"""Local search reads only the policy corpus and the search terms supplied on the command line."""
from pathlib import Path
import sys,json,re,math,collections
P=Path(__file__).resolve().parents[1]
cards=[json.loads(s)for s in (P/'16/cards.jsonl').read_text().splitlines()]
def grams(t):
 s=re.sub(r'\s','',t.casefold())
 return collections.Counter(s[i:i+2]for i in range(len(s)-1))
units={r['unit']:r['title'] for r in cards}
docs={k:grams((name+' ')*4+' '.join(a['text'] for a in cards if a['unit']==k))for k,name in units.items()}
def search(query,n=2):
 q=grams(query)
 def rank(k):
  return sum(math.log(1+(len(docs)+1)/(sum(a in g for g in docs.values())+1))*min(q[a],2)*docs[k][a]/(docs[k][a]+1.5)for a in q if a in docs[k])
 return sorted(units,key=rank,reverse=True)[:n]
def show(ids,level):
 return '\n'.join(f"[{a['id']}] {a['title']} {a['text']}"for a in cards if a['unit'] in ids and a['level']<=level)
if __name__=='__main__':
 assert len(sys.argv)>1
 keys=list(dict.fromkeys(k for arg in sys.argv[1:]for k in search(arg)))
 print(show(keys,4))
