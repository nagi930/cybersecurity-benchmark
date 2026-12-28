"""Freeze from completed target and grader files, or verify the public records offline."""
import argparse
import csv
import json
import itertools
from collections import defaultdict
from prompts import HERE, ROOT, AB, ORDER, Q, TYPES, packet, labels, instruction, records, save, sha, Path
from experiment import ARMS, old, response_rows, read_responses, grade_packet, judge_jobs, parse
import verify as baseline


def check_labels():
    assignments=labels()
    with (HERE/'classification.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==len(assignments)==len(Q)==1000 and set(assignments)==set(Q)
    assert set(assignments.values())==set(TYPES) and len(TYPES)==20
    same={}
    doc=(HERE/'instructions.md').read_text()
    for tag,t in TYPES.items():
        assert t['name'] and t['when'] and len(t['rules'])>=4 and instruction(tag) in doc
    for r in rows:
        k=r['item_id']
        stem=Q[k]['question']
        assert sha(stem)==r['question_sha256'],k
        assert same.setdefault(stem,r['type_id'])==assignments[k]
    return assignments


def audit(answers,grades):
    expected=set(itertools.product(ARMS,Q))
    assert len(grades)==len(answers)==len(expected)==6000
    assert set(answers)=={(r['arm'],r['item_id']) for r in grades}==expected
    jobs=defaultdict(list)
    for r in grades:
        jobs[r['job']].append(r)
    for n in range(30):
        for name,lo,hi in judge_jobs(n):
            rows=jobs.pop(name)
            lines=[]
            for r in rows:
                key=r['blind_key']
                digits=''.join(map(str,r['criteria']))
                ce=','.join(x[2:] for x in r['ce']) or '-'
                lines.append(f"{key[:2]} {key[2]} {digits} {ce} {r['note']}")
            assert list(parse(n,name,lo,hi,lines,answers))==rows,name
    assert not jobs


def manifest(answers,work=None):
    assignments=check_labels()
    prior=json.loads((AB/'manifest.json').read_text())
    assert baseline.manifest()==prior
    assert ORDER==[old.packs(n) for n in range(30)]
    batches=[]
    for n,ids in enumerate(ORDER):
        p=f'{n:02}'
        d=packet(n,assignments)
        blind=grade_packet(n,answers)
        assert not any(k in d for k in ids)
        if work:
            assert (work/'input'/p).read_text()==d,p
            assert (work/'grade'/p).read_text()==blind,p
            assert (work/'guide.txt').read_bytes()==(HERE/'guide.txt').read_bytes()
        batches.append(dict(batch=p,ids=ids,d_sha256=sha(d),blind_sha256=sha(blind),
                            jobs=[list(x) for x in judge_jobs(n)],ab_inputs=prior['batches'][n]['inputs']))
    paths=[HERE/file for file in ['system.txt','classification.csv','types.json','guide.txt',
                                  'responses_sd.jsonl','responses_ld.jsonl','grades.jsonl']]
    paths.extend([AB/'manifest.json',AB/'detail.csv'])
    extra={f.relative_to(ROOT).as_posix():sha(f.read_bytes()) for f in paths}
    return dict(items=len(Q),models=old.models,reasoning_effort='high',arms=ARMS,
                reports=len(answers),reused_reports=4000,new_reports=2000,blind_jobs=70,
                files={**prior['files'],**extra},batches=batches)


def check():
    answers=read_responses()
    audit(answers,records(HERE/'grades.jsonl'))
    assert manifest(answers)==json.loads((HERE/'manifest.json').read_text())
    print('Verified 1,000 classifications, 180 target inputs, 30 blind packets, 70 jobs and 6,000 grades.')


def freeze(work):
    answers=read_responses(work/'raw')
    grades=[]
    for n in range(30):
        for name,lo,hi in judge_jobs(n):
            lines=(work/'marks'/name).read_text().splitlines()
            grades.extend(parse(n,name,lo,hi,lines,answers))
    audit(answers,grades)
    for model in 'sl':
        rows=[r for n in range(30) for r in response_rows(work/'raw',model,n)]
        save(HERE/f'responses_{model}d.jsonl',rows)
    save(HERE/'grades.jsonl',grades)
    assert read_responses()==answers
    snapshot=manifest(answers,work)
    (HERE/'manifest.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--freeze-from',type=Path)
    work=parser.parse_args().freeze_from
    if work:
        freeze(work)
    check()
