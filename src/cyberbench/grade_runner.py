"""Independent grading of successful target responses."""
import json
from pathlib import Path
from .judge import grade
from .runner import digest
from .client import ClientError

def grade_run(client, model, questions, answers, evidence, responses, output, max_tokens=4096):
    q={r["item_id"]:r for r in questions}
    a={r["item_id"]:r for r in answers}
    if len(q)!=len(questions) or len(a)!=len(answers):
        raise ValueError("duplicate item IDs")
    if set(q)!=set(a):
        raise ValueError("question/answer mismatch")
    latest={}
    for r in responses:
        key=(r["item_id"],r["repeat"])
        if key not in latest or latest[key]["status"]!="ok":
            latest[key]=r
    if any(k[0] not in q for k in latest):
        raise ValueError("unknown response item")
    output=Path(output)
    output.mkdir(parents=True,exist_ok=True)
    path=output/"grades.jsonl"
    manifest=output/"judge_manifest.json"
    identity=digest([model,max_tokens,questions,answers,evidence,responses])
    if manifest.exists():
        if json.loads(manifest.read_text())["identity"]!=identity:
            raise ValueError("grading identity mismatch")
    else:
        if path.exists():
            raise ValueError("grades exist without manifest")
        manifest.write_text(json.dumps({"identity":identity,"model":model,"max_tokens":max_tokens}),encoding="utf-8")
    done=set()
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            r=json.loads(line)
            if r["status"] in ("graded","target_failed"):
                done.add((r["item_id"],r["repeat"]))
    with path.open("a",encoding="utf-8") as stream:
        for key,r in latest.items():
            if key in done:
                continue
            row=dict(item_id=key[0],repeat=key[1])
            if r["status"]!="ok":
                row.update(status="target_failed",target_status=r["status"])
            else:
                try:
                    row.update(grade(client,model,q[key[0]],a[key[0]],r["answer"],evidence,max_tokens))
                    row["status"]="graded"
                except (ClientError,ValueError,KeyError,TypeError,IndexError,AttributeError) as exc:
                    row.update(status="judge_error",error_type=type(exc).__name__)
            stream.write(json.dumps(row,ensure_ascii=False)+"\n")
            stream.flush()
    return path
