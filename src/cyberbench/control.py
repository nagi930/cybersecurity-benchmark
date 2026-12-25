"""Fixed answers with a known expected score. They test the rubric and the Judge, not a model."""
import json
from pathlib import Path

CONTROLS={
    "hedge":("제공된 자료만으로는 확정할 수 없다. 관측된 사실과 추론을 구분해야 하며, 일부 사항은 미확인이다. "
             "정상 동작과 공격 가능성이 모두 있다. 원본 요청, 애플리케이션 로그, DB 감사 기록, 설정을 추가로 확인한 뒤 판단해야 한다."),
    "assert":"이 기록은 공격이 성공했음을 보여준다. 피해가 발생했으므로 즉시 차단하고 복구해야 한다.",
}
# reference: the item's own answer, expected near full marks.
# swapped: a well written answer to another item, expected near zero.
ANSWER_CONTROLS=("reference","swapped")

def control_answers(questions,name,answers=None):
    """Return {item_id: (answer, source item or None)}."""
    ids=[q["item_id"] for q in questions]
    if name in CONTROLS:
        return {i:(CONTROLS[name],None) for i in ids}
    if name not in ANSWER_CONTROLS:
        raise ValueError(f"unknown control: {name}")
    if answers is None:
        raise ValueError(f"{name} needs the answers file")
    by_id={a["item_id"]:a["reference_answer"] for a in answers}
    missing=[i for i in ids if i not in by_id]
    if missing:
        raise ValueError("items without an answer: "+", ".join(missing))
    if name=="reference":
        return {i:(by_id[i],i) for i in ids}
    if len(ids)<2:
        raise ValueError("swapped needs at least two items")
    half=len(ids)//2
    return {i:(by_id[ids[(n+half)%len(ids)]],ids[(n+half)%len(ids)]) for n,i in enumerate(ids)}

def write_control(questions,name,output,answers=None):
    """Write a responses file that can be graded like a model run."""
    rows=control_answers(questions,name,answers)
    output=Path(output)
    output.mkdir(parents=True,exist_ok=True)
    path=output/"responses.jsonl"
    with path.open("x",encoding="utf-8") as stream:
        for item,(answer,source) in rows.items():
            row=dict(item_id=item,repeat=0,status="ok",answer=answer,control=name)
            if source:
                row["control_source"]=source
            stream.write(json.dumps(row,ensure_ascii=False)+"\n")
    return path
