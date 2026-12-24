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
from .client import Client, ClientError

def load_config(path):
    cfg=json.loads(path.read_text(encoding="utf-8"))
    allowed={"base_url","model","api_key_env","timeout","temperature","max_tokens","repeats"}
    if not isinstance(cfg,dict) or set(cfg)-allowed:
        raise ValueError("unknown configuration fields")
    for k in ("base_url","model"):
        if not isinstance(cfg.get(k),str) or not cfg[k].strip():
            raise ValueError(f"missing {k}")
    url=urlsplit(cfg["base_url"])
    if url.scheme not in ("http","https") or not url.hostname or url.username or url.password or url.query or url.fragment:
        raise ValueError("invalid base_url; credentials and query strings forbidden")
    for k in ("timeout","max_tokens","repeats"):
        if k in cfg and (type(cfg[k]) is not int or cfg[k]<1):
            raise ValueError(f"invalid {k}")
    if "temperature" in cfg and (type(cfg["temperature"]) not in (int,float) or not 0<=cfg["temperature"]<=2):
        raise ValueError("invalid temperature")
    if "api_key_env" in cfg and (not isinstance(cfg["api_key_env"],str) or not cfg["api_key_env"].isidentifier()):
        raise ValueError("invalid api_key_env")
    return cfg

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
    args=p.parse_args()
    try:
        cfg=load_config(args.config)
        if args.command=="doctor":
            client=Client(cfg["base_url"],cfg.get("api_key_env","VLLM_API_KEY"),cfg.get("timeout",120))
            ids=[r["id"] for r in client.models().get("data",[])]
            if cfg["model"] not in ids:
                raise ValueError("configured model not listed by server")
            print("Configured model is available.")
        elif args.command=="calibrate":
            errors=validate_bundle(args.root,args.questions,args.answers,args.evidence,args.sources,args.split=="validation")
            if errors:
                raise ValueError("dataset validation failed: "+"; ".join(errors))
            client=Client(cfg["base_url"],cfg.get("api_key_env","VLLM_API_KEY"),cfg.get("timeout",120))
            report=calibrate(args.root,client,cfg["model"],load_records(args.calibration),load_records(args.questions),load_records(args.answers),load_records(args.evidence),args.output,args.split,cfg.get("max_tokens",4096))
            print(json.dumps(report,indent=2))
        elif args.command=="grade":
            errors=validate_bundle(args.root,args.questions,args.answers,args.evidence,args.sources,not args.allow_draft)
            if errors:
                raise ValueError("dataset validation failed: "+"; ".join(errors))
            client=Client(cfg["base_url"],cfg.get("api_key_env","VLLM_API_KEY"),cfg.get("timeout",120))
            print(grade_run(client,cfg["model"],load_records(args.questions),load_records(args.answers),load_records(args.evidence),load_records(args.responses),args.output,cfg.get("max_tokens",4096)))
        else:
            rows=load_records(args.questions)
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
