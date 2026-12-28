"""Freeze inputs from the pinned Knowledge release. No lessons, labels or model outputs are read."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(p):return [json.loads(l)for l in p.read_text(encoding='utf-8').splitlines()]
def encode(records):
    return ''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n'for r in records)
def render(r,bank,system):
    target=r['target_id']
    basis=r['basis_ids']
    n=int(r['level'][1:])
    assert target not in basis and len(set(basis))==n-1
    assert bank[target]['level']==r['level'] and bank[target]['basis']==basis
    assert [bank[k]['level']for k in basis]==['L1','L2','L3'][:n-1]
    assert all(bank[k]['topic']==bank[target]['topic']for k in basis)
    assert all(bank[k]['basis']==basis[:i]for i,k in enumerate(basis))
    parts=['[답변 형식]',r['format'],'[규칙]',r['rule'],'',r['label'],r['question']]
    if r.get('scope'):parts.append('대상 / '+r['scope'])
    if r.get('extra'):parts.append(r['extra'])
    if basis:
        parts.extend(['','[참고 자료]']+['- '+bank[k]['text']for k in basis])
    if r.get('scenario'):parts.extend(['','[업무 자료]',r['scenario']])
    return dict(item_id=r['item_id'],messages=[dict(role='system',content=system),dict(role='user',content='\n'.join(parts))])
def build(soc,check=False):
    lock=json.loads((ROOT/'knowledge.lock.json').read_text(encoding='utf-8'))
    for file,digest in lock['files'].items():
        if sha((soc/file).read_bytes())!=digest:
            raise SystemExit('Knowledge version mismatch: '+file)
    nodes=rows(soc/'knowledge.jsonl')
    bank={r['knowledge_id']:r for r in nodes}
    assert len(bank)==len(nodes)
    source=json.loads((soc/'registry.json').read_text(encoding='utf-8'))
    specs=rows(ROOT/'items.jsonl')
    used={r['target_id']for r in specs}
    assert used==set(bank)
    refids={key for n in nodes for key in n['ref_ids']}
    for ref in refids:assert source['references'][ref]['source_id'] in source['sources']
    system=(ROOT/'system.txt').read_text(encoding='utf-8').strip()
    outputs=[render(r,bank,system)for r in specs]
    payload=encode(outputs)
    path=ROOT/'messages.jsonl'
    if check:
        assert payload==path.read_text(encoding='utf-8')
    else:
        path.write_text(payload,encoding='utf-8')
    print('Reconstructed',len(outputs),'messages using only lower levels.')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run with assertions enabled')
    build(Path(sys.argv[1]),'--check'in sys.argv)

