"""Cross-record checks. Schema validation must run separately."""
from collections import Counter

def check_records(questions, answers, evidence, competency_ids, release=False):
    errors = []
    def index(rows, key):
        counts = Counter(r[key] for r in rows)
        errors.extend(f"duplicate {key}: {k}" for k,v in counts.items() if v > 1)
        return {r[key]:r for r in rows}
    q = index(questions,"item_id")
    a = index(answers,"item_id")
    e = index(evidence,"evidence_id")
    if not q:
        errors.append("empty question set")
    for key in sorted(q.keys()-a.keys()):
        errors.append(f"missing answer: {key}")
    for key in sorted(a.keys()-q.keys()):
        errors.append(f"orphan answer: {key}")
    for key,row in q.items():
        if row["competency_id"] not in competency_ids:
            errors.append(f"unknown competency: {key}")
        if release and row["status"] != "approved":
            errors.append(f"unapproved question: {key}")
    for key,row in a.items():
        criteria = row["criteria"]
        if sum(c["points"] for c in criteria) != 10:
            errors.append(f"invalid total points: {key}")
        if len({c["criterion_id"] for c in criteria}) != len(criteria):
            errors.append(f"duplicate criterion: {key}")
        if release and row["status"] != "approved":
            errors.append(f"unapproved answer: {key}")
        for c in criteria:
            for ref in c["evidence_ids"]:
                if ref not in e:
                    errors.append(f"unknown evidence: {key}/{ref}")
                elif e[ref]["kind"] == "scenario_fact" and e[ref].get("item_id") != key:
                    errors.append(f"foreign scenario evidence: {key}/{ref}")
    for key,row in e.items():
        if release and row["status"] != "verified":
            errors.append(f"unverified evidence: {key}")
        if row["kind"] == "scenario_fact" and row.get("item_id") not in q:
            errors.append(f"orphan scenario evidence: {key}")
        for ref in row.get("premise_ids",[]):
            if ref not in e:
                errors.append(f"unknown premise: {key}/{ref}")
    visiting, done = set(), set()
    def visit(key):
        if key in visiting:
            errors.append(f"cyclic evidence: {key}")
            return
        if key in done or key not in e:
            return
        visiting.add(key)
        for ref in e[key].get("premise_ids",[]):
            visit(ref)
        visiting.remove(key)
        done.add(key)
    for key in e:
        visit(key)
    # Follow every premise, not just direct criterion references.
    for item_id,row in a.items():
        seen=set()
        pending=[ref for c in row["criteria"] for ref in c["evidence_ids"]]
        while pending:
            ref=pending.pop()
            if ref in seen or ref not in e:
                continue
            seen.add(ref)
            record=e[ref]
            if record["kind"]=="scenario_fact" and record.get("item_id")!=item_id:
                message=f"foreign scenario evidence: {item_id}/{ref}"
                if message not in errors:
                    errors.append(message)
            pending.extend(record.get("premise_ids",[]))
    return errors
