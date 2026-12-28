"""Reuse the original question, evidence and source graph. Replace every grade, including A/B."""
import base64
import gzip
import json
import re
from prompts import HERE, AB, TYPES, Q, labels, records, instruction, SYSTEM, ENVELOPE
from experiment import ARMS, HARD, old, hard_points, read_responses
from analysis import read_csv


def original():
    html=(AB/'baseline.html').read_text()
    blob=re.search(r"atob\('([A-Za-z0-9+/=]+)'\)",html)[1]
    return json.loads(gzip.decompress(base64.b64decode(blob)))


def render(answers,grades,summary,out):
    areas,previous,evidence,sources=original()
    tags=labels()
    items=[]
    for row in previous:
        k=row[0]
        if ('sd',k) not in grades:
            continue
        assert row[9]==Q[k]['question'] and row[10]==Q[k]['scenario']
        assert all(row[14+i][5]==answers[a,k] for i,a in enumerate(old.arms))
        parts=[]
        for a in ARMS:
            text=answers[a,k]
            g=grades[a,k]
            parts.append([g['score'],hard_points(k,text),g['ce'],g['criteria'],g['note'],text])
        items.append(row[:14]+parts+row[18:]+[tags[k]])
    prompts={tag:[t['name'],t['when'],instruction(tag)] for tag,t in TYPES.items()}
    context=dict(a=old.prompts['a'],b=old.prompts['b'],d=SYSTEM,common=ENVELOPE,summary=summary)
    raw=json.dumps([areas,items,evidence,sources,prompts,context],sort_keys=True,
                   ensure_ascii=False,separators=(',',':')).encode()
    blob=base64.b64encode(gzip.compress(raw,compresslevel=7,mtime=0)).decode()
    template=(HERE/'dashboard.html.in').read_text()
    assert template.count('__GZIP__')==1
    out.write_text(template.replace('__GZIP__',blob))


if __name__=='__main__':
    from finalize import check
    check()
    grades={(x['arm'],x['item_id']):x for x in records(HERE/'grades.jsonl')}
    render(read_responses(),grades,read_csv(HERE/'summary.csv')[0],AB/'results.html')
