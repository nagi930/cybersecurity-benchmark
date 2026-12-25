"""Eleventh-batch scenarios and the facts that their answers state."""
import json
import re
import sqlite3
import sys
import unittest
from pathlib import Path
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scenarios.practical_11 import ROWS, STATE, build

class PracticalBatch11Tests(unittest.TestCase):
    def setUp(self):
        self.built=build()
        self.q={r["item_id"]:r for r in load_records(ROOT/"dataset/pilot/questions.jsonl")}
        self.a={r["item_id"]:r["reference_answer"] for r in load_records(ROOT/"dataset/pilot/answers.jsonl")}
        self.db=sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
    def sql(self,item):
        return re.findall(r"```sql\n(.*?)```",self.a[item],re.S)
    def test_published_text_is_generated_text(self):
        for item,(text,_) in self.built.items():
            self.assertEqual(self.q[item]["scenario"],text,item)
    def test_type_and_unit_queries(self):
        self.db.execute("create table conn(user,duration integer,bytes_out text,device,size integer)")
        self.db.executemany("insert into conn values(?,?,?,?,?)",ROWS)
        self.assertEqual(self.db.execute("select user from conn order by bytes_out desc limit 1").fetchone(),("yun",))
        top,total=(self.db.execute(q).fetchone() for q in self.sql("COM-C16-002"))
        self.assertEqual((top,total),(("lee",1200000),(10485760,)))
    def test_empty_states(self):
        rows=dict(name={"user":"a"},null={"user":None},empty={"user":""},missing={},text={"user":"null"})
        self.db.execute("create table req(user,raw)")
        for state,n in STATE.items():
            self.db.executemany("insert into req values(?,?)",[(rows[state].get("user"),json.dumps(rows[state]))]*n)
        self.assertEqual(self.db.execute("select count(*) from req where user is null or user=''").fetchone()[0],280)
        self.assertEqual(sorted(n for _,n in self.db.execute(self.sql("COM-C16-003")[0])),[20,60,100,120,700])
    def test_costs(self):
        f=self.built["COM-C15-005"][1]
        self.assertEqual((f["pay"],f["dc"],round(f["even"])),({"P":6300,"Q":32500},{"P":150021,"Q":25150},48))
    def test_sampling(self):
        f=self.built["COM-C19-002"][1]
        self.assertEqual((round(f["rel"],1),round(f["zero"]),round(f["upper"],-2)),(4.3,66,3000))
    def test_truncated_length(self):
        self.assertEqual(len(self.built["COM-C19-003"][1]["cmd"]),256)

if __name__=="__main__":
    unittest.main()
