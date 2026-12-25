"""Fifteenth-batch scenarios and the facts that their answers state."""
import re
import sys
import unittest
from pathlib import Path
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scenarios.practical_15 import EV, build

class PracticalBatch15Tests(unittest.TestCase):
    def setUp(self):
        self.built=build()
        self.q={r["item_id"]:r for r in load_records(ROOT/"dataset/pilot/questions.jsonl")}
        self.a={r["item_id"]:r["reference_answer"] for r in load_records(ROOT/"dataset/pilot/answers.jsonl")}
    def test_published_text_is_generated_text(self):
        for item,(text,_) in self.built.items():
            self.assertEqual(self.q[item]["scenario"],text,item)
    def test_image_rule(self):
        n={}
        exec(re.search(r"```python\n(.*?)```",self.a["EDR-E04-003"],re.S).group(1),n)
        self.assertEqual([i for i,im,c,p,s,_ in EV if n["check"](im,c,p,s)=="정상"],["v2","v5"])
    def test_arguments(self):
        f=self.built["EDR-E18-001"][1]
        source="D:\\My Data\\a.txt"
        self.assertEqual([f[k][1] for k in ("c1","c2","c3")],[source]*3)
        self.assertEqual(f["c1"][2],'E:\\out"')
        self.assertEqual(f["c3"][2],"E:\\out\\")
        self.assertEqual(len(f["c4"]),4)
        self.assertEqual(f["c5"][1],"D:\\HR\\salary.xlsx")
    def test_figures(self):
        self.assertEqual(self.built["EDR-E06-004"][1]["kb"],264)
        self.assertEqual(self.built["EDR-E15-003"][1]["deadline"],"11:10")

if __name__=="__main__":
    unittest.main()
