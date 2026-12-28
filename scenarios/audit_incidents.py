"""Read displayed records, without access to sampling or internal case roles."""
import re,json
from collections import defaultdict
from datetime import datetime
def seconds(label):
 h,m,s=map(int,label.rstrip('Z').split(':'))
 return h*3600+m*60+s

def verify(row):
 skill=row['competency_id'];events={}
 for s in row['scenario'].splitlines():
  if s.startswith('EV'):events[s[:5]]=s[5:].strip()
 def records(pat):
  for k,text in events.items():
   match=re.fullmatch(pat,text)
   if match:yield (k,*match.groups())
 yes=set();maybe=set();proof=set();targets=set()
 def observe(actor,k,found):
  if found is True:yes.add(actor);proof.add(k)
  if found is None:maybe.add(actor)
 if skill=='W40-K003':
  sent={key:(k,n)for k,key,n in records(r'(\S+) sent=(\S+)')}
  for _,doc,obj,a,b,link in records(r'(DOC-\d+) (\S+) v7 restricted=(\d+)-(\d+) share=(\S+)'):
   targets.add(doc);covered=set();unknown=set();used=set()
   area=set(range(int(a),int(b)+1))
   for _,key,path,token,lo,hi in records(r'\S+ (\S+) "GET (\S+)\?v=7 HTTP/2.0" share=(\S+) bytes=(\d+)-(\d+) 206'):
    if path!=obj or token!=link:continue
    ev,n=sent[key]
    if n=='?':unknown.update(range(int(lo),int(hi)+1));continue
    touched=area.intersection(range(int(lo),int(lo)+int(n)))
    if touched:used.add(ev);covered.update(touched)
   if area<=covered:yes.add(doc);proof.update(used)
   elif area<=covered|unknown:maybe.add(doc)
 elif skill=='E40-K001':
  for _,host,root,dest in records(r'(\S+) source=(\S+) relay=(\S+):443'):
   targets.add(host);parents={};sockets=[]
   for k,l in events.items():
    if not l.startswith('{'):continue
    obj=json.loads(l)
    if obj['Computer']!=host:continue
    if obj['EventID']==1:parents[obj['ProcessGuid']]=obj['ParentProcessGuid']
    if obj['EventID']==3 and obj['DestinationIp']==dest:sockets.append((k,obj['ProcessGuid']))
   for k,g in sockets:
    while g in parents and g!=root:g=parents[g]
    observe(host,k,None if g=='?'else g==root)
 elif skill=='C06-K004':
  index={sid:(a,gen,seconds(t))for _,a,sid,gen,t in records(r'(\S+) sid=(\S+) rev=(\d+) revoked_at=(\S+)')}
  targets={v[0]for v in index.values()}
  bodies={req:k for k,req in records(r'(\S+) GET \S+ HTTP/2 200 private bytes=\d+')}
  for _,ts,key,sid,rev,x,y in records(r'(\S+) node=\S+ req=(\S+) sid=(\S+) rev=(\d+) fast=\[(\d+),(\d+)\]'):
   user,g,cut=index[sid]
   if key in bodies and rev==g:
    times={seconds(ts)-s>=cut for s in range(int(x),int(y)+1)}
    observe(user,bodies[key],None if len(times)>1 else times.pop())
 elif skill=='W40-K001':
  auth={a:(u,seconds(b),seconds(e))for _,a,u,b,e in records(r'(\S+) delegate=(\S+) \[(\S+), (\S+)\)')}
  targets=set(auth)
  tx={req:(db,xid)for _,req,db,xid in records(r'(\S+) db=(\S+) xid=(\S+)')}
  commits={(db,xid):(k,n)for k,db,xid,n in records(r'(\S+) xid=(\d+) COMMIT applied=(\S+)')}
  for _,ts,req,user,acct in records(r'(\S+) (\S+) (\S+) "PATCH /accounts/(\S+) HTTP/1.1" 202 89'):
   delegate,lo,hi=auth[acct]
   if user==acct or (delegate==user and lo<=seconds(ts)<hi):continue
   if tx[req] in commits:
    k,n=commits[tx[req]];observe(acct,k,None if n=='?'else int(n)>0)
 elif skill=='E14-K004':
  sessions={}
  for s in events.values():
   if not s.startswith('{'):continue
   d=json.loads(s);user=d['TargetUserName'];targets.add(user)
   sessions[(user,d['Computer'],d['TargetLogonId'])]=d['LogonType']
  for k,pc,u,l,n in records(r'\S+ (\S+) user=(\S+) LogonId=(\S+) name=master.csv read=(\d+)'):
   if int(n):observe(u,k,None if l=='?'else sessions[(u,pc,l)]==10)
 elif skill=='E36-K003':
  times={(ep,st):ts for _,ts,ep,st in records(r'(\S+) (ep\d+) (applied|released)')}
  for _,asset,ep,ip,g,peer in records(r'(\S+) (ep\d+) ip=(\S+) lease=(\d+) control=(\S+)'):
   targets.add(asset)
   for k,addr,lease,remote,t in records(r'(\S+) lease=(\d+) peer=(\S+) open=(\S+) last=\S+'):
    if (addr,lease)==(ip,g) and remote!=peer:
     observe(asset,k,None if t=='?'else times[(ep,'applied')]<=t<times[(ep,'released')])
 elif skill=='W11-K002':
  subjects={sid:u for _,u,sid in records(r'tenant=(\S+) session=(\S+)')}
  targets=set(subjects.values())
  items={(node,n):owner for _,node,n,owner in records(r'(\S+)/(\d+) owner=(\S+) class=private')}
  for k,sid,node,seq in records(r'\S+ (\S+) GET \S+ (\S+) seq=(\d+) HIT 200 payload=[1-9]\d*'):
   if (node,seq)in items:
    owner=items[node,seq]
    observe(subjects[sid],k,None if owner=='?'else owner!=subjects[sid])
 else:raise ValueError(skill)
 return dict(yes=sorted(yes),no=sorted(targets-yes-maybe),unknown=sorted(maybe-yes),proof=sorted(proof))
