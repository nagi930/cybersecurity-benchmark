from grade import *
def calc(stage):
 ids=load('18/ids.json')
 scores=[];ss=[]
 for label in ('ABCDEF' if stage=='18'else'GHIJ'):
  for m,model in [('s','Sol'),('l','Luna')]:
   path=P/stage/'raw'/(label+m)
   d=readblock(path,ids)
   assert set(d)==set(ids)
   g=[row(i,d[i],condition=label,model=model)for i in ids]
   scores+=g;ss.append(dict(condition=label,model=model,**summary(g)))
 write(stage+'/detail.csv',scores)
 write(stage+'/comparison.csv',ss)
 print([(x['condition'],x['model'],x['total'],x['decision'])for x in ss])
if __name__=='__main__':calc(sys.argv[1])
