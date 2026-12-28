"""Create the offline HTML explorer from the released responses and evaluations."""
import base64
import gzip
import json
import csv
from pathlib import Path
from analyze import make_detail, areas
from collect import data, here, arms, read, all_reports, validate, items, rubrics

def render(rows, answers, grades, out):
    with (data/'index.csv').open(encoding='utf-8-sig') as stream:
        index={x['문항']:x for x in csv.DictReader(stream)}
    proofs={x['evidence_id']:x for x in read(data/'evidence.jsonl')}
    sources={x['source_id']:x for x in read(data/'sources.jsonl')}
    derivations={x['item_id']:x for x in read(data/'derivations.jsonl')}
    packed=[]
    evidence={}
    references={}
    def add_reference(eid):
        if eid in evidence:
            return
        e=proofs[eid]
        source=e.get('source_id')
        evidence[eid]=[e['statement'],source,e.get('locator'),e['kind'],e.get('premise_ids',[])]
        if source:
            s=sources[source]
            assert s['url'].startswith('https://')
            references[source]=[s['title'],s['url'],s['version'],s['accessed_on'],s['rights_status']]
        for parent in e.get('premise_ids',[]):
            add_reference(parent)
    def trace(ids):
        stack=list(ids)
        seen=set()
        while stack:
            key=stack.pop()
            if key in seen:
                continue
            seen.add(key)
            add_reference(key)
            stack.extend(proofs[key].get('premise_ids',[]))
        return {eid for eid in seen if proofs[eid].get('source_id')}

    for r in rows:
        k=r['item_id']
        q=items[k]
        a=rubrics[k]
        item=[k,r['area'],r['level'],r['topic_name'],r['competency'],r['competency_name'],r['family'],
              r['subset'],r['decision'],q['question'],q['scenario'],a['reference_answer'],
              [c['description'] for c in a['criteria']],a['critical_errors']]
        for arm in arms:
            g=grades[k,arm]
            item.append([g['score'],r[arm+'_titles'],g['ce'],g['criteria'],g['note'],answers[arm,k]])
        d=derivations[k]
        direct=index[k]['근거ID'].split()
        refs=index[k]['출처ID'].split()
        criteria=[[c['criterion_id'],c['points'],c['evidence_ids']] for c in a['criteria']]
        claims=[[c['claim_id'],c['criterion_ids'],c['answer_quote'],c['scenario_lines'],c['reasoning'],
                 c['evidence_ids']] for c in d['claims']]
        links={eid for c in criteria for eid in c[2]}
        links.update(x for c in claims for x in c[5])
        derived=sorted(trace(links)-set(direct))
        design=sorted(trace(eid for step in d['design'] for eid in step.get('evidence_ids',[]))
                      - set(derived) - set(direct))
        assert {evidence[e][1]for e in direct}==set(refs) and refs,k
        assert all(0<i<=len(q['scenario'].splitlines())for c in claims for i in c[3]),k
        all_direct=direct+derived+design
        all_refs=sorted({evidence[e][1] for e in all_direct})
        item.extend([criteria,claims,d['gaps'],all_direct,all_refs,derived,design,refs])
        packed.append(item)
    payload=json.dumps([areas,packed,evidence,references],sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
    blob=base64.b64encode(gzip.compress(payload,compresslevel=7,mtime=0)).decode()
    template=(here/'viewer.html.in').read_text()
    assert template.count('__GZIP__')==1
    Path(out).write_text(template.replace('__GZIP__',blob))

if __name__=='__main__':
    from verify import check
    check()
    grades={(x['item_id'],x['arm']):x for x in read(here/'grades.jsonl')}
    render(make_detail(),validate(all_reports()),grades,here/'baseline.html')
