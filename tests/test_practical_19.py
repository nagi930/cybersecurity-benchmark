"""Nineteenth-batch scenarios and the facts that their answers state."""
import sys
import unittest
from pathlib import Path
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scenarios.practical_19 import build

class PracticalBatch19Tests(unittest.TestCase):
    def setUp(self):
        self.built=build()
        self.q={r["item_id"]:r for r in load_records(ROOT/"dataset/pilot/questions.jsonl")}
        self.a={r["item_id"]:r["reference_answer"] for r in load_records(ROOT/"dataset/pilot/answers.jsonl")}
    def test_published_text_is_generated_text(self):
        for item,(text,_) in self.built.items():
            self.assertEqual(self.q[item]["scenario"],text,item)
    def test_answers_state_computed_facts(self):
        fact=lambda i:self.built[i][1]
        self.assertIn(f"{fact('XDM-X02-002')['size']}바이트",self.a["XDM-X02-002"])
        self.assertEqual(round(fact("XDM-X05-003")["rate"]),12)
        self.assertIn(f"{fact('XDM-X05-003')['share']*100:.1f}%",self.a["XDM-X05-003"])
        self.assertIn(f"{fact('XDM-X07-003')['p']*100:.2f}%",self.a["XDM-X07-003"])
        self.assertIn(f"{fact('XDM-X07-003')['two']*100:.0f}%",self.a["XDM-X07-003"])
        scope=fact("XDM-X08-003")
        self.assertIn(f"{scope['miss']}대",self.a["XDM-X08-003"])
        self.assertIn(f"{scope['pct']:.1f}%",self.a["XDM-X08-003"])

if __name__=="__main__":
    unittest.main()
