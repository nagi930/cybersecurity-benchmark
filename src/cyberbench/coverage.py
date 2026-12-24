"""Show which competencies still need items, to plan the next authoring batch."""
import argparse
import json
from collections import Counter
from pathlib import Path
from .dataset_cli import load_records

VERDICTS=("concept","confirmed","refuted","mixed","insufficient")

def coverage(competencies,questions,design):
    known={r["competency_id"]:r["topic_id"] for r in competencies}
    unknown=sorted({q["competency_id"] for q in questions}-set(known))
    if unknown:
        raise ValueError("unknown competencies: "+", ".join(unknown))
    ids={q["item_id"] for q in questions}
    bad=[r["item_id"] for r in design if r["item_id"] not in ids or r["verdict"] not in VERDICTS]
    if bad or len({r["item_id"] for r in design})!=len(design):
        raise ValueError("invalid design records: "+", ".join(bad or ["duplicates"]))
    used=Counter(q["competency_id"] for q in questions)
    topics={}
    for key,topic in known.items():
        row=topics.setdefault(topic,dict(competencies=0,covered=0,items=0,missing=[]))
        row["competencies"]+=1
        row["items"]+=used[key]
        if used[key]:
            row["covered"]+=1
        else:
            row["missing"].append(key)
    return dict(items=len(questions),competencies=len(known),covered=len(used),
                levels=dict(sorted(Counter(q["level"] for q in questions).items())),
                verdicts=dict(Counter(r["verdict"] for r in design)),unclassified=len(ids)-len(design),topics=topics)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=Path.cwd())
    p.add_argument("--suite",help="topic prefix, such as W, E or C")
    args=p.parse_args()
    data=args.root/"dataset/pilot"
    try:
        rows=[r for path in sorted((args.root/"blueprint/competencies").glob("*.jsonl")) for r in load_records(path)]
        if args.suite:
            rows=[r for r in rows if r["topic_id"].rstrip("0123456789")==args.suite]
        ids={r["competency_id"] for r in rows}
        questions=[q for q in load_records(data/"questions.jsonl") if not args.suite or q["competency_id"] in ids]
        kept={q["item_id"] for q in questions}
        design=[r for r in load_records(data/"item_design.jsonl") if not args.suite or r["item_id"] in kept]
        result=coverage(rows,questions,design)
    except (OSError,ValueError,KeyError) as exc:
        p.exit(1,f"Coverage failed: {exc}\n")
    topics=result.pop("topics")
    print(json.dumps(result,ensure_ascii=False))
    for topic,row in topics.items():
        missing=" missing: "+", ".join(row["missing"]) if row["missing"] else ""
        print(f"{topic}: {row['covered']}/{row['competencies']} competencies, {row['items']} items{missing}")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
