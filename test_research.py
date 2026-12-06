import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import research as app
import review

def sample(number=1):
    payload = dict(commit="a"*40,checks=copy.deepcopy(app.REFERENCE))
    return dict(number=number,user=dict(login="demo"),state="open",title="[Reproduction] test",
                body="```json\n"+json.dumps(payload)+"\n```")

class Tests(unittest.TestCase):
    def test_reject(self):
        for k,v in [("restart_equal",False),("source_sha256","bad"),("final",{}),("config",{})]:
            with self.assertRaises(ValueError):
                app.validate({**app.REFERENCE,k:v})
        for v in [float("nan"),False,-1,1e-6]:
            report=copy.deepcopy(app.REFERENCE)
            report["max_abs"]["bath_error_J"]=v
            with self.assertRaises(ValueError):
                app.validate(report)

    def test_intake_and_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            folder=root/"test/research"
            items=[sample(),sample(2),dict(sample(3),body="failed"),
                   dict(sample(4),title="physics"),dict(sample(5),pull_request={})]
            app.sync("test/research",items,root)
            before=(folder/"index.json").read_bytes()
            app.sync("test/research",items,root)
            self.assertEqual(before,(folder/"index.json").read_bytes())
            rows=json.loads(before)
            self.assertEqual([r["kind"] for r in rows.values()],
                             ["待独立复核","重复报告","需人工检查","研究提案","代码提案"])
            proof=root/"review.json"
            proof.write_bytes(app.encode(dict(commit="a"*40,checks={**app.REFERENCE,"platform":"TestOS"})))
            version=rows["1"]["version"]
            with self.assertRaises(ValueError):
                review.decide(folder,1,version,proof,"demo")
            review.decide(folder,1,version,proof,"reviewer")
            review.change(folder,None)
            self.assertIsNone(json.loads((folder/"decisions.json").read_bytes())[-1])
            with self.assertRaises(ValueError):
                review.change(folder,None)
            items[0]["body"]="retracted"
            app.sync("test/research",items,root)
            with self.assertRaises(ValueError):
                review.decide(folder,1,version,proof,"reviewer")
            self.assertEqual(len(list((folder/"history/1").glob("*.json"))),2)

    def test_pagination(self):
        from io import BytesIO
        pages = [app.encode([sample(i) for i in range(1,101)]),app.encode([sample(101)])]
        with patch("urllib.request.urlopen",side_effect=[BytesIO(page) for page in pages]):
            self.assertEqual(len(list(app.receive("test/research"))),101)

    def test_fields(self):
        import re
        from urllib.parse import urlsplit, parse_qs
        readme = (app.ROOT/"README.md").read_text(encoding="utf8")
        links = re.findall(r"\| \[(0[0-6]) [^\]]+\]\((https[^)]+)\)",readme)
        self.assertEqual([k for k,_ in links], [f"{i:02}" for i in range(7)])
        for k,url in links:
            query = parse_qs(urlsplit(url).query)
            self.assertTrue((app.ROOT/".github/ISSUE_TEMPLATE"/query["template"][0]).is_file())
            self.assertEqual(app.taxonomy(dict(title=query["title"][0]))[0],[k])
        self.assertEqual(app.taxonomy(dict(title="[A01] [07]",body="Direction:\r\nNext")), (["00"],"未指定"))
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            a,b=sample(),sample(2)
            a.update(title="[Reproduction] [06] [01] [06] Test",body="Direction: Heat  flow\r\n"+a["body"])
            b.update(title="[01] Other",body="方向：heat flow",user=dict(login="second"),state="closed")
            app.sync("test/research",[a,b],root)
            rows=json.loads((root/"test/research/index.json").read_bytes())
            self.assertEqual(len(rows),2)
            self.assertEqual(rows["1"]["fields"],["01","06"])
            self.assertEqual(rows["1"]["kind"],"待独立复核")
            summary=(root/"test/research/INBOX.md").read_text(encoding="utf8")
            self.assertIn("01 基础物理 / Heat flow · #1 #2 · 多人参与",summary)
            self.assertIn("06 观测与科学验证 / Heat flow · #1",summary)
            self.assertNotIn("<script>",str(app.field_index({"1":dict(rows["1"],direction="<script>")})))

    def test_first_contribution(self):
        idea = dict(sample(), title="[Idea] Can light be isolated?", body="Why?", state="closed")
        self.assertEqual(app.classify(idea)[0], "想法与疑问")
        self.assertEqual(app.taxonomy(idea)[0], ["00"])
        self.assertEqual(app.classify(dict(idea, pull_request={}))[0], "代码提案")
        with tempfile.TemporaryDirectory() as tmp:
            app.sync("test/first", [idea], Path(tmp))
            row = json.loads((Path(tmp)/"test/first/index.json").read_bytes())["1"]
            self.assertEqual((row["author"], row["state"], row["kind"]), ("demo", "closed", "想法与疑问"))
        for path in ("README.md", "docs/start.md", "docs/run.md", "docs/capabilities.md"):
            doc = app.ROOT/path
            for url in app.re.findall(r"\]\(([^)]+)\)",doc.read_text(encoding="utf8")):
                if url.startswith("https://"):
                    if "?template=" in url:
                        name = url.split("?template=")[1].split("&")[0]
                        self.assertTrue((app.ROOT/".github/ISSUE_TEMPLATE"/name).is_file(), url)
                elif not url.startswith("#"):
                    self.assertTrue((doc.parent/url.split("#")[0]).is_file(), url)
