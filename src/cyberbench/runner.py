"""Sequential baseline runner with append-only results and identity checks."""
import hashlib
import json
import time
from pathlib import Path
from .client import Client, ClientError
from .target_input import target_messages

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False).encode()).hexdigest()

def run(questions, config, output, client=None):
    output=Path(output)
    ids=[q["item_id"] for q in questions]
    if len(set(ids))!=len(ids):
        raise ValueError("duplicate question IDs")
    identity=digest({"config":config,"questions":questions,"messages":[target_messages(q) for q in questions]})
    output.mkdir(parents=True,exist_ok=True)
    manifest=output/"manifest.json"
    results=output/"responses.jsonl"
    if manifest.exists():
        if json.loads(manifest.read_text())["identity"]!=identity:
            raise ValueError("experiment identity mismatch")
    else:
        if results.exists():
            raise ValueError("results exist without manifest")
        manifest.write_text(json.dumps({"identity":identity,"config":config},indent=2),encoding="utf-8")
    done=set()
    if results.exists():
        for line in results.read_text(encoding="utf-8").splitlines():
            row=json.loads(line)
            if row["status"]=="ok":
                done.add((row["item_id"],row["repeat"]))
    client=client or Client(config["base_url"],config.get("api_key_env","VLLM_API_KEY"),config.get("timeout",120))
    with results.open("a",encoding="utf-8") as stream:
        for q in questions:
            for repeat in range(config.get("repeats",1)):
                if (q["item_id"],repeat) in done:
                    continue
                start=time.monotonic()
                row={"item_id":q["item_id"],"repeat":repeat}
                try:
                    raw=client.complete(config["model"],target_messages(q),config.get("temperature",0.0),config.get("max_tokens",4096))
                    row["raw"]=raw
                    choices=raw.get("choices") or []
                    choice=choices[0] if choices else {}
                    answer=(choice.get("message") or {}).get("content")
                    row["answer"]=answer
                    row["status"]="truncated" if choice.get("finish_reason")=="length" else "ok" if isinstance(answer,str) and answer.strip() else "empty"
                except ClientError as exc:
                    row.update(status="api_error",error=str(exc))
                row["elapsed_seconds"]=time.monotonic()-start
                stream.write(json.dumps(row,ensure_ascii=False)+"\n")
                stream.flush()
    return results
