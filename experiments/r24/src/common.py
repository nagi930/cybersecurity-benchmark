from pathlib import Path
import csv,collections,json,hashlib,random,statistics,itertools,math,sys,re,unicodedata
P=Path(__file__).resolve().parents[1]
def dump(k,v):
 f=P/k;f.parent.mkdir(exist_ok=True,parents=True);f.write_text(json.dumps(v,ensure_ascii=False,indent=1)+'\n')
def load(k):return json.loads((P/k).read_text())
def rows(k):return list(map(json.loads,(P/k).read_text().splitlines()))
def lines(k,vs):
 f=P/k;f.parent.mkdir(exist_ok=True,parents=True);f.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in vs))
def read(k):return list(csv.DictReader((P/k).open(encoding='utf-8-sig')))
def write(k,rs):
 rs=list(rs);assert rs,k
 with (P/k).open('w',encoding='utf-8-sig',newline='') as fp:
  w=csv.DictWriter(fp,fieldnames=rs[0].keys());w.writeheader();w.writerows(rs)
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):return ''.join(x for x in unicodedata.normalize('NFKC',t).casefold() if x.isalnum())
def group(vs,k):
 d=collections.defaultdict(list)
 for v in vs:d[v[k]].append(v)
 return d
def avg(vals):return round(statistics.mean(vals),4)
