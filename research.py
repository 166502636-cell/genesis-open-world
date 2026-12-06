"""Read-only GitHub intake. Never runs submitted code or renders submitted Markdown."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parent
STORE = ROOT / ".research"
REFERENCE = json.loads((ROOT / "docs/reference.json").read_text(encoding="utf8"))
LIMITS = dict(mass_error_kg=1e-15, bath_error_J=1e-10, micro_error_J=1e-13,
              optical_error_J=1e-15, tracer_error_mol=1e-18, divergence_s=1e-8, Re_component=.1)


def encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True, indent=2).encode()


def digest(value):
    return hashlib.sha256(value).hexdigest()


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(data)
    os.replace(tmp.name, path)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def remote():
    url = git("remote", "get-url", "origin")
    match = re.fullmatch(r"(?:git@github.com:|https://github.com/)([\w.-]+/[\w.-]+)", url)
    if not match:
        raise ValueError("请指定 --repo owner/repository")
    return match[1].removesuffix(".git")


def receive(repo):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "Genesis-research"}
    token = os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    def request(endpoint):
        url = f"https://api.github.com/repos/{repo}/{endpoint}"
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as response:
            return json.load(response)
    page = 1
    while True:
        batch = request(f"issues?state=all&sort=created&direction=asc&per_page=100&page={page}")
        for item in batch:
            if "pull_request" in item and item["state"] == "open":
                pr = request(f"pulls/{int(item['number'])}")
                item["head_sha"] = pr["head"]["sha"]
                item["base_ref"] = pr["base"]["ref"]
            yield item
        if len(batch) < 100:
            break
        page += 1


def validate(report):
    def walk(actual, reference, key):
        if isinstance(reference, dict):
            if not isinstance(actual, dict) or set(actual) != set(reference):
                raise ValueError(key + " 字段不匹配")
            for k,v in reference.items():
                walk(actual[k], v, key+"."+k)
        elif isinstance(reference, bool):
            if actual is not reference:
                raise ValueError(key + " 重启结果异常")
        elif isinstance(reference, str):
            if not isinstance(actual,str) or not actual.strip() or len(actual)>128:
                raise ValueError(key + " 无效文字")
        elif type(actual) not in (float,int) or not math.isfinite(actual):
            raise ValueError(key + " 非有限数字")
    walk(report, REFERENCE, "checks")
    if report["source_sha256"] != REFERENCE["source_sha256"] or report["config"] != REFERENCE["config"]:
        raise ValueError("快照或工况不同")
    for key,limit in LIMITS.items():
        peak = report["max_abs"][key]
        if not 0 <= peak < limit or abs(report["final"][key]) > peak:
            raise ValueError(key + " 误差超限或记录矛盾")
    for section in ("final","cold_control","disconnected"):
        for key, expected in REFERENCE[section].items():
            observed = report[section][key]
            if key in LIMITS:
                if abs(observed) >= LIMITS[key]:
                    raise ValueError(section+"."+key+" 超限")
            elif not math.isclose(observed,expected,rel_tol=1e-8,abs_tol=1e-15):
                raise ValueError(section+"."+key+" 偏离参考值")


def classify(item):
    if "pull_request" in item:
        return "代码提案", "审查差异、独立复跑与分支检查", None
    if item["title"].lower().startswith("[idea]"):
        return "想法与疑问", "等待讨论，尚未作为实验验证", None
    if not item["title"].lower().startswith("[reproduction]"):
        return "研究提案", "核查来源、授权和可检验预测", None
    try:
        body = item.get("body") or ""
        matches = re.findall(r"(?ms)^```json[ \t]*\r?\n(.*?)^```[ \t]*\r?$", body)
        if len(matches)!=1:
            raise ValueError("需一段 JSON 或人工处理错误日志")
        payload = json.loads(matches[0])
        if not re.fullmatch("[0-9a-f]{40}",payload["commit"]):
            raise ValueError("缺少提交哈希")
        if set(payload)!={"checks","commit"}:
            raise ValueError("提交字段错误")
        validate(payload["checks"])
        return "待独立复核", "数值初筛通过，需排除复制或同源结果", digest(encode(payload))
    except (ValueError, TypeError, KeyError, OverflowError, RecursionError) as exc:
        return "需人工检查", str(exc)[:100], None


FIELDS = ["自由探索", "基础物理", "物质与化学", "环境与空间",
          "复杂系统与生命起源", "计算科学与人工智能", "观测与科学验证"]


def taxonomy(item):
    codes = sorted(set(re.findall(r"\[(0[0-6])\]", item["title"]))) or ["00"]
    match = re.search(r"(?im)^[ \t]*(?:direction|方向)[ \t]*[:：]([^\r\n]*)",
                      item.get("body") or "")
    name = " ".join(match[1].split()) if match else ""
    return codes, name or "未指定"


def field_index(rows):
    groups = {}
    for row in rows.values():
        for code in row["fields"]:
            key = code, row["direction"].casefold()
            groups.setdefault(key, []).append(row)
    lines = ["## 领域与自定方向 / Research directory", ""]
    for (code, _), projects in sorted(groups.items()):
        name = re.sub(r"[^\w .，。()+/-]", " ", projects[0]["direction"])[:80]
        authors = {p["author"].casefold() for p in projects}
        refs = " ".join(f"#{p['number']}" for p in projects)
        note = " · 多人参与，建议复核分类" if len(authors) > 1 and projects[0]["direction"] != "未指定" else ""
        lines.append(f"- {code} {FIELDS[int(code)]} / {name} · {refs}{note}")
    return lines + ["", "## 项目 / Projects", ""]


def sync(repo, entries, store=STORE):
    if not re.fullmatch(r"[a-zA-Z0-9_-]+/[a-zA-Z0-9_.-]+",repo) or repo.split("/")[1] in (".",".."):
        raise ValueError("Invalid repository")
    directory = store/repo
    rows,seen = {},{}
    for item in entries:
        number = int(item["number"])
        raw = encode(item)
        version = digest(raw)
        save(directory/"history"/str(number)/(version+".json"),raw)
        kind,reason,fingerprint = classify(item)
        if fingerprint in seen:
            kind,reason = "重复报告",f"与 #{seen[fingerprint]} 的提交内容相同"
        elif fingerprint:
            seen[fingerprint]=number
        fields,direction = taxonomy(item)
        rows[number] = dict(fields=fields,direction=direction,number=number,kind=kind,reason=reason,state=item["state"],
            author=item["user"]["login"],title=item["title"],version=version,
            head=item.get("head_sha"),updated=item.get("updated_at"))
    lines = [f"# {repo} 研究收件箱","",f"共 {len(rows)} 项，开放中 {sum(r['state']=='open' for r in rows.values())} 项。自动初筛只用于安排复核。",""]
    lines.extend(field_index(rows))
    for row in sorted(rows.values(),key=lambda r:r["updated"] or "",reverse=True):
        n = row["number"]
        title = re.sub(r"[^\w .，。！？-]", " ",row["title"])[:90]
        reason = re.sub(r"[^\w .，。！？#-]", " ",row["reason"])
        author = re.sub(r"[^\w-]", "",row["author"])
        lines.append(f"- [#{n}](https://github.com/{repo}/issues/{n}) {row['state']} · **{row['kind']}** · {title} · {author} · {reason}")
        if row["head"]:
            lines.append("  - 待审提交 " + row["head"])
    save(directory/"index.json",encode(rows))
    save(directory/"INBOX.md",("\n".join(lines)+"\n").encode())
    print(directory/"INBOX.md")


def submit():
    if git("status","--porcelain","--untracked-files=no"):
        raise ValueError("请使用干净版本复现")
    commit = git("rev-parse","HEAD")
    subprocess.run([__import__("sys").executable,"outer/check.py"],cwd=ROOT,check=True)
    checks=json.loads((ROOT/"outer/checks.json").read_bytes())
    validate(checks)
    if git("rev-parse","HEAD")!=commit or git("status","--porcelain","--untracked-files=no"):
        raise ValueError("运行期间版本变更")
    path = STORE/"submission.md"
    save(STORE/"evidence.json",encode(dict(commit=commit,checks=checks)))
    save(path,b"```json\n"+encode(dict(commit=commit,checks=checks))+b"\n```\n")
    print(path)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("action",choices=["submit","sync","verify"])
    parser.add_argument("--repo")
    args=parser.parse_args()
    if args.action=="submit":
        submit()
    elif args.action=="verify":
        validate(json.loads((ROOT/"outer/checks.json").read_bytes()))
    else:
        repo=args.repo or remote()
        sync(repo,receive(repo))
