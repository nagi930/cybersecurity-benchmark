"""Scenarios from batch 21 on: published text equals generated text, and computed facts appear in answers."""
import importlib
import re
import sys
import unittest
from pathlib import Path
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
MODULES=sorted(p.stem for p in (ROOT/"scenarios").glob("practical_*.py") if int(p.stem.split("_")[1])>=21)

class PracticalBasicTests(unittest.TestCase):
    def setUp(self):
        self.q={r["item_id"]:r for r in load_records(ROOT/"dataset/pilot/questions.jsonl")}
        self.a={r["item_id"]:r["reference_answer"] for r in load_records(ROOT/"dataset/pilot/answers.jsonl")}
        self.modules={m:importlib.import_module("scenarios."+m) for m in MODULES}
    def test_published_text_and_facts(self):
        for module in self.modules.values():
            for item,(text,facts) in module.build().items():
                self.assertEqual(self.q[item]["scenario"],text,item)
                for value in facts.get("in_answer",[]):
                    self.assertIn(value,self.a[item],item)
    def python(self,item):
        names={}
        exec(re.search(r"```python\n(.*?)```",self.a[item],re.S).group(1),names)
        return names
    def test_address_code(self):
        fixed=self.python("COM-C02-004")["is_internal"]
        old=self.modules["practical_21"].prefix_rule
        ips=("10.200.3.4","172.31.9.9","172.40.1.5","192.168.0.7","172.15.8.8")
        self.assertEqual([i for i in ips if fixed(i)!=old(i)],["172.40.1.5","172.15.8.8"])

if __name__=="__main__":
    unittest.main()
