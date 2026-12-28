"""Verify the standalone Korean EL5 request set without network access."""
import gzip
import json
import re
from collections import Counter
from pathlib import Path

here = Path(__file__).resolve().parent
page = (here / 'EL5-Desk.html').read_text(encoding='utf-8')
payload = page.split('<script id="payload" type="application/json">', 1)[1].split('</script>', 1)[0]
view = json.loads(payload)
rows = sorted(view['rows'], key=lambda row: row['sequence'])
requests = list(map(json.loads, (here / 'EL5-Desk.jsonl').read_text(encoding='utf-8').splitlines()))
assert len(rows) == len(requests) == len({r['item_id'] for r in rows}) == 299
assert Counter(r['actor'] for r in rows) == {'담당자 문의': 179, '에이전트 작업': 120}
assert len({re.sub(r'[0-9A-Z-]+', '_', r['question']) for r in rows}) == 299
assert len({r['messages'][1]['content'] for r in rows}) == 299
for item, req in zip(rows, requests, strict=True):
    assert set(item).isdisjoint({'score', 'responses', 'results', 'runs'})
    assert req == {'item_id': item['item_id'], 'messages': item['messages']}
    system, user = req['messages']
    assert set(system) == set(user) == {'role', 'content'}
    assert (system['role'], user['role']) == ('system', 'user')
    assert system == rows[0]['messages'][0]
    label = '문의' if item['actor'] == '담당자 문의' else '작업 요청'
    content = [item['output_spec'], '', f'[{label}]', item['question']]
    if item['scope']:
        content.append('대상 / ' + item['scope'])
    if item['extra']:
        content.append(item['extra'])
    content.extend(['', '[자료]', item['scenario']])
    assert '\n'.join(content) == user['content']
    assert item['reference_answer'] not in user['content']
    assert sum(c['points'] for c in item['criteria']) == 10
    for key in item['references']:
        assert view['ev'][key]['source_id'] in view['sources']
    if item['kind'] == 'INC' and label == '작업 요청':
        assert '티켓 내 전체 대상' in item['scope'] and item['extra'].startswith('추가 확인')
base = here.parent / 'benchmark.jsonl.gz'
if base.exists():
    with gzip.open(base, 'rt', encoding='utf-8') as fp:
        original = {v['item_id']: v for v in map(json.loads, fp) if v['level'] == 'EL5'}
    assert set(original) == {r['item_id'] for r in rows}
    assert (here.parent / 'system-v4.2.txt').read_text(encoding='utf-8').strip() == system['content']
    for row in rows:
        prior = original[row['item_id']]
        for key in ['criteria', 'reference_answer', 'references', 'sequence', 'area']:
            assert prior[key] == row[key]
        assert prior['question'] != row['question']
        if row['kind'] == 'RAW':
            assert prior['scenario'].splitlines()[1] == row['scenario'].splitlines()[1]
        if row['kind'] == 'INC':
            assert prior['scenario'].splitlines()[3:] == row['scenario'].splitlines()[3:]
            assert prior['focus'] in row['scope'] + row['extra']
        if row['kind'] == 'DX':
            assert prior['scenario'].splitlines()[-1] == row['scenario'].splitlines()[-1]
            for line in prior['scenario'].splitlines():
                if line.startswith(('scope=', '{"scope"')):
                    assert line in row['scenario']
            if row['actor'] == '담당자 문의':
                assert all(v in row['scope'] for v in prior['reconcile']['targets'])
print('OK: 299 requests, 179 staff inquiries, 120 agent tasks, inputs match viewer')
