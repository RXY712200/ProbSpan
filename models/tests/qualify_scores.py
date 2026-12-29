"""Independent exact-mask and rational/100+200-bit paired scoring checks."""
from fractions import Fraction as F
import hashlib
import itertools
import json
import math
import random
import subprocess
import sys
import time

from mpmath import mp

MIN = 2.0**-40
ETA = math.ulp(0.0)
mp.prec = 256


def row(a, b, w=1., y=1, flags=(1, 1, 1, 0)):
    return (a, b, w, y, *flags)


def cases():
    yield 0, []
    yield 2, [row(0., 1.), row(1., 0.)]
    yield 2, [row(.5, 0.), row(.5, 1.)]
    yield 2, [row(.5, .5), row(0., .5, flags=(1, 0, 1, 0))]
    yield 2, [row(.5, .5), row(0., .5)]
    points = [0., ETA, sys.float_info.min, .5, math.nextafter(1., 0.), 1.,
              2.**-54, math.nextafter(.5, 0.), math.nextafter(.5, 1.)]
    weights = [0., MIN, math.nextafter(MIN, 1.), math.nextafter(1., 0.), 1.]
    for a, y, w in itertools.product(points, range(2), weights):
        yield 1, [row(a, .5, w, y)]
    for flags in itertools.product(range(2), repeat=4):
        yield 1, [row(0., 0., flags=flags)]
    for n in (2, 100, 10000, 1000000):
        for a in (ETA, .8):
            pair = [row(a, .5, MIN), row(.5, a, MIN)]
            yield n, pair
            yield n, pair[::-1]
        yield n, [row(.8, .2), row(.2, math.nextafter(.8, 1.))]
    # Same opportunities, different entity mass. Include both directions.
    for w in (1., .25):
        yield 5, [row(.9, .6, w)] * 4 + [row(.4, .9)]
    # Independent seeded challenge after fixing the analytic bounds.
    rng = random.Random(330057)
    for i in range(128):
        sample = []
        for _ in range(13):
            a = math.ldexp(rng.uniform(.5, 1.), -rng.randrange(1074))
            flags = rng.choice([(1, 1, 1, 0), (1, 1, 1, 0),
                                tuple(rng.randrange(2) for _ in range(4))])
            # Integer exponents avoid platform-specific pow rounding in the case hash.
            weight = math.ldexp(rng.uniform(.5, 1.), -rng.randrange(40))
            sample.append(row(a, rng.random(), weight,
                              rng.randrange(2), flags))
        yield 13, sample


def rational(x):
    return mp.mpf(x.numerator) / x.denominator


def log_reference(rows, weight, bits):
    with mp.workprec(bits):
        terms = [[], [], []]
        for a, b, y, w in rows:
            losses = []
            for p in (a, b):
                if p == 1-y:
                    losses.append(mp.zero)  # State separately checked before comparison.
                else:
                    losses.append(-mp.log(p) if y else -mp.log1p(-mp.mpf(p)))
            for dest, x in zip(terms, [*losses, losses[0]-losses[1]]):
                dest.append(rational(w)*x)
        return [mp.fsum(t)/rational(weight) for t in terms]


def verify(n, pattern, line, maxima):
    fields = iter(line.split())
    pools = [[0, F()] for _ in range(8)]
    counters = [0]*4
    rows = []
    for i, (a, b, weight, y, ha, hb, label, delay) in enumerate(pattern):
        count = (n-1-i)//len(pattern)+1
        w = count*F(weight)
        visible = label and not delay
        paired = visible and ha and hb
        mask = [True, label, visible, ha, hb, ha and hb, paired, paired and w]
        for pool, included in zip(pools, mask):
            if included:
                pool[0] += count
                pool[1] += w
        if paired and w:
            rows.append((a, b, y, w))
            for j, p in enumerate((a, b)):
                counters[j] += count*(p == 1-y)
                counters[j+2] += count*(p != y)
    for count, weight in pools:
        assert int(next(fields)) == count
        error = abs(F(float(next(fields)))-weight)
        assert error <= weight*2**-51
        maxima['weight_abs'] = max(maxima['weight_abs'], float(error))
    assert [int(next(fields)) for _ in counters] == counters
    W = pools[-1][1]
    if W:
        exact = [F(), F(), F()]
        for a, b, y, w in rows:
            x, z = (F(a)-y)**2, (F(b)-y)**2
            for j, term in enumerate((x, z, x-z)):
                exact[j] += w*term
        brier = [x/W for x in exact]
        logs = log_reference(rows, W, 200)
        coarse = log_reference(rows, W, 100)
    for metric, factor in [('brier', 2**-47), ('log', 2**-44)]:
        ia, ib = counters[:2] if metric == 'log' else (0, 0)
        states = [2 if ia else 1, 2 if ib else 1,
                  4 if ia and ib else 2 if ia else 3 if ib else 1]
        if not W:
            states = [0]*3
        direction = {0: 0, 2: 3, 3: 2, 4: 0}.get(states[2])
        means = []
        for j, state in enumerate(states):
            assert int(next(fields)) == state
            mean, radius = float(next(fields)), float(next(fields))
            means.append(mean)
            if state != 1:
                continue
            scale = mean if j < 2 else sum(means[:2])
            assert radius == factor*scale + 2**-990
            if metric == 'log':
                error = abs(mp.mpf(mean)-logs[j])
                tier = abs(logs[j]-coarse[j])
                assert tier <= radius/10
                maxima['tier'] = max(maxima['tier'], float(tier))
                ref = logs[j]
            else:
                ref = brier[j]
                error = abs(F(mean)-ref)
            assert error <= radius, (metric, j, mean, ref, radius)
            key = metric + 'ABD'[j]
            if n == 1:
                maxima[key+'_leaf'] = max(maxima.get(key+'_leaf', 0), float(error))
            if j == 2 and n == 5 and metric == 'brier':
                assert (mean < 0) == (pattern[0][2] == 1)
            maxima[key] = max(maxima.get(key, 0), float(error))
            if j < 2 and ref:
                key += '_relative'
                maxima[key] = max(maxima.get(key, 0), float(error/abs(ref)))
            if j == 2:
                direction = 3 if mean > radius else 2 if mean < -radius else 1
        assert int(next(fields)) == direction
    assert not list(fields)


def main():
    grid = list(cases())
    data = ''.join(f'{n} {len(pattern)}\n' +
                   ''.join(' '.join(map(str, r))+'\n' for r in pattern)
                   for n, pattern in grid).encode()
    digest = hashlib.sha256(data).hexdigest()
    assert digest == '7460caa6cab0d5e6824d6becb7e1877273a46fb923202233a15e5a2305494e0e'
    start = time.perf_counter()
    lines = subprocess.check_output([sys.argv[1]], input=data).decode().splitlines()
    elapsed = time.perf_counter()-start
    maxima = dict(weight_abs=0, tier=0)
    for (n, pattern), line in zip(grid, lines, strict=True):
        verify(n, pattern, line, maxima)
    print(json.dumps(dict(cases=len(grid), rows=sum(n for n, _ in grid),
                          sha256=digest, maxima=maxima,
                          numerical_failures=0, probe_seconds=elapsed), indent=2))


if __name__ == '__main__':
    main()
