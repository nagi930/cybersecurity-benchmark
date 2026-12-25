#!/usr/bin/env python3
"""Print how close the scenarios are to working material. Counts only; it does not judge quality."""
import json
import re
from collections import defaultdict
from pathlib import Path
from statistics import median

RAW=re.compile(r'^\s*(e\d+ )?\{.*\}|"\w+": |<Event|msg=audit|HTTP/[12](\.\d)?" \d{3}|\[id "\d+"\]|AUDIT: SESSION|\bip=\S+ dev=',re.M)
WORK=re.compile(r"작성하시오|고쳐 쓰시오|수정하시오|산출하시오|계산하시오|복원하시오")

def main():
    rows=[json.loads(l) for l in (Path(__file__).resolve().parents[1]/"dataset/pilot/questions.jsonl").open(encoding="utf-8")]
    groups=defaultdict(list)
    for q in rows:
        s=q["scenario"]
        groups[q["item_id"].split("-")[0],q["level"]].append((sum(bool(l.strip()) for l in s.split("\n")),bool(RAW.search(s)),bool(WORK.search(q["question"])),q["item_id"]))
    print("area level items median_lines short(<=6) raw_records work_product")
    for key in sorted(groups):
        v=groups[key]
        print(*key,len(v),median(x[0] for x in v),*(sum(x) for x in zip(*((r[0]<=6,r[1],r[2]) for r in v))))
    all_rows=[x for v in groups.values() for x in v]
    print("total",len(all_rows),"short",sum(x[0]<=6 for x in all_rows),"raw",sum(x[1] for x in all_rows),"work",sum(x[2] for x in all_rows))

if __name__=="__main__":
    main()
