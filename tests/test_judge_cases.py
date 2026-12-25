import unittest
from pathlib import Path
from cyberbench.calibration_checks import check_calibration
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]

class JudgeCaseTests(unittest.TestCase):
    def setUp(self):
        self.c=load_records(ROOT/"dataset/calibration/judge_cases.jsonl")
        self.g=load_records(ROOT/"dataset/calibration/judge_design.jsonl")
        self.q,self.a=(load_records(ROOT/f"dataset/pilot/{n}.jsonl") for n in ("questions","answers"))
    def test_valid(self):
        self.assertEqual(check_calibration(ROOT,self.c,self.q,self.a),[])
    def test_every_judge_competency_has_one_group(self):
        want=[r["competency_id"] for r in load_records(ROOT/"blueprint/competencies/judge.jsonl")]
        self.assertEqual(sorted(g["competency_id"] for g in self.g),sorted(want))
        self.assertEqual(sorted(i for g in self.g for i in g["cases"]),sorted(c["calibration_id"] for c in self.c))
    def test_relations_hold_in_the_labels(self):
        by={c["calibration_id"]:c for c in self.c}
        for g in self.g:
            with self.subTest(g["competency_id"]):
                cases=[by[i] for i in g["cases"]]
                self.assertTrue(all(c["variant"]==g["competency_id"] for c in cases))
                scores=[c["expected_scores"] for c in cases]
                if g["relation"] in ("equal","ordered"):
                    self.assertEqual(len(cases),2)
                    self.assertEqual(cases[0]["item_id"],cases[1]["item_id"])
                if g["relation"]=="equal":
                    self.assertEqual(scores[0],scores[1])
                elif g["relation"]=="ordered":
                    self.assertGreater(sum(scores[0].values()),sum(scores[1].values()))
                elif g["relation"]=="full":
                    limits={r["item_id"]:{c["criterion_id"]:c["points"] for c in r["criteria"]} for r in self.a}
                    self.assertTrue(all(c["expected_scores"]==limits[c["item_id"]] for c in cases))
                else:
                    self.assertEqual((g["relation"],len(cases)),("single",1))

if __name__=="__main__":
    unittest.main()
