"""Generate joinable, UTF-8 lookup tables; model input stays in questions.jsonl."""
from pathlib import Path
from urllib.parse import urlsplit
from collections import Counter,defaultdict
import json,csv
root=Path(__file__).resolve().parents[1];data=root/'dataset/pilot'
def read(p):return [json.loads(l) for l in p.read_text().splitlines()]
def write(path,headers,entries):
 with path.open('w',encoding='utf-8-sig',newline='')as f:
  out=csv.writer(f,lineterminator='\n');out.writerow(headers);out.writerows(entries)
def build():
 qs=read(data/'questions.jsonl')
 hard=set(json.loads((data/'hard_items.json').read_text()))
 topics={e['topic_id']:e['title']for e in json.loads((root/'blueprint/taxonomy.json').read_text())}
 skills={x['competency_id']:x['title']for f in (root/'blueprint/competencies').glob('*.jsonl') for x in read(f) if x['topic_id'][0]!='J'}
 sources={x['source_id']:x for x in read(data/'sources.jsonl')}
 ev={x['evidence_id']:x for x in read(data/'evidence.jsonl') if x['kind']=='direct_source'}
 kinds={x['item_id']:x['verdict']for x in read(data/'item_design.jsonl')}
 ids={t['item_id']:sorted({k for c in t['claims'] for k in c['evidence_ids'] if k in ev}) for t in read(data/'derivations.jsonl')}
 groups=dict(COM='공통 보안',WAF='웹 보안과 WAF',EDR='Windows와 EDR',XPL='Linux와 macOS',XDM='시스템 간 교차 분석',REL='분석 신뢰성')
 old=Counter(x['competency_id']for x in qs[:566]);new=Counter(x['competency_id']for x in qs[566:])
 all_rows=[];members=defaultdict(list);by_source=defaultdict(set);sources_by_skill=defaultdict(set)
 for n,q in enumerate(qs):
  k=q['item_id'];c=q['competency_id'];t=c.split('-')[0]
  s=sorted({ev[e]['source_id']for e in ids[k]});assert s
  members[c].append(k)
  for u in s:by_source[u].add(k)
  sources_by_skill[c].update(s)
  all_rows.append([k,groups[k[:3]],t,topics[t],c,skills[c],q['level'],kinds[k],q['item_family_id'],'고난도'if k in hard else '일반', '신규' if n>=566 else '기존',len(q['scenario'].splitlines()),' '.join(ids[k]),' '.join(s),q['question'].replace('\n',' ')])
 write(data/'index.csv','문항 영역 주제ID 주제 역량ID 세부역량 수준 판정 문항군 시험군 구분 시나리오행 근거ID 출처ID 질문'.split(),all_rows)
 inventory=[]
 for c in sorted(skills):
  family=c.split('-')[0];cases=members[c];tot=len(cases)
  inventory.append([c,topics[family],skills[c],old[c],new[c],tot,len(set(cases)&hard),len(sources_by_skill[c]),'추가 사례 필요' if tot<2 else '복수 사례',' '.join(cases)])
 write(data/'coverage.csv','역량ID 주제 세부역량 기존 신규 합계 고난도 출처수 현황 문항ID'.split(),inventory)
 write(data/'source_index.csv','출처ID 문서명 도메인 URL 버전 확인일 권리검토 답안연결수 문항ID'.split(),
       ([k,v['title'],urlsplit(v['url']).hostname,v['url'],v['version'],v['accessed_on'],v['rights_status'],len(by_source[k]),' '.join(sorted(by_source[k]))]for k,v in sorted(sources.items())))
 for subset in [qs[566:],qs]:
  links=set(i for x in subset for i in ids[x['item_id']]);src={ev[i]['source_id'] for i in links}
  print(len(subset),'items',len(links),'references',len(src),'source IDs',len({sources[i]['url']for i in src}),'URLs',len({urlsplit(sources[i]['url']).hostname for i in src}),'hosts')
 print(len(skills),'skills',len(new),'with additions',sum(old[c]==1<old[c]+new[c]for c in skills),'expanded')
if __name__=='__main__':build()
