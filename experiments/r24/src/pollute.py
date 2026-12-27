from cases import OPS
from retrieval import *
prefix=(P/'18/pack/A').read_text().split('T051 ')[0]
picked=[Q[i]for i in load('18/ids.json')]
for tag in 'GHIJ':
 data=[]
 for x in picked:
  j=x['j'];alt=OPS[(j+1)%8]
  bad=' '.join(alt[1:])
  wrong={'G':'[폐기한 이전 판본] '+OPS[j][0]+' '+bad,'H':'[개별 규정에 반대하는 미승인 메모] '+OPS[j][0]+' '+bad,'I':'[다른 조직의 별도 규칙] '+alt[0]+' '+bad,'J':''}[tag]
  base=short(x) if tag=='J' else x['question']
  data.append(x['id']+' '+base+' '+wrong)
 if tag=='J':
  extra='이 묶음은 세 필드의 이름과 적용 규정명만 제시한다. 판정 전에 python3 -B r24/17/search.py 도구의 인자로 규정 이름을 개별 따옴표 문자열로 입력해 원문을 검색하고, 검색된 현행 규정을 따른다. 여러 이름을 한 번에 조회해도 된다.'
 else:extra=''
 (P/'19/pack'/tag).write_text(prefix+extra+'\n'+'\n'.join(data)+'\n')
