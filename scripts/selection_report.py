"""Count within-repeat comparisons for one model and one four-condition test."""
import argparse
import json
from pathlib import Path

from cyberbench.dataset_cli import load_records
from cyberbench.judge import validate_grade

PILOT = Path(__file__).resolve().parents[1] / "dataset" / "pilot"
# Adjacent cells differ in decisive evidence. Rows differ in irrelevant evidence.
CHECKS = {"change": ((0, 1), (2, 3)), "keep": ((0, 2), (1, 3)), "all": ((0, 1, 2, 3),)}


CONFLICT_CHECKS = {
    "reverse": ((0, 1),),
    "withhold": ((2, 3),),
    "resolve": ((2, 0), (3, 1)),
    "all": ((0, 1, 2, 3),),
}


TRIAGE_CHECKS = {
    "evidence": ((0, 1), (2, 3)),
    "priority": ((0, 2), (1, 3)),
    "all": ((0, 1, 2, 3),),
}
SUITES = {"selection": CHECKS, "conflict": CONFLICT_CHECKS, "triage": TRIAGE_CHECKS}


def summarize(grades, repeats, *, suite="selection"):
    """Incomplete cells never count as decisions. Do not pool separate model runs."""
    if type(repeats) is not int or repeats < 1:
        raise ValueError("expected a positive number of repeats")
    if suite not in SUITES:
        raise ValueError("unknown test suite")
    checks = SUITES[suite]
    ids = json.loads((PILOT / f"{suite}_items.json").read_text(encoding="utf-8"))
    if not ids or len(ids) % 4 or len(ids) != len(set(ids)):
        raise ValueError("expected complete groups of four distinct items")
    answers = {a["item_id"]: a for a in load_records(PILOT / "answers.jsonl")}
    by_key = {}
    decisions = 0
    for row in grades:
        item, repeat = row["item_id"], row["repeat"]
        if item not in ids or type(repeat) is not int or not 0 <= repeat < repeats:
            raise ValueError(f"unexpected item or repeat: {item}, {repeat}")
        if row["status"] in ("target_failed", "judge_error"):
            continue
        key = item, repeat
        if row["status"] != "graded" or key in by_key:
            raise ValueError(f"invalid or duplicate grade: {key}")
        grade = validate_grade(row["detail"], answers[item])
        if any(row[k] != grade[k] for k in ("score", "critical_error")):
            raise ValueError(f"inconsistent grade: {key}")
        points = {c["criterion_id"]: c["score"] for c in grade["detail"]["criteria"]}
        if suite == "conflict" and points["R01"] not in (0, 2):
            raise ValueError(f"verdict must score zero or two: {key}")
        decision = points["R01"] == 2 and not grade["critical_error"]
        decisions += int(decision)
        core = decision and points["R02"] == 3
        plan = points["R03"] == 2
        by_key[key] = dict(decision=decision, core=core, supported=core and plan,
                           plan=plan, justification=points["R04"] == 3)

    def counts(group, check):
        result = dict(passed=0, failed=0, incomplete=0)
        for repeat in range(repeats):
            for subset in checks[check]:
                cells = [by_key.get((group[i], repeat)) for i in subset]
                if None in cells:
                    result["incomplete"] += 1
                elif all(c["core" if check == "change" else "supported"] for c in cells):
                    result["passed"] += 1
                else:
                    result["failed"] += 1
        return result

    groups = [ids[i:i + 4] for i in range(0, len(ids), 4)]
    topics = {g[0]: {check: counts(g, check) for check in checks} for g in groups}
    totals = {check: {key: sum(t[check][key] for t in topics.values())
                      for key in ("passed", "failed", "incomplete")} for check in checks}
    result = dict(expected=len(ids) * repeats, graded=len(by_key),
                  correct_decisions=decisions, totals=totals, groups=topics)
    if suite == "triage":
        result["correct_plans"] = sum(c["plan"] for c in by_key.values())
        result["complete_reasoning"] = sum(c["core"] for c in by_key.values())
        result["complete_follow_up"] = sum(c["justification"] for c in by_key.values())
    if suite == "conflict":
        labels = {r["item_id"]: r["verdict"] for r in load_records(PILOT / "item_design.jsonl")}
        expected = ["confirmed", "refuted", "insufficient", "insufficient"]
        if any([labels[i] for i in group] != expected for group in groups):
            raise ValueError("unexpected conflict group order")
        result["by_verdict"] = {}
        for label in dict.fromkeys(expected):
            cells = [c for (i, _), c in by_key.items() if labels[i] == label]
            result["by_verdict"][label] = dict(
                expected=sum(labels[i] == label for i in ids) * repeats,
                graded=len(cells), correct=sum(c["decision"] for c in cells),
                supported=sum(c["supported"] for c in cells))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grades", type=Path, required=True)
    parser.add_argument("--repeats", type=int, required=True)
    parser.add_argument("--suite", choices=tuple(SUITES), default="selection")
    args = parser.parse_args()
    print(json.dumps(summarize(load_records(args.grades), args.repeats, suite=args.suite), indent=2))
