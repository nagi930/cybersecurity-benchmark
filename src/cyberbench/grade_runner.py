"""Independent grading of successful target responses."""
from datetime import datetime, timezone
from pathlib import Path
from .judge import PROMPT_VERSION, grade_row, judge_messages
from .storage import digest, open_manifest, process, read_log

def latest_responses(responses):
    """Keep one response per item and repeat: the first success, else the last attempt."""
    latest={}
    for r in responses:
        key=(r["item_id"],r["repeat"])
        if key not in latest or latest[key]["status"]!="ok":
            latest[key]=r
    return latest

def grade_run(client, model, questions, answers, evidence, responses, output, max_tokens=4096, structured=False, concurrency=1):
    q={r["item_id"]:r for r in questions}
    a={r["item_id"]:r for r in answers}
    if len(q)!=len(questions) or len(a)!=len(answers):
        raise ValueError("duplicate item IDs")
    if set(q)!=set(a):
        raise ValueError("question/answer mismatch")
    latest=latest_responses(responses)
    if any(k[0] not in q for k in latest):
        raise ValueError("unknown response item")
    output=Path(output)
    output.mkdir(parents=True,exist_ok=True)
    path=output/"grades.jsonl"
    identity=digest(dict(model=model,max_tokens=max_tokens,prompt=PROMPT_VERSION,structured=structured))
    items={k:digest(judge_messages(q[k],a[k],"",evidence)) for k in sorted({k for k,_ in latest})}
    open_manifest(output/"judge_manifest.json",path,identity,items,
                  dict(started_at=datetime.now(timezone.utc).isoformat(),prompt=PROMPT_VERSION,model=model,max_tokens=max_tokens,structured=structured,concurrency=concurrency))
    hashes={k:digest([r["status"],r.get("answer")]) for k,r in latest.items()}
    done=set()
    for r in read_log(path):
        key=(r["item_id"],r["repeat"])
        if r["status"]=="graded" and hashes.get(key,r["response_sha256"])!=r["response_sha256"]:
            raise ValueError(f"graded response changed: {key[0]} repeat {key[1]}")
        # A failed response that later succeeded has a new hash and is graded then.
        if r["status"] in ("graded","target_failed") and hashes.get(key)==r["response_sha256"]:
            done.add(key)
    def work(key):
        r=latest[key]
        row=dict(item_id=key[0],repeat=key[1],response_sha256=hashes[key])
        if r["status"]!="ok":
            return dict(row,status="target_failed",target_status=r["status"])
        return dict(row,**grade_row(client,model,q[key[0]],a[key[0]],r["answer"],evidence,max_tokens,structured))
    process([k for k in latest if k not in done],work,path,concurrency)
    return path
