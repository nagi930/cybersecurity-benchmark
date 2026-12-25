"""Run the code and policy in the second-batch answers against their own scenarios."""
import json
import re
import sys
import types
import unittest
from ipaddress import ip_address, ip_network
from pathlib import Path
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scenarios.practical_02 import build, evaluate, real_client

class PracticalBatch2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.built=build()
        cls.q={r["item_id"]:r for r in load_records(ROOT/"dataset/pilot/questions.jsonl")}
        cls.a={r["item_id"]:r["reference_answer"] for r in load_records(ROOT/"dataset/pilot/answers.jsonl")}
    def block(self,item,lang):
        return re.findall(rf"```{lang}\n(.*?)```",self.a[item],re.S)
    def test_published_text_is_generated_text(self):
        for item,(text,_) in self.built.items():
            self.assertEqual(self.q[item]["scenario"],text,item)
    def test_answers_state_the_computed_facts(self):
        f={k:v[1] for k,v in self.built.items()}
        want={
            "WAF-W11-001":[f"{f['WAF-W11-001']['attempts']}번",f["WAF-W11-001"]["direct"]],
            "WAF-W11-002":[*(str(m) for _,m,_ in f["WAF-W11-002"]["leaks"]),str(f["WAF-W11-002"]["kept"])],
            "WAF-W11-003":[*f["WAF-W11-003"]["end"].values(),f["WAF-W11-003"]["last_ok"],f["WAF-W11-003"]["down"],f"{f['WAF-W11-003']['total']}건",f"{f['WAF-W11-003']['user5']}건"],
            "WAF-W11-004":[*(p for p,_,_ in f["WAF-W11-004"]["extra"]),f"{f['WAF-W11-004']['refund']:,}원"],
            "WAF-W11-005":[f"| {a} | {b}" for a,b in f["WAF-W11-005"]["seen"]],
            "WAF-W15-001":[f"{f['WAF-W15-001']['ok']}건",*f["WAF-W15-001"]["known"]],
            "WAF-W15-002":[f"{f['WAF-W15-002']['checked']}개",f"{f['WAF-W15-002']['per_window']}번"],
            "WAF-W15-003":[*f["WAF-W15-003"]["taken"].values()],
            "WAF-W15-004":[f"{f['WAF-W15-004']['total']}개",f"재설정 전 {f['WAF-W15-004']['before']}개",f"재설정 뒤 {f['WAF-W15-004']['after']}개"],
            "WAF-W15-005":[f"{f['WAF-W15-005']['skipped']}건",*f["WAF-W15-005"]["bad"]],
        }
        for item,parts in want.items():
            for part in parts:
                self.assertIn(part,self.a[item],item)
    def test_client_ip_fix(self):
        request=types.SimpleNamespace(remote_addr="",headers={})
        ns={"ip_network":ip_network,"ip_address":ip_address,"request":request}
        exec(self.block("WAF-W11-001","python")[0],ns)
        facts=self.built["WAF-W11-001"][1]; trusted=[ip_network(n) for n in facts["trusted"]]
        for peer,xff,*_ in facts["rows"]:
            request.remote_addr,request.headers=peer,{"X-Forwarded-For":xff}
            self.assertEqual(ns["client_ip"](),real_client(peer,xff,trusted))
        request.remote_addr,request.headers="10.20.0.5",{"X-Forwarded-For":"10.20.0.9, 198.51.100.77, 203.0.113.4"}
        self.assertEqual(ns["client_ip"](),"198.51.100.77")
        request.headers={"X-Forwarded-For":"not-an-address"}
        self.assertEqual(ns["client_ip"](),"not-an-address")
    def test_order_fix_charges_once(self):
        class UniqueViolation(Exception): pass
        rows,charges={},[]
        def insert(_,order_key,**k):
            if order_key in rows: raise UniqueViolation
            rows[order_key]=k
        db=types.SimpleNamespace(insert=insert,update=lambda _,order_key,**k:rows[order_key].update(k),order_status=lambda key:rows[key])
        pg=types.SimpleNamespace(charge=lambda *a,**k:(charges.append(k["idempotency_key"]),types.SimpleNamespace(id="p1"))[1])
        ns={"db":db,"pg":pg,"UniqueViolation":UniqueViolation}; exec(self.block("WAF-W11-004","python")[0],ns)
        req=types.SimpleNamespace(order_key="k",card_token="t",amount=1)
        ns["create_order"](req); ns["create_order"](req)
        self.assertEqual(charges,["k"])
    def test_lock_fix(self):
        store={}
        redis=types.SimpleNamespace(get=store.get,delete=lambda k:store.pop(k,None),expire=lambda *a:None,incr=lambda k:store.update({k:int(store.get(k) or 0)+1}))
        db=types.SimpleNamespace(query=lambda _,p:types.SimpleNamespace(pw_hash="right") if p[0] in("seo.jy","cs-03") else None)
        ns={"redis":redis,"db":db,"bcrypt":types.SimpleNamespace(checkpw=lambda a,b:a==b)}; exec(self.block("WAF-W15-002","python")[0],ns)
        login=ns["login"]
        got=[login(n,"x","203.0.113.61") for n in ("seo.jy","Seo.jy","SEO.JY","seo.JY","sEO.jy","SEo.jy")]
        self.assertEqual(got,["FAIL"]*5+["LOCKED"])
        for _ in range(6): login("cs-03","x","198.51.100.200")
        self.assertEqual(login("cs-03","right","192.0.2.33"),"OK")
    def test_policy_fix(self):
        facts=self.built["WAF-W15-005"][1]; fixed=json.loads(self.block("WAF-W15-005","json")[0])
        self.assertEqual(fixed,facts["fixed"])
        for ts,account,ip,client,days,_ in facts["rows"]:
            self.assertIsNone(evaluate(fixed,dict(account=account,ip=ip,client=client,remembered_days=days)),ts)

if __name__=="__main__":
    unittest.main()
