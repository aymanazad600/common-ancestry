"""MATH 2030/2130, Winter 2025. New implementation of the two report listings."""
import argparse
from collections import Counter
import json
from math import comb
from pathlib import Path
from random import Random
from statistics import mean

N = 6
DEMO_SEED = 15405


def step(previous, pairs):
    """Combine the two parents' founder sets, including repeated selections."""
    return [previous[a] | previous[b] for a, b in pairs]


def generations(rng):
    row = [{x} for x in range(N)]
    edges = []
    mrca = None
    while True:
        pairs = [[rng.randrange(N), rng.randrange(N)] for _ in row]
        edges.append(pairs)
        row = step(row, pairs)
        common = set.intersection(*row)
        g = len(edges) + 1  # the founders count as generation 1
        if common and mrca is None:
            mrca = g
        if common == set.union(*row):
            return dict(mrca=mrca, aca=g, size=len(common), edges=edges)


def theoretical_probability():
    # Inclusion-exclusion over the six events that a founder was never picked.
    return sum((-1)**(k+1)*comb(N,k)*(N-k)**(2*N)
               for k in range(1, N+1)) / N**(2*N)


def probability_check(rng, trials=100000):
    return sum(len({rng.randrange(N) for _ in range(2*N)}) < N
               for _ in range(trials)) / trials


def experiment(seed=42):
    rng = Random(seed)
    examples, counts = [], {k: Counter() for k in ('mrca','aca','size')}
    for i in range(10000):
        result = generations(rng)
        if i < 50:
            examples.append(result['edges'])
        for k in counts:
            counts[k][result[k]] += 1
    return dict(seed=seed, guide=generations(Random(DEMO_SEED))['edges'],
                examples=examples, counts=counts, exact=theoretical_probability(),
                estimate=probability_check(Random(seed+1)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--build', action='store_true')
    args = parser.parse_args()
    if args.build and args.seed != 42:
        parser.error("The published calculations use seed 42. Run other seeds without --build.")
    data = experiment(args.seed)
    for key, counts in data['counts'].items():
        print(key, 'mean', mean(counts.elements()), 'distribution', sorted(counts.items()))
    print('Generation 2, fewer than six founders: estimated',data['estimate'],'exact',data['exact'])
    if args.build:
        page = Path(__file__).with_name('index.html')
        before, rest = page.read_text(encoding='utf8').split('/*data*/')
        _, after = rest.split('/*end*/')
        page.write_text(before+'/*data*/'+json.dumps(data,separators=(',',':'))+'/*end*/'+after,encoding='utf8')
