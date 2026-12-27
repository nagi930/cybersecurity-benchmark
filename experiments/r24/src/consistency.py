from grade import *
def check(x):
 y=parse(x['output'])
 if not y:return ['format']
 q=Q[x['id']];a,b,c,lo,hi,d,scope,first,fb,u=y
 if int(lo)>int(hi):return ['range']
 goal=q['K']+int('K 초과' in q['question'])
 right='D'if int(hi)<goal else 'M' if int(lo)>=goal else 'H'
 return (['decision']if d!=right else [])+(['uncertainty']if ('U'in [a,b,c])!=(u=='Y')else[])+(['priority']if first not in scope else[])+(['empty']if d=='D'and scope!='-'else [])
def calc(rs):
 out=[]
 for x in rs:
  why=check(x)
  out.append(dict(run=x['run'],id=x['id'],trial=x['trial'],position=x['position'],model=x['model'],version=x['version'],flags=','.join(why),miss=10-x['points'],correct_decision=x['decision'],target=x['target'],predicted=x['prediction'],bounds_correct=x['low']*x['high']))
 return out
if __name__=='__main__':
 result=calc(score_blocks());write('14/consistency.csv',result)
 print(collections.Counter((x['target'],x['predicted'])for x in result))
 print(collections.Counter((bool(x['flags']),x['miss']>0)for x in result))
