"""Count within-repeat comparisons from one model's selection grades."""
import argparse
import json
from pathlib import Path

from cyberbench.dataset_cli import load_records
from cyberbench.judge import validate_grade

PILOT = Path(__file__).resolve().parents[1] / "dataset" / "pilot"
# Adjacent cells differ in decisive evidence. Rows differ in irrelevant evidence.
CHECKS = {"change": ((0, 1), (2, 3)), "keep": ((0, 2), (1, 3)), "all": ((0, 1, 2, 3),)}


def summarize(grades, repeats):
    """Incomplete cells never count as decisions. Do not pool separate model runs."""
    if type(repeats) is not int or repeats < 1:
        raise ValueError("expected a positive number of repeats")
    ids = json.loads((PILOT / "selection_items.json").read_text(encoding="utf-8"))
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
        decision = points["R01"] == 2 and not grade["critical_error"]
        decisions += int(decision)
        core = decision and points["R02"] == 3
        by_key[key] = (core, core and points["R03"] == 2)

    def counts(group, check):
        result = dict(passed=0, failed=0, incomplete=0)
        for repeat in range(repeats):
            for subset in CHECKS[check]:
                cells = [by_key.get((group[i], repeat)) for i in subset]
                if None in cells:
                    result["incomplete"] += 1
                elif all(c[0 if check == "change" else 1] for c in cells):
                    result["passed"] += 1
                else:
                    result["failed"] += 1
        return result

    groups = [ids[i:i + 4] for i in range(0, len(ids), 4)]
    topics = {g[0]: {check: counts(g, check) for check in CHECKS} for g in groups}
    totals = {check: {key: sum(t[check][key] for t in topics.values())
                      for key in ("passed", "failed", "incomplete")} for check in CHECKS}
    return dict(expected=len(ids) * repeats, graded=len(by_key),
                correct_decisions=decisions, totals=totals, groups=topics)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grades", type=Path, required=True)
    parser.add_argument("--repeats", type=int, required=True)
    args = parser.parse_args()
    print(json.dumps(summarize(load_records(args.grades), args.repeats), indent=2))
