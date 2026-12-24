"""Validate an explicit dataset bundle without exposing answers to a target."""
import argparse
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
from .source_checks import check_sources
from .dataset_checks import check_records

def load_records(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]

def validate_bundle(root, questions, answers, evidence, sources, release=False):
    errors = []
    bundles = {}
    for name,path in (("question",questions),("answer",answers),("evidence",evidence),("source",sources)):
        schema=json.loads((root/"schemas"/f"{name}.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        validator=Draft202012Validator(schema, format_checker=FormatChecker())
        rows=load_records(path)
        bundles[name]=rows
        for i,row in enumerate(rows,1):
            errors.extend(f"{name} record {i}: {err.message}" for err in validator.iter_errors(row))
    if errors:
        return errors
    competencies=[r for p in sorted((root/"blueprint/competencies").glob("*.jsonl")) for r in load_records(p)]
    ids={r["competency_id"] for r in competencies if not release or (r.get("status")=="approved" and r.get("source_review")=="verified")}
    return check_records(bundles["question"],bundles["answer"],bundles["evidence"],ids,release) + check_sources(bundles["source"],bundles["evidence"],release)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--root",type=Path,default=Path.cwd())
    for name in ("questions","answers","evidence","sources"):
        p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--release",action="store_true")
    args=p.parse_args()
    try:
        errors=validate_bundle(args.root,args.questions,args.answers,args.evidence,args.sources,args.release)
    except (OSError,ValueError,KeyError,TypeError) as exc:
        p.exit(1,f"Invalid bundle: {exc}\n")
    for error in errors:
        print(error)
    if not errors:
        print("Bundle structural checks passed; source truth and semantic quality not assessed.")
    return int(bool(errors))

if __name__=="__main__":
    raise SystemExit(main())
