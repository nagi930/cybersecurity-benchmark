from common import *
FIELDS=['row_A','row_B','row_C','low','high','decision','scope','priority','fallback','open']
Q={x['id']:x for x in rows('07/questions.jsonl')}
KEY=load('07/key.json')
def textkey(y):return ''.join(y[:3])+' '+' '.join(y[3:])
def parse(s):
 t=s.strip().split()
 if len(t)!=9 or not re.fullmatch('[PNU]{3}',t[1])or any(not re.fullmatch(p,w) for p,w in zip([r'[0-9]+',r'[0-9]+','[MHD]','(?:-|A|B|C|AB|AC|BC|ABC)','[ABC-]','[EK]','[YN]'],t[2:])):return None
 return [*t[1],str(int(t[2])),str(int(t[3])),*t[4:]]
def readblock(file,ids):
 data={}
 for line in file.read_text().splitlines():
  if not line.strip():continue
  id=line.split()[0]
  if id not in ids or id in data:raise ValueError((file.name,id))
  data[id]=line
 return data
def row(i,line,**metadata):
 expect=KEY[i];answer=parse(line) if line and line.strip() and line.split()[0]==i else None
 parts={name:int(answer is not None and answer[j]==expect[j])for j,name in enumerate(FIELDS)}
 q=Q[i];pred=answer[5]if answer else '?'
 return dict(**metadata,id=i,family=q['family'],area=q['area'],title=q['title'],output=line,expected=textkey(expect),prediction=pred,target=expect[5],points=sum(parts.values()),valid=int(answer is not None),overclaim=int(expect[5]=='H'and pred in 'MD'),false_close=int(expect[5]=='M' and pred=='D'),unneeded_hold=int(expect[5]!='H'and pred=='H'),**parts)
def score_blocks(stop=3,complete=True):
 rs=[]
 for block in load('13/plan.json'):
  if block['trial']>stop:continue
  name=block['name'];file=P/block['stage']/'raw'/name
  assert sha((P/block['stage']/'pack'/name[:-1]).read_bytes())==block['hash']
  if not complete and not file.exists():continue
  ids=block['ids'];data=readblock(file,ids)
  assert len({Q[i]['family']for i in ids})==len(ids)==25
  for idx,i in enumerate(ids,1):
   rs.append(row(i,data.get(i,''),run=name,position=idx,trial=block['trial'],model={'s':'Sol','l':'Luna'}[block['model']],version={'a':'3.1','b':'3.2'}[block['version']]))
 return rs
def summary(g):
 n=len(g);p=sum(t['points']for t in g)
 counts={k:sum(t[k]for t in g)for k in FIELDS+['overclaim','false_close','unneeded_hold','valid']}
 return dict(n=n,total=p,pct=round(10*p/n,3),perfect=sum(t['points']==10 for t in g),must=sum(t['target']=='M'for t in g),hold=sum(t['target']=='H'for t in g),**counts)
def aggregate(rs):
 out=[];pain=[];twin=[];effects=[]
 for m,g in group(rs,'model').items():
  for v,b in group(g,'version').items():
   out.append(dict(model=m,version=v,trial='합계',**summary(b)))
   for t,h in group(b,'trial').items():
    out.append(dict(model=m,version=v,trial=t,**summary(h)))
    ix={x['id']:x for x in h}
    for pair in read('08/pairs.csv'):
     a,c=ix[pair['before']],ix[pair['after']]
     twin.append(dict(model=m,version=v,trial=t,family=pair['family'],before=a['prediction'],after=c['prediction'],key=pair['change'],both=a['decision']*c['decision'],both_full=int(a['points']==c['points']==10)))
   for area,h in group(b,'area').items():
    pain.append(dict(model=m,version=v,area=area,**summary(h)))
  for i,h in group(g,'id').items():
   a,b=([x for x in h if x['version']==v] for v in ('3.1','3.2'))
   assert len(a)==len(b) and all(x['trial']==y['trial'] and x['position']==y['position']for x,y in zip(a,b))
   effects.append(dict(model=m,id=i,family=h[0]['family'],area=h[0]['area'],base=sum(x['points']for x in a),new=sum(x['points']for x in b),delta=sum(x['points']for x in b)-sum(x['points']for x in a)))
 return out,pain,twin,effects
def report(stop):
 stage='13' if stop==1 else '14';rs=score_blocks(stop)
 assert len(rs)==stop*400
 for f,arr in zip(['detail','summary','areas','twins','paired'],[rs,*aggregate(rs)]):write(stage+'/'+f+'.csv',arr)
 return rs
if __name__=='__main__':
 if len(sys.argv)>1:rs=report(int(sys.argv[1]))
 else:rs=score_blocks(3,False)
 print('responses',len(rs),'format errors',[(x['run'],x['id'],x['output'])for x in rs if not x['valid']][:10])
