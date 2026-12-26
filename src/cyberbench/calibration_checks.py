"""Validate calibration labels against the associated question and rubric."""
import json
from jsonschema import Draft202012Validator
from .calibration import evaluate
from .quality_checks import allowed_scores

def check_calibration(root, records, questions, answers, release=False):
    schema=json.loads((root/"schemas/calibration.schema.json").read_text(encoding="utf-8"))
    validator=Draft202012Validator(schema)
    errors=[f"record {i}: {err.message}" for i,r in enumerate(records,1) for err in validator.iter_errors(r)]
    if errors:
        return errors
    if not records:
        return ["empty calibration set"]
    try:
        evaluate(records,[])
    except ValueError as exc:
        errors.append(str(exc))
    q={r["item_id"]:r for r in questions}
    a={r["item_id"]:r for r in answers}
    for r in records:
        key=r["item_id"]
        label=r["calibration_id"]
        if key not in q or key not in a:
            errors.append(f"unknown item: {label}")
            continue
        if r["item_family_id"]!=q[key]["item_family_id"]:
            errors.append(f"family mismatch: {label}")
        limits={c["criterion_id"]:allowed_scores(c) for c in a[key]["criteria"]}
        scores=r["expected_scores"]
        if set(scores)!=set(limits):
            errors.append(f"invalid expected scores: {label}")
        for k in sorted(scores.keys() & limits.keys()):
            if type(scores[k]) is not int or scores[k] not in limits[k]:
                errors.append(f"invalid expected scores: {label}/{k}: {scores[k]} outside {list(limits[k])}")
        if set(r["expected_critical_errors"])-set(a[key]["critical_errors"]):
            errors.append(f"unknown critical error: {label}")
        if release and (r["status"]!="approved" or q[key]["status"]!="approved" or a[key]["status"]!="approved"):
            errors.append(f"unapproved calibration: {label}")
    return errors
