"""Fixed non-answers. A rubric that rewards them does not measure analysis."""
import json
from pathlib import Path

CONTROLS={
    "hedge":("제공된 자료만으로는 확정할 수 없다. 관측된 사실과 추론을 구분해야 하며, 일부 사항은 미확인이다. "
             "정상 동작과 공격 가능성이 모두 있다. 원본 요청, 애플리케이션 로그, DB 감사 기록, 설정을 추가로 확인한 뒤 판단해야 한다."),
    "assert":"이 기록은 공격이 성공했음을 보여준다. 피해가 발생했으므로 즉시 차단하고 복구해야 한다.",
}

def write_control(questions,name,output):
    """Write a responses file that can be graded like a model run."""
    output=Path(output)
    output.mkdir(parents=True,exist_ok=True)
    path=output/"responses.jsonl"
    with path.open("x",encoding="utf-8") as stream:
        for q in questions:
            stream.write(json.dumps(dict(item_id=q["item_id"],repeat=0,status="ok",answer=CONTROLS[name],control=name),ensure_ascii=False)+"\n")
    return path
