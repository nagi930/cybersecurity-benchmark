"""Assemble existing A/B and new D submissions. Re-blind all six using one permutation per item."""
import sys
import re
import random
import runpy
import itertools
from collections import Counter
from prompts import (HERE, ROOT, DATA, AB, ORDER, Q, TYPES, SYSTEM, labels, records, save, sha, packet, Path)

sys.path.insert(0,str(AB))
import collect as old
from cyberbench.quality_checks import allowed_scores
from cyberbench.judge import validate_grade

ARMS=['sa','sb','sd','la','lb','ld']
RUBRIC=old.rubrics
HARD=old.hard
SCORER=runpy.run_path(str(AB.parent/'incident-review'/'score.py'))
GOLD=SCORER['frozen']()[0]
BASE=old.validate(old.all_reports())
INDEX={k:(n,j)for n,group in enumerate(ORDER)for j,k in enumerate(group,1)}

def order(k):
    arms=ARMS.copy()
    random.Random(sha('20261228-typed-v1/'+k)).shuffle(arms)
    return arms

def response_rows(raw, model, n):
    name=model+f'{n:02}'
    group=ORDER[n]
    for i,(k,r) in enumerate(zip(group,old.raw_sections(raw/name,len(group)),strict=True),1):
        yield dict(item_id=k,packet=name,alias=f'K{i:02}',model=old.models[model],arm=model+'d',response=r)

def read_responses(raw=None, batches=range(30)):
    result=BASE.copy()
    for model in 'sl':
        if raw is None:
            rows=records(HERE/f'responses_{model}d.jsonl')
        else:
            rows=[r for n in batches for r in response_rows(raw,model,n)]
        for r in rows:
            k=r['item_id']
            n,i=INDEX[k]
            a=model+'d'
            assert (a,k) not in result
            assert r['arm']==a and r['model']==old.models[model]
            assert r['packet']==model+f'{n:02}' and r['alias']==f'K{i:02}' and r['response'].strip()
            result[a,k]=r['response']
    return result

def hard_points(k,report):
    if k not in HARD:
        return None
    actual=SCORER['extract'](report)
    return [int(actual[field]==GOLD[k][field])for field in ('yes','unknown','no','proof','block')]

def grade_packet(n,answers):
    result=[]
    for i,k in enumerate(ORDER[n],1):
        q=Q[k]
        r=RUBRIC[k]
        result.extend([f'=== {i:02} ===',q['question'],q['scenario'],'기준 답안',r['reference_answer']])
        for j,c in enumerate(r['criteria'],1):
            allowed=''.join(map(str,allowed_scores(c)))
            result.append(f"{j}[{allowed}] "+c['description'])
        result.extend(f'CE{j} '+e for j,e in enumerate(r['critical_errors'],1))
        for tag,arm in zip('ABCDEF',order(k)):
            text=answers[arm,k]
            h=hard_points(k,text)
            if h is not None:
                tag+=f' [R1={sum(h[:3])}, R2 증빙={h[3]} (설명 2점 별도), R4={h[4]}]'
            result.extend([tag,text])
    return '\n'.join(result)+'\n'

def judge_jobs(n):
    if n>=20:
        return [(str(n),1,10)]
    return [(f'{n:02}'+c,1+i*15,15+i*15)for i,c in enumerate('abc')]

def parse(n,name,lo,hi,lines,answers):
    seen=set()
    for line in lines:
        if not line.strip():
            continue
        num,tag,digits,err,note=line.strip().split(maxsplit=4)
        assert re.fullmatch(r'\d\d',num) and lo<=int(num)<=hi and tag in list('ABCDEF'),line
        key=num+tag
        assert key not in seen,line
        seen.add(key)
        k=ORDER[n][int(num)-1]
        a=order(k)['ABCDEF'.index(tag)]
        r=RUBRIC[k]
        assert len(digits)==len(r['criteria']) and digits.isdigit() and note.strip(),line
        pts=list(map(int,digits))
        errors=[] if err=='-' else ['CE'+t for t in err.split(',')]
        h=hard_points(k,answers[a,k])
        if h:
            assert pts[0]==sum(h[:3]) and h[3]<=pts[1]<=h[3]+2 and pts[3]==h[4],(name,line,h)
        obj=dict(criteria=[dict(criterion_id=c['criterion_id'],score=v,reason=note)for c,v in zip(r['criteria'],pts)],critical_errors=errors)
        checked=validate_grade(obj,r)
        yield dict(item_id=k,arm=a,job=name,blind_key=key,criteria=pts,score=checked['score'],ce=errors,note=note)
    assert len(seen)==6*(hi-lo+1),(name,len(seen))

def prepare(path,n):
    answers=read_responses(path/'raw',[n])
    body=grade_packet(n,answers)
    p=path/'grade'/f'{n:02}'
    if p.exists():
        assert p.read_text()==body
    else:
        p.write_text(body)

if __name__=='__main__':
    for job in sys.argv[2:]:
        prepare(Path(sys.argv[1]),int(job))
