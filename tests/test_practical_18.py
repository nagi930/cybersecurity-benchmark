"""Eighteenth-batch scenarios and the facts that their answers state."""
import os
import re
import sys
import unittest
from pathlib import Path
from urllib.parse import unquote, unquote_plus
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scenarios.practical_18 import COMMON, build

class PracticalBatch18Tests(unittest.TestCase):
    def setUp(self):
        self.built=build()
        self.q={r["item_id"]:r for r in load_records(ROOT/"dataset/pilot/questions.jsonl")}
        self.a={r["item_id"]:r for r in load_records(ROOT/"dataset/pilot/answers.jsonl")}
    def test_published_text_is_generated_text(self):
        for item,(text,_) in self.built.items():
            self.assertEqual(self.q[item]["scenario"],text,item)
    def test_pairs(self):
        rubric=lambda i:[(c["description"],c["points"]) for c in self.a[i]["criteria"]]
        self.assertEqual(rubric("REL-R10-001"),rubric("REL-R10-003"))
        for item in ("REL-R10-002","REL-R10-004"):
            for line in COMMON:
                self.assertIn(line,self.built[item][0])
        self.assertNotIn("203.0.113.219",self.built["REL-R10-002"][0])
        self.assertIn("203.0.113.219",self.built["REL-R10-004"][0])
    def test_double_decoding(self):
        seen=[]
        for query in ("..%2F..%2Fetc%2Fpasswd","%252e%252e%252f%252e%252e%252fetc%252fpasswd"):
            name=unquote_plus(query)
            self.assertIn(query,self.built["REL-R12-003"][0])
            seen.append((".." in name,os.path.normpath(os.path.join("/srv/files",unquote(name)))))
        self.assertEqual(seen,[(True,"/etc/passwd"),(False,"/etc/passwd")])
        names={}
        exec(re.search(r"```python\n(.*?)```",self.a["REL-R12-003"]["reference_answer"],re.S).group(1),names)
        self.assertTrue(names["resolve"]("a.pdf"))
        self.assertIsNone(names["resolve"]("../../etc/passwd"))

if __name__=="__main__":
    unittest.main()
