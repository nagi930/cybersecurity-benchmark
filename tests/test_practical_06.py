"""Sixth-batch scenarios, facts, and the Python fixes in the answers."""
import html
import re
import sys
import tempfile
import types
import unicodedata
import unittest
from pathlib import Path
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scenarios.practical_06 import build

class PracticalBatch6Tests(unittest.TestCase):
    def setUp(self):
        self.built=build()
        self.q={r["item_id"]:r for r in load_records(ROOT/"dataset/pilot/questions.jsonl")}
        self.a={r["item_id"]:r["reference_answer"] for r in load_records(ROOT/"dataset/pilot/answers.jsonl")}
    def block(self,item):
        return re.search(r"```python\n(.*?)```",self.a[item],re.S)[1]
    def test_published_text_is_generated_text(self):
        for item,(text,_) in self.built.items():
            self.assertEqual(self.q[item]["scenario"],text,item)
    def test_answers_state_the_computed_facts(self):
        f={k:v[1] for k,v in self.built.items()}
        want={"WAF-W01-003":[f"{f['WAF-W01-003']['auto']:,}원"],"WAF-W02-003":[f"{v:,}바이트" for v in f["WAF-W02-003"]["unseen"].values()],"WAF-W03-002":[f"{f['WAF-W03-002']['count']:,}건"],
            "WAF-W04-001":f["WAF-W04-001"]["hosts"],"WAF-W04-003":f["WAF-W04-003"]["resolved"],"WAF-W05-002":f["WAF-W05-002"]["words"]}
        for item,parts in want.items():
            for part in parts:
                self.assertIn(part,self.a[item],item)
        self.assertEqual(len(f["WAF-W02-002"]["body"]),6)
    def test_escaping_after_normalisation(self):
        request=types.SimpleNamespace(args={"q":"\uff1cb\uff1e"})
        ns={"unicodedata":unicodedata,"html":html,"request":request}
        exec("def view():\n"+re.sub(r"^","    ",self.block("WAF-W05-003"),flags=re.M),ns)
        self.assertEqual(ns["view"](),"<p>&lt;b&gt; 검색 결과</p>")
    def test_download_fix(self):
        class NotFound(Exception): pass
        def abort(code): raise NotFound(code)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"files"; root.mkdir(); (Path(tmp)/"app.yml").write_text("key")
            for name in ("report.pdf","10%20off.pdf"): (root/name).write_text("x")
            source=self.block("WAF-W05-004").replace("/srv/files",str(root))
            for name,ok in (("report.pdf",True),("10%20off.pdf",True),("../app.yml",False),("..%2fapp.yml",False),(str(Path(tmp)/"app.yml"),False)):
                ns={"request":types.SimpleNamespace(args={"name":name}),"abort":abort,"send_file":lambda p:p}
                exec("def view():\n"+re.sub(r"^","    ",source,flags=re.M),ns)
                if ok: self.assertEqual(ns["view"]().name,name)
                else: self.assertRaises(NotFound,ns["view"])

if __name__=="__main__":
    unittest.main()
