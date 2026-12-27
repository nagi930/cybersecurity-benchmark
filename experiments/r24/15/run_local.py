"""Run an already-authorized loopback deployment. No remote service is contacted."""
import urllib.request, urllib.parse, json, os, time, sys, hashlib, argparse
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'src'))
from grade import row,readblock,summary,write,sha,load
class LocalOnly(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args):raise ValueError('redirect denied')
def local(base,method,body=None):
 url=urllib.parse.urlsplit(base)
 if url.hostname not in {'127.0.0.1','localhost','::1'} or url.scheme not in {'http','https'} or url.username or url.password or url.query or url.fragment:raise ValueError('use approved loopback server')
 headers={'Content-Type':'application/json'}
 if os.getenv('LOCAL_MODEL_TOKEN'):headers['Authorization']='Bearer '+os.environ['LOCAL_MODEL_TOKEN']
 req=urllib.request.Request(base.rstrip('/')+'/'+method,data=None if body is None else json.dumps(body).encode(),headers=headers)
 with urllib.request.build_opener(urllib.request.ProxyHandler({}),LocalOnly()).open(req,timeout=5 if body is None else 420)as r:return json.load(r)
def infer(base,model,messages,limit=4096):
 t=time.monotonic()
 v=local(base,'chat/completions',dict(model=model,messages=messages,max_tokens=limit,temperature=0.2))
 if v.get('model')!=model:raise ValueError('unexpected model in completion')
 c=v['choices'][0]
 if c['finish_reason']!='stop' or not c['message']['content'].strip():raise ValueError('unfinished response')
 return dict(text=c['message']['content'],model=model,elapsed=round(time.monotonic()-t,3),usage=v.get('usage'))
def messages(t):
 a,b=t.removeprefix('SYSTEM\n').split('\nUSER\n',1)
 return [dict(role='system',content=a),dict(role='user',content=b)]
def check(base,model):
 if model not in [x['id']for x in local(base,'models')['data']]:raise ValueError('expected model unavailable')
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--base',default='http://127.0.0.1:8000/v1');p.add_argument('--model',default='google/gemma-4-26B-A4B-it')
 p.add_argument('--run',action='store_true');p.add_argument('--check',action='store_true')
 a=p.parse_args();jobs=[b for b in load('13/plan.json')if b['model']=='s']
 assert len(jobs)==24
 for b in jobs:
  f=P/b['stage']/'pack'/b['name'][:-1]
  assert sha(f.read_bytes())==b['hash']and len(messages(f.read_text()))==2
 print('checked 24 blocks x 25 = 600 items')
 if not(a.run or a.check):return
 check(a.base,a.model);print('model name confirmed')
 if not a.run:return
 out=P/'15/local'/sha(a.model.encode())[:16];out.mkdir(exist_ok=True,parents=True)
 ss=[]
 for b in jobs:
  stem=b['name'][:-1];packet=(P/b['stage']/'pack'/stem).read_text()
  cache=out/(stem+'.json')
  if not cache.exists():
   rec=infer(a.base,a.model,messages(packet));rec.update(hash=b['hash'])
   with cache.open('x')as fp:json.dump(rec,fp,ensure_ascii=False)
  rec=json.loads(cache.read_text())
  if rec['model']!=a.model or rec['hash']!=b['hash']:raise ValueError('stale output')
  rfile=out/(stem+'.txt');rfile.write_text(rec['text']);d=readblock(rfile,b['ids'])
  ss.extend(row(i,d.get(i,''),model=a.model,version=b['version'],trial=b['trial'])for i in b['ids'])
 write(out/'detail.csv',ss)
 write(out/'summary.csv',[dict(version=v,**summary([r for r in ss if r['version']==v]))for v in 'ab'])
if __name__=='__main__':
 try:main()
 except OSError as e:sys.exit('Local endpoint unavailable: '+str(e)[:180])
