"""Append-only JSONL logs and atomic manifests."""
import hashlib
import json
import os
from concurrent.futures import ThreadPoolExecutor, as_completed

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False).encode()).hexdigest()

def read_log(path):
    """Read a log, dropping a final line torn by an interrupted write.

    The torn text is kept beside the log. Damage anywhere else is an error.
    """
    if not path.exists():
        return []
    data=path.read_bytes()
    end=data.rfind(b"\n")+1
    tail=data[end:]
    if tail.strip():
        try:
            json.loads(tail)
        except ValueError:
            with path.with_name(path.name+".torn").open("ab") as stream:
                stream.write(tail+b"\n")
            with path.open("r+b") as stream:
                stream.truncate(end)
            data=data[:end]
        else:
            with path.open("ab") as stream:
                stream.write(b"\n")
    rows=[]
    for i,line in enumerate(data.decode("utf-8").split("\n"),1):
        if line.strip():
            try:
                rows.append(json.loads(line))
            except ValueError:
                raise ValueError(f"corrupt record: {path.name} line {i}") from None
    return rows

def write_json(path,value):
    temporary=path.with_name(path.name+".tmp")
    temporary.write_text(json.dumps(value,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    os.replace(temporary,path)

def open_manifest(path,log,identity,items,settings):
    """Create or extend a manifest. Items may be added but never changed."""
    if path.exists():
        manifest=json.loads(path.read_text(encoding="utf-8"))
        if manifest.get("format")!=2:
            raise ValueError(f"{path.name} uses an older format; use a new output directory")
        if manifest["identity"]!=identity:
            raise ValueError("experiment identity mismatch; use a new output directory")
        changed=sorted(k for k,v in items.items() if manifest["items"].get(k,v)!=v)
        if changed:
            raise ValueError("experiment identity mismatch; changed items: "+", ".join(changed[:5]))
    else:
        if log.exists():
            raise ValueError(f"{log.name} exists without a manifest")
        manifest=dict(format=2,identity=identity,items={},sessions=[])
    manifest["items"].update(items)
    manifest["sessions"].append(settings)
    write_json(path,manifest)

def process(jobs,work,path,concurrency=1):
    """Run jobs on worker threads; only this thread writes the log."""
    with path.open("a",encoding="utf-8") as stream, ThreadPoolExecutor(max_workers=concurrency) as pool:
        futures=[pool.submit(work,job) for job in jobs]
        try:
            for future in as_completed(futures):
                stream.write(json.dumps(future.result(),ensure_ascii=False)+"\n")
                stream.flush()
        except BaseException:
            pool.shutdown(wait=False,cancel_futures=True)
            raise
