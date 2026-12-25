"""Ninth-batch scenarios and the facts that their answers state."""
import hashlib
import re
import sys
import unittest
from pathlib import Path
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scenarios.practical_09 import build

class PracticalBatch9Tests(unittest.TestCase):
    def setUp(self):
        self.built=build()
        self.q={r["item_id"]:r for r in load_records(ROOT/"dataset/pilot/questions.jsonl")}
        self.a={r["item_id"]:r["reference_answer"] for r in load_records(ROOT/"dataset/pilot/answers.jsonl")}
    def test_published_text_is_generated_text(self):
        for item,(text,_) in self.built.items():
            self.assertEqual(self.q[item]["scenario"],text,item)
    def test_addresses(self):
        text,facts=self.built["COM-C03-002"]
        rows=re.findall(r"^(q\d)  (\S+)\s+(.+?)\s{2,}/",text,re.M)
        for trusted,key in ((None,"now"),({"10.0.0.5","192.0.2.10"},"true")):
            for item,peer,header in rows:
                chain=[x.strip() for x in header.split(",")]+[peer]
                while len(chain)>1 and (trusted is None or chain[-1] in trusted):
                    chain.pop()
                self.assertEqual(chain[-1],facts[key][item])
    def test_cache_times(self):
        for name,value in self.built["COM-C04-003"][1].items():
            self.assertRegex(self.a["COM-C04-003"],rf"\| {name} \|.*{value}")
    def test_self_approval(self):
        f=self.built["COM-C06-003"][1]
        self.assertEqual((f["ids"],f["self_total"]),(["P-306","P-318"],8700000))
        self.assertIn("8,700,000",self.a["COM-C06-003"])
    def test_signature_rule(self):
        self.assertEqual(self.built["COM-C08-004"][1]["ok"],["u1","u4"])
    def test_hash_migration(self):
        names={}
        exec(re.search(r"```python\n(.*?)```",self.a["COM-C07-003"],re.S).group(1),names)
        for salt in (b"","s".encode()*16):
            row=names["wrap"](hashlib.sha256(salt+b"pw").digest(),salt)
            self.assertTrue(names["check"](row,"pw"))
            self.assertFalse(names["check"](row,"px"))
        self.assertTrue(names["check"](names["create"]("pw"),"pw"))

if __name__=="__main__":
    unittest.main()
