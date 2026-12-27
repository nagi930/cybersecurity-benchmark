from common import *
r=read('01/revisions.csv')
def parse(tag):
 m=load('03/map'+tag+'.json');d={}
 for t in (P/f'03/{tag}.txt').read_text().splitlines():
  if not t.strip():continue
  k,c,w=t.split(maxsplit=2);i,mod=m[k]
  assert (i,mod)not in d and len(c)==int(r[i-1]['points'])and set(c)<=set('10?'),(i,k,c,r[i-1]['points'])
  d[i,mod]=(c,w)
 assert len(d)==40
 return d
u=parse('u');v=parse('v')
rs=[]
for k in sorted(u):
 i,mod=k;row=r[i-1]; a,x=u[k];b,y=v[k]
 for j,(aa,bb,tt) in enumerate(zip(a,b,row['after'].split('|'),strict=True),1):
  rs.append(dict(seq=row['seq'],criterion=row['criterion'],part=j,model=mod,rule=tt,u=aa,v=bb,why_u=x,why_v=y,status='확인 필요' if aa!=bb or aa=='?' else '일치'))
write('03/ratings.csv',rs)
kept=[x for x in rs if '?'not in (x['u'],x['v'])]
a=sum(x['u']==x['v']for x in kept)/len(kept)
e=sum(math.prod(sum(x[t]==z for x in kept)/len(kept)for t in 'uv')for z in '10')
result=dict(segments=len(rs),valid=len(kept),same=sum(x['u']==x['v']for x in kept),agreement=round(a,4),kappa=round((a-e)/(1-e),4)if e<1 else None,review=sum(x['status']=='확인 필요' for x in rs))
dump('03/agreement.json',result);print(result)
for x in rs:
 if x['status']=='확인 필요':print(*[x[k]for k in ('seq','model','rule','u','v','why_u','why_v')])
