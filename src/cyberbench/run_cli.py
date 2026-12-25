"""Baseline CLI. Config contains references to secrets, never secret values."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit
from .dataset_cli import load_records
from .runner import run
from .grade_runner import grade_run
from .calibration_runner import calibrate
from .dataset_cli import validate_bundle
from .client import ClientError, client_from_config
from .control import ANSWER_CONTROLS, CONTROLS, write_control
from .compare import compare, load_run
from .report import build_report, markdown
from .storage import read_log, write_json

def load_config(path):
    cfg=json.loads(path.read_text(encoding="utf-8"))
    allowed={"base_url","model","api_key_env","timeout","temperature","max_tokens","repeats","concurrency","max_retries","structured_output"}
    if not isinstance(cfg,dict) or set(cfg)-allowed:
        raise ValueError("unknown configuration fields")
    for k in ("base_url","model"):
        if not isinstance(cfg.get(k),str) or not cfg[k].strip():
            raise ValueError(f"missing {k}")
    url=urlsplit(cfg["base_url"])
    if url.scheme not in ("http","https") or not url.hostname or url.username or url.password or url.query or url.fragment:
        raise ValueError("invalid base_url; credentials and query strings forbidden")
    for k in ("timeout","max_tokens","repeats","concurrency"):
        if k in cfg and (type(cfg[k]) is not int or cfg[k]<1):
            raise ValueError(f"invalid {k}")
    if "max_retries" in cfg and (type(cfg["max_retries"]) is not int or not 0<=cfg["max_retries"]<=10):
        raise ValueError("invalid max_retries")
    if "structured_output" in cfg and type(cfg["structured_output"]) is not bool:
        raise ValueError("invalid structured_output")
    if "temperature" in cfg and (type(cfg["temperature"]) not in (int,float) or not 0<=cfg["temperature"]<=2):
        raise ValueError("invalid temperature")
    if "api_key_env" in cfg and (not isinstance(cfg["api_key_env"],str) or not cfg["api_key_env"].isidentifier()):
        raise ValueError("invalid api_key_env")
    return cfg

def select(questions,path):
    """Keep only the listed items, in question order."""
    if path is None:
        return questions
    wanted=json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(wanted,list) or not wanted or len(set(wanted))!=len(wanted):
        raise ValueError("item list must be a non-empty JSON array of unique IDs")
    missing=set(wanted)-{q["item_id"] for q in questions}
    if missing:
        raise ValueError("unknown items: "+", ".join(sorted(missing)))
    return [q for q in questions if q["item_id"] in set(wanted)]

def main():
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest="command",required=True)
    for name in ("doctor","run"):
        cmd=sub.add_parser(name)
        cmd.add_argument("--config",type=Path,required=True)
        if name=="run":
            cmd.add_argument("--questions",type=Path,required=True)
            cmd.add_argument("--output",type=Path,required=True)
            cmd.add_argument("--limit",type=int)
            cmd.add_argument("--items",type=Path,help="JSON array of item IDs")
    cmd=sub.add_parser("grade")
    cmd.add_argument("--config",type=Path,required=True)
    cmd.add_argument("--root",type=Path,default=Path.cwd())
    for name in ("questions","answers","evidence","sources","responses","output"):
        cmd.add_argument("--"+name,type=Path,required=True)
    cmd.add_argument("--allow-draft",action="store_true")
    cmd=sub.add_parser("calibrate")
    cmd.add_argument("--config",type=Path,required=True)
    cmd.add_argument("--root",type=Path,default=Path.cwd())
    for name in ("questions","answers","evidence","sources","calibration","output"):
        cmd.add_argument("--"+name,type=Path,required=True)
    cmd.add_argument("--split",choices=("development","validation"),default="development")
    cmd=sub.add_parser("report")
    for name in ("questions","responses","grades","output"):
        cmd.add_argument("--"+name,type=Path,required=True)
    cmd.add_argument("--items",type=Path,help="JSON array of item IDs")
    cmd=sub.add_parser("control",help="write fixed non-answers for grading")
    cmd.add_argument("--kind",choices=sorted(CONTROLS)+sorted(ANSWER_CONTROLS),required=True)
    cmd.add_argument("--answers",type=Path,help="needed for reference and swapped")
    cmd.add_argument("--questions",type=Path,required=True)
    cmd.add_argument("--items",type=Path,help="JSON array of item IDs")
    cmd.add_argument("--output",type=Path,required=True)
    cmd=sub.add_parser("compare",help="compare runs and list criteria to review")
    cmd.add_argument("--run",dest="runs",action="append",required=True,metavar="NAME=DIR",help="directory with responses.jsonl and judge/grades.jsonl")
    for name in ("questions","answers","design","output"):
        cmd.add_argument("--"+name,type=Path,required=True)
    cmd.add_argument("--items",type=Path,help="JSON array of item IDs")
    cmd.add_argument("--calibration",type=Path,action="append",default=[],help="calibration output directory")
    args=p.parse_args()
    try:
        if args.command=="control":
            print(write_control(select(load_records(args.questions),args.items),args.kind,args.output,
                                load_records(args.answers) if args.answers else None))
            return 0
        if args.command=="compare":
            runs={}
            for value in args.runs:
                name,_,path=value.partition("=")
                if not name or not path or name in runs:
                    raise ValueError(f"invalid run: {value}")
                runs[name]=load_run(Path(path))
            calibration={p.name:json.loads((p/"calibration_report.json").read_text(encoding="utf-8")) for p in args.calibration}
            compare(select(load_records(args.questions),args.items),load_records(args.answers),load_records(args.design),runs,args.output,calibration)
            print(args.output/"summary.md")
            return 0
        if args.command=="report":
            for path in (args.responses,args.grades):
                if not path.exists():
                    raise ValueError(f"missing file: {path}")
            report=build_report(select(load_records(args.questions),args.items),read_log(args.responses),read_log(args.grades))
            args.output.mkdir(parents=True,exist_ok=True)
            write_json(args.output/"report.json",report)
            (args.output/"report.md").write_text(markdown(report),encoding="utf-8")
            print(args.output/"report.md")
            return 0
        cfg=load_config(args.config)
        if args.command=="doctor":
            client=client_from_config(cfg)
            ids=[r["id"] for r in client.models().get("data",[])]
            if cfg["model"] not in ids:
                raise ValueError("configured model not listed by server")
            print("Configured model is available.")
        elif args.command=="calibrate":
            errors=validate_bundle(args.root,args.questions,args.answers,args.evidence,args.sources,args.split=="validation")
            if errors:
                raise ValueError("dataset validation failed: "+"; ".join(errors))
            client=client_from_config(cfg)
            report=calibrate(args.root,client,cfg["model"],load_records(args.calibration),load_records(args.questions),load_records(args.answers),load_records(args.evidence),args.output,args.split,cfg.get("max_tokens",4096),cfg.get("structured_output",False))
            print(json.dumps(report,indent=2))
        elif args.command=="grade":
            errors=validate_bundle(args.root,args.questions,args.answers,args.evidence,args.sources,not args.allow_draft)
            if errors:
                raise ValueError("dataset validation failed: "+"; ".join(errors))
            client=client_from_config(cfg)
            print(grade_run(client,cfg["model"],load_records(args.questions),load_records(args.answers),load_records(args.evidence),read_log(args.responses),args.output,cfg.get("max_tokens",4096),cfg.get("structured_output",False),cfg.get("concurrency",1)))
        else:
            rows=select(load_records(args.questions),args.items)
            if args.limit is not None:
                if args.limit<1:
                    raise ValueError("limit must be positive")
                rows=rows[:args.limit]
            if not rows:
                raise ValueError("empty question set")
            print(run(rows,cfg,args.output))
    except (OSError,ValueError,KeyError,TypeError,ClientError) as exc:
        p.exit(1,f"Run failed: {exc}\n")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
