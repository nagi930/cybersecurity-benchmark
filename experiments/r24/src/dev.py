from common import *
observed={x['packet']:x for x in read('12/observations.csv')}
out=[]
for f in sorted((P/'12/raw').iterdir()):
 a,b=f.read_text().split('===')
 def head(s):return re.findall('^## (.*)',s,re.M)==['결론','판단 근거','판단의 한계','후속 조치']
 obs=observed[f.name];v=obs['dev1']
 out.append(dict(model=f.name[1],setup=['v3.1','형식 제거','근거 제거','조치 제거','점검 제거','v3.2'][int(f.name[0])],dev1=v,dev2=obs['dev2'],format_score=int(head(a))+int(head(b)),tokens_not_measured_chars=len(a.strip())+len(b.strip()),reason=obs['reason']))
assert len(out)==12
write('12/development.csv',out)
