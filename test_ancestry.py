import unittest
from pathlib import Path
import json
from random import Random
from ancestry import step, generations, theoretical_probability, experiment, DEMO_SEED


class TestAncestry(unittest.TestCase):
    def test_reported_results_by_tracking_descendants(self):
        # Follow each founder's descendants instead of combining ancestor sets.
        from collections import Counter
        rng = Random(42)
        counts = {k: Counter() for k in ('mrca', 'aca', 'size')}
        simultaneous = 0
        for _ in range(10000):
            lines = [{i} for i in range(6)]
            first = None
            for generation in range(2, 101):
                parents = [(rng.choice(range(6)), rng.choice(range(6))) for _ in range(6)]
                lines = [{j for j, (a, b) in enumerate(parents) if a in line or b in line}
                         for line in lines]
                if first is None and any(len(line) == 6 for line in lines):
                    first = generation
                if all(len(line) in (0, 6) for line in lines):
                    break
            else:
                self.fail("Unexpectedly long simulation for seed 42")
            simultaneous += first == generation
            counts['mrca'][first] += 1
            counts['aca'][generation] += 1
            counts['size'][sum(bool(line) for line in lines)] += 1
        self.assertEqual(simultaneous, 103)
        self.assertEqual(counts['mrca'][3]+counts['mrca'][4], 9336)
        self.assertEqual(counts['aca'][6]+counts['aca'][7], 5480)
        self.assertEqual(counts['size'].most_common(1), [(5, 4687)])
        for key, total in [('mrca', 36164), ('aca', 68594), ('size', 49688)]:
            self.assertEqual(sum(k*v for k,v in counts[key].items()), total)
        actual = experiment(42)
        self.assertEqual(actual['counts'], counts)
        self.assertEqual(actual['estimate'], 55976/100000)

    def test_repeated_parent(self):
        self.assertEqual(step([{1}, {2}], [[0,0],[1,0]]), [{1},{1,2}])

    def test_exact_probability(self):
        # Independent check by counting sequences that encounter k distinct founders.
        ways = [1] + [0]*6
        for _ in range(12):
            ways = [0]+[k*ways[k]+(7-k)*ways[k-1] for k in range(1,7)]
        self.assertAlmostEqual(sum(ways[:6])/6**12, theoretical_probability())

    def test_guide(self):
        d = generations(Random(DEMO_SEED))
        self.assertEqual((d['mrca'],d['aca'],d['size']), (4,6,4))
        row = [{x} for x in 'ABCDEF']
        for i, pairs in enumerate(d['edges'],2):
            row = step(row,pairs)
            self.assertEqual(set.union(*row),set('ABCDE' if i==2 else 'ABDE'))
            if i==4:
                self.assertEqual(set.intersection(*row),{'D'})

    def test_runs(self):
        rng=Random(11)
        for _ in range(100):
            d=generations(rng)
            self.assertLessEqual(d['mrca'], d['aca'])
            self.assertEqual(d['aca'],len(d['edges'])+1)
            row=[{i} for i in range(6)]
            for g, pairs in enumerate(d['edges'],2):
                self.assertEqual(len(pairs),6)
                row=step(row,pairs)
                self.assertEqual(bool(set.intersection(*row)), g>=d['mrca'])
                self.assertEqual(all(person==row[0] for person in row),g==d['aca'])
            self.assertEqual(len(row[0]),d['size'])

    def test_web_data(self):
        html=Path(__file__).with_name('index.html').read_text(encoding='utf8')
        data=json.loads(html.split('/*data*/')[1].split('/*end*/')[0])
        self.assertEqual(len(data['examples']),50)
        for counts in data['counts'].values():
            self.assertEqual(sum(counts.values()),10000)
        self.assertLess(abs(data['estimate']-data['exact']),0.01)
        self.assertEqual(data,json.loads(json.dumps(experiment(data['seed']))))

if __name__=='__main__':
    unittest.main()
