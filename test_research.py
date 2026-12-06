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
