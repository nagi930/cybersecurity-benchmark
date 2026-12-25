"""Tenth-batch scenarios and the facts that their answers state."""
import json
import re
import sys
import unittest
from pathlib import Path
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scenarios.practical_10 import INST, NAMES, alerts, build

class PracticalBatch10Tests(unittest.TestCase):
    def setUp(self):
        self.built=build()
        self.q={r["item_id"]:r for r in load_records(ROOT/"dataset/pilot/questions.jsonl")}
        self.a={r["item_id"]:r["reference_answer"] for r in load_records(ROOT/"dataset/pilot/answers.jsonl")}
    def code(self,item):
        return re.search(r"```python\n(.*?)```",self.a[item],re.S).group(1)
    def test_published_text_is_generated_text(self):
        for item,(text,_) in self.built.items():
            self.assertEqual(self.q[item]["scenario"],text,item)
    def test_nested_json(self):
        f=self.built["COM-C09-003"][1]
        inner=json.loads(json.loads(f["line"])["raw"])
        self.assertEqual((inner["path"],inner["name"]),(f["path"],f["name"]))
    def test_lossy_names_collide(self):
        a,b=(n.decode("utf-8","replace") for n in NAMES)
        self.assertEqual(a,b)
        names={}
        exec(self.code("COM-C09-004"),names)
        self.assertEqual(names["name"],NAMES[0].decode("euc-kr"))
    def test_version_rule(self):
        names={}
        exec(self.code("COM-C11-003"),names)
        self.assertEqual([i for i,v,o,r,_ in INST if names["vulnerable"](v,o,r)],["e1","e8"])
    def test_alerts_before_and_after(self):
        self.assertEqual([u for _,u in alerts()],["lim"])
        self.assertEqual([u for _,u in alerts(window=600,after=600)],["lim","woo","song"])
    def test_rates(self):
        f=self.built["COM-C15-003"][1]
        self.assertEqual([round(100*f[k],1) for k in ("ppv","ppv_b","ideal","real")],[1.0,91.7,49.5,2.4])
        for part in ("1.0%","91.7%","49.5%","2.4%"):
            self.assertIn(part,self.a["COM-C15-003"])

if __name__=="__main__":
    unittest.main()
