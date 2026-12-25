"""Scenarios from batch 21 on: published text equals generated text, and computed facts appear in answers."""
import importlib
import re
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
MODULES=sorted(p.stem for p in (ROOT/"scenarios").glob("practical_*.py") if int(p.stem.split("_")[1])>=21)

class PracticalBasicTests(unittest.TestCase):
    def setUp(self):
        self.q={r["item_id"]:r for r in load_records(ROOT/"dataset/pilot/questions.jsonl")}
        self.a={r["item_id"]:r["reference_answer"] for r in load_records(ROOT/"dataset/pilot/answers.jsonl")}
        self.modules={m:importlib.import_module("scenarios."+m) for m in MODULES}
    def test_published_text_and_facts(self):
        for module in self.modules.values():
            for item,(text,facts) in module.build().items():
                self.assertEqual(self.q[item]["scenario"],text,item)
                for value in facts.get("in_answer",[]):
                    self.assertIn(value,self.a[item],item)
    def python(self,item):
        names={}
        exec(re.search(r"```python\n(.*?)```",self.a[item],re.S).group(1),names)
        return names
    def test_address_code(self):
        fixed=self.python("COM-C02-004")["is_internal"]
        old=self.modules["practical_21"].prefix_rule
        ips=("10.200.3.4","172.31.9.9","172.40.1.5","192.168.0.7","172.15.8.8")
        self.assertEqual([i for i in ips if fixed(i)!=old(i)],["172.40.1.5","172.15.8.8"])
    def test_web_code(self):
        web=self.modules["practical_27"]
        good,expired,other=web.build()["WAF-W17-001"][1]["tokens"]
        check=self.python("WAF-W17-001")["check"]
        self.assertEqual([bool(check(t,web.KEY,web.NOW)) for t in (good,expired,other,web.token(web.PAYLOADS[0],alg="none"))],[True,False,False,False])
        path_of=self.python("WAF-W27-001")["path_of"]
        self.assertTrue(path_of("guide.pdf"))
        for name in ("../../etc/passwd","/etc/hostname"):
            self.assertIsNone(path_of(name))
        self.assertEqual(web.strip_once("....//....//etc/passwd"),"/etc/passwd")
        con=sqlite3.connect(":memory:")
        con.executescript("CREATE TABLE posts(id INTEGER,title TEXT,open INTEGER);INSERT INTO posts VALUES(1,'a',1),(2,'b',0);")
        view=self.python("WAF-W23-001")["view"]
        self.assertEqual([view(con,"1"),view(con,"2"),view(con,"9 OR 1=1")],[(1,"a"),None,None])
        con.close()
    def test_log_filter_without_shell(self):
        save=self.python("XPL-EX02-001")["save_errors"]
        with tempfile.TemporaryDirectory() as folder:
            source,target=Path(folder,"app.log"),Path(folder,"result.txt")
            source.write_text("ok\nan error\n",encoding="utf-8")
            self.assertTrue(save("app",target,{"app":source}))
            self.assertEqual(target.read_text(encoding="utf-8"),"an error\n")
            self.assertFalse(save("app; id",target,{"app":source}))
    def test_review_output(self):
        render=self.python("WAF-W32-003")["render"]
        for row in self.modules["practical_30"].REVIEWS:
            self.assertNotIn("<script",render({"text":row[3]}))

if __name__=="__main__":
    unittest.main()
