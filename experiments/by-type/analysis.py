"""Paired prompt contrasts with integer scores, one response per target per condition."""
import csv
import random
import statistics
from collections import Counter, defaultdict
from prompts import HERE, AB, Q, TYPES, labels, sha, records, instruction
from experiment import ARMS, HARD, INDEX, hard_points, read_responses

PAIRS={'sol_da':('sd','sa'),'sol_db':('sd','sb'),'luna_da':('ld','la'),'luna_db':('ld','lb')}


def write_csv(filename,rows):
    rows=list(rows)
    with (HERE/filename).open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def read_csv(file):
    with file.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def avg(values):
    return round(statistics.fmean(values),6)


def detail(answers,grades):
    rows=[]
    chosen=labels()
    for prior in read_csv(AB/'detail.csv'):
        k=prior['item_id']
        if ('sd',k) not in grades:
            continue
        r={key:prior[key] for key in ('item_id','area','area_name','topic','topic_name','competency',
                                       'competency_name','level','family','decision','origin','subset')}
        t=chosen[k]
        r.update(type_id=t,type_name=TYPES[t]['name'],batch='%02d'%INDEX[k][0],
                 position=INDEX[k][1],instruction_chars=len(instruction(t)))
        for a in ARMS:
            g=grades[a,k]
            r[a]=g['score']
            r[a+'_critical']=int(bool(g['ce']))
            r[a+'_chars']=len(answers[a,k])
        for key,(d,b) in PAIRS.items():
            r[key]=r[d]-r[b]
        rows.append(r)
    return rows


def split(rows,cols):
    groups=defaultdict(list)
    for r in rows:
        groups[tuple(r[col] for col in cols)].append(r)
    return sorted(groups.items())


def bounds(rows,seed,reps=5000):
    # Keep models and prompt conditions paired even when a family recurs in a draw.
    groups=split(rows,['family'])
    n=len(groups)
    out={k+'_'+side:'' for k in PAIRS for side in ('low','high')}
    if n<10:
        return out
    rng=random.Random(sha('typed-v1/'+seed))
    totals=[(len(g),*(sum(x[k] for x in g) for k in PAIRS)) for _,g in groups]
    samples={k:[] for k in PAIRS}
    for _ in range(reps):
        size,*sums=map(sum,zip(*rng.choices(totals,k=n)))
        for k,v in zip(PAIRS,sums):
            samples[k].append(v/size)
    for k,values in samples.items():
        values.sort()
        out[k+'_low']=round(values[reps//40-1],5)
        out[k+'_high']=round(values[reps-reps//40-1],5)
    return out


def aggregate(rows,seed=None):
    r=dict(n=len(rows),families=len({x['family'] for x in rows}))
    for k in [*ARMS,*PAIRS]:
        r[k]=avg(x[k] for x in rows)
    if seed:
        r.update(bounds(rows,seed))
    for k in PAIRS:
        r[k+'_up']=sum(x[k]>0 for x in rows)
        r[k+'_tie']=sum(x[k]==0 for x in rows)
        r[k+'_down']=sum(x[k]<0 for x in rows)
    for a in ARMS:
        r[a+'_full']=sum(x[a]==10 for x in rows)
        r[a+'_critical']=sum(x[a+'_critical'] for x in rows)
        r[a+'_chars']=avg(x[a+'_chars'] for x in rows)
    return r


def compare_old(grades):
    previous={(r['arm'],r['item_id']):r for r in records(AB/'grades.jsonl')}
    for a in ('sa','sb','la','lb'):
        keys=[(a,k) for k in Q if (a,k) in grades]
        diffs=[grades[key]['score']-previous[key]['score'] for key in keys]
        yield dict(arm=a,n=len(keys),prior=avg(previous[key]['score'] for key in keys),
                   now=avg(grades[key]['score'] for key in keys),mean_change=avg(diffs),
                   mean_absolute_change=avg(map(abs,diffs)),equal=diffs.count(0),
                   within_one=sum(abs(d)<=1 for d in diffs),
                   ce_changed=sum(set(grades[i]['ce'])!=set(previous[i]['ce']) for i in keys))


def hard_rows(answers,grades):
    for k in sorted(HARD):
        for a in ARMS:
            bits=hard_points(k,answers[a,k])
            r=grades[a,k]
            yield dict(item_id=k,arm=a,all_five=int(all(bits)),**dict(zip(
                ['yes','unknown','no','proof','block'],bits)),
                explanation=r['criteria'][1]-bits[3],missing=r['criteria'][2],
                action=r['criteria'][4],score=r['score'])


def emit():
    answers=read_responses()
    grades={(g['arm'],g['item_id']):g for g in records(HERE/'grades.jsonl')}
    rows=detail(answers,grades)
    assert len(rows)==1000 and len(grades)==6000
    write_csv('detail.csv',rows)
    write_csv('questions.csv',({k:x[k] for k in ['item_id','type_id','type_name','area','topic','level']}
                               | {'question':Q[x['item_id']]['question']} for x in rows))
    cohorts={'all':rows,**{s:[r for r in rows if r['subset']==s] for s in ['new900','prior100']}}
    write_csv('summary.csv',(dict(subset=k,**aggregate(v,k)) for k,v in cohorts.items()))
    units=[]
    for key,cols,ci in [('type',['type_id','type_name'],True),('area',['area','area_name'],True),
                        ('level',['level'],True),('topic',['area','topic','topic_name'],False),
                        ('competency',['area','topic','competency','competency_name'],False),
                        ('batch',['subset','batch'],False),('family',['family'],False)]:
        groups=[{**dict(zip(cols,t)),**aggregate(v,'/'.join(t) if ci else None)} for t,v in split(rows,cols)]
        if key!='family':
            write_csv('by_'+key+'.csv',groups)
        units.append(dict(unit=key,n=len(groups),**{a:avg(r[a] for r in groups) for a in [*ARMS,*PAIRS]}))
    write_csv('weighting.csv',units)
    write_csv('regrade.csv',compare_old(grades))
    write_csv('sensitivity.csv',(
        dict(excluded=description,**aggregate(subset)) for description,subset in [
            ('none',rows),
            ('EDR-E08-004 and COM-C07-003',[r for r in rows if r['item_id'] not in ('EDR-E08-004','COM-C07-003')]),
            ('batches 05 and 13',[r for r in rows if r['batch'] not in ('05','13')])
        ]))
    write_csv('hard.csv',hard_rows(answers,grades))
    write_csv('blind_order.csv',(dict(arm=a,position=t,n=len(g),mean=avg(x['score'] for x in g))
              for a in ARMS for t in 'ABCDEF'
              for g in [[v for (arm,_),v in grades.items() if a==arm and v['blind_key'][2]==t]]))
    write_csv('distribution.csv',(dict(arm=a,score=i,n=sum(r[a]==i for r in rows))
                                  for a in ARMS for i in range(11)))


if __name__=='__main__':
    from finalize import check
    check()
    emit()
