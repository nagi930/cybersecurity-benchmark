"""Fourteenth-batch scenarios and the facts that their answers state."""
import gzip
import re
import sys
import unittest
from pathlib import Path
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scenarios.practical_14 import build

class PracticalBatch14Tests(unittest.TestCase):
    def setUp(self):
        self.built=build()
        self.q={r["item_id"]:r for r in load_records(ROOT/"dataset/pilot/questions.jsonl")}
        self.a={r["item_id"]:r["reference_answer"] for r in load_records(ROOT/"dataset/pilot/answers.jsonl")}
    def test_published_text_is_generated_text(self):
        for item,(text,_) in self.built.items():
            self.assertEqual(self.q[item]["scenario"],text,item)
    def test_scores(self):
        got={k:(v[0],v[3]) for k,v in self.built["WAF-W37-001"][1].items()}
        self.assertEqual(got,{"k1":(3,"통과"),"k2":(5,"차단"),"k3":(3,"통과"),"k4":(12,"차단"),"k5":(2,"응답 차단"),"k6":(4,"통과")})
    def test_threshold_estimates(self):
        f=self.built["WAF-W37-004"][1]
        self.assertEqual((f["attack"],f["normal_left"],round(902*171/200)),(63,239,771))
    def test_counts(self):
        f=self.built["WAF-W38-003"][1]
        self.assertEqual((round(f["expected"]),round(f["sd"])),(96220,138))
    def test_body_limit(self):
        self.assertEqual([k for k,v in self.built["WAF-W35-002"][1].items() if v=="통과"],["r1","r4"])
    def test_bounded_inflate(self):
        n={}
        exec(re.search(r"```python\n(.*?)```",self.a["WAF-W35-003"],re.S).group(1),n)
        self.assertEqual(len(n["inflate"](gzip.compress(b"a"*1000),1000)),1000)
        with self.assertRaises(n["TooLarge"]):
            n["inflate"](gzip.compress(b"a"*1001),1000)
        with self.assertRaises(ValueError):
            n["inflate"](gzip.compress(b"abc")[:-3])

if __name__=="__main__":
    unittest.main()
