"""Generate blind scoring sheets and compare completed human scores to Judge output."""
import argparse
import csv
import json
import textwrap
from pathlib import Path

from cyberbench.calibration import evaluate
from cyberbench.dataset_cli import load_records
from cyberbench.grade_runner import latest_responses
from cyberbench.judge import critical_ids, judge_messages, validate_grade
from cyberbench.storage import digest

DATA = Path(__file__).resolve().parents[1] / "dataset"
FIELDS = ["case_id", "criterion_id", "max_points", "score", "critical_errors", "notes"]


def load_cases(run=None):
    """Never use model identity, author labels or Judge scores as selection criteria."""
    questions = {r["item_id"]: r for r in load_records(DATA / "pilot/questions.jsonl")}
    answers = {r["item_id"]: r for r in load_records(DATA / "pilot/answers.jsonl")}
    cases = {}

    def add(key, item, candidate):
        q, a = questions[item], answers[item]
        code = "C" + digest([key, q, a, candidate])[:16]
        if code in cases:
            raise ValueError("duplicate case")
        cases[code] = (key, q, a, candidate)

    if run is None:
        for name in ("development", "judge_cases"):
            for r in load_records(DATA / f"calibration/{name}.jsonl"):
                add((name, r["calibration_id"]), r["item_id"], r["candidate"])
    else:
        items = set(json.loads((DATA / "pilot/discrimination_items.json").read_text()))
        for name in ("strong", "weak"):
            rows = latest_responses(load_records(run / name / "responses.jsonl"))
            for (item, repeat), row in rows.items():
                if item not in items:
                    raise ValueError(f"unexpected item {item}")
                if row["status"] == "ok":
                    add((name, item, repeat), item, row["answer"])
    if not cases:
        raise ValueError("no cases to review")
    # Give each item a turn before repeating it. No scores enter the ordering.
    groups = {}
    for code in sorted(cases):
        groups.setdefault(cases[code][1]["item_id"], []).append(code)
    order = [code for n in range(max(map(len, groups.values())))
             for group in groups.values() for code in group[n:n+1]]
    return {code: cases[code] for code in order}


def export(cases, path):
    path.mkdir(parents=True, exist_ok=False)
    with (path / "scores.csv").open("x", encoding="utf-8-sig", newline="") as f, \
         (path / "cases.txt").open("x", encoding="utf-8") as pages:
        writer = csv.writer(f)
        writer.writerow(FIELDS)
        for code, (_, q, a, candidate) in cases.items():
            print(code, q["item_id"], file=pages)
            for label, value in [("질문", q["question"]), ("자료", q.get("scenario", "")),
                                 ("채점할 답변", candidate), ("모범답안", a["reference_answer"])]:
                print(label, textwrap.indent(value, "    "), sep="\n", file=pages)
            for c in a["criteria"]:
                cid, points = c["criterion_id"], c["points"]
                print(cid, f"({points}점)", c["description"], file=pages)
                writer.writerow([code, cid, points, "", "", ""])
            for cid, description in critical_ids(a).items():
                print(cid, description, file=pages)
            print("\n" + "=" * 60, file=pages)


