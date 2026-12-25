"""Third-batch answers against their scenarios. Flask and Pydantic replays run where those packages are installed."""
import importlib.util
import json
import re
import sys
import unittest
from pathlib import Path
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scenarios.practical_03 import MIDDLEWARE, ORDERS, PGTX, PRICE, TRANSFERS, build

def has(*names):
    return all(importlib.util.find_spec(n) for n in names)

class PracticalBatch3Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.built=build()
        cls.q={r["item_id"]:r for r in load_records(ROOT/"dataset/pilot/questions.jsonl")}
        cls.a={r["item_id"]:r["reference_answer"] for r in load_records(ROOT/"dataset/pilot/answers.jsonl")}
    def block(self,item,lang,n=0):
        return re.findall(rf"```{lang}\n(.*?)```",self.a[item],re.S)[n]
    def test_published_text_is_generated_text(self):
        for item,(text,_) in self.built.items():
            self.assertEqual(self.q[item]["scenario"],text,item)
    def test_answers_state_the_computed_facts(self):
        f={k:v[1] for k,v in self.built.items()}
        want={
            "WAF-W12-002":[f"{f['WAF-W12-002']['under']:,}원",f"{f['WAF-W12-002']['refund']:,}원"],
            "WAF-W12-003":["4,800,000원","B-777","-50,000원"],
            "WAF-W12-004":[*(str(k) for k in f["WAF-W12-004"]["leaked"]),"12월 21일 03:15:31"],
            "WAF-W13-001":[f"{f['WAF-W13-001']['over']:,}점","20건"],
            "WAF-W13-003":[*(f"{k} {v:,}원" for k,v in f["WAF-W13-003"]["balance"].items()),"502번","503번"],
            "WAF-W13-005":f["WAF-W13-005"]["leaked"],
        }
        for item,parts in want.items():
            for part in parts:
                self.assertIn(part,self.a[item],item)
    def test_python_side_of_the_parser_gap(self):
        for raw,_,_,_,app in TRANSFERS:
            if isinstance(app,tuple):
                d=json.loads(raw); self.assertEqual((d["to"],d["amount"]),app,raw)
    def test_balances_follow_from_the_log(self):
        bal=dict(A=100000,B=50000,C=30000,D=0); saved=save=None
        for session,sql,reply in PGTX:
            if sql=="BEGIN": saved=dict(bal)
            elif sql.startswith("SAVEPOINT"): save=dict(bal)
            elif sql.startswith("ROLLBACK TO"): bal=save
            elif reply=="ROLLBACK": bal=saved
            elif reply=="UPDATE 1":
                sign,amount,who=re.search(r"bal([+-])(\d+) WHERE id='(\w)'",sql).groups(); bal[who]+=int(sign+amount)
        self.assertEqual(bal,self.built["WAF-W13-003"][1]["balance"])
    @unittest.skipUnless(has("flask"),"flask not installed")
    def test_middleware_before_and_after(self):
        from flask import Flask, abort, jsonify, request
        rows=self.built["WAF-W12-001"][1]["rows"]
        bodies={"member":'return jsonify({1:{"name":"kim","phone":"010-0000-0001"},2:{"name":"lee","phone":"010-0000-0002"}}[mid])',"report":'return b"x"*1240',"flush":"return jsonify(flushed=5120)","notice":'return "공지"',"stats":"return jsonify(members=48211,sales=183000000)"}
        def make(source):
            ran=[]; app=Flask("t"); ns=dict(app=app,request=request,abort=abort,jsonify=jsonify,ran=ran)
            for name,body in bodies.items():
                source=re.sub(rf"(def {name}\([^)]*\):) \.\.\.[^\n]*",lambda m:f"{m[1]}\n    ran.append('{name}'); {body}",source)
            exec(source,ns); return app.test_client(),ran
        old,ran=make(MIDDLEWARE)
        for *_,ip,method,path,user,status,length,sent in rows:
            r=old.open(path,method=method,headers={} if user=="-" else {"X-User":user})
            self.assertEqual((r.status_code,len(r.data)),(status,sent),(method,path))
        fixed=re.sub(r"@app.before_request.*?abort\(401\)\n",lambda m:self.block("WAF-W12-001","python"),MIDDLEWARE,count=1,flags=re.S)
        new,ran=make(fixed)
        for *_,ip,method,path,user,status,length,sent in rows:
            if user=="-":
                ran.clear(); r=new.open(path,method=method)
                self.assertEqual((r.status_code,ran),(200,["notice"]) if path=="/public/notice" else (401,[]),(method,path))
    @unittest.skipUnless(has("pydantic"),"pydantic not installed")
    def test_order_model_fix(self):
        import pydantic
        saved=[]
        ns=dict(BaseModel=pydantic.BaseModel,ConfigDict=pydantic.ConfigDict,Field=pydantic.Field,json=json,PRICE=PRICE,coupon_discount=lambda o:0,save_order=lambda o,a:saved.append(a))
        exec(self.block("WAF-W12-002","python"),ns); got={}
        for rid,_,_,raw,_,_ in ORDERS:
            saved.clear()
            try: ns["create_order"](raw)
            except ValueError: pass
            got[rid]=saved[0] if saved else None
        self.assertEqual({k:v for k,v in got.items() if v},{"a1":25800,"a2":38700,"a7":45000,"a13":12900})

if __name__=="__main__":
    unittest.main()
