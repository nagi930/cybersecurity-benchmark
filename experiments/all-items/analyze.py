"""Aggregate paired 10-point report grades and estimate uncertainty at the item-family level."""
import csv,math,random,statistics,json,sys,re,hashlib
from collections import defaultdict, Counter
from pathlib import Path
from grades import audit
from collect import *
areas={'COM':'공통 보안','WAF':'웹 보안과 WAF','EDR':'Windows와 EDR','XPL':'Linux와 macOS','XDM':'시스템 간 교차 분석','REL':'분석 신뢰성'}
labels=dict(sa='Sol v3.1',sb='Sol v3.2',la='Luna v3.1',lb='Luna v3.2')
topics={x['topic_id']:x['title']for x in json.loads((root/'blueprint/taxonomy.json').read_text())}
skills={x['competency_id']:x['title'] for p in (root/'blueprint/competencies').glob('*.jsonl')for x in read(p)}
def out(name,rows):
 path=here/name;rows=list(rows)
 assert rows,name
 with path.open('w',newline='',encoding='utf-8-sig')as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
  w.writeheader();w.writerows(rows)
def pc(num,n):return round(100*num/n,3)if n else None
def mean(v):return round(statistics.fmean(v),5)
def title_use(s):
 heads=re.findall(r'^## +([^\n]+?)\s*$',s,re.M)
 return int(heads==['결론','판단 근거','판단의 한계','후속 조치'])
