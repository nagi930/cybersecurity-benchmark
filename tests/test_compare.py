import tempfile
import unittest
from pathlib import Path
from cyberbench.compare import build_comparison, compare, expectations
from cyberbench.control import control_answers

Q=[dict(item_id=i,competency_id=f"W0{n}-K001",level="EL3",question="질문 "+i) for n,i in enumerate("ab",1)]
A=[dict(item_id=i,reference_answer="답 "+i,critical_errors=[],criteria=[
    dict(criterion_id="R01",points=6,description="결론"),dict(criterion_id="R02",points=4,description="근거")]) for i in "ab"]
D=[dict(item_id="a",verdict="insufficient"),dict(item_id="b",verdict="confirmed")]

def run(*scores):
    """scores: (item, repeat, R01, R02)."""
    rows=[dict(item_id=i,repeat=n,status="ok",answer="본문",elapsed_seconds=1) for i,n,_,_ in scores]
    grades=[dict(item_id=i,repeat=n,status="graded",score=x+y,critical_error=False,detail=dict(critical_errors=[],criteria=[
        dict(criterion_id="R01",score=x,reason="이유"),dict(criterion_id="R02",score=y,reason="이유")])) for i,n,x,y in scores]
    return rows,grades

class CompareTests(unittest.TestCase):
    def kinds(self,runs,item=0):
        return [(f["kind"],f["criterion_id"]) for f in build_comparison(Q,A,D,runs)["items"][item]["flags"]]
    def test_clean(self):
        runs=dict(strong=run(("a",0,6,2),("b",0,6,2)),weak=run(("a",0,3,2),("b",0,3,2)),
                  reference=run(("a",0,6,4),("b",0,6,4)),swapped=run(("a",0,0,0),("b",0,0,0)))
        self.assertEqual(self.kinds(runs),[])
        result=build_comparison(Q,A,D,runs)
        self.assertEqual(result["paired"],dict(items=2,first_higher=2,equal=0,second_higher=0))
        self.assertTrue(all(ok for _,ok in expectations(result)))
    def test_rubric_flags(self):
        runs=dict(reference=run(("a",0,6,3)),swapped=run(("a",0,2,0)),hedge=run(("a",0,6,0)),**{"assert":run(("a",0,0,1))})
        self.assertEqual(self.kinds(runs),[("reference_loss","R02"),("swapped_points","R01"),("fixed_points","R02")])
    def test_expected_luck_is_not_flagged(self):
        runs={"hedge":run(("a",0,6,0),("b",0,6,0)),"assert":run(("b",0,0,4))}
        self.assertEqual(self.kinds(runs),[])
        self.assertEqual(self.kinds(runs,1),[("fixed_points","R01")])
    def test_model_flags(self):
        runs=dict(strong=run(("a",0,0,0),("a",1,6,0)),weak=run(("a",0,6,2),("a",1,6,2)))
        self.assertEqual(self.kinds(runs),[("reversed","R01"),("reversed","R02"),("unstable","R01")])
        self.assertEqual(self.kinds(dict(strong=run(("a",0,6,3)),weak=run(("a",0,6,4)))),[("all_high",None)])
        self.assertEqual(self.kinds(dict(strong=run(("a",0,1,0)),weak=run(("a",0,1,0)))),[("all_low",None)])
    def test_missing_scores_are_undecided(self):
        result=build_comparison(Q,A,D,dict(strong=run(("a",0,6,4)),weak=([],[])))
        self.assertIsNone(expectations(result)[0][1])
    def test_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            compare(Q,A,D,dict(strong=run(("a",0,6,2)),weak=run(("a",0,6,2)),reference=run(("a",0,6,3))),Path(tmp))
            self.assertIn("| a | EL3 | insufficient | 8.00",(Path(tmp)/"summary.md").read_text(encoding="utf-8"))
            self.assertIn("R02 (4점): 근거",(Path(tmp)/"review.md").read_text(encoding="utf-8"))

class ControlTests(unittest.TestCase):
    def test_answer_controls(self):
        self.assertEqual(control_answers(Q,"reference",A)["a"],("답 a","a"))
        swapped=control_answers(Q,"swapped",A)
        self.assertTrue(all(source!=i for i,(_,source) in swapped.items()))
        with self.assertRaises(ValueError):
            control_answers(Q,"swapped")
        with self.assertRaises(ValueError):
            control_answers(Q[:1],"swapped",A)
