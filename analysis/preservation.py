"""Separate recordability, pathway averages and blinded image ratings for R07.

The papers use different species, sample units, interventions and readouts.
No joint probability is estimated. Only the authors' image score sheet is fetched.
"""
import csv
from fractions import Fraction
from itertools import product
from statistics import mean, median

from common import files, publish

RATINGS = {
    "blinded.tsv": (
        "https://raw.githubusercontent.com/andymckenzie/Aldehyde_based_cryopreservation/"
        "3f8b354fb869e2e617995c1ee25656e914d45f36/Cryo%20blinding%20-%20org%20sheet.tsv",
        "7747a377c13137d317a3e64bab4d1541f1011751e31b66e33784bbc8cbdc9ed1",
    ),
}


def physiology():
    # German et al., doi:10.1073/pnas.2516848123. First seven rows of Table S5
    # describe other outcomes. Do not reuse this denominator for the slice study.
    other, unrecordable, recordable = sum([1, 2, 1, 3, 2, 2, 2]), 7, 10
    classified = recordable + unrecordable
    total = classified + other
    counts = dict(total=total, recordable=recordable, non_recordable=unrecordable,
                  other=other, of_all=recordable / total,
                  among_last_two_categories=recordable / classified)
    # Results, Figs 2F and 4G. Percentage of baseline, SEM, slices and mice.
    ca = [157.68, 7.14, 8, 7]
    dg = [125.04, 5.03, 10, 9]
    # Use the published control mean for DG as a common descriptive reference.
    pathways = {}
    for key, ref, test in [
        ("CA1_slice", ca, [138.06, 6.90, 7, 7]),
        ("DG_slice", dg, [147.96, 7.20, 5, 3]),
        ("DG_in_situ", dg, [125.39, 6.10, 9, 4]),
    ]:
        pathways[key] = dict(reference=ref, preserved=test,
                             delta_points=round(test[0] - ref[0], 2))
    # Stress test for the single summary metric. These are site-defined weights.
    a, b = (pathways[k]["delta_points"] for k in ("CA1_slice", "DG_slice"))
    contrasts = []
    for weight in (0, .25, .50, b / (b - a), .75, 1):
        signed = weight * a + (1 - weight) * b
        absolute = weight * abs(a) + (1 - weight) * abs(b)
        contrasts.append(dict(CA1_weight=weight, signed=round(signed, 8),
                              absolute=round(absolute, 8)))
    # Table S7. Use the table's cell counts only for the table's quantities.
    # The main text has a different n for the in situ resting potential.
    intrinsic = {}
    for key, n, rest, capacitance, width in [
        ("CA1_control", 24, -74.66, 82.13, 0.94),
        ("CA1_slice", 13, -74.82, 75.84, 0.83),
        ("DG_control", 32, -85.97, 75.65, 0.82),
        ("DG_slice", 16, -83.17, 58.18, 0.64),
        ("DG_in_situ", 11, -82.15, 64.75, 0.73),
    ]:
        intrinsic[key] = dict(table_n=n, resting_mV=rest, capacitance_pF=capacitance,
                              spike_half_width_ms=width)
    return dict(iterations=counts, LTP=pathways, slice_weighting=contrasts,
                properties=intrinsic)


def score_sheet(path):
    # Garrood et al., doi:10.1371/journal.pone.0344932. Keep both ratings per
    # image. The twelve specimens are all from one dog (refined arm).
    specimens = {}
    with path.open(encoding="utf-8", newline="") as stream:
        rows = csv.reader(stream, delimiter="\t")
        assert next(rows)[2:] == ["number", "m score", "a score"]
        current = None
        for i, (key, _, index, first, second) in enumerate(rows, 1):
            if key:
                assert key not in specimens
                specimens[key] = []
                current = key
            assert current and int(index) == i
            x, y = int(first), int(second)
            assert 1 <= x <= 5 and 1 <= y <= 5
            specimens[current].append((x, y))
    assert set(specimens) == {f"{c}{i}" for c in "cn" for i in range(7, 13)}
    return specimens


def describe(groups, cutoff):
    # Small numerical grades are favourable. At a given threshold an image
    # either meets the condition for both readers, just one, or neither.
    pairs = [p for s in groups for p in s]
    per_specimen = [Fraction(sum(a + b for a, b in s), 2 * len(s)) for s in groups]
    both = [sum(max(a, b) <= cutoff for a, b in s) for s in groups]
    some = sum(min(a, b) <= cutoff < max(a, b) for a, b in pairs)
    return dict(specimens=len(groups), images=len(pairs),
                equal=sum(a == b for a, b in pairs), agree_below_or_at=sum(both),
                split=some, agree_above=len(pairs) - sum(both) - some,
                fraction_by_specimen=float(mean(Fraction(b, len(s)) for b, s in zip(both, groups))),
                grade_mean=float(mean(per_specimen)), grade_median=float(median(per_specimen)))


def ratings(specimens):
    result = {}
    for region, members in [("all", range(7, 13)), ("grey", range(7, 10)), ("white", range(10, 13))]:
        c, n = [[specimens[f"{k}{i}"] for i in members] for k in "cn"]
        region_data = {}
        for cutoff in range(1, 5):
            x, y = describe(c, cutoff), describe(n, cutoff)
            measure = "fraction_by_specimen"
            # Delete one specimen per arm in every possible way, balancing arm sizes.
            # This is a descriptive range of alternative subsets, not an interval estimate.
            gaps = [describe(c[:i] + c[i + 1:], cutoff)[measure]
                    - describe(n[:j] + n[j + 1:], cutoff)[measure]
                    for i, j in product(range(len(c)), range(len(n)))]
            region_data[str(cutoff)] = dict(cryopreserved=x, control=y,
                                            gap=x[measure] - y[measure],
                                            subsets=len(gaps), range_after_deletion=[min(gaps), max(gaps)])
        result[region] = region_data
    return result


if __name__ == "__main__":
    paths = files(__doc__, RATINGS)
    publish(dict(mouse=physiology(), dog=ratings(score_sheet(paths["blinded.tsv"]))))
