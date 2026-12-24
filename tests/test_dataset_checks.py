import unittest
from cyberbench.dataset_checks import check_records

class DatasetTests(unittest.TestCase):
    def setUp(self):
        self.q=[dict(item_id="q",competency_id="c",status="approved")]
        self.a=[dict(item_id="q",status="approved",criteria=[dict(criterion_id="r",points=10,evidence_ids=["e"])])]
        self.e=[dict(evidence_id="e",kind="scenario_fact",item_id="q",status="verified")]
    def check(self):
        return check_records(self.q,self.a,self.e,{"c"},True)
    def test_valid(self):
        self.assertEqual(self.check(),[])
    def test_points(self):
        self.a[0]["criteria"][0]["points"]=9
        self.assertIn("invalid total points: q",self.check())
    def test_missing_answer(self):
        self.a=[]
        self.assertIn("missing answer: q",self.check())
    def test_missing_evidence(self):
        self.e=[]
        self.assertIn("unknown evidence: q/e",self.check())
    def test_foreign_scenario(self):
        self.e[0]["item_id"]="other"
        self.assertIn("foreign scenario evidence: q/e",self.check())
    def test_cycle(self):
        self.e[0].update(kind="derived_inference",premise_ids=["e"])
        self.assertIn("cyclic evidence: e",self.check())
    def test_unverified(self):
        self.e[0]["status"]="draft"
        self.assertIn("unverified evidence: e",self.check())
    def test_transitive_foreign_scenario(self):
        self.e[0].update(kind="derived_inference",premise_ids=["middle"])
        self.e.append(dict(evidence_id="middle",kind="derived_inference",premise_ids=["foreign"],status="verified"))
        self.e.append(dict(evidence_id="foreign",kind="scenario_fact",item_id="other",status="verified"))
        self.assertIn("foreign scenario evidence: q/foreign",self.check())
