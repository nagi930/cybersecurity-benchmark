"""Fifth-batch scenarios, facts, and the CORS code in the answers (Flask parts run where Flask is installed)."""
import importlib.util
import re
import sys
import unittest
from pathlib import Path
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scenarios.practical_05 import EVIL, GOOD, ORIGIN_CODE, ORIGINS, P, build

FLASK=importlib.util.find_spec("flask")

class PracticalBatch5Tests(unittest.TestCase):
    def setUp(self):
        self.built=build()
        self.q={r["item_id"]:r for r in load_records(ROOT/"dataset/pilot/questions.jsonl")}
        self.a={r["item_id"]:r["reference_answer"] for r in load_records(ROOT/"dataset/pilot/answers.jsonl")}
    def block(self,item,n=0):
        return re.findall(r"```python\n(.*?)```",self.a[item],re.S)[n]
    def test_published_text_is_generated_text(self):
        for item,(text,_) in self.built.items():
            self.assertEqual(self.q[item]["scenario"],text,item)
    def test_answers_state_the_computed_facts(self):
        for part in self.built["WAF-W09-004"][1]["hit"]+["**7건**"]:
            self.assertIn(part,self.a["WAF-W09-004"])
        ns={"re":re}; exec(ORIGIN_CODE.split("@app")[0],ns)
        self.assertEqual([i for i,o in enumerate(ORIGINS,1) if not ns["allowed"](o)],[9,12])
    @unittest.skipUnless(FLASK,"flask not installed")
    def test_origin_fix_passes_its_own_test(self):
        from flask import Flask, request
        for source,ok in ((ORIGIN_CODE,False),(self.block("WAF-W09-005"),True)):
            app=Flask("t"); app.get("/me")(lambda:"x"); exec(source,{"app":app,"request":request,"re":re})
            ns={}; exec(self.block("WAF-W09-005",1),ns)
            if ok: ns["test_cors_allows_only_listed_origins"](app.test_client())
            else: self.assertRaises(AssertionError,ns["test_cors_allows_only_listed_origins"],app.test_client())
    @unittest.skipUnless(FLASK,"flask not installed")
    def test_cors_and_csrf_fix(self):
        from flask import Flask, abort, request
        app=Flask("t"); exec(self.block("WAF-W09-002"),{"app":app,"request":request,"abort":abort})
        app.before_request(lambda:None if request.cookies.get("sid") else ("",401))
        app.add_url_rule("/v1/<x>","v",lambda x:"ok",methods=["GET","PUT","POST"])
        c=app.test_client(); c.set_cookie("sid","1"); go=lambda m,o,t="application/json",p="/v1/transfer":c.open(p,method=m,headers={"Origin":o},data="{}",content_type=t)
        self.assertEqual([go("OPTIONS",P).status_code,go("PUT",P,p="/v1/profile").status_code,go("POST",P).status_code],[204,200,200])
        self.assertIn("X-Trace",go("OPTIONS",P).headers["Access-Control-Allow-Headers"])
        self.assertEqual([go("POST",EVIL,"text/plain").status_code,go("OPTIONS",EVIL).status_code,go("POST",P,"text/plain").status_code],[403,403,415])
        self.assertIsNone(go("GET",EVIL).headers.get("Access-Control-Allow-Origin"))

if __name__=="__main__":
    unittest.main()
