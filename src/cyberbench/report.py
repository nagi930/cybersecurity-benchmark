"""Aggregate one run. Failures are reported separately, never as wrong answers."""
from collections import Counter, defaultdict
from statistics import mean, median, pstdev
from .grade_runner import latest_responses

def ratio(x,y):
    return x/y if y else None

def average(values):
    values=list(values)
    return mean(values) if values else None

def grouped(items,key):
    groups=defaultdict(list)
    for r in items:
        groups[key(r)].append(r)
    return {k:dict(items=len(v),scored_items=sum(r["score"] is not None for r in v),
                   mean_score=average(r["score"] for r in v if r["score"] is not None))
            for k,v in sorted(groups.items())}

def build_report(questions,responses,grades):
    known={q["item_id"] for q in questions}
    if any(r["item_id"] not in known for r in responses+grades):
        raise ValueError("unknown item in responses or grades")
    latest=latest_responses(responses)
    graded={}
    outcome={}
    for g in grades:
        key=(g["item_id"],g["repeat"])
        if key not in latest:
            raise ValueError("grade without a response")
        outcome[key]=g["status"]
        if g["status"]=="graded":
            graded[key]=g
    repeats=max((k[1] for k in latest),default=0)+1
    expected=len(questions)*repeats
    statuses=Counter(r["status"] for r in latest.values())
    statuses["not_run"]=expected-len(latest)
    items=[]
    for q in questions:
        rows=[graded[(q["item_id"],n)] for n in range(repeats) if (q["item_id"],n) in graded]
        scores=[r["score"] for r in rows]
        items.append(dict(item_id=q["item_id"],competency_id=q["competency_id"],level=q["level"],scores=scores,
                          score=average(scores),spread=pstdev(scores) if len(scores)>1 else None,
                          critical_errors=sum(r["critical_error"] for r in rows)))
    by_competency=grouped(items,lambda r:r["competency_id"])
    repeated=[r for r in items if r["spread"] is not None]
    elapsed=sorted(r["elapsed_seconds"] for r in latest.values() if r["status"]=="ok" and "elapsed_seconds" in r)
    usage=[u for r in latest.values() if isinstance(r.get("raw"),dict) and isinstance(u:=r["raw"].get("usage"),dict)]
    scores=[r["score"] for r in items if r["score"] is not None]
    ok=statuses["ok"]
    return dict(
        questions=len(questions),repeats=repeats,expected_responses=expected,
        response_status={k:v for k,v in sorted(statuses.items()) if v},
        completion_rate=ratio(ok,expected),
        graded=len(graded),judge_errors=sum(v=="judge_error" for k,v in outcome.items() if k not in graded),
        grading_rate=ratio(len(graded),ok),
        item_mean=average(scores),
        competency_mean=average(v["mean_score"] for v in by_competency.values() if v["mean_score"] is not None),
        floor_mean=ratio(sum(g["score"] for g in graded.values()),expected),
        critical_error_rate=ratio(sum(g["critical_error"] for g in graded.values()),len(graded)),
        consistency=dict(items=len(repeated),mean_spread=average(r["spread"] for r in repeated),
                         identical_rate=ratio(sum(r["spread"]==0 for r in repeated),len(repeated))),
        latency_seconds=dict(median=median(elapsed),p95=elapsed[max(0,-(-95*len(elapsed)//100)-1)]) if elapsed else None,
        tokens=dict(responses_with_usage=len(usage),**{k:sum(u.get(k) or 0 for u in usage) for k in ("prompt_tokens","completion_tokens")}),
        by_level=grouped(items,lambda r:r["level"]),
        by_topic=grouped(items,lambda r:r["competency_id"].split("-")[0]),
        by_competency=by_competency,items=items)

def show(value,percent=False):
    return "-" if value is None else f"{value:.1%}" if percent else f"{value:.2f}"

def markdown(r):
    lines=["# 평가 보고서","","| 지표 | 값 |","|---|---|",
        f"| 문항 × 반복 | {r['questions']} × {r['repeats']} |",
        f"| 응답 완료율 | {show(r['completion_rate'],True)} |",
        f"| 채점 완료율 | {show(r['grading_rate'],True)} |",
        f"| 문항 평균 (10점) | {show(r['item_mean'])} |",
        f"| 역량 평균 (10점) | {show(r['competency_mean'])} |",
        f"| 미채점을 0점으로 본 하한 | {show(r['floor_mean'])} |",
        f"| 중대한 오류율 | {show(r['critical_error_rate'],True)} |",
        f"| 반복 점수 동일 비율 | {show(r['consistency']['identical_rate'],True)} |",
        "","응답 상태: "+", ".join(f"{k} {v}" for k,v in r["response_status"].items())+f". Judge 오류: {r['judge_errors']}."]
    for title,key in (("수준별","by_level"),("영역별","by_topic")):
        lines+=["",f"## {title}","","| 구분 | 문항 | 채점 문항 | 평균 |","|---|---|---|---|"]
        lines+=[f"| {k} | {v['items']} | {v['scored_items']} | {show(v['mean_score'])} |" for k,v in r[key].items()]
    lines+=["","평균에는 채점된 응답만 들어간다. 완료율이 낮으면 하한과 함께 해석한다. Judge 정확도와 문항 승인 여부는 이 보고서가 보증하지 않는다. 문항과 정답이 공개되어 학습 오염을 배제할 수 없다.",""]
    return "\n".join(lines)
