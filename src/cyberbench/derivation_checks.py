"""Check that every rubric criterion can be traced to scenario lines or sources."""
import json
from jsonschema import Draft202012Validator

def check_derivations(root, derivations, questions, answers, evidence):
    schema = json.loads((root / "schemas/derivation.schema.json").read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    errors = [f"record {i}: {e.message}" for i, r in enumerate(derivations, 1) for e in validator.iter_errors(r)]
    if errors:
        return errors
    q = {r["item_id"]: r for r in questions}
    a = {r["item_id"]: r for r in answers}
    ev = {r["evidence_id"]: r for r in evidence}
    seen = set()
    for r in derivations:
        item = r["item_id"]
        if item in seen or item not in q or item not in a:
            errors.append(f"duplicate or unknown item: {item}")
            continue
        seen.add(item)
        lines = len((q[item].get("scenario") or "").split("\n")) if q[item].get("scenario") else 0
        criteria = {c["criterion_id"] for c in a[item]["criteria"]}
        covered = set()
        for c in r["claims"]:
            label = f"{item}/{c['claim_id']}"
            covered |= set(c["criterion_ids"])
            if c["answer_quote"] not in a[item]["reference_answer"]:
                errors.append(f"text not in the answer: {label}")
            if set(c["criterion_ids"]) - criteria:
                errors.append(f"unknown criterion: {label}")
            if any(n > lines for n in c["scenario_lines"]):
                errors.append(f"scenario line out of range: {label}")
            want = {(True, True): "combined", (True, False): "scenario", (False, True): "source", (False, False): "judgement"}
            if c["type"] != want[bool(c["scenario_lines"]), bool(c["evidence_ids"])]:
                errors.append(f"claim type does not match its evidence: {label}")
        for ref in {i for x in r["claims"] + r["design"] for i in x["evidence_ids"]}:
            record = ev.get(ref)
            if not record or record["kind"] != "direct_source":
                errors.append(f"not a quoted source: {item}/{ref}")
            elif "context" not in record:
                errors.append(f"evidence without context: {item}/{ref}")
        for missing in sorted(criteria - covered):
            errors.append(f"criterion without a claim: {item}/{missing}")
    return errors
