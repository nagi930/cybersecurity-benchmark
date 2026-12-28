"""Check published conditions, packet isolation, blind scores, partitions and UI data."""
import base64
import csv
import gzip
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

EXP=Path(__file__).resolve().parents[1]/'experiments'/'by-type'
BASE=EXP.parent/'all-items'
ARMS=('sa','sb','sd','la','lb','ld')


def read(name):
    with (EXP/name).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def jsonl(path):
    return [json.loads(x) for x in path.read_text().splitlines()]


def unpack(name,template):
    html=(BASE/name).read_text()
    raw=re.search(r"atob\('([A-Za-z0-9+/=]+)'\)",html)[1]
    assert html.replace(raw,'__GZIP__')==template.read_text()
    return json.loads(gzip.decompress(base64.b64decode(raw)))


class TypedPrompts(unittest.TestCase):
    def test_frozen_inputs_and_grades(self):
        subprocess.run([sys.executable,'-B','finalize.py'],cwd=EXP,check=True)

    def test_message_order_and_no_hidden_answer_fields(self):
        subprocess.run([sys.executable,'-B','-c',"""
from prompts import *
from finalize import check_labels
tags=check_labels()
for k,t in tags.items():
    question=Q[k]
    text=user_input(k,t)
    assert text.startswith('[답변 형식]') and text.index('[답변 규칙]')<text.index('[질문]')
    assert text.endswith('[질문]\\n'+question['question']+'\\n\\n[분석 자료]\\n'+question['scenario'])
    assert messages(k,t)==[dict(role='system',content=SYSTEM),dict(role='user',content=text)]
    Q[k]={key:question[key] for key in ('question','scenario')}
    assert text==user_input(k,t)
"""],cwd=EXP,check=True)

    def test_partitions(self):
        detail=read('detail.csv')
        self.assertEqual(len(detail),1000)
        grades={(x['arm'],x['item_id']):x for x in jsonl(EXP/'grades.jsonl')}
        self.assertEqual(len(grades),6000)
        labels={r['item_id']:r['type_id'] for r in read('classification.csv')}
        for r in detail:
            self.assertEqual(labels[r['item_id']],r['type_id'])
            for a in ARMS:
                g=grades[a,r['item_id']]
                self.assertEqual(g['score'],int(r[a]))
                self.assertEqual(bool(g['ce']),int(r[a+'_critical']))
            for m in ['sol','luna']:
                for c in 'ab':
                    self.assertEqual(int(r[m+'_d'+c]),int(r[m[0]+'d'])-int(r[m[0]+c]))
        for field,n in [('type_id',20),('area',6),('topic',137),('competency',490),('level',5),('batch',30)]:
            meta=read('by_'+field.split('_')[0]+'.csv')
            self.assertEqual(len(meta),n)
            self.assertEqual({r[field] for r in meta},{r[field] for r in detail})
            for g in meta:
                self.compare_group(g,[r for r in detail if r[field]==g[field]])
        for r in read('summary.csv'):
            self.compare_group(r,[x for x in detail if r['subset']=='all' or x['subset']==r['subset']])

    def compare_group(self,g,rows):
        self.assertEqual(int(g['n']),len(rows))
        self.assertEqual(int(g['families']),len({r['family'] for r in rows}))
        for a in ARMS:
            self.assertEqual(int(g[a+'_full']),sum(x[a]=='10' for x in rows))
            self.assertEqual(int(g[a+'_critical']),sum(int(x[a+'_critical']) for x in rows))
            self.assertAlmostEqual(float(g[a]),sum(int(x[a]) for x in rows)/len(rows),delta=1e-6)
        for k in ('sol_da','sol_db','luna_da','luna_db'):
            changes=[int(x[k]) for x in rows]
            self.assertAlmostEqual(float(g[k]),sum(changes)/len(rows),delta=1e-6)
            self.assertEqual(int(g[k+'_up']),sum(i>0 for i in changes))
            self.assertEqual(int(g[k+'_tie']),changes.count(0))
            self.assertEqual(int(g[k+'_down']),sum(i<0 for i in changes))
            if k+'_low' in g:
                self.assertEqual(bool(g[k+'_low']),int(g['families'])>=10)

    def test_viewer(self):
        area,items,evidence,sources,types,prompts=unpack('results.html',EXP/'dashboard.html.in')
        a0,old,e0,s0=unpack('baseline.html',BASE/'viewer.html.in')
        self.assertTrue(a0==area and e0==evidence and s0==sources)
        self.assertEqual(len(items),1000)
        self.assertEqual(len(types),20)
        self.assertEqual(prompts['summary'],read('summary.csv')[0])
        labels={r['item_id']:r['type_id'] for r in read('classification.csv')}
        d={(x['arm'],x['item_id']):x['response'] for a in ('sd','ld')
           for x in jsonl(EXP/f'responses_{a}.jsonl')}
        grades={(x['arm'],x['item_id']):x for x in jsonl(EXP/'grades.jsonl')}
        hard={(x['arm'],x['item_id']):x for x in read('hard.csv')}
        self.assertEqual(len(hard),600)
        for row,prior in zip(items,old,strict=True):
            k=row[0]
            self.assertEqual(row[:14]+row[20:28],prior[:14]+prior[18:])
            self.assertEqual(row[28],labels[k])
            for i,a in enumerate(ARMS):
                key=a,k
                g=grades[key]
                score,bits,ce,pts,note,text=row[i+14]
                self.assertEqual([score,ce,pts,note],[g['score'],g['ce'],g['criteria'],g['note']])
                self.assertEqual(text,d[key] if a.endswith('d') else prior[14+('sa','sb','la','lb').index(a)][5])
                if key in hard:
                    self.assertEqual(bits,[int(hard[key][x]) for x in ('yes','unknown','no','proof','block')])
                    self.assertEqual(int(hard[key]['all_five']),int(all(bits)))
                else:
                    self.assertIsNone(bits)
