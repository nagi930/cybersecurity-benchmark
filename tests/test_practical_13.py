"""Thirteenth-batch scenarios and the facts that their answers state."""
import re
import sys
import types
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scenarios.practical_13 import CARD, SESS, build

class PracticalBatch13Tests(unittest.TestCase):
    def setUp(self):
        self.built=build()
        self.q={r["item_id"]:r for r in load_records(ROOT/"dataset/pilot/questions.jsonl")}
        self.a={r["item_id"]:r["reference_answer"] for r in load_records(ROOT/"dataset/pilot/answers.jsonl")}
    def run_code(self,item,**names):
        exec(re.search(r"```python\n(.*?)```",self.a[item],re.S).group(1),names)
        return names
    def test_published_text_is_generated_text(self):
        for item,(text,_) in self.built.items():
            self.assertEqual(self.q[item]["scenario"],text,item)
    def test_session_policy(self):
        valid=self.run_code("WAF-W16-002",timedelta=timedelta)["valid"]
        t=lambda s:datetime.strptime(s,"%H:%M")
        got={i:valid(types.SimpleNamespace(revoked=r.startswith("예"),created=t(a),last_action=t(u)),t("18:00")) for i,a,u,_,r in SESS}
        self.assertEqual(got,{i:v=="ok" for i,v in self.built["WAF-W16-002"][1].items()})
    def test_masking(self):
        n=self.run_code("WAF-W22-002")
        self.assertEqual(n["clean_query"](f"card={CARD}&q=a"),"card=****&q=a")
        self.assertEqual(n["clean"]("orderNo","2026122400012345"),"2026122400012345")
        self.assertNotIn(CARD,n["clean"]("memo",f"번호 {CARD} 확인"))
        self.assertEqual(n["clean_headers"]({"Authorization":"Bearer x"}),{"Authorization":"****"})
    def test_counts(self):
        self.assertEqual((self.built["WAF-W19-004"][1]["tickets"],self.built["WAF-W20-001"][1]["docs"],self.built["WAF-W20-003"][1]["people"]),(92,40000,251))

if __name__=="__main__":
    unittest.main()
