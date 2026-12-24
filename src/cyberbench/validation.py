"""Structural blueprint checks; not a semantic or source verifier."""
import json
from pathlib import Path
from collections import Counter

def validate(root: Path, release: bool = False) -> list[str]:
    errors = []
    topics = json.loads((root / "blueprint/taxonomy.json").read_text(encoding="utf-8"))
    rows = []
    for path in sorted((root / "blueprint/competencies").glob("*.jsonl")):
        rows.extend(json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip())
    topic_ids = [r["topic_id"] for r in topics]
    ids = [r["competency_id"] for r in rows]
    for label, values in (("topic", topic_ids), ("competency", ids)):
        errors.extend(f"duplicate {label}: {k}" for k,v in Counter(values).items() if v > 1)
    if not topics or not rows:
        errors.append("empty blueprint")
    covered = {r["topic_id"] for r in rows}
    errors.extend(f"missing topic: {t}" for t in sorted(set(topic_ids)-covered))
    errors.extend(f"unknown topic: {t}" for t in sorted(covered-set(topic_ids)))
    for r in rows:
        if not r.get("title", "").strip():
            errors.append(f"empty title: {r['competency_id']}")
        if release and (r.get("status") != "approved" or r.get("source_review") != "verified"):
            errors.append(f"unapproved competency: {r['competency_id']}")
    return errors

def main():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=Path.cwd())
    p.add_argument("--release", action="store_true")
    args = p.parse_args()
    try:
        errors = validate(args.root, args.release)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        p.exit(1, f"Invalid blueprint: {exc}\n")
    for error in errors:
        print(error)
    if not errors:
        print("Structural checks passed; semantic and source review not assessed.")
    return int(bool(errors))

if __name__ == "__main__":
    raise SystemExit(main())
