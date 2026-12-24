import unittest
from cyberbench.judge import validate_grade,judge_messages

class JudgeTests(unittest.TestCase):
    def setUp(self):
        self.a=dict(reference_answer="reference",criteria=[dict(criterion_id="r",points=10,evidence_ids=["e"])],critical_errors=["unsupported conclusion"])
        self.g=dict(criteria=[dict(criterion_id="r",score=8,reason="partial")],critical_errors=[])
    def test_valid(self):
        self.assertEqual(validate_grade(self.g,self.a)["score"],8)
    def test_overflow(self):
        self.g["criteria"][0]["score"]=11
        with self.assertRaises(ValueError):
            validate_grade(self.g,self.a)
    def test_missing(self):
        self.g["criteria"]=[]
        with self.assertRaises(ValueError):
            validate_grade(self.g,self.a)
    def test_duplicate(self):
        self.g["criteria"]*=2
        with self.assertRaises(ValueError):
            validate_grade(self.g,self.a)
    def test_critical(self):
        self.g["critical_errors"]=["unsupported conclusion"]
        self.assertTrue(validate_grade(self.g,self.a)["critical_error"])
    def test_unknown_error(self):
        self.g["critical_errors"]=["invented"]
        with self.assertRaises(ValueError):
            validate_grade(self.g,self.a)
    def test_evidence_closure(self):
        m=judge_messages(dict(question="q"),self.a,"candidate",[dict(evidence_id="e",premise_ids=["p"]),dict(evidence_id="p",statement="premise"),dict(evidence_id="unused",statement="UNUSED_SECRET")])
        self.assertIn("premise",m[1]["content"])
        self.assertNotIn("UNUSED_SECRET",m[1]["content"])
