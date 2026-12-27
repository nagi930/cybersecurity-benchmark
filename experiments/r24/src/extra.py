from common import *
folder=P/'14/extra'
samples=[s.split('|')for s in (folder/'probes.txt').read_text().splitlines()]
ids=['as','al','bs','bl']
rng=random.Random(29139)
labels=[]
for i in range(4):
 order=ids[:];rng.shuffle(order)
 labels.append(order)
def packet(j,tag):
 return (folder/'raw'/tag).read_text().split('===')[j].strip()
def show(i):
 print(samples[i][3:])
 for j,k in enumerate(labels[i]):
  s=packet(i,k)
  print(i,j,' '.join(t for t in s.splitlines()if not t.startswith('##')))
if __name__=='__main__':
 if len(sys.argv)>1:
  for n in sys.argv[1:]:show(int(n))
 else:
  out=[]
  for ln in (folder/'audit.txt').read_text().splitlines():
   if not ln.strip():continue
   i,j,d,*note=ln.split();i=int(i);j=int(j);tag=labels[i][j];s=packet(i,tag)
   assert len(d)==8 and all(t in '01'for t in d)
   out.append(dict(id=samples[i][0],model='Sol'if tag[-1]=='s'else'Luna',version='3.1'if tag[0]=='a'else'3.2',alias=j,earned=d,points=d.count('1'),note=' '.join(note),chars=len(s),format=int(re.findall('^## (.+)',s,re.M)==['결론','판단 근거','판단의 한계','후속 조치'])))
  assert len(out)==len({(r['id'],r['alias'])for r in out})==16
  write('14/extra/grades.csv',out)
