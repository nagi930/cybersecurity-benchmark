from retrieval import *
import shlex
def compare():
 out=[]
 for lab in 'FGHIJ':
  stage='18' if lab=='F' else '19'
  for m in 'sl':
   args=[];found=set()
   if lab in 'FJ':
    cmds=(P/stage/(lab+m+'-query.txt')).read_text().splitlines()
    for cmd in cmds:
     terms=shlex.split(cmd)
     args.extend(t for t in terms if re.search('[가-힣]',t))
    found=set(key for t in args for key in search(t))
   ref={a.split()[0]:a.split()[1:]for a in (P/'18/raw'/('A'+m)).read_text().splitlines()}
   for a in (P/stage/'raw'/(lab+m)).read_text().splitlines():
    i,*values=a.split()
    q=Q[i]
    want={'E'+str(q['k']),'O'+str(q['j'])}
    out.append(dict(condition=lab,model='Sol'if m=='s'else 'Luna',id=i,change=int(ref[i]!=values),decision_change=int(values[3]!=ref[i][3]),available_in_search=int(want<=found)if args else ''))
 write('19/context.csv',out)
 for k,g in group(out,'condition').items():print(k,sum(x['change']for x in g),sum(x['decision_change']for x in g),sum(x['available_in_search']or 0 for x in g))
if __name__=='__main__':compare()
