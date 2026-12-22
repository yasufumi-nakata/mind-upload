"""Match offline CA1 activity and later behavior by subject across Zaki et al. panels.

Joint reading of Figures 1e–g, 4e, 5c and Extended Data Figure 9b–c.
A comparison between experiments changes both sample and recording protocol.
Only aggregates leave this script.
"""
from collections import Counter
from csv import DictReader
from io import TextIOWrapper
from itertools import combinations
from math import factorial, isclose, isfinite
from statistics import mean
from zipfile import ZipFile

from common import files, publish


INPUTS = {
    "Zaki2024.zip": (
        "https://codeload.github.com/denisecailab/RetrospectiveMemoryLinkingData_2024/zip/a5081645d3d3e5743ade58ea632c28b003794345",
        "66193eb09cd18b6af9e444050a2e38a743a96853a9eb801f428d603f1207557d",
    ),
}
COMMIT = 'a5081645d3d3e5743ade58ea632c28b003794345'
GROUP = {'LowShock': 'low', 'HighShock': 'high', '0.25mA': 'low', '1.5mA': 'high',
         'Low Shock': 'low', 'High Shock': 'high'}


def read(z, panel, column, key=None, state=None):
    path = f'RetrospectiveMemoryLinkingData_2024-{COMMIT}/{panel}.csv'
    out = {}
    with z.open(path) as raw, TextIOWrapper(raw, encoding='utf-8-sig', newline='') as text:
        for row in DictReader(text):
            if state and row['SleepState'] != state:
                continue
            mouse = row['Mouse']
            assert mouse and mouse == mouse.strip()
            level = GROUP[row['Amplitude']]
            label = row[key] if key else column
            value = float(row[column])
            point = out.setdefault((mouse, level), {})
            assert label not in point and isfinite(value)
            point[label] = value
    assert len(out) == len({m for m, _ in out})
    return out


def paired(z, second=False):
    if second:
        y = read(z, 'ExtendedData9/ExtData9c', 'Freezing', 'Context')
        av = read(z, 'ExtendedData9/ExtData9b', 'Freezing')
        x = read(z, 'Figure5/Fig_5c', 'Fraction', 'EnsembleCombo', 'wake')
    else:
        y = read(z, 'Figure1/Fig_1f', 'Freezing', 'Context')
        av = read(z, 'Figure1/Fig_1e', 'Freezing')
        x = read(z, 'Figure4/Fig_4e', 'Fraction', 'Ensemble')
        # A second panel provides an internal check of the sign and the join.
        ref = read(z, 'Figure1/Fig_1g', 'MemoryLinkingStrength')
        recall = read(z, 'Figure1/Fig_1g', 'AversiveFreezing')
        assert y.keys() == ref.keys() == recall.keys()
        for k, v in y.items():
            assert isclose(v['Neutral'] - v['Novel'], ref[k]['MemoryLinkingStrength'], abs_tol=1e-8)
            assert av[k]['Freezing'] == recall[k]['AversiveFreezing']
    assert x.keys() <= y.keys() == av.keys()
    assert (len(x), len(y)) == ((9, 9) if second else (15, 22))
    for v in y.values():
        assert v.keys() == {'Neutral', 'Novel'}
    rows = []
    for k, v in sorted(x.items()):
        assert v.keys() == {'Overlap x Neutral', 'Overlap x Aversive'}
        rows.append((k[0], k[1], v['Overlap x Neutral'] - v['Overlap x Aversive'],
                     y[k]['Neutral'] - y[k]['Novel']))
    return rows, len(y)


def order(rows):
    # No ties in either contrast here. Pairs sharing a mouse are dependent.
    for i in (2, 3):
        assert len({r[i] for r in rows}) == len(rows)
    pairs = list(combinations(rows, 2))
    correct = sum((a[2] - b[2]) * (a[3] - b[3]) > 0 for a, b in pairs)
    return {'agree': correct, 'pairs': len(pairs)}


