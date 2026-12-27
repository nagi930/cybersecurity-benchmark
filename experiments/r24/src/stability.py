from grade import *
def normalize(line):
 if parse(line):return line
 t=line.split()
 if len(t)>=10 and re.fullmatch('[PNU]{3}',''.join(t[1:-7])):
  t=[t[0],''.join(t[1:-7]),*t[-7:]]
  if parse(' '.join(t)):return ' '.join(t)
 return line
def get_stats(rs):
 groups=[]
 for (name,ver),g in itertools.groupby(sorted(rs,key=lambda x:(x['model'],x['version'])),key=lambda x:(x['model'],x['version'])):
  for i,allruns in group(g,'id').items():
   assert len(allruns)==3
   preds=[r['prediction']for r in allruns];pt=[r['points']for r in allruns]
   groups.append(dict(model=name,version=ver,id=i,decisions=''.join(preds),scores='/'.join(map(str,pt)),changed=int(len(set(preds))>1),any_change=int(len({r['output']for r in allruns})>1),all_correct=int(all(r['decision']for r in allruns)),all_full=int(min(pt)==10),gap=max(pt)-min(pt)))
 return groups
def intervals(rs):
 out=[]
 for m,g in group(rs,'model').items():
  groups=group(g,'family')
  rng=random.Random(241207)
  blocks=[(len(b)//2,sum(r['points']*(1 if r['version']=='3.2'else -1)for r in b)) for b in groups.values()]
  sim=[]
  for _ in range(10000):
   samples=rng.choices(blocks,k=len(blocks))
   sim.append(10*sum(x[1]for x in samples)/sum(x[0]for x in samples))
  sim.sort()
  out.append(dict(model=m,estimate=round(10*sum(r[1]for r in blocks)/sum(r[0]for r in blocks),4),lower=round(sim[249],4),upper=round(sim[9749],4)))
 return out
def run():
 rs=report(3)
 st=get_stats(rs)
 write('14/stability.csv',st);write('14/intervals.csv',intervals(rs))
 out=[]
 for m,x in group(rs,'model').items():
  for v,b in group(x,'version').items():
   zz=[t for t in st if t['model']==m and t['version']==v]
   clean=sum(row(t['id'],normalize(t['output']))['points']for t in b)
   n0=sum(t['points']for t in b);changes={j:sum(t[j]for t in zz)for j in ['changed','any_change','all_correct','all_full']}
   out.append(dict(model=m,version=v,raw=n0,spaces=clean,**changes))
 write('14/changes.csv',out)
if __name__=='__main__':run()
