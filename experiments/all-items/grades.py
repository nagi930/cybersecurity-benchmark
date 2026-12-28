"""Preserve the blind judgements and enforce the published score lattice before joining."""
from collect import *
from cyberbench.judge import validate_grade

def parse(markfile,n):
 case_keys=packs(n);seen=set()
 for line in markfile.read_text().splitlines():
  if not line.strip():continue
  seq,tag,digits,critical,note=line.strip().split(maxsplit=4)
  assert tag in list('ABCD') and re.fullmatch('[0-9]{2}',seq) and 1<=int(seq)<=len(case_keys),line
  k=case_keys[int(seq)-1]
  arm=blind(k,n>=30)['ABCD'.index(tag)]
  assert (k,arm)not in seen, ('duplicate',seq,tag)
  seen.add((k,arm))
  a=rubrics[k]
  assert len(digits)==len(a['criteria'])and digits.isdigit()and note.strip(),line
  scores=list(map(int,digits))
  ce=[]if critical=='-'else ['CE'+c for c in critical.split(',')]
  if (arm,k)in hard_parts:
   p=hard_parts[arm,k]
   assert scores[0]==p[0]and scores[3]==p[3]and p[1]<=scores[1]<=p[1]+2,(seq,tag,p,digits)
  result={'criteria':[dict(criterion_id=c['criterion_id'],score=v,reason=note)for c,v in zip(a['criteria'],scores)],'critical_errors':ce}
  try:check=validate_grade(result,a)
  except ValueError as e:raise ValueError((markfile.name,seq,tag,digits,str(e)))from e
  yield dict(item_id=k,arm=arm,blind_batch=f'{n:02}',blind_key=seq+tag,score=check['score'],criteria=scores,ce=ce,note=note)
 assert len(seen)==4*len(case_keys),('missing',sorted(set(itertools.product(case_keys,arms))-seen))

def collate(path):
 rows=[g for n in range(30)for g in parse(path/f'{n:02}',n)]
 assert len(rows)==len(set((g['item_id'],g['arm']) for g in rows))==4000
 save(here/'grades.jsonl',rows)

def audit():
 reports=all_reports();raw=validate(reports);graded=read(here/'grades.jsonl')
 from tempfile import TemporaryDirectory
 with TemporaryDirectory()as tmp:
  for n in range(30):
   batch=[r for r in graded if r['blind_batch']==f'{n:02}']
   text=''.join(f"{r['blind_key'][:2]} {r['blind_key'][2]} {''.join(map(str,r['criteria']))} {','.join(x[2:] for x in r['ce'])or '-'} {r['note']}\n"for r in batch)
   p=Path(tmp)/str(n);p.write_text(text)
   assert list(parse(p,n))==batch
 assert len(graded)==len(raw)==4000
 assert set((r['arm'],r['item_id'])for r in graded)==set(raw)
 print('Validated all 4,000 aligned answers, grade vectors, CE IDs and blind assignments.')
if __name__=='__main__':
 if len(sys.argv)==2:collate(Path(sys.argv[1]))
 audit()