def bootstrap(rows,seed,b=5000):
 # Resample a family as a unit, respecting unequal numbers of items in each group.
 families=defaultdict(list)
 for r in rows:families[r['family']].append(r)
 clusters=[(len(m),sum(x['sol_delta']for x in m),sum(x['luna_delta']for x in m))for m in families.values()]
 n=len(clusters)
 if n<10:return dict(sol_low='',sol_high='',luna_low='',luna_high='')
 rand=random.Random(digest('review1/'+seed));u=[];v=[]
 for _ in range(b):
  size,sd,ld=zip(*rand.choices(clusters,k=n))
  denom=sum(size);u.append(sum(sd)/denom);v.append(sum(ld)/denom)
 u.sort();v.sort()
 return dict(sol_low=round(u[b//40-1],4),sol_high=round(u[b-b//40-1],4),luna_low=round(v[b//40-1],4),luna_high=round(v[b-b//40-1],4))
def make_detail():
 with (data/'index.csv').open(encoding='utf-8-sig')as f:
  index={x['문항']:x for x in csv.DictReader(f)}
 reports=all_reports();responses=validate(reports);grades={(g['arm'],g['item_id']):g for g in read(here/'grades.jsonl')}
 loc={(reverse[x['model'],x['version']],x['item_id']):x for x in reports}
 result=[]
 for q in qs:
  k=q['item_id'];skill=q['competency_id'];topic=skill.split('-')[0]
  area=k[:3]
  r=dict(item_id=k,area=area,area_name=areas[area],topic=topic,topic_name=topics[topic],competency=skill,competency_name=skills[skill],
         level=q['level'],family=q['item_family_id'],decision=index[k]['판정'],origin=index[k]['구분'],subset='prior100' if k in hard else 'new900')
  assert (index[k]['영역'],index[k]['역량ID'])==(areas[area],skill)
  for a in arms:
   g=grades[a,k];s=responses[a,k]
   r[a]=g['score'];r[a+'_critical']=int(bool(g['ce']));r[a+'_titles']=title_use(s);r[a+'_chars']=len(s)
   p=loc[a,k];r[a+'_slot']=p['packet']+'/'+p['alias']
  r['sol_delta']=r['sb']-r['sa'];r['luna_delta']=r['lb']-r['la']
  result.append(r)
 return result

def aggregate(rows, seed=None):
    """Use the same denominator for all four arms. CE flags do not overwrite rubric scores."""
    n = len(rows)
    stats = dict(n=n, families=len({x['family'] for x in rows}))
    for model, a, b in [('sol', 'sa', 'sb'), ('luna', 'la', 'lb')]:
        changes = [r[b]-r[a] for r in rows]
        stats[a] = mean(x[a] for x in rows)
        stats[b] = mean(x[b] for x in rows)
        stats[model+'_delta'] = mean(changes)
        stats[model+'_up'] = sum(d>0 for d in changes)
        stats[model+'_same'] = changes.count(0)
        stats[model+'_down'] = sum(d<0 for d in changes)
    if seed is not None:
        stats.update(bootstrap(rows, seed))
    for arm in arms:
        stats[arm+'_full'] = sum(x[arm]==10 for x in rows)
        stats[arm+'_critical'] = sum(x[arm+'_critical'] for x in rows)
        stats[arm+'_titles'] = sum(x[arm+'_titles'] for x in rows)
        stats[arm+'_chars'] = mean(x[arm+'_chars'] for x in rows)
    return stats

def group(rows, cols, ci=False):
    buckets = defaultdict(list)
    for x in rows:
        buckets[tuple(x[c] for c in cols)].append(x)
    for key, members in sorted(buckets.items()):
        yield {**dict(zip(cols,key)), **aggregate(members, '/'.join(key) if ci else None)}

def diagnostics(rows):
    # Keep the old 100 separate even when comparing all EL5 questions.
    el5 = [r for r in rows if r['level']=='EL5' and r['subset']=='new900']
    assert len(el5)==47
    cohorts = {'all':rows, 'new900':[r for r in rows if r['subset']=='new900'],
               'prior100':[r for r in rows if r['subset']=='prior100'], 'other_el5':el5}
    out('summary.csv', (dict(subset=k,**aggregate(v,k)) for k,v in cohorts.items()))
    for name,cols,ci in [
        ('area',['area','area_name'],True),
        ('level',['level'],True),
        ('area_level',['area','area_name','level'],True),
        ('decision',['decision'],True),
        ('topic',['area','topic','topic_name'],False),
        ('competency',['area','topic','topic_name','competency','competency_name'],False),
        ('subset_area',['subset','area','area_name'],True),
    ]:
        out('by_'+name+'.csv', group(rows,cols,ci))
    # Sensitivity to weighting: one vote per competency or family instead of per question.
    sensitivity = []
    for key in ['family','competency','topic','area']:
        groups = list(group(rows, [key]))
        sensitivity.append(dict(weight_unit=key, units=len(groups),
             **{a:mean(g[a] for g in groups) for a in arms+['sol_delta','luna_delta']}))
    out('weighting.csv', sensitivity)
    comparisons = []
    for subset, members in cohorts.items():
        for arm in arms:
            counts = Counter(x[arm] for x in members)
            comparisons.append(dict(subset=subset, arm=arm,n=len(members),
                **{'points_'+str(i):counts[i] for i in range(11)}))
    out('distribution.csv', comparisons)
    # Explicit part of the hard-set rubric covers five of the ten available points.
    partial = []
    for a in arms:
        gg = [x for x in read(here/'grades.jsonl') if x['arm']==a and x['item_id'] in hard]
        assert len(gg)==100
        proof = [hard_parts[a,x['item_id']][1] for x in gg]
        partial.append(dict(arm=a,n=len(gg),classification_3=mean(x['criteria'][0] for x in gg),
            evidence_1=mean(proof),explanation_2=mean(x['criteria'][1]-p for x,p in zip(gg,proof)),
            missing_evidence_1=mean(x['criteria'][2] for x in gg),
            paths_1=mean(x['criteria'][3] for x in gg),action_2=mean(x['criteria'][4] for x in gg)))
    out('hard_components.csv', partial)
    positions = []
    for g in read(here/'grades.jsonl'):
        positions.append(dict(slot=g['blind_key'][-1], arm=g['arm'], score=g['score']))
    out('blind_order.csv', (dict(slot=t,arm=a,n=len(b),avg=mean(g['score'] for g in b))
        for t in 'ABCD' for a in arms for b in [[g for g in positions if g['slot']==t and g['arm']==a]]))
    out('by_packet.csv', group([{**r, 'batch':r['sa_slot'].split('/')[0][2:]} for r in rows], ['subset','batch']))
    out('by_position.csv', group([{**r, 'position':(int(r['sa_slot'][-2:])-1)//15+1}
        for r in cohorts['new900']], ['position']))

def main():
    audit()
    rows = make_detail()
    assert len(rows)==1000 and len({r['family'] for r in rows})==709
    assert len({r['competency'] for r in rows})==490 and len({r['topic'] for r in rows})==137
    out('detail.csv', rows)
    diagnostics(rows)

if __name__=='__main__':
    main()
