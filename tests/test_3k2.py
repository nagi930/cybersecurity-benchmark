"""Regression checks on the 3K.2 release, including anonymized model scoring."""
import csv,gzip,hashlib,io,json,unittest
from pathlib import Path
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]/'dataset'/'soc3000'
def read(name):
    with (ROOT/(name+'.jsonl')).open(encoding='utf8') as stream:
        return list(map(json.loads,stream))
class ReviewTests(unittest.TestCase):
    def test_public_pilot_and_scoring(self):
        items=list(map(json.loads,gzip.decompress((ROOT/'benchmark.jsonl.gz').read_bytes()).splitlines()))
        new={v['item_id']:v for v in items[1600:]}
        self.assertEqual(len(new),1400)
        self.assertEqual(sum(v['level']=='EL5'for v in new.values()),150)
        self.assertEqual(sum(len(v.get('fixture',{}).get('counterexamples',[]))for v in new.values()),490)
        self.assertTrue(all(v['revision']=='3k.2'for v in new.values()))
        data=read('pilot_results')
        self.assertEqual(len(data),40)
        self.assertEqual(len(set(r['item_id']for r in data)),40)
        self.assertEqual(len({new[r['item_id']]['type_id']for r in data}),18)
        self.assertEqual(len({new[r['item_id']]['stage']for r in data}),9)
        for r in data:
            self.assertEqual(set(r['responses']),{'Sol','Luna'})
            self.assertEqual({v['slot']for v in r['responses'].values()},{'A','B'})
            for v in r['responses'].values():
                self.assertTrue(v['answer'] and v['reason'])
                self.assertEqual(len(v['vector']),5)
                for x,y in zip(v['vector'],new[r['item_id']]['criteria']):
                    self.assertTrue(0<=x<=y['points'])
                self.assertEqual(v['score'],min(5 if v['critical'] else 10,sum(v['vector'])))
        with ZipFile(ROOT/'SOC-3000.zip')as z:
            for name in ('pilot_stats.csv','pilot_results.jsonl','pilot_scores.csv','process_review.csv','pilot_sql.csv','pilot_selection.jsonl'):
                self.assertEqual(z.read(name),(ROOT/name).read_bytes())
            sample={r['item_id']:r for r in read('pilot_selection')}
            keys={r['request_id']:r['item_id']for r in csv.DictReader(io.StringIO(z.read('private_key.csv').decode('utf-8-sig')))}
            self.assertEqual(set(sample),{r['item_id']for r in data})
            for v in map(json.loads,z.read('model_input.jsonl').splitlines()):
                item=keys[v['request_id']]
                if item in sample:
                    self.assertEqual(sample[item]['sha256'],hashlib.sha256(v['messages'][1]['content'].encode()).hexdigest())
        with (ROOT/'process_review.csv').open(encoding='utf-8-sig')as f:
            self.assertEqual([int(x['phase']) for x in csv.DictReader(f)],list(range(1,10)))

