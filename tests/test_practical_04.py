"""Fourth-batch scenarios and the facts that their answers state."""
import sys
import unittest
from pathlib import Path
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scenarios.practical_04 import build

class PracticalBatch4Tests(unittest.TestCase):
    def setUp(self):
        self.built=build()
        self.q={r["item_id"]:r for r in load_records(ROOT/"dataset/pilot/questions.jsonl")}
        self.a={r["item_id"]:r["reference_answer"] for r in load_records(ROOT/"dataset/pilot/answers.jsonl")}
    def test_published_text_is_generated_text(self):
        for item,(text,_) in self.built.items():
            self.assertEqual(self.q[item]["scenario"],text,item)
    def test_answers_state_the_computed_facts(self):
        f={k:v[1] for k,v in self.built.items()}
        clock=f["WAF-W10-004"]
        want={
            "WAF-W10-001":[*f["WAF-W10-001"]["complete"],f"{f['WAF-W10-001']['sent']:,}바이트"],
            "WAF-W10-004":[f"{-clock['hi']:.3f}초",f"{-clock['lo']:.3f}초",*(f"{x:.3f}초" for x in clock["delete"])],
            "WAF-W14-001":[x[0] for x in f["WAF-W14-001"]["bad"]],
            "WAF-W14-002":[f"{f['WAF-W14-002']['missing']}명"],
            "WAF-W14-003":[f"{x:,}바이트" for x in f["WAF-W14-003"]["limit"]]+[f"{f['WAF-W14-003']['dup']}건"],
            "WAF-W14-004":[*f["WAF-W14-004"]["event_expiry"],f["WAF-W14-004"]["disk"]],
            "WAF-W14-005":[f"{f['WAF-W14-005']['total']:,}원","네 번"],
        }
        for item,parts in want.items():
            for part in parts:
                self.assertIn(part,self.a[item],item)
        self.assertEqual(len(f["WAF-W14-005"]["extra"]),4)

if __name__=="__main__":
    unittest.main()