def read_scores(cases, path):
    """A blank case is unreviewed. A partially filled one needs correction."""
    grouped = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            raise ValueError("score columns changed")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"malformed score row {reader.line_num}")
            code, cid = row["case_id"], row["criterion_id"]
            if code not in cases or cid in grouped.setdefault(code, {}):
                raise ValueError(f"unknown case or duplicate criterion {code}/{cid}")
            grouped[code][cid] = row
    reviewed = {}
    for code, rows in grouped.items():
        _, q, a, _ = cases[code]
        limits = {c["criterion_id"]: c["points"] for c in a["criteria"]}
        if not set(rows) <= limits.keys() or any(int(r["max_points"]) != limits[k] for k,r in rows.items()):
            raise ValueError(f"rubric mismatch {code}")
        if all(not r["score"].strip() and not r["critical_errors"].strip() for r in rows.values()):
            continue
        errors = [r["critical_errors"].strip() for r in rows.values() if r["critical_errors"].strip()]
        if set(rows) != set(limits) or len(errors) != 1 or any(not r["score"].strip() for r in rows.values()):
            raise ValueError(f"incomplete scores or missing error decision {code}")
        ids = [] if errors == ["-"] else errors[0].split()
        criteria = [dict(criterion_id=k, score=int(r["score"]), reason=r["notes"].strip() or "human")
                    for k, r in rows.items()]
        grade = validate_grade(dict(criteria=criteria, critical_errors=ids), a)
        reviewed[code] = dict(calibration_id=code, item_family_id=q["item_family_id"],
                              split="development", expected_scores={c["criterion_id"]: c["score"] for c in criteria},
                              expected_critical_errors=grade["detail"]["critical_errors"])
    if not reviewed:
        raise ValueError("no completed human scores")
    return reviewed


def judge_grades(cases, run, targets):
    result = {}
    evidence = load_records(DATA / "pilot/evidence.jsonl")
    if targets:
        for name in ("strong", "weak"):
            folder = run / name / "judge"
            manifest = json.loads((folder / "judge_manifest.json").read_text())
            for g in load_records(folder / "grades.jsonl"):
                if g["status"] == "graded":
                    key = (name, g["item_id"], g["repeat"])
                    result[key] = (g, manifest["items"][g["item_id"]])
    else:
        for name in ("development", "judge_cases"):
            for g in load_records(run / "calibration" / name / "calibration_grades.jsonl"):
                result[name, g["calibration_id"]] = (g, None)
    grades = {}
    for code, (key, q, a, candidate) in cases.items():
        if key not in result:
            continue
        g, fingerprint = result[key]
        if targets and (fingerprint != digest(judge_messages(q, a, "", evidence))
                        or g["response_sha256"] != digest(["ok", candidate])):
            raise ValueError(f"data changed for {code}")
        if not targets and g.get("case_digest") != digest(judge_messages(q, a, candidate, evidence)):
            raise ValueError(f"unverified calibration inputs for {code}, rerun calibration in a fresh directory")
        grades[code] = dict(g, calibration_id=code)
    return grades


def compare(cases, reviewed, grades):
    matched = [grades[code] for code in reviewed if code in grades]
    metrics = evaluate(list(reviewed.values()), matched)
    differences = []
    for g in matched:
        if g["status"] != "graded":
            continue
        code = g["calibration_id"]
        human = reviewed[code]
        diff = {c["criterion_id"]: [human["expected_scores"][c["criterion_id"]], c["score"]]
                for c in g["detail"]["criteria"] if human["expected_scores"][c["criterion_id"]] != c["score"]}
        ce = set(human["expected_critical_errors"]) != set(g["detail"]["critical_errors"])
        if diff or ce:
            differences.append(dict(case_id=code, item_id=cases[code][1]["item_id"],
                                    human_judge=diff, critical_disagreement=ce))
    return dict(available=len(cases), reviewed_items=len({cases[k][1]["item_id"] for k in reviewed}),
                metrics=metrics, differences=differences, approval="not_assessed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, help="directory of a full discrimination test")
    parser.add_argument("--targets", action="store_true", help="use actual strong and weak responses")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--export", type=Path, help="create a fresh local directory")
    mode.add_argument("--scores", type=Path, help="compare completed scores with the Judge")
    args = parser.parse_args()
    if (args.targets or args.scores) and not args.run:
        parser.error("--run is required for target responses or score comparison")
    try:
        cases = load_cases(args.run if args.targets else None)
        if args.export:
            export(cases, args.export)
            print(f"{len(cases)} cases in {args.export}")
        else:
            reviewed = read_scores(cases, args.scores)
            grades = judge_grades(cases, args.run, args.targets)
            print(json.dumps(compare(cases, reviewed, grades), ensure_ascii=False, indent=2))
    except (OSError, KeyError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
