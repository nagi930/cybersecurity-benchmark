"""Check the level contract, model messages and answer isolation with or without the sibling repos."""
from pathlib import Path
from collections import Counter
import hashlib,json,sys,copy
import build
R=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def web(soc):
    bank={n['knowledge_id']:n for n in build.rows(soc/'knowledge.jsonl')}
    areas=dict(COM='공통 보안',EDR='EDR',WAF='WAF',IAM='계정과 권한',MAIL='메일',CLOUD='클라우드',NET='네트워크',OPS='관제 운영',XDM='교차 분석',XPL='실행 분석')
    obj=dict(nodes=bank,areas=areas,release=load(R/'knowledge.lock.json')['release'],
             registry=load(soc/'registry.json'),rows=build.rows(R/'items.jsonl'),
             inputs={x['item_id']:x['messages']for x in build.rows(R/'messages.jsonl')},
             answers={x['item_id']:x for x in build.rows(R/'answers.jsonl')})
    encoded=json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
    return (R/'template.html').read_text(encoding='utf-8').replace('__PAYLOAD__',encoded)
def verify(soc=None,training=None,write=False):
    page=R/'SOC-Levels.html'
    lock=load(R/'knowledge.lock.json')
    if soc is not None:
        build.build(soc,True)
        expected=web(soc)
        if write:page.write_text(expected,encoding='utf-8')
        assert page.read_text(encoding='utf-8')==expected
    view=json.loads(page.read_text(encoding='utf-8').split('id="data" type="application/json">',1)[1].split('</script>',1)[0])
    assert view['release']==lock['release']
    bank=view['nodes']
    assert build.sha(build.encode(bank.values()).encode())==lock['files']['knowledge.jsonl']
    assert build.sha((json.dumps(view['registry'],ensure_ascii=False,indent=2)+'\n').encode())==lock['files']['registry.json']
    specs=build.rows(R/'items.jsonl');answers=build.rows(R/'answers.jsonl');inputs=build.rows(R/'messages.jsonl')
    system=(R/'system.txt').read_text(encoding='utf-8').strip()
    assert len(bank)==504 and len(set(s['target_id']for s in specs))==504
    assert specs==view['rows'] and len(specs)==len(inputs)==len(answers)==850
    assert Counter(s['level']for s in specs)=={'L1':126,'L2':126,'L3':299,'L4':299}
    assert len({s['item_id']for s in specs})==len({s['question']for s in specs})==850
    assert len(set(x['messages'][1]['content']for x in inputs))==850
    assert len(set(x['family_id']for x in specs))==126
    pairs={}
    for s,key,p in zip(specs,answers,inputs,strict=True):
        uid=s['item_id'];target=bank[s['target_id']]
        assert uid==key['item_id']==p['item_id'] and s['target_id']==key['target_id']
        assert view['answers'][uid]==key and view['inputs'][uid]==p['messages']
        assert p==build.render(s,bank,system)
        assert all(set(m)=={'role','content'}for m in p['messages'])
        msg=p['messages'][1]['content']
        assert ('[참고 자료]'in msg)==bool(s['basis_ids'])
        assert key['reference_answer'] not in msg and target['text'] not in msg,(uid,'leak')
        assert target['knowledge_id']not in msg and '[채점 기준]' not in msg
        assert all(bank[k]['text']in msg for k in s['basis_ids'])
        assert sum(t['points']for t in key['criteria'])==10 and all(t['anchor'] for t in key['criteria'])
        first=bank[s['basis_ids'][0]]if s['basis_ids']else target
        assert first['level']=='L1'and key['ref_ids']==first['ref_ids']and key['ref_ids']
        for rid in key['ref_ids']:
            ref=view['registry']['references'][rid]
            assert ref['locator'] and view['registry']['sources'][ref['source_id']]['url'].startswith('https://')
        if s['case_id']:
            assert s['level']in ('L3','L4') and s['scenario']
            pairs.setdefault(s['case_id'],{})[s['level']]=s['family_id']
        else:assert s['level'] in ('L1','L2')
    assert len(pairs)==299 and all(p['L3']==p['L4']for p in pairs.values())
    # Negative tests. An omitted layer, reversed order or target on the input side must fail.
    ex=next(s for s in specs if s['level']=='L4')
    ids=ex['basis_ids']
    for bad in (ids[1:],ids[::-1],ids+[ex['target_id']],[ids[0],ids[0],ids[2]],['unknown']+ids[1:]):
        try:build.render({**ex,'basis_ids':bad},bank,system)
        except (AssertionError,KeyError):continue
        raise ValueError('Invalid basis accepted')
    print('850 clean messages, 299 paired cases, 504 nodes. Five invalid bindings rejected.')
    if training:
        assert load(training/'knowledge.lock.json')==lock
        samples=build.rows(training/'messages.jsonl')
        links=build.rows(training/'provenance.jsonl')
        assert len(links)==len(samples)
        norm=lambda t:''.join(t.lower().split())
        pool={norm(t)for s,k in zip(specs,answers)for t in (s['question'],s['scenario'],k['reference_answer']) if t}
        for sample,link in zip(samples,links,strict=True):
            assert sample['lesson_id']==link['lesson_id']
            assert not any(norm(t['content'])in pool for t in sample['messages'])
            assert set(link['knowledge_ids'])<=bank.keys()
            assert set(link['ref_ids'])<=view['registry']['references'].keys()
        print(len(samples),'learning records checked for exact reuse after case/space normalization')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without -O')
    args=[Path(p)for p in sys.argv[1:]if p!='--write']
    verify(*args,write='--write'in sys.argv)

