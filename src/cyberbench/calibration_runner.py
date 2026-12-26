"""Run a single calibration split and report observed metrics."""
import json
from pathlib import Path
from .judge import PROMPT_VERSION, grade_row, judge_messages
from .calibration import evaluate
from .storage import digest
from .calibration_checks import check_calibration

def calibrate(root, client, model, records, questions, answers, evidence, output, split="development", max_tokens=4096, structured=False):
    errors=check_calibration(root,records,questions,answers,release=(split=="validation"))
    if errors:
        raise ValueError("; ".join(errors))
    selected=[r for r in records if r["split"]==split]
    if not selected:
        raise ValueError("empty selected split")
    q={r["item_id"]:r for r in questions}
    a={r["item_id"]:r for r in answers}
    output=Path(output)
    output.mkdir(parents=True,exist_ok=True)
    path=output/"calibration_grades.jsonl"
    if path.exists() or (output/"calibration_report.json").exists():
        raise ValueError("use a new output directory")
    grades=[]
    with path.open("x",encoding="utf-8") as stream:
        for r in selected:
            key=r["item_id"]
            row = dict(calibration_id=r["calibration_id"],
                       case_digest=digest(judge_messages(q[key], a[key], r["candidate"], evidence)),
                       **grade_row(client, model, q[key], a[key], r["candidate"], evidence, max_tokens, structured))
            grades.append(row)
            stream.write(json.dumps(row,ensure_ascii=False)+"\n")
            stream.flush()
    report=dict(model=model,prompt=PROMPT_VERSION,split=split,metrics=evaluate(selected,grades),approval="not_assessed")
    (output/"calibration_report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    return report
