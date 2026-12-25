"""Generated scenarios must match their generator, and answers must match the computed facts."""
import re
import sys
import unittest
from pathlib import Path
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scenarios.practical_01 import build

class PracticalScenarioTests(unittest.TestCase):
    def setUp(self):
        self.built=build()
        self.q={r["item_id"]:r for r in load_records(ROOT/"dataset/pilot/questions.jsonl")}
        self.a={r["item_id"]:r["reference_answer"] for r in load_records(ROOT/"dataset/pilot/answers.jsonl")}
    def test_published_text_is_generated_text(self):
        for item,(text,_) in self.built.items():
            self.assertEqual(self.q[item]["scenario"],text,item)
    def test_answers_state_the_computed_facts(self):
        f={k:v[1] for k,v in self.built.items()}
        want={
            "WAF-W10-005":[f"{f['WAF-W10-005']['count']}명",f"{f['WAF-W10-005']['rows']}행"],
            "WAF-W12-005":[str(v) for v in (*f["WAF-W12-005"]["victims"],f["WAF-W12-005"]["grade"])],
            "WAF-W13-004":[f["WAF-W13-004"]["secret"],f"{f['WAF-W13-004']['tests']}건"],
            "WAF-W33-002":[*f["WAF-W33-002"]["sessions"],f["WAF-W33-002"]["exposed"]],
        }
        for item,parts in want.items():
            for part in parts:
                self.assertIn(part,self.a[item],item)
    def test_sigma_rule_in_the_answer_separates_the_sample(self):
        answer=self.a["EDR-E31-001"]
        enc,hidden=re.findall(r"CommandLine\|re\|i: '([^']+)'",answer)
        path=re.search(r"ParentImage: '([^']+)'",answer)[1].lower()
        for bad,host,image,command,parent,_ in self.built["EDR-E31-001"][1]["events"]:
            hit=(image.lower().endswith(("\\powershell.exe","\\pwsh.exe")) and re.search(enc,command,re.I)
                 and re.search(hidden,command,re.I) and parent.lower()!=path)
            self.assertEqual(bool(hit),bool(bad),host)
    def test_crs_scores_after_the_narrow_exclusion(self):
        excluded=set(re.findall(r"ruleRemoveTargetById=(\d+);ARGS:content",self.a["WAF-W36-004"]))
        for ip,uri,arg,hits in __import__("scenarios.practical_01",fromlist=["x"]).CRS_HITS:
            score=sum({"CRITICAL":5,"WARNING":3}[h[3]] for h in hits if not (uri=="/admin/posts" and arg=="content" and h[0] in excluded))
            normal=arg=="content" and ip!="10.8.1.66"
            self.assertEqual(score<5,normal,(ip,arg,score))

if __name__=="__main__":
    unittest.main()
