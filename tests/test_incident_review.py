"""Release checks for actual evidence changes, independent of model performance."""
from collections import Counter, defaultdict
import csv,json,re,unittest
from scenarios.build_review import data,rows,extension,exp

class IncidentReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = rows(data/'questions.jsonl')
        cls.new, cls.gold = extension()
        cls.added = cls.new['questions']

    def test_coverage(self):
        self.assertEqual(len(self.items),1000)
        self.assertEqual(len({(x['scenario'],x['question']) for x in self.items}),1000)
        self.assertEqual(len({x['competency_id'] for x in self.items}),490)
        self.assertEqual(self.items[566:],self.added)
        self.assertEqual(len(self.gold),100)
        self.assertEqual(list(self.gold),json.loads((data/'hard_items.json').read_text()))
        with (data/'index.csv').open(encoding='utf-8-sig') as file:
            lookup=list(csv.DictReader(file))
        self.assertEqual([r['문항'] for r in lookup],[q['item_id'] for q in self.items])
        self.assertTrue(all(r['근거ID'] and r['출처ID'] for r in lookup))

    def test_pairs(self):
        pairs=defaultdict(list)
        answers={a['item_id']:a['reference_answer']for a in self.new['answers']}
        for x in self.added:
            pairs[x['item_family_id']].append(x)
        self.assertEqual(len(pairs),217)
        for name,(a,b) in pairs.items():
            self.assertEqual(a['question'],b['question'],name)
            left,right=[q['scenario'].splitlines()for q in (a,b)]
            self.assertEqual(len(left),len(right))
            self.assertEqual(sum(x!=y for x,y in zip(left,right)),1,name)
            self.assertNotEqual(answers[a['item_id']],answers[b['item_id']])

    def test_scope_and_active_paths_from_the_actual_logs(self):
        for q in self.added:
            k=q['item_id']
            if k not in self.gold:
                continue
            g=self.gold[k]
            groups=g['yes']+g['unknown']+g['no']
            self.assertEqual(len(set(groups)),len(groups))
            self.assertTrue(set(g['proof']) <= set(re.findall(r'^EV\d+',q['scenario'],re.M)))
            targets=set(g['yes']+g['unknown'])
            events=re.findall(r'^(\d\d:\d\d:\d\d) (path-\d+) v(\d+) (\w+) applied$',q['scenario'],re.M)
            opened=[]
            for path,version,members in re.findall(r'^(path-\d+) +version=(\d+) +targets=(.*)$',q['scenario'],re.M):
                valid=sorted((t,op) for t,p,v,op in events if t<='10:10:00' and (p,v)==(path,version))
                if valid[-1][1]=='open' and targets.intersection(members.split(',')):
                    opened.append(path)
            self.assertEqual(g['block'],sorted(opened),k)

    def test_facts_recovered_from_visible_evidence(self):
        from scenarios.audit_incidents import verify
        for q in self.added:
            key=q['item_id']
            if key not in self.gold:
                continue
            with self.subTest(key=key):
                for field,values in verify(q).items():
                    self.assertEqual(values,self.gold[key][field],field)
