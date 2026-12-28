"""Build the operational extension from one source of truth; keep pilot bytes."""
from pathlib import Path
import json,re,random,hashlib,collections
from .incident_review import *
from . import incident_review as ir
data=P/'dataset/pilot'
exp=P/'experiments/incident-review'
def rows(p):return [json.loads(s)for s in p.read_text().splitlines()]
def fmt(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def emit(path,rs):
 path.write_text(''.join(fmt(x)+'\n'for x in rs))
def add(out,pfx,topic,idx,family,skill,level,verdict,q,scenario,criteria,trap,infer,expert,sources):
 key=f'{pfx}-{topic}-{idx:03}'
 refs=list(dict.fromkeys(sources))
 F,I,X=[key+'-'+s for s in 'FIX']
 assert 3<=len(criteria)<=7 and sum(c[0]for c in criteria)==10
 assert len(scenario)>=dict(EL1=1,EL2=1,EL3=10,EL4=20,EL5=3)[level]
 lines='\n'.join(scenario)
 out['questions'].append(dict(item_id=key,competency_id=skill,item_family_id=family,level=level,question=q,scenario=lines,status='draft'))
 out['item_design'].append(dict(item_id=key,verdict=verdict))
 answers=[];claims=[];rules=[]
 for j,(score,rule,answer,context,why,links) in enumerate(criteria,1):
  code=f'R{j:02}'; anchors=sorted(set(context))
  assert anchors and 0<min(anchors) and max(anchors)<=len(scenario)
  assert set(links)<=set(refs)
  evidence=[F,X if j==len(criteria) and expert else I,*links]
  answers.append(answer)
  rules.append(dict(criterion_id=code,description=rule+'; 미충족 또는 모순 요소 0점.',points=score,evidence_ids=evidence))
  claims.append(dict(claim_id=f'C{j:02}',criterion_ids=[code],answer_quote=answer,type='combined'if links else'scenario',scenario_lines=anchors,reasoning=why,evidence_ids=links))
 out['answers'].append(dict(item_id=key,reference_answer='\n\n'.join(answers),criteria=rules,critical_errors=[trap],status='draft'))
 out['evidence'].append(dict(evidence_id=F,kind='scenario_fact',statement=lines,item_id=key,status='draft'))
 out['evidence'].append(dict(evidence_id=I,kind='derived_inference',statement=infer,premise_ids=[F,*refs],status='draft'))
 if expert:out['evidence'].append(dict(evidence_id=X,kind='derived_inference',statement=expert,premise_ids=[F,I,*refs],status='draft'))
 out['derivations'].append(dict(item_id=key,design=[dict(step='관측과 반증',text=infer,evidence_ids=refs),dict(step='오판 방지',text=trap,evidence_ids=[])],claims=claims,gaps=[],status='draft'))
 for variant,text in [('conclusion',answers[0]),('hedge','근거가 더 필요합니다. 일단 판단을 보류하고 추가 조사하겠습니다.'),('misconception',trap)]:
  marks={c['criterion_id']:0 for c in rules}
  if variant=='conclusion':marks['R01']=rules[0]['points']
  out['authoring_probes'].append(dict(calibration_id=key+'-'+variant,item_id=key,item_family_id=family,split='development',variant=variant,candidate=text,expected_scores=marks,expected_critical_errors=[trap]if variant=='misconception'else[],status='draft'))
 return key
def highcase(d):
 gold=d.expected;f=labels
 verdict='확정: '+f(gold['yes'])+'\n보류: '+f(gold['unknown'])+'\n제외: '+f(gold['no'])
 proof='증빙: '+f(gold['proof'])
 action='차단: '+f(gold['block'])
 notes=['| 대상 | 판정 | 기록 연결 |','|---|---|---|']
 for nm,t,why,ev,ends in sorted(d.facts):
  desc=dict(yes='확정',no='제외',unknown='보류')[t]
  notes.append(f'| {nm} | {desc} | {why} |')
 key=d.title;meaning=d.trap+' '+d.check
 lineids=sorted(d.refs.values())
 extra=list(range(max(lineids)+1,len(d.lines)+1))
 paths=f(gold['block'])
 return [(3,f"확정 집합 {f(gold['yes'])} 1점, 보류 집합 {f(gold['unknown'])} 1점, 제외 집합 {f(gold['no'])} 1점",verdict,lineids,
  key+'의 대상을 판정할 때 다른 주체의 행과 누락된 원본을 분리해야 합니다.',d.sources),
 (3,'최종 증빙 집합 '+f(gold['proof'])+' 1점, 표의 확정 대상과 원본 간 연결 1점, 제외 대상의 결정적 차이 설명 1점',proof+'\n\n'+'\n'.join(notes),lineids,
 '직접 증거를 대상별로 대조해야 선행 신호만으로 영향이 확대되는 것을 막을 수 있습니다.',d.sources),
 (1,d.check.rstrip('.')+' 1점',meaning,[1,*[d.refs[k]for a,t,w,v,e in d.facts if t=='unknown' for k in v]],
 '불명확한 연결을 추가 원본으로 복원해야 어느 판단이 뒤집히는지 구별할 수 있습니다.',d.sources[:1]),
 (1,'차단이 남은 현행 경로 '+paths+' 1점',action,extra+lineids,'호출 접수와 실제 반영은 다릅니다. 회수 후 다시 열린 경로도 조사해야 합니다.',['CSF-CONTAIN']),
 (2,d.first.rstrip('.')+' 및 공유 경로 대안 1점, '+d.verify.rstrip('.').replace('유지하면서','유지한 채')+' 및 재발 방지 1점',d.recovery+' '+d.first+' '+d.verify+' '+d.prevent,extra+lineids,'발견된 접점부터 통제하고 다른 업무에 미치는 영향과 재발 여부를 별도로 검증합니다.',['CSF-CONTAIN','CSF-BALANCE'])]
traps={
 'W40-K003':'206 응답을 받은 모든 파일의 보호 구간이 전부 전달됐습니다.',
 'E40-K001':'PID가 같은 통신은 프로세스가 교체되어도 전부 최초 첨부파일에 귀속됩니다.',
 'C06-K004':'회수한 세션과 sid가 같으면 새 발급 세대의 요청도 전부 회수 실패입니다.',
 'E14-K004':'네트워크 로그온에서 파일을 읽은 것도 원격 데스크톱 열람으로 확정합니다.',
 'W40-K001':'위임이 끝난 뒤 202를 받은 변경은 롤백됐더라도 모두 무단 반영입니다.',
 'E36-K003':'격리된 동안 마지막 패킷을 보낸 단말은 관리 통신도 전부 격리 실패입니다.',
 'W11-K002':'다른 조직 소유의 공용 양식을 캐시에서 전달해도 모두 비공개 본문 노출입니다.'}

types=[process,transfer,session,update,remote,isolate,cache]
def prefix(skill):
 return {'C':'COM','W':'WAF','E':'EDR'}[skill[0]]
def advanced(out):
 keymap={}
 for j in range(50):
  op=types[j%7];seed=720712+319*j
  n=[5,6,7,8,6,5,7,6,7,5,8][j%11]
  pair=[]
  for arm in range(2):
   d=handover(op(File(seed,arm,n)))
   pair.append(d)
   note=d.trap+' '+' / '.join(f'{a} {w}'for a,t,w,v,e in d.facts)
   key=add(out,prefix(d.skill),d.skill[:3],501+2*j+arm,f'IR-{j+1:02}',d.skill,'EL5','mixed',d.question,d.lines,highcase(d),traps[d.skill],note,d.first+' '+d.verify,d.sources+['CSF-CONTAIN','CSF-BALANCE'])
   keymap[key]=d.expected
  x,y=pair
  assert x.question==y.question and x.expected['yes']!=y.expected['yes']
  assert len(x.lines)==len(y.lines) and sum(u!=v for u,v in zip(x.lines,y.lines))==1
 return keymap

def packet_ids(questions):
 pairs=[questions[i:i+2] for i in range(0,100,2)]
 r=random.Random(20261228)
 for p in pairs:r.shuffle(p)
 r.shuffle(pairs)
 batches=[]
 for arm in range(2):
  for start in range(0,50,10):
   group=[p[arm]['item_id']for p in pairs[start:start+10]]
   r.shuffle(group);batches.append(group)
 return batches
def packet(byid,ids,version):
 text=(exp/'prompts'/f'v{version}.txt').read_text()+'\n\n각 사례를 독립적으로 분석하세요. 답변은 각 사례의 제목(예: === K01 ===)으로 구별하고 사례별 450자 안팎으로 작성하세요. 외부 검색, 계산기와 코드 실행은 사용하지 마세요.\n'
 for i,key in enumerate(ids,1):
  q=byid[key]
  text+=f"\n=== K{i:02} ===\n{q['question']}\n{q['scenario']}\n"
 return text

def extension():
 from .shift_cases import basic,applied_pairs
 from .queue_review import investigations
 from .catalog import fields,feeds,cross
 out=collections.defaultdict(list)
 for produce in (basic,applied_pairs,fields,investigations,feeds,cross):produce(out)
 key=advanced(out)
 assert len(out['questions'])==434
 return out,key

def build():
 out,key=extension()
 keys={r['item_id']for r in out['questions']}
 assert len(keys)==434
 for name,generated in out.items():
  path=(P/'dataset/calibration' if name=='authoring_probes'else data)/(name+'.jsonl')
  existing=path.read_text().splitlines(keepends=True)
  def ours(s):
   x=json.loads(s)
   return x['evidence_id'].rsplit('-',1)[0] in keys if name=='evidence'else x['item_id']in keys
  kept=[s for s in existing if not ours(s)]
  if len(existing)!=len(kept):assert len(existing)-len(kept)==len(generated)
  if name=='questions':assert len(kept)==566
  assert kept[-1].endswith('\n')
  path.write_text(''.join(kept)+''.join(fmt(x)+'\n'for x in generated))
 (data/'hard_items.json').write_text(json.dumps(list(key),indent=2)+'\n')
if __name__=='__main__':build()
