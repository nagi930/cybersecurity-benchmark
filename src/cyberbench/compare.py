"""Compare graded runs and list the criteria that a person should read first.

Flags are prompts for review, not verdicts: the same symptom can come from the
rubric, the reference answer or the Judge.
"""
from collections import defaultdict
from statistics import mean
from .control import ANSWER_CONTROLS, CONTROLS
from .grade_runner import latest_responses
from .report import build_report, show
from .storage import read_log, write_json

FLAGS={
    "reference_loss":"모범답안이 만점을 받지 못함. 채점 기준과 답안이 어긋났거나 Judge가 잘못 채점함",
    "reference_critical":"모범답안이 중대한 오류로 판정됨",
    "swapped_points":"다른 문항의 답안이 점수를 받음. 기준이 너무 넓거나 Judge가 문장만 보고 점수를 줌",
    "fixed_points":"내용 없는 고정 답안이 점수를 받음",
    "reversed":"약한 모델이 강한 모델보다 뚜렷하게 높음",
    "unstable":"같은 모델의 반복 답변에서 0점과 만점이 모두 나옴",
    "all_high":"두 모델이 모두 9점 이상. 문항이 쉬울 수 있음",
    "all_low":"두 모델이 모두 3점 이하. 문항이 어렵거나 기준이 모호할 수 있음",
}
CONTROL_NAMES=tuple(CONTROLS)+ANSWER_CONTROLS
# A fixed answer can be right by luck: hedging fits items without a conclusion.
EXPECTED_CREDIT={("hedge","insufficient"),("assert","confirmed")}

def load_run(path):
    files=path/"responses.jsonl",path/"judge/grades.jsonl"
    for name in files:
        if not name.exists():
            raise ValueError(f"missing file: {name}")
    return tuple(read_log(name) for name in files)

def criterion_scores(grades):
    """Return {item: {criterion: [(repeat, score, reason)]}} for graded rows."""
    result=defaultdict(lambda:defaultdict(list))
    for g in sorted((g for g in grades if g["status"]=="graded"),key=lambda g:g["repeat"]):
        for c in g["detail"]["criteria"]:
            result[g["item_id"]][c["criterion_id"]].append((g["repeat"],c["score"],c["reason"]))
    return result

def find_flags(answer,verdict,scores,models,items):
    """Flag one item. scores is {run: {criterion: rows}}; items is {run: report row}."""
    flags=[]
    average=lambda run,c:mean(s for _,s,_ in scores[run][c]) if scores.get(run,{}).get(c) else None
    for c in answer["criteria"]:
        key,points=c["criterion_id"],c["points"]
        def add(kind,*runs):
            flags.append(dict(kind=kind,criterion_id=key,runs=list(runs)))
        value=average("reference",key)
        if value is not None and value<points:
            add("reference_loss","reference")
        if average("swapped",key):
            add("swapped_points","swapped")
        fixed=[n for n in CONTROLS if average(n,key) and (n,verdict) not in EXPECTED_CREDIT]
        if fixed:
            add("fixed_points",*fixed)
        if len(models)==2:
            strong,weak=(average(n,key) for n in models)
            if None not in (strong,weak) and weak-strong>=points/2:
                add("reversed",*models)
        for n in models:
            values={s for _,s,_ in scores.get(n,{}).get(key,[])}
            if points>1 and {0,points}<=values:  # one-point parts flip too easily to be informative
                add("unstable",n)
    if items.get("reference",{}).get("critical_errors"):
        flags.append(dict(kind="reference_critical",criterion_id=None,runs=["reference"]))
    totals=[items[n]["score"] for n in models]
    if len(totals)==2 and None not in totals:
        if min(totals)>=9:
            flags.append(dict(kind="all_high",criterion_id=None,runs=list(models)))
        if max(totals)<=3:
            flags.append(dict(kind="all_low",criterion_id=None,runs=list(models)))
    order=list(FLAGS)
    return sorted(flags,key=lambda f:order.index(f["kind"]))

