"""Independent of answer keys: post-check a model's three claimed states against cardinality and policy."""
from pathlib import Path
import sys,json,re
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'src'))
from common import read,rows,write,group
from cases import OPS
def review(q,line):
 words=line.split()
 if len(words)!=9 or words[0]!=q['id']or not re.fullmatch('[PNU]{3}',words[1]):return ['format']
 s=words[1];j=q['j'];spec=OPS[j];rec=q['records'];threshold=q['K']
 def size(wanted):
  return len(set(''.join(r[1]for r,z in zip(rec,s)if z in wanted))-{q['exclude']})
 a,b=size('P'),size('PU')
 def satisfies(n):return n>=threshold if '이상'in spec[1]else n>threshold
 verdict='M' if satisfies(a)else'H' if satisfies(b)else'D'
 wanted={'M':['P','PU','P','P','PU','P','PU','PU'][j],'H':['U','U','PU','PU','U','U','PU','PU'][j],'D':''}[verdict]
 names=[i for i,t in enumerate(s)if t in wanted]
 mask=''.join('ABC'[i]for i in names)or'-'
 first='ABC'[min(names,key=lambda i:rec[i][2]if '기한'in spec[3]else -rec[i][3])] if names else '-'
 escalate=next(flag for term,flag in [('둘 이상',len(names)>1),('미결','U'in s),('M만',verdict=='M'),('H만',verdict=='H')]if term in spec[4])
 proposed=[str(a),str(b),verdict,mask,first,'E'if escalate else'K','Y'if 'U'in s else'N']
 return [name for name,guess,actual in zip(['low','high','decision','scope','priority','fallback','open'],words[2:],proposed)if guess!=actual]
def replay():
 q={x['id']:x for x in rows('07/questions.jsonl')};items=[];out=[]
 for stage in ['14','18','19']:
  for t in read(stage+'/detail.csv'):
   flags=review(q[t['id']],t['output'])
   items.append(dict(stage=stage,trial=t.get('trial','1'),model=t['model'],condition=t.get('version',t.get('condition')),id=t['id'],flags=','.join(flags),review=int(bool(flags)),decision_error=1-int(t['decision']),nonperfect=int(t['points']!='10')))
 for st,g in group(items,'stage').items():
  for model,h in [('all',g),*group(g,'model').items()]:
   flag=[x for x in h if x['review']]
   out.append(dict(stage=st,model=model,n=len(h),flag=len(flag),bad=sum(u['nonperfect']for u in h),flag_bad=sum(u['nonperfect']for u in flag),wrong=sum(u['decision_error']for u in h),flag_wrong=sum(u['decision_error']for u in flag)))
 write('24/flags.csv',items);write('24/replay.csv',out)
if __name__=='__main__':replay()
