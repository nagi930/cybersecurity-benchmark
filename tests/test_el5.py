"""Reconcile the offline viewer, published messages, independent marks and ZIP."""
import base64, csv, gzip, hashlib, io, json, re, subprocess, sys, tempfile, unittest
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]/'dataset'/'soc3000'
def items(name):
    return list(map(json.loads,(ROOT/(name+'.jsonl')).read_text(encoding='utf8').splitlines()))

class EL5(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data=list(map(json.loads,gzip.decompress((ROOT/'benchmark.jsonl.gz').read_bytes()).splitlines()))
        cls.all=data
        cls.el={v['item_id']:v for v in data if v['level']=='EL5'}
        cls.messages={v['item_id']:v['messages']for v in items('el5_messages')}
        cls.runs={v['item_id']:v['responses'] for v in items('el5_results')}
        page=(ROOT/'SOC-3000.html').read_text(encoding='utf8')
        cls.site=json.loads(gzip.decompress(base64.b64decode(re.search(r'id="payload">([A-Za-z0-9+/=]+)</script>',page)[1])))
    def test_scope_and_distinct_prompts(self):
        self.assertEqual(len(self.el),299)
        self.assertEqual(len({r['question']for r in self.el.values()}),299)
        self.assertEqual(Counter(x['work']['kind']for x in self.el.values()),
                         {'INC':100,'CASE':46,'OPS':30,'DX':120,'RAW':3})
        self.assertTrue(all(v['revision']=='3k.4' for v in self.el.values()))
        self.assertEqual(len(self.all[1600:]),1400)
        self.assertEqual(sum(v['level']=='EL5'for v in self.all[1600:]),150)
        self.assertEqual(sum(len(v.get('fixture',{}).get('counterexamples',[]))for v in self.all[1600:]),490)
        self.assertEqual(set(self.messages),set(self.el))
        self.assertEqual(set(self.runs),set(self.el))
    def test_messages_and_assistant_only_output(self):
        self.assertEqual(len(items('el5_messages')),299)
        outputs=items('el5_responses')
        self.assertEqual(len(outputs),598)
        self.assertEqual(len({(v['item_id'],v['model'])for v in outputs}),598)
        for x in outputs:
            self.assertEqual(x['message'],dict(role='assistant',content=self.runs[x['item_id']][x['model']]['content']))
        for k,r in self.el.items():
            u=r['output_spec']+'\n\n[질문]\n'+r['question']+'\n\n[분석 자료]\n'+r['scenario']
            self.assertEqual(self.messages[k],[dict(role='system',content=self.site['sys']),dict(role='user',content=u)])
    def test_published_inputs_and_displayed_scores(self):
        self.assertEqual(self.runs,self.site['runs'])
        with ZipFile(ROOT/'SOC-3000.zip')as z:
            index={r['request_id']:r['item_id'] for r in csv.DictReader(io.StringIO(z.read('private_key.csv').decode('utf-8-sig')))}
            messages={index[x['request_id']]:x['messages'] for x in map(json.loads,z.read('model_input.jsonl').splitlines())}
            self.assertEqual(len(messages),3000)
            for r in self.site['items']:
                self.assertEqual(messages[r['item_id']],[dict(role='system',content=self.site['sys']),dict(role='user',content=r['user'])])
            for p in ROOT.glob('el5_*'):
                self.assertEqual(z.read(p.name),p.read_bytes())
            self.assertFalse(any(s.startswith('pilot_') for s in z.namelist()))
    def test_independent_replay(self):
        with tempfile.TemporaryDirectory() as d, ZipFile(ROOT/'SOC-3000.zip') as z:
            z.extractall(d)
            subprocess.run([sys.executable,'-B','verify.py'],cwd=d,check=True)
    def test_answer_partitions(self):
        with (ROOT/'el5_stats.csv').open(encoding='utf-8-sig') as f:
            stats=list(csv.DictReader(f))
        for m in ['Sol','Luna']:
            records=[r[m]for r in self.runs.values()]
            for fld in ['all','actor','task','area','topic','kind','level','track','competency_id','type_id']:
                sub=[s for s in stats if s['group']==fld and s['model']==m]
                for key,amount in [('n',299),('perfect',sum(v['score']==10 for v in records)),('conclusion_full',sum(v['vector'][0]==3 for v in records)),('action_full',sum(v['vector'][4]==2 for v in records))]:
                    self.assertEqual(sum(int(s[key])for s in sub),amount)
    def test_masked_components(self):
        for k,resp in self.runs.items():
            self.assertEqual(set(resp),{'Sol','Luna'})
            self.assertEqual({v['slot']for v in resp.values()},{'A','B'})
            for v in resp.values():
                self.assertEqual(len(v['vector']),5)
                self.assertEqual(v['score'],sum(v['vector']))
                self.assertTrue(all(0<=x<=y for x,y in zip(v['vector'],[3,2,2,1,2])))

    def test_work_requests(self):
        self.assertEqual(Counter(v['work']['actor']for v in self.el.values()),{'담당자 질문':179,'관제 에이전트':120})
        for row in self.site['items']:
            if row['level']!='EL5':
                self.assertNotIn(row['item_id'], self.runs)
                continue
            r=self.el[row['item_id']]
            self.assertNotIn('contract',r)
            self.assertNotIn('loss_check',r)
            self.assertEqual(r['work']['actor'],row['actor'])
            self.assertEqual(r['work']['deliverable'],row['deliver'])
            self.assertEqual([v['points'] for v in row['criteria']], [3,2,2,1,2])
            self.assertEqual(row['user'],self.messages[row['item_id']][1]['content'])
            for token in ('[운영 기록]', '최소 손실안','세 안의 비용'):
                self.assertNotIn(token,row['user'])
        for item,vals in self.runs.items():
            for score in vals.values():
                self.assertNotIn('extra_loss',score)
                self.assertEqual(score['correct'],score['score']==10)
                self.assertTrue(score['reason'].strip())