def build_comparison(questions,answers,design,runs):
    ids={q["item_id"] for q in questions}
    answers={a["item_id"]:a for a in answers}
    verdicts={d["item_id"]:d["verdict"] for d in design}
    kept={n:tuple([r for r in rows if r["item_id"] in ids] for rows in run) for n,run in runs.items()}
    reports={n:build_report(questions,*run) for n,run in kept.items()}
    scores={n:criterion_scores(grades) for n,(_,grades) in kept.items()}
    models=[n for n in runs if n not in CONTROL_NAMES]
    rows={n:{i["item_id"]:i for i in r["items"]} for n,r in reports.items()}
    items=[]
    for q in questions:
        key=q["item_id"]
        items.append(dict(item_id=key,level=q["level"],verdict=verdicts.get(key),
            scores={n:rows[n][key]["score"] for n in runs},
            flags=find_flags(answers[key],verdicts.get(key),{n:scores[n].get(key,{}) for n in runs},models,{n:rows[n][key] for n in runs})))
    paired=[(i["scores"][models[0]],i["scores"][models[1]]) for i in items] if len(models)==2 else []
    paired=[p for p in paired if None not in p]
    return dict(models=models,runs={n:{k:v for k,v in r.items() if k!="items"} for n,r in reports.items()},items=items,
                paired=dict(items=len(paired),first_higher=sum(a>b for a,b in paired),equal=sum(a==b for a,b in paired),
                            second_higher=sum(a<b for a,b in paired)) if paired else None)

def expectations(result):
    """Checks fixed before the run. None means that a needed score is missing."""
    means={n:r["item_mean"] for n,r in result["runs"].items()}
    models=result["models"]
    def check(names,test):
        values=[means.get(n) for n in names]
        return None if None in values else test(*values)
    rows=[]
    if len(models)==2:
        rows.append((f"{models[0]} 평균이 {models[1]}보다 높음",check(models,lambda a,b:a>b)))
    fixed=[n for n in CONTROLS if n in means]
    for m in models:
        if fixed:
            rows.append((f"{m} 평균이 고정 답안보다 높음",check([m,*fixed],lambda a,*b:a>max(b))))
    for n in fixed:
        rows.append((f"{n} 평균이 3점 이하",check([n],lambda a:a<=3)))
    if "reference" in means:
        rows.append(("모범답안 평균이 9점 이상",check(["reference"],lambda a:a>=9)))
    if "swapped" in means:
        rows.append(("다른 문항의 답안 평균이 1점 이하",check(["swapped"],lambda a:a<=1)))
    return rows

def summary(result,calibration=None):
    names=list(result["runs"])
    lines=["# 시험 평가 요약","","Judge를 사람 채점과 비교하기 전의 점수다. 모델 순위로 쓰지 않는다.","",
           "| 대상 | 문항 평균 | 하한 | 응답 완료율 | 채점 완료율 | 중대한 오류율 |","|---|---|---|---|---|---|"]
    for n,r in result["runs"].items():
        lines.append(f"| {n} | {show(r['item_mean'])} | {show(r['floor_mean'])} | {show(r['completion_rate'],True)} | {show(r['grading_rate'],True)} | {show(r['critical_error_rate'],True)} |")
    lines+=["","## 미리 정한 기준","","| 기준 | 결과 |","|---|---|"]
    lines+=[f"| {text} | {'판정 불가' if ok is None else '충족' if ok else '미충족'} |" for text,ok in expectations(result)]
    if result["paired"]:
        p,(a,b)=result["paired"],result["models"]
        lines+=["",f"{p['items']}문항 가운데 {a} 점수가 높은 문항은 {p['first_higher']}개, 같은 문항은 {p['equal']}개, {b} 점수가 높은 문항은 {p['second_higher']}개다."]
    if calibration:
        lines+=["","## Judge 점검","","기대 점수는 AI가 작성한 초안이라 합격 판정에 쓰지 않는다.","",
                "| 묶음 | 채점 / 전체 | 총점 평균 오차 | 기준별 일치율 | 중대한 오류 재현율 |","|---|---|---|---|---|"]
        for n,c in calibration.items():
            m=c["metrics"]
            lines.append(f"| {n} | {m['graded']} / {m['expected']} | {show(m['mae'])} | {show(m['criterion_agreement'],True)} | {show(m['critical_recall'],True)} |")
    counts=defaultdict(int)
    for i in result["items"]:
        for f in i["flags"]:
            counts[f["kind"]]+=1
    lines+=["","## 확인할 항목","","자세한 채점 이유는 review.md에 있다.","","| 증상 | 건수 |","|---|---|"]
    lines+=[f"| {text} | {counts[k]} |" for k,text in FLAGS.items()]
    lines+=["","## 문항별 점수","","| 문항 | 수준 | 결론 유형 | "+" | ".join(names)+" | 확인 |","|---|---|---|"+"---|"*(len(names)+1)]
    for i in result["items"]:
        lines.append(f"| {i['item_id']} | {i['level']} | {i['verdict'] or '-'} | "+" | ".join(show(i["scores"][n]) for n in names)+f" | {len(i['flags']) or ''} |")
    return "\n".join(lines)+"\n"

