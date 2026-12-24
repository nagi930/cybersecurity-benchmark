import unittest
from cyberbench.report import build_report, markdown

def q(i,competency,level):
    return dict(item_id=i,competency_id=competency,level=level)
def ok(i,n=0):
    return dict(item_id=i,repeat=n,status="ok",elapsed_seconds=2.0,raw=dict(usage=dict(prompt_tokens=10,completion_tokens=5)))
def g(i,score,n=0,critical=False):
    return dict(item_id=i,repeat=n,status="graded",score=score,critical_error=critical)

class ReportTests(unittest.TestCase):
    def setUp(self):
        self.q=[q("a","W01-K001","EL1"),q("b","W01-K001","EL2"),q("c","W02-K001","EL2"),q("d","W02-K001","EL5")]
        self.r=[ok("a"),ok("b"),ok("c"),dict(item_id="d",repeat=0,status="truncated")]
        self.g=[g("a",10),g("b",4),g("c",1,critical=True),dict(item_id="d",repeat=0,status="target_failed")]
    def test_failures_are_not_zero(self):
        r=build_report(self.q,self.r,self.g)
        self.assertEqual(r["item_mean"],5)
        self.assertEqual(r["competency_mean"],4)
        self.assertEqual(r["floor_mean"],3.75)
        self.assertEqual(r["completion_rate"],0.75)
        self.assertAlmostEqual(r["critical_error_rate"],1/3)
        self.assertIsNone(r["by_level"]["EL5"]["mean_score"])
        self.assertEqual(r["tokens"]["prompt_tokens"],30)
        self.assertIn("75.0%",markdown(r))
    def test_not_run_and_judge_error(self):
        r=build_report(self.q,self.r[:2],[g("a",10),dict(item_id="b",repeat=0,status="judge_error")])
        self.assertEqual(r["response_status"],{"not_run":2,"ok":2})
        self.assertEqual((r["judge_errors"],r["grading_rate"]),(1,0.5))
    def test_judge_error_then_graded(self):
        r=build_report(self.q[:1],self.r[:1],[dict(item_id="a",repeat=0,status="judge_error"),g("a",6)])
        self.assertEqual((r["judge_errors"],r["item_mean"]),(0,6))
    def test_repeats(self):
        r=build_report(self.q[:2],[ok("a"),ok("a",1),ok("b"),ok("b",1)],[g("a",4),g("a",8,1),g("b",5),g("b",5,1)])
        self.assertEqual(r["item_mean"],5.5)
        self.assertEqual(r["consistency"]["identical_rate"],0.5)
        self.assertEqual(r["consistency"]["mean_spread"],1)
    def test_empty(self):
        markdown(build_report(self.q,[],[]))
    def test_unknown_item(self):
        with self.assertRaises(ValueError):
            build_report(self.q[:1],self.r,[])
