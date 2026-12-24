"""Baseline runner with append-only results and identity checks."""
import time
from datetime import datetime, timezone
from pathlib import Path
from .client import ClientError, client_from_config
from .storage import digest, open_manifest, process, read_log
from .target_input import PROMPT_VERSION, target_messages
from .textutil import strip_reasoning

# Repeating these with unchanged settings is not expected to help.
FINAL={"ok","truncated","empty","context_exceeded"}

def read_response(raw):
    """Return (status, answer) for a completion, without trusting its structure."""
    choices=raw.get("choices")
    choice=choices[0] if isinstance(choices,list) and choices else None
    if not isinstance(choice,dict) or not isinstance(choice.get("message"),dict):
        return "invalid_response",None
    answer=choice["message"].get("content")
    if isinstance(answer,str):
        answer=strip_reasoning(answer)
    if choice.get("finish_reason")=="length":
        return "truncated",answer
    return ("ok" if isinstance(answer,str) and answer.strip() else "empty"),answer

def run(questions, config, output, client=None):
    output=Path(output)
    ids=[q["item_id"] for q in questions]
    if len(set(ids))!=len(ids):
        raise ValueError("duplicate question IDs")
    temperature=config.get("temperature",0.0)
    max_tokens=config.get("max_tokens",4096)
    messages={q["item_id"]:target_messages(q) for q in questions}
    # Only settings that can change an answer belong to the identity.
    identity=digest(dict(model=config["model"],temperature=float(temperature),max_tokens=max_tokens,prompt=PROMPT_VERSION))
    output.mkdir(parents=True,exist_ok=True)
    results=output/"responses.jsonl"
    open_manifest(output/"manifest.json",results,identity,{k:digest(m) for k,m in messages.items()},
                  dict(started_at=datetime.now(timezone.utc).isoformat(),prompt=PROMPT_VERSION,config=config))
    done={(r["item_id"],r["repeat"]) for r in read_log(results) if r["status"] in FINAL}
    client=client or client_from_config(config)
    def work(job):
        item_id,repeat=job
        row={"item_id":item_id,"repeat":repeat}
        start=time.monotonic()
        try:
            row["raw"]=client.complete(config["model"],messages[item_id],temperature,max_tokens)
            row["status"],row["answer"]=read_response(row["raw"])
        except ClientError as exc:
            row.update(status="context_exceeded" if exc.context_exceeded else "api_error",error=str(exc))
        row["elapsed_seconds"]=time.monotonic()-start
        return row
    jobs=[(k,n) for k in ids for n in range(config.get("repeats",1)) if (k,n) not in done]
    process(jobs,work,results,config.get("concurrency",1))
    return results
