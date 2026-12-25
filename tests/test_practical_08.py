"""Eighth-batch scenarios and the facts that their answers state."""
import re
import sys
import types
import unittest
from pathlib import Path
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scenarios.practical_08 import CHANGED, DIAG, build, sri

class Denied(Exception):
    pass

class PracticalBatch8Tests(unittest.TestCase):
    def setUp(self):
        self.built=build()
        self.q={r["item_id"]:r for r in load_records(ROOT/"dataset/pilot/questions.jsonl")}
        self.a={r["item_id"]:r["reference_answer"] for r in load_records(ROOT/"dataset/pilot/answers.jsonl")}
    def code(self,item):
        return re.search(r"```python\n(.*?)```",self.a[item],re.S).group(1)
    def test_published_text_is_generated_text(self):
        for item,(text,_) in self.built.items():
            self.assertEqual(self.q[item]["scenario"],text,item)
    def test_script_hash(self):
        self.assertIn(sri(DIAG),self.a["WAF-W08-011"])
        self.assertIn(sri(DIAG),self.q["WAF-W08-011"]["scenario"])
        self.assertNotEqual(sri(DIAG),sri(CHANGED))
    def test_exposure_range(self):
        f=self.built["WAF-W08-005"][1]
        self.assertEqual((f["done"],f["views"]),(658,1600))
        for part in ("658건","1,600회"):
            self.assertIn(part,self.a["WAF-W08-005"])
    def test_logout_removes_server_state(self):
        gone,revoked=[],{}
        def redirect(_):
            return types.SimpleNamespace(headers={},delete_cookie=lambda name:None)
        names=dict(redirect=redirect,sessions=types.SimpleNamespace(delete=gone.append),revoked=types.SimpleNamespace(add=lambda j,expires_at:revoked.update({j:expires_at})),read_token=lambda t:{"jti":"j1","exp":9} if t else None)
        exec(self.code("WAF-W08-004"),names)
        names["logout"](types.SimpleNamespace(cookies={"sid":"8c1e","at":"t"}))
        self.assertEqual((gone,revoked),(["8c1e"],{"j1":9}))
    def test_profile_owner_check(self):
        rows,log={"A","B"},[]
        def abort(status):
            raise Denied(status)
        names=dict(abort=abort,audit=lambda text,**k:log.append((text,k["actor"])),ticket_is_open=lambda t,a:(t,a)==("T-121","B"),
                   db=types.SimpleNamespace(execute=lambda q,v:types.SimpleNamespace(rowcount=int(v[1] in rows))))
        exec(self.code("WAF-W08-010"),names)
        user=lambda i,r="user":types.SimpleNamespace(id=i,role=r)
        names["update_profile"](user("A"),"A","n")
        names["update_profile"](user("cs07","agent"),"B","n","T-121")
        for who,target in ((user("U77"),"A"),(user("cs07","agent"),"A"),(user("Z"),"Z")):
            with self.assertRaises(Denied):
                names["update_profile"](who,target,"n","T-121" if who.role=="agent" else None)
        self.assertEqual([t for t,_ in log if t.endswith("committed")],["profile update committed"]*2)

if __name__=="__main__":
    unittest.main()
