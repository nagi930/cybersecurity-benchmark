"""Recompute the progress table and list the evidence affected by each source."""
import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]


def records(name):
    with (ROOT / "dataset" / name).open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def evidence_index():
    by_source = defaultdict(list)
    for row in records("pilot/evidence.jsonl"):
        if row["kind"] == "direct_source":
            by_source[row["source_id"]].append(row["evidence_id"])
    return by_source


def progress_table():
    questions = records("pilot/questions.jsonl")
    traces = records("pilot/derivations.jsonl")
    sources = records("pilot/sources.jsonl")
    direct = {eid for ids in evidence_index().values() for eid in ids}
    linked = sum(any(direct.intersection(step.get("evidence_ids", []))
                     for step in row["claims"] + row["design"]) for row in traces)
    counts = [
        ("문항", len(questions)),
        ("승인된 문항", sum(q["status"] == "approved" for q in questions)),
        ("개발용 보정 사례", len(records("calibration/development.jsonl"))),
        ("작성자 점검용 사례", len(records("calibration/authoring_probes.jsonl"))),
        ("Judge 점검용 사례", len(records("calibration/judge_cases.jsonl"))),
        ("근거를 연결한 답안 문장", sum(len(row["claims"]) for row in traces)),
        ("외부 출처를 연결한 문항", linked),
        ("근거의 한계를 기록한 문항", sum(bool(row["gaps"]) for row in traces)),
        ("기록한 한계", sum(len(row["gaps"]) for row in traces)),
        ("직접 인용 기록", len(direct)),
        ("등록 출처", len(sources)),
        ("공개 권리 검토 대기 출처", sum(s["rights_status"] == "pending" for s in sources)),
    ]
    return "\n".join(["| 항목 | 건수 |", "|---|---:|"] +
                     [f"| {name} | {count:,} |" for name, count in counts])


def write_rights(stream):
    direct = evidence_index()
    out = csv.writer(stream)
    out.writerow(["source_id", "host", "url", "rights_status", "quote_count", "evidence_ids"])
    for row in sorted(records("pilot/sources.jsonl"), key=lambda r: r["source_id"]):
        ids = sorted(direct[row["source_id"]])
        out.writerow([row["source_id"], urlsplit(row["url"]).hostname, row["url"],
                      row["rights_status"], len(ids), " ".join(ids)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rights", action="store_true", help="write a source inventory as CSV")
    if parser.parse_args().rights:
        write_rights(sys.stdout)
    else:
        print(progress_table())
