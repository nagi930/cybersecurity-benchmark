"""Offline integrity and evidence replay. Run with Python 3.11+, assertions enabled."""
from pathlib import Path
import gzip
import hashlib
from collections import Counter
import json
import re
from audit import replay_inc, replay_dx

if not __debug__:
    raise RuntimeError('Run without -O.')
base=Path(__file__).resolve().parent
def records(name):
    with (base / name).open(encoding='utf-8') as file:
        return [json.loads(line)for line in file]

def check_http(r):
    s=r['scenario'].splitlines()[1]
    z=json.loads(r['reference_answer'])
    header,body=s[s.index('POST /'):].split(r'\r\n\r\n',1)
    h=header.split(r'\r\n')
    assert h[0].split()[:2]==[z['method'],z['path']]
    fields=[l.split(': ',1)for l in h[1:]]
    assert [v for k,v in fields if k.lower()=='x-region']==z['regions']
    assert dict(fields)['Host']==z['host'] and dict(fields)['X-Request-ID']==z['request_id']
    obj=json.JSONDecoder().raw_decode(body.replace(r'\"','"'))[0]
    field,val=r['scope'].split(' / ')[1].split('=')
    def find(d,path=''):
        if isinstance(d,list):
            for i,v in enumerate(d):
                yield from find(v,path+'['+str(i)+']')
        elif isinstance(d,dict):
            for k,v in d.items():
                p=path+'.'+k if path else k
                if k==field and v==val:
                    yield p
                yield from find(v,p)
    assert list(find(obj))==z['matches']
    status=re.search(r'(?:response_code="|HTTP/1\.1 )(\d{3})',s)
    assert (int(status[1])if status else None)==z['status']
    assert z['assessment'] and z['next_check']

page=(base/'EL5-Desk.html').read_text(encoding='utf-8')
v=json.loads(page.split('<script id="payload" type="application/json">',1)[1].split('</script>',1)[0])
rows=sorted(v['rows'],key=lambda x:x['sequence'])
prompts=records('EL5-Desk.jsonl')
keys=records('EL5-Knowledge.jsonl')
assert len(rows)==len(prompts)==len(keys)==299
assert len({r['item_id']for r in rows})==len({r['sequence']for r in rows})==299
assert len({re.sub('[0-9A-Z-]+','_',r['question'])for r in rows})==299
assert len({r['messages'][1]['content']for r in rows})==299
assert Counter(r['actor']for r in rows)=={'담당자 문의':179,'에이전트 작업':120}
assert Counter(r['kind']for r in rows)=={'DX':120,'INC':100,'OPS':30,'CASE':46,'RAW':3}
tally=Counter()
nodes=set()
used=set()
src=set()
for r,p,z in zip(rows,prompts,keys,strict=True):
    item=r['item_id']
    assert p=={'item_id':item,'messages':r['messages']}
    system,user=p['messages']
    assert [system['role'],user['role']]==['system','user']
    assert all(set(m)=={'role','content'}for m in p['messages'])
    assert hashlib.sha256(system['content'].encode()).hexdigest()=='72fa76a890d606d9567902a5cc92f24a4521b67dfdd343003d76a91091e6fba2'
    msg=[r['output_spec'],'','[작업]'if r['actor']=='에이전트 작업' else '[문의]',r['question']]
    if r['scope']:msg.append('대상 / '+r['scope'])
    if r['extra']:msg.append(r['extra'])
    msg.extend(['','[자료]',r['scenario']])
    assert '\n'.join(msg)==user['content']
    assert user['content'].startswith('[답변 형식]') and '[규칙]' in r['output_spec']
    assert r['reference_answer'] not in user['content']
    assert r['reference_answer'] and not set(r).intersection(['score','scores','sol','luna','answers'])
    for k in ['item_id','knowledge','reference_answer','criteria']:assert r[k]==z[k]
    g=r['knowledge']
    assert list(g)==['L1','L2','L3','L4']
    a,b,c,d=g.values()
    assert [x['id']for x in g.values()]==[item+'-'+l for l in g]
    nodes.update(x['id']for x in g.values())
    assert b['basis']==[a['id']] and c['basis']==[b['id']] and c['inputs']==[a['id'],b['id']]
    assert d['basis']==[a['id'],b['id'],c['id']] and d['decisions']==[c['decision_key']]
    assert d['task']==r['question'] and d['mode'] and d['scope'] and d['output']
    assert all([a['observations'],b['principle'],c['rule'],c['counterexample'],c['conclusion'],c['recheck'],d['action'],d['completion'],d['restrictions']])
    ss=r['scenario'].splitlines()
    assert a['scenario_lines'] and all(1<=n<=len(ss) and ss[n-1].strip()for n in a['scenario_lines'])
    assert [t['level']for t in r['criteria']]==list(g)
    assert [t['points']for t in r['criteria']]==[2,2,3,3]
    assert all(t['anchor'] and t['description']and t['scenario_lines']==a['scenario_lines']for t in r['criteria'])
    assert a['evidence_ids']==r['references']==[s['evidence_id']for s in z['references']]
    assert set(a['source_ids'])=={s['source_id'] for s in z['references']}
    assert a['source_ids']
    for rec in z['references']:
        e=v['ev'][rec['evidence_id']]
        s=v['sources'][rec['source_id']]
        assert all(e[k]==rec[k]for k in ['source_id','statement','context','locator'])
        assert rec['statement']and rec['locator'] and s['title']==rec['title']and s['url']==rec['url'] and s['url'].startswith('https://')
        used.add(rec['evidence_id']);src.add(rec['source_id'])
    if r['kind']in ('INC','DX'):
        by_id=dict((replay_inc if r['kind']=='INC' else replay_dx)(r))
        assert len(by_id)==len(c['checks'])and by_id==a['record_lines']
        assert all(set(num)<=set(a['scenario_lines'])for num in by_id.values())
        tally[r['kind']]+=len(by_id)
    if r['kind']=='RAW':check_http(r)
assert len(nodes)==1196 and tally=={'INC':362,'DX':320}
assert used==set(v['ev']) and src==set(v['sources'])
print(len(rows),'prompts and answer keys;',len(nodes),'linked nodes;',len(used),'evidence IDs;',len(src),'source IDs')
print('Replayed',dict(tally),'and parsed 3 raw HTTP records.')
parent=base.parent/'benchmark.jsonl.gz'
if parent.is_file():
    with gzip.open(parent,'rt',encoding='utf-8')as f:
        old={j['item_id']:j for j in map(json.loads,f)if j['level']=='EL5'}
    assert set(old)=={r['item_id']for r in rows}
    for r in rows:
        before=old[r['item_id']]
        assert all(before[k]==r[k]for k in ('area','sequence'))
        original=before['scenario'].splitlines()
        now=r['scenario'].splitlines()
        if r['kind']=='INC':assert now[3:len(original)]==original[3:]
        if r['kind']=='DX':
            assert all(l in now for l in original if l.startswith(('scope=','{"scope"')))
            for row in r['knowledge']['L3']['checks']:
                assert before['reconcile']['observed'][row['id']]==row['observed']
        if r['kind']=='RAW':assert now[1]==original[1]
    print('Original IDs, area, order and incident, reconciliation and raw input checked.')

