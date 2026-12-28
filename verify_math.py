"""Exact checks for the six-founder model. Run with Python 3.9+."""
from collections import Counter
from fractions import Fraction
from math import comb
from random import Random
import json
from pathlib import Path
from ancestry import generations, theoretical_probability


def transition(i, j):
    """Probability that i descendants in one row have j in the next."""
    q = 1 - Fraction(6 - i, 6) ** 2
    return comb(6, j) * q**j * (1 - q)**(6 - j)


def fixation():
    # Solve (I-Q)h = b for the five non-absorbing states by row reduction.
    a = [[int(i == j) - transition(i, j) for j in range(1, 6)]
         + [transition(i, 6)] for i in range(1, 6)]
    for i in range(5):
        pivot = a[i][i]
        a[i] = [x / pivot for x in a[i]]
        for k in range(5):
            if k != i:
                factor = a[k][i]
                a[k] = [v - factor*w for v, w in zip(a[k], a[i])]
    return [Fraction(0)] + [row[-1] for row in a] + [Fraction(1)]


def verify():
    # Count sequences ending with k distinct founders, without inclusion-exclusion.
    ways = [1] + [0]*6
    for _ in range(12):
        ways = [0] + [k*ways[k] + (7-k)*ways[k-1] for k in range(1, 7)]
    assert sum(ways) == 6**12 and ways[6] == 953029440
    missing = Fraction(sum(ways[:6]), 6**12)
    assert float(missing) == theoretical_probability()
    assert round(float(missing)*100, 4) == 56.2184
    assert round(float(Fraction(5, 6)**12)*100, 2) == 11.22
    h = fixation()
    for i in range(7):
        assert sum(transition(i, j) for j in range(7)) == 1
        assert sum(transition(i, j)*h[j] for j in range(7)) == h[i]
    assert 6*h[1] == Fraction(3772330341380623, 757644716163033)
    print('Exact mean final size', 6*h[1], float(6*h[1]))
    print('Probability of missing at least one founder', missing, float(missing))
    html = Path(__file__).with_name('index.html').read_text(encoding='utf8')
    data = json.loads(html.split('/*data*/')[1].split('/*end*/')[0])
    assert data['seed'] == 42
    rows = ['A B C D E F', 'D E AB DE AE CD', 'AE DE DE D D AB',
            'ADE ABDE ABD ABDE D ADE', 'ADE ABDE ABDE ABDE ADE ABDE',
            'ABDE ABDE ABDE ABDE ABDE ABDE']
    row = rows[0].split()
    assert len(data['guide']) == 5
    for pairs, expected in zip(data['guide'], rows[1:]):
        row = [''.join(sorted(set(row[a]+row[b]))) for a, b in pairs]
        assert row == expected.split()
    rng = Random(42)
    joint = Counter()
    for _ in range(10000):
        r = generations(rng)
        joint[r['mrca'], r['aca'], r['size']] += 1
    for i, key in enumerate(('mrca', 'aca', 'size')):
        histogram = Counter()
        for values, count in joint.items():
            histogram[str(values[i])] += count
        assert histogram == data['counts'][key]
        print(key, 'weighted sum', sum(int(k)*n for k, n in histogram.items()))
    assert sum(n for (x, y, _), n in joint.items() if x == y) == 103
    print('All checks passed')


if __name__ == '__main__':
    verify()
