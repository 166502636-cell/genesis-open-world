"""Local maintainer decisions. Candidate and rollback pointers, never live world data."""
import argparse
import json
import re
from pathlib import Path
from research import STORE, digest, encode, save, validate

def decide(directory, number, version, evidence, reviewer):
    index = json.loads((directory/"index.json").read_bytes())
    item = index[str(number)]
    if item["version"]!=version or item["state"]!="open" or item["kind"]!="待独立复核":
        raise ValueError("请重新同步，核对状态和版本")
    if reviewer.lower()==item["author"].lower() or not reviewer.strip():
        raise ValueError("需要另一位复核者")
    raw = (directory/"history"/str(number)/(version+".json")).read_bytes()
    if digest(raw)!=version:
        raise ValueError("归档不匹配")
    body=json.loads(raw)["body"]
    submitted=json.loads(re.findall(r"(?ms)^```json[ \t]*\r?\n(.*?)^```[ \t]*\r?$",body)[0])
    proof=evidence.read_bytes()
    result=json.loads(proof)
    if result["commit"]!=submitted["commit"]:
        raise ValueError("复核版本不同")
    validate(result["checks"])
    if result["checks"]==submitted["checks"]:
        raise ValueError("同一份结果无法提供独立证据，请人工审查同平台复现")
    entry=dict(number=number,version=version,reviewer=reviewer,proof=digest(proof),commit=result["commit"])
    save(directory/"proofs"/(entry["proof"]+".json"),proof)
    change(directory,entry)

def change(directory,entry):
    ledger=directory/"decisions.json"
    records=json.loads(ledger.read_bytes()) if ledger.exists() else []
    stack=[]
    for record in records:
        if record is None:
            stack.pop()
        else:
            stack.append(record)
    if entry is None and not stack:
        raise ValueError("当前没有可撤销的候选")
    if entry is not None and entry in stack:
        raise ValueError("候选已登记")
    records.append(entry)
    save(ledger,encode(records))
    print("候选记录",len(stack)+(1 if entry else -1))

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("repo")
    sub=parser.add_subparsers(dest="action",required=True)
    add=sub.add_parser("candidate")
    add.add_argument("number",type=int)
    add.add_argument("version")
    add.add_argument("evidence",type=Path)
    add.add_argument("reviewer")
    sub.add_parser("rollback")
    args=parser.parse_args()
    directory=STORE/args.repo
    if not directory.resolve().is_relative_to(STORE.resolve()) or not (directory/"index.json").is_file():
        raise ValueError("请先同步仓库")
    if args.action=="candidate":
        decide(directory,args.number,args.version,args.evidence,args.reviewer)
    else:
        change(directory,None)
