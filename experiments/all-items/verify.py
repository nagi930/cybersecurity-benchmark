"""Rebuild the packets in memory and verify the published evaluation without inference."""
import argparse
import csv
import json
from grades import audit
from collect import (here, first, data, read, digest, fmt, prompts, arms, items, packet,
                     packs, all_reports, validate, grade_tasks, reverse, models, versions)

def packet_manifest(responses, check_dir=None):
    with (first/'packets.csv').open(encoding='utf-8-sig') as f:
        prior = {x['packet']:x for x in csv.DictReader(f)}
    result = []
    for n in range(30):
        ids = packs(n)
        assert len(ids)==len(set(ids))==(45 if n<20 else 10)
        assert len({items[k]['item_family_id'] for k in ids})==len(ids)
        blind_input = grade_tasks(ids,responses)
        if check_dir:
            assert (check_dir/'grade'/f'{n:02}').read_text()==blind_input
        record = dict(batch=f'{n:02}', subset='new900' if n<20 else 'prior100',
                      ids=ids, blind_sha256=digest(blind_input), inputs={})
        for a in arms:
            name = a+(f'{n:02}' if n<20 else str(n-20))
            text = packet(ids,a[1])
            if n>=20:
                assert prior[name]['ids'].split()==ids and prior[name]['sha256']==digest(text)
            elif check_dir:
                assert (check_dir/'input'/name[1:]).read_text()==text
            assert not any(k in text for k in ids)
            record['inputs'][a] = dict(packet=name, sha256=digest(text), model=models[a[0]],
                                       version=versions[a[1]], reasoning_effort='high')
        result.append(record)
    return result

def manifest(check_dir=None):
    raw = all_reports()
    tasks = packet_manifest(validate(raw),check_dir)
    lookup = {v['packet']:(b,v) for b in tasks for v in b['inputs'].values()}
    assert len(lookup)==120
    for r in raw:
        b, meta = lookup[r['packet']]
        a = reverse[r['model'],r['version']]
        assert b['inputs'][a]==meta
        i = b['ids'].index(r['item_id'])
        assert r['alias']==f'K{i+1:02}'
    paths = [data/p for p in ['questions.jsonl','answers.jsonl','hard_items.json','index.csv','evidence.jsonl','derivations.jsonl','sources.jsonl']]
    paths.extend([first/'responses.jsonl', first/'packets.csv', *sorted((first/'prompts').glob('*.txt'))])
    paths.extend([here/'guide.txt',here/'grades.jsonl',here/'repeat.jsonl', *(here/f'responses_{a}.jsonl' for a in arms)])
    repeated = []
    responses = validate(raw)
    for n in range(30,34):
        ids = packs(n)
        blind_input = grade_tasks(ids,responses,repeat=True)
        if check_dir:
            assert (check_dir/'grade'/str(n)).read_text()==blind_input
        repeated.append(dict(batch=str(n), ids=ids, blind_sha256=digest(blind_input)))
    root = here.parents[1]
    paths.extend([root/'blueprint/taxonomy.json', *sorted((root/'blueprint/competencies').glob('*.jsonl'))])
    return dict(files={p.relative_to(root).as_posix():digest(p.read_bytes()) for p in paths},
                target_sessions=120, reports=4000, items=1000, batches=tasks, recheck=repeated)

def check():
    audit()
    assert manifest()==json.loads((here/'manifest.json').read_text())
    print('Verified source hashes, 120 target inputs and 30 shuffled grading packets and 4 recheck packets.')

if __name__=='__main__':
    from pathlib import Path
    parser = argparse.ArgumentParser()
    parser.add_argument('--freeze-from',type=Path)
    opts = parser.parse_args()
    if opts.freeze_from:
        result=manifest(opts.freeze_from)
        (here/'manifest.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    check()
