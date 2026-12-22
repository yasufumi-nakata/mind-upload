"""Bulk rescaling and subcellular geometry, using Korogod et al. (2015).

Use three separate summaries. Never join rows between workbooks. The
rescaling calculation uses group averages with explicit assumptions and
does not infer a before/after transformation of an individual synapse.
"""
from math import prod
from statistics import mean, median
import warnings

from openpyxl import load_workbook

from common import files, publish


INPUTS = {
    "elife05793s001.xlsx": (
        "https://pmc-oa-opendata.s3.amazonaws.com/PMC4530226.1/elife05793s001.xlsx",
        "7bfe18e66c634d46b107b838d50da427d150999a88dc258d530a58f100cb83fa",
    ),
    "elife05793s002.xlsx": (
        "https://pmc-oa-opendata.s3.amazonaws.com/PMC4530226.1/elife05793s002.xlsx",
        "3904d1ac935ba02ec0bac6b19ad73fb9000b5f0b9ead7108ace0d2a1020de91d",
    ),
    "elife05793s005.xlsx": (
        "https://pmc-oa-opendata.s3.amazonaws.com/PMC4530226.1/elife05793s005.xlsx",
        "53a252a9ef815ae623352dbfaadd5f0bedf82ae3604d88dfd37a58c453d5e7cf",
    ),
}


def sheet(path):
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        # These legacy Excel files include optional formatting extensions.
        # Read the given cells, never resave the source workbooks.
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", "Unknown extension is not supported", UserWarning)
            return list(book.active.values)
    finally:
        book.close()


def bulk(one, two):
    def depth(c, count):
        return mean(row[c] for row in one[3:3 + count])

    def axis(start, count):
        return mean(mean(row[5:8]) for row in one[start - 1:start - 1 + count])

    axes = dict(depth=depth(2, 14) / depth(1, 6),
                rostrocaudal=axis(19, 4) / axis(6, 4),
                mediolateral_and_diagonals=axis(24, 6) / axis(11, 6))
    factor = prod(axes.values())
    ecs = {}
    for condition, offset, summary in [("cryo", 9, one[16][11]), ("chemical", 4, one[16][10])]:
        ecs[condition] = dict(row_mean_pct=mean(r[10] for r in one[offset:offset + 4]),
                              sheet_summary_pct=summary)
    cryo, chem = (mean(r[i] for r in two[3:7]) for i in (1, 2))
    return dict(axes=axes, volume_proxy=factor, extracellular_fraction=ecs,
                density_per_um3=dict(cryo=cryo, chemical=chem,
                                     ratio=chem / cryo, corrected_chemical=chem * factor,
                                     corrected_ratio=chem * factor / cryo,
                                     matching_volume_fraction=cryo / chem))


def gaps(two, scale):
    def distribution(x):
        return dict(n=len(x), mean_nm=mean(x), median_nm=median(x),
                    below_nm={str(t): sum(a < t for a in x) for t in (25, 50, 100, 150, 200)})
    def distances(col):
        return [1000 * row[col] for row in two[27:101] if row[col] is not None]

    c, f = distances(1), distances(2)
    assert (len(c), len(f)) == (74, 73)
    return dict(cryo=distribution(c), chemical=distribution(f),
                sheet_means_nm=[1000 * two[103][i] for i in (1, 2)],
                chemical_isotropic=distribution([v / scale ** (1/3) for v in f]),
                linear_factor=scale ** (1/3), ratio_of_means=mean(f) / mean(c))


def shells(five):
    """Use the supplied normalised densities in the common five 30 nm bins."""
    out = {}
    for label, col, n in [("cryo", 0, 34), ("chemical", 7, 35)]:
        rows = [r[col + 1:col + 6] for r in five[47:82] if r[col] is not None]
        assert len(rows) == n and all(len(r) == 5 and min(r) >= 0 and sum(r) > 0 for r in rows)
        totals = [sum(r) for r in rows]
        densities = [mean(v) for v in zip(*rows)]
        out[label] = dict(rows=n, per_um=densities, first_bin_empty=sum(r[0] == 0 for r in rows),
                          mean_within_30_fraction=mean(r[0] / sum(r) for r in rows),
                          fraction_of_means=densities[0] / mean(totals),
                          cumulative=[mean(sum(r[:k]) for r in rows) for k in range(1, 6)])
    return out


if __name__ == "__main__":
    sources = files(__doc__, INPUTS)
    one, two, five = [sheet(sources[name]) for name in INPUTS]
    tissue = bulk(one, two)
    publish(dict(tissue=tissue, gaps=gaps(two, tissue["volume_proxy"]), vesicles=shells(five)))
