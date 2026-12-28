"""Build D from public question text, labels and presentation instructions only."""
from pathlib import Path
import json
import csv
import hashlib

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
DATA=ROOT/'dataset/pilot'
AB=HERE.parent/'all-items'
def records(path):
    return [json.loads(s) for s in path.read_text().splitlines() if s.strip()]
def save(path, rows):
    path.write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in rows))
def sha(s):
    return hashlib.sha256(s.encode() if isinstance(s,str) else s).hexdigest()

Q={x['item_id']:x for x in records(DATA/'questions.jsonl')}
ORDER=[b['ids'] for b in json.loads((AB/'manifest.json').read_text())['batches']]
TYPES=json.loads((HERE/'types.json').read_text())
SYSTEM=(HERE/'system.txt').read_text().strip()
ENVELOPE='각 사례를 독립적으로 분석하세요. 답변은 각 사례의 제목(예: === K01 ===)으로 구별하고 사례별 450자 안팎으로 작성하세요. 외부 검색, 계산기와 코드 실행은 사용하지 마세요.'

def labels():
    with (HERE/'classification.csv').open(encoding='utf-8-sig') as stream:
        return {x['item_id']:x['type_id'] for x in csv.DictReader(stream)}

def instruction(tag):
    t=TYPES[tag]
    rules=['해당 질문에 명시된 형식과 범위가 우선이다. 요청한 사항만 답하고, 해당하지 않는 항목은 생략한다.', *t['rules']]
    return '[답변 형식]\n'+t['format']+'\n\n[답변 규칙]\n'+'\n'.join(f'{n}. {v}' for n,v in enumerate(rules,1))

def user_input(k,tag):
    q=Q[k]
    return instruction(tag)+'\n\n[질문]\n'+q['question']+'\n\n[분석 자료]\n'+q['scenario']

def messages(k,tag):
    """Single-item API adapter. Recorded runs instead used the batched packet below."""
    return [dict(role='system',content=SYSTEM),dict(role='user',content=user_input(k,tag))]

def packet(batch, assignments):
    return SYSTEM+'\n\n'+ENVELOPE+'\n'+''.join(
        f'\n=== K{i:02} ===\n'+user_input(k,assignments[k])+'\n'
        for i,k in enumerate(ORDER[batch],1))

if __name__=='__main__':
    import sys
    dest=Path(sys.argv[1])
    dest.mkdir(exist_ok=True,parents=True)
    ids=labels()
    for n in range(30):
        (dest/f'{n:02}').write_text(packet(n,ids))
