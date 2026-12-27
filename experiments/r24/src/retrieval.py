from common import *
from grade import Q,KEY
sys.path.insert(0,str(P/'17'))
from search import search,show,cards
def names(x):return x['question'].split('산정 | ')[1].split('. 세 값은')[0]
def short(x):
 s=x['question']
 return s.split('. 세 값은')[0]+'. 세 값은 '+s.split('. 세 값은 ')[1].split('.')[0]+'. A('+s.split(' A(')[1].split(' 적용 조건은')[0]
def bench():
 out=[]
 for x in Q.values():
  expected=['E'+str(x['k']),'O'+str(x['j'])]
  for mode,query in [('규정명',names(x)),('기록 포함',short(x)),('이름 제거',short(x).replace(names(x),''))]:
   g=search(query,5);m=len(set(g[:2])&set(expected))
   out.append(dict(id=x['id'],mode=mode,query=query,want=','.join(expected),found=','.join(g),hits=m,miss=2-m,all=int(m==2),both5=int(set(expected)<=set(g))))
 write('17/retrieval.csv',out)
 for k,g in group(out,'mode').items():
  print(k,sum(x['hits']for x in g),sum(x['all']for x in g),sum(x['both5']for x in g))
if __name__=='__main__':bench()
