import copy
import unittest
from pathlib import Path
from cyberbench.dataset_cli import load_records
from cyberbench.derivation_checks import check_derivations

ROOT=Path(__file__).resolve().parents[1]

class DerivationTests(unittest.TestCase):
    def setUp(self):
        self.d,self.q,self.a,self.e=(load_records(ROOT/f"dataset/pilot/{n}.jsonl") for n in ("derivations","questions","answers","evidence"))
    def check(self,d):
        return check_derivations(ROOT,d,self.q,self.a,self.e)
    def test_valid(self):
        self.assertEqual(self.check(self.d),[])
    def test_reports_broken_links(self):
        d=copy.deepcopy(self.d[:1])
        d[0]["claims"][0]["answer_quote"]="답안에 없는 문장"
        d[0]["claims"][1]["scenario_lines"]=[99]
        d[0]["claims"]=[c for c in d[0]["claims"] if "R04" not in c["criterion_ids"]]
        errors=" ".join(self.check(d))
        for text in ("text not in the answer","scenario line out of range","criterion without a claim"):
            self.assertIn(text,errors)

if __name__=="__main__":
    unittest.main()