def permuted_counts(sizes):
    """Exact null distribution for total within-group concordances, no ties.

    In each group order by X. Insert the next Y rank in all available slots.
    At step j each position contributes from 0 to j-1 new concordances.
    The convolution accounts for pairs that share a mouse.
    """
    ways = [1]
    for size in sizes:
        for j in range(2, size + 1):
            following = [0] * (len(ways) + j - 1)
            for i, multiplicity in enumerate(ways):
                for addition in range(j):
                    following[i + addition] += multiplicity
            ways = following
    return ways


def split_rows(rows):
    return {g: [r for r in rows if r[1] == g] for g in ('low', 'high')}


def within(rows):
    by_level = [Counter(order(g)) for g in split_rows(rows).values()]
    return dict(sum(by_level, Counter()))


def compare(rows, available):
    parts = split_rows(rows)
    groups = {g: dict(n=len(block), x=mean(a[2] for a in block),
                      y=mean(a[3] for a in block), **order(block))
              for g, block in parts.items()}
    totals = within(rows)
    counts = permuted_counts([len(block) for block in parts.values()])
    assert len(counts) == totals['pairs'] + 1
    assert sum(counts) == factorial(len(parts['low'])) * factorial(len(parts['high']))
    # Central set between the 2.5% and 97.5% discrete quantiles (inclusive).
    lower = next(i for i in range(len(counts)) if 40 * sum(counts[:i+1]) >= sum(counts))
    upper = totals['pairs'] - lower
    deleted = [within(rows[:i] + rows[i+1:]) for i in range(len(rows))]
    pct = [100 * r['agree'] / r['pairs'] for r in deleted]
    all_pairs = order(rows)
    return dict(behavior=available, matched=len(rows), by_condition=groups,
                within=totals, between={k: all_pairs[k] - totals[k] for k in totals},
                within_permutations=sum(counts), central_95=[lower, upper],
                leave_one_out_pct=[min(pct), max(pct)])


def fit(train, test, recenter=False):
    """Two condition means vs the same means plus a shared within-condition slope."""
    assert {r[0] for r in train}.isdisjoint(r[0] for r in test)
    groups = split_rows(train)
    x0 = {g: mean(r[2] for r in block) for g, block in groups.items()}
    y0 = {g: mean(r[3] for r in block) for g, block in groups.items()}
    slope = (sum((x - x0[g]) * (y - y0[g]) for _, g, x, y in train)
             / sum((x - x0[g])**2 for _, g, x, _ in train))
    if recenter:
        # Diagnostic only. Uses all neural summaries in the new cohort,
        # including those of the test subjects, but no recall outcomes.
        x0 = {g: mean(r[2] for r in block) for g, block in split_rows(test).items()}
    return slope, [(abs(y - y0[g]), abs(y - y0[g] - slope*(x - x0[g]))) for _, g, x, y in test]


def errors(pairs):
    return dict(n=len(pairs), baseline_mae_pp=mean(a for a, _ in pairs),
                with_neural_mae_pp=mean(b for _, b in pairs),
                improved=sum(b < a for a, b in pairs), tied=sum(b == a for a, b in pairs))


def transfer(source, target):
    slope, pairs = fit(source, target)
    _, centered = fit(source, target, recenter=True)
    return dict(slope=slope, **errors(pairs), target_centered=errors(centered))


def leave_one_out(rows):
    return errors([fit(rows[:i]+rows[i+1:], [row])[1][0] for i, row in enumerate(rows)])


def calculate(archive):
    with ZipFile(archive) as z:
        a, n = paired(z)
        b, m = paired(z, True)
    return dict(source='10.1038/s41586-024-08168-4', commit=COMMIT,
                first_hour=compare(a, n), wake=compare(b, m),
                errors={'A_loo': leave_one_out(a), 'B_loo': leave_one_out(b),
                        'A_to_B': transfer(a, b), 'B_to_A': transfer(b, a)})


if __name__ == '__main__':
    paths = files(__doc__, INPUTS)
    publish(calculate(paths['Zaki2024.zip']))
