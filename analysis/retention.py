"""Synaptic sampling in Lin et al., bioRxiv v1, Fig. 5M.

The only inputs are the denominators and percentages printed in the
preprint (10.64898/2025.12.09.692927, pp. 8, 31–33). The paper groups
spines across mice. Enumerate what those totals allow without guessing
any actual mouse's observations. This is a sensitivity analysis.
"""
from fractions import Fraction
from itertools import combinations
from math import comb

from common import publish


def allocations(total, parts, minimum):
    """Ordered integer compositions with a common lower bound."""
    residual = total - minimum * parts
    for cuts in combinations(range(1, residual + parts), parts - 1):
        bounds = (0, *cuts, residual + parts)
        yield tuple(y - x - 1 + minimum for x, y in zip(bounds, bounds[1:]))


def printed_count(n, percent):
    (k,) = (k for k in range(n + 1) if f"{100*k/n:.2f}" == percent)
    return k


def possibilities(k, n, animals, ratio):
    """Each represented mouse contributes at least one spine."""
    for sizes in allocations(n, animals, 1):
        if ratio and max(sizes) > min(sizes) * ratio:
            continue
        for positives in allocations(k, animals, 0):
            if any(h > m for h, m in zip(positives, sizes)):
                continue
            mean = sum(Fraction(h, m) for h, m in zip(positives, sizes)) / animals
            yield mean, [f"{h}/{m}" for h, m in zip(positives, sizes)]


def limits(group, ratio):
    rows = list(possibilities(*group, ratio))
    low, left = min(rows)
    high, right = max(rows)
    return dict(lo_pct=float(100 * low), hi_pct=float(100 * high),
                example_lo=left, example_hi=right, feasible_allocations=len(rows))


def exact(a, b):
    """Two-sided Fisher test for a 2x2 spine table. No adjustment for nesting."""
    x, m, _ = a
    y, n, _ = b
    k = x + y
    observed = comb(m, x) * comb(n, y)
    weights = [comb(m, i) * comb(n, k-i) for i in range(max(0, k-n), min(k, m) + 1)]
    assert sum(weights) == comb(m + n, k)
    return sum(w for w in weights if w <= observed) / sum(weights)


def calculate():
    tagged = (printed_count(12, "33.33"), 12, 2)
    random = (printed_count(60, "3.33"), 60, 3)
    ranges = []
    for cap in (1, 2, 4, None):
        a, b = limits(tagged, cap), limits(random, cap)
        ranges.append(dict(max_sample_ratio=cap, clustered=a, random=b,
                           difference_pp=[a['lo_pct'] - b['hi_pct'], a['hi_pct'] - b['lo_pct']]))
    return dict(source="10.64898/2025.12.09.692927 v1 Fig. 5M",
                fields=["spines_on_multi_synaptic_boutons", "spines", "mice"],
                clustered=tagged, random=random, fisher_spines=exact(tagged, random),
                equal_mouse_sensitivity=ranges)


if __name__ == "__main__":
    publish(calculate())
