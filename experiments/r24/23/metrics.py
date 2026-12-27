"""Only fixed-field, locally paired metrics. No payloads or staff details."""
import argparse,csv,collections,json,statistics,math,re,sys
from pathlib import Path
FIELDS='pair,domain,arm,seconds,gold,final,proposed,edited,unsupported'.split(',')
def collect(path):
 pairs=collections.defaultdict(dict)
 with path.open(encoding='utf-8-sig',newline='')as f:
  reader=csv.DictReader(f)
  if reader.fieldnames!=FIELDS:raise ValueError('Header differs, omit all text and personal fields')
  for rownum,x in enumerate(reader,2):
   if None in x or any(v is None for v in x.values()):raise ValueError('row width')
   i=x['pair'];mode=x['arm'];label=x['domain']
   if not re.fullmatch('R[0-9]{6}',i)or mode not in ('manual','assisted')or label not in ('EDR','WAF'):raise ValueError('invalid code')
   if mode in pairs[i]:raise ValueError('duplicated pair arm')
   if not re.fullmatch('[0-9]+(?:[.][0-9]+)?',x['seconds']) or not 0<float(x['seconds'])<=86400:raise ValueError('invalid seconds')
   if x['gold']not in ['TP','FP','REVIEW']or x['final']not in ['TP','FP','REVIEW']or x['unsupported']not in ('0','1'):raise ValueError('invalid classification')
   if mode=='assisted':
    if x['proposed']not in ['TP','FP','REVIEW']or x['edited']not in ('0','1')or (x['proposed']!=x['final'] and x['edited']=='0'):raise ValueError('invalid assisted edit')
   elif x['proposed']or x['edited']:raise ValueError('manual must omit AI columns')
   pairs[i][mode]=x
 if not pairs:raise ValueError('empty')
 for v in pairs.values():
  if len(v)!=2 or any(v['manual'][k]!=v['assisted'][k] for k in ('domain','gold')):raise ValueError('unpaired samples, mixed domains or truth')
 return list(pairs.values())
def pct(a,b):return round(100*a/b,3) if b else None
def stats(values):
 result={}
 for dom in ['ALL','WAF','EDR']:
  subset=[x for x in values if dom=='ALL'or x['manual']['domain']==dom]
  if not subset:continue
  m=len(subset);v={'pairs':m};tm={}
  for k in ['manual','assisted']:
   r=[x[k]for x in subset];times=sorted(float(y['seconds'])for y in r);tm[k]=sum(times)
   v[k]=dict(total_s=round(tm[k],3),median_s=statistics.median(times),p95_s=times[math.ceil(0.95*m)-1],
    final_correct_pct=pct(sum(y['gold']==y['final']for y in r),m),
    final_unsupported_pct=pct(sum(int(y['unsupported'])for y in r),m),
    false_negative_count=sum(y['gold']=='TP' and y['final']=='FP' for y in r),
    unneeded_review_pct=pct(sum(y['gold']!='REVIEW'and y['final']=='REVIEW'for y in r),sum(y['gold']!='REVIEW'for y in r)))
   if k=='assisted':v[k].update(proposal_correct_pct=pct(sum(y['gold']==y['proposed']for y in r),m),edits_pct=pct(sum(int(y['edited'])for y in r),m),decision_changes_pct=pct(sum(y['proposed']!=y['final']for y in r),m))
  v.update(net_seconds=round(tm['manual']-tm['assisted'],3),time_reduction_pct=pct(tm['manual']-tm['assisted'],tm['manual']),median_paired_gain_s=round(statistics.median(float(r['manual']['seconds'])-float(r['assisted']['seconds'])for r in subset),3))
  result[dom]=v
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('file',type=Path);p.add_argument('--out',type=Path);p.add_argument('--fixture',action='store_true');a=p.parse_args()
 simulated=a.fixture or a.file.read_bytes()==Path(__file__).with_name('fixture.csv').read_bytes()
 doc=json.dumps(dict(input_type='synthetic test only' if simulated else 'local data, origin unverified',metrics=stats(collect(a.file))),ensure_ascii=False,indent=2)
 if a.out:
  with a.out.open('x')as f:f.write(doc+'\n')
 else:print(doc)
