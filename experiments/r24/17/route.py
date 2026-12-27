"""Optional title-only search when a controlled label exists, otherwise return candidates for review."""
from search import search,units
import re
def lookup(text):
 candidates=[v for v in units.values() if re.sub(r'\s','',v) in re.sub(r'\s','',text)]
 if len(candidates)==2:
  top=search(' '.join(candidates))
  if {units[k]for k in top}==set(candidates)and {k[0]for k in top}=={'E','O'}:return top,True
 return search(text,5),False
if __name__=='__main__':
 import csv
 from pathlib import Path
 root=Path(__file__).resolve().parent
 with open(root/'retrieval.csv',encoding='utf-8-sig')as f:rs=list(csv.DictReader(f))
 with open(root/'routed.csv','w',encoding='utf-8-sig',newline='')as f:
  w=csv.writer(f);w.writerow(['id','mode','results','adopt','hit'])
  for r in rs:
   g,ok=lookup(r['query'])
   w.writerow([r['id'],r['mode'],','.join(g),int(ok),int(set(r['want'].split(','))<=set(g[:2]))])