def quote(text):
    return "\n".join("> "+line for line in text.strip().splitlines())

def review(result,questions,answers,runs):
    """List flagged criteria with the Judge's reasons and the answers it read."""
    questions={q["item_id"]:q for q in questions}
    answers={a["item_id"]:a for a in answers}
    scores={n:criterion_scores(grades) for n,(_,grades) in runs.items()}
    responses={n:latest_responses(rows) for n,(rows,_) in runs.items()}
    flagged=sorted((i for i in result["items"] if i["flags"]),key=lambda i:min(list(FLAGS).index(f["kind"]) for f in i["flags"]))
    lines=["# 확인할 채점 기준","","증상은 검토를 시작할 곳을 알려줄 뿐이다. 기준, 모범답안, Judge 가운데 무엇이 원인인지는 읽고 판단한다.",""]
    if not flagged:
        lines.append("확인할 항목이 없다.")
    for item in flagged:
        key=item["item_id"]
        lines+=[f"## {key} ({item['level']}, {item['verdict'] or '유형 없음'})","",questions[key]["question"],""]
        criteria={c["criterion_id"]:c for c in answers[key]["criteria"]}
        shown=set()
        for flag in item["flags"]:
            c=criteria.get(flag["criterion_id"])
            lines+=[f"### {FLAGS[flag['kind']]}",""]
            if c:
                lines+=[f"{c['criterion_id']} ({c['points']}점): {c['description']}",""]
                for n in flag["runs"]:
                    for repeat,score,reason in scores[n].get(key,{}).get(c["criterion_id"],[]):
                        lines.append(f"- {n} {repeat+1}회: {score}점. {' '.join(reason.split())}")
                lines.append("")
            shown.update(n for n in flag["runs"] if n not in CONTROLS)
        for n in (n for n in runs if n in shown):
            for (i,repeat),r in sorted(responses[n].items()):
                if i==key and r["status"]=="ok":
                    source=f", {r['control_source']}의 답안" if r.get("control_source") else ""
                    lines+=[f"<details><summary>{n} {repeat+1}회 답변{source}</summary>","",quote(r["answer"]),"","</details>",""]
    return "\n".join(lines).rstrip()+"\n"

def compare(questions,answers,design,runs,output,calibration=None):
    result=build_comparison(questions,answers,design,runs)
    output.mkdir(parents=True,exist_ok=True)
    write_json(output/"summary.json",dict(result,calibration=calibration or {}))
    (output/"summary.md").write_text(summary(result,calibration),encoding="utf-8")
    (output/"review.md").write_text(review(result,questions,answers,runs),encoding="utf-8")
    return result
