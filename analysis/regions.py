"""Region contrast after storage, calculated on public GSE325022 counts.

Pooled tissue, technical repeats. These descriptive counts of retained contrasts
neither estimate preservation of individual identity nor test differential expression.
"""
from itertools import product

import numpy as np
from openpyxl import load_workbook

from common import files, publish

INPUTS = {
    "cortex.xlsx": (
        "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE325nnn/GSE325022/suppl/GSE325022_cleaned_rna_seq_CORTEX_1_.xlsx",
        "ae24f43b97cef7239f35bb1b599731be97c94ff0efe875725b696ef5633ba482",
    ),
    "hippocampus.xlsx": (
        "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE325nnn/GSE325022/suppl/GSE325022_official_hippocampus_readcounts.xlsx",
        "87e21a8e22aab4bd99503a102bb8a9a993f2c618f5cc56970a428f2b9e28cb49",
    ),
}


def load(path, region):
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = book.active.values
        header = next(rows)
        labels = [region + method + str(j) + " Read Count" for method in "FSV" for j in (1, 2, 3)]
        order = [header.index(k) for k in labels]
        assert len(set(order)) == 9
        names, values = [], []
        for row in rows:
            names.append(row[0])
            values.append([row[i] for i in order])
        arr = np.array(values, dtype=float)
        assert all(names) and len(set(names)) == len(names)
        assert np.all(np.isfinite(arr)) and np.all(arr >= 0)
    finally:
        book.close()
    # Keep the fractional counts as deposited. Scale against the original
    # library totals before matching gene symbols across regions.
    return names, arr * 1e6 / arr.sum(axis=0)


def contrasts(fresh, floor, fold):
    high_is_cortex = fresh[0] > fresh[1]
    selected = (fresh.min(axis=0) >= floor) & (fresh.max(axis=0) >= fold * fresh.min(axis=0))
    return selected, high_is_cortex


def compare(test, mask, cortex, fold):
    higher, lower = np.where(cortex, test, test[::-1])
    direction = mask & (higher > lower)
    large = direction & (higher >= fold * lower)
    return dict(direction=int(direction.sum()), magnitude=int(large.sum()),
                equal=int((mask & (higher == lower)).sum()))


def leave_out(samples, floor, fold):
    # samples[region, gene, condition (F/S/V), technical reaction]
    # Choose two fresh reactions in each region, check the third in each.
    # For each fresh selection and preservation method, assess all 3x3
    # ways of omitting one technical repeat in each stored region.
    pairs = list(product(range(3), repeat=2))
    others = (samples.sum(axis=3, keepdims=True) - samples) / 2
    rows = dict(fresh=[], snap=[], vitrified=[])
    for c, h in pairs:
        train = np.stack([others[0, :, 0, c], others[1, :, 0, h]])
        sel, cortex = contrasts(train, floor, fold)
        n = int(sel.sum())
        test = np.stack([samples[0, :, 0, c], samples[1, :, 0, h]])
        rows["fresh"].append(dict(n=n, **compare(test, sel, cortex, fold)))
        for i, key in enumerate(("snap", "vitrified"), 1):
            for a, b in pairs:
                test = np.stack([others[0, :, i, a], others[1, :, i, b]])
                rows[key].append(dict(n=n, **compare(test, sel, cortex, fold)))
    result = {}
    for key, runs in rows.items():
        result[key] = dict(combinations=len(runs), minimum_n=min(t["n"] for t in runs),
                           maximum_n=max(t["n"] for t in runs))
        for metric in ("direction", "magnitude"):
            fraction = [row[metric] / row["n"] for row in runs]
            result[key][metric] = [min(fraction), max(fraction)]
    return result


def levels(m, floor, fold):
    """Check the level within each tissue separately from the contrast."""
    sel, cortex = contrasts(m[:, :, 0], floor, fold)
    fresh = m[:, sel, 0]
    result = {}
    for i, key in enumerate(("snap", "vitrified"), 1):
        test = m[:, sel, i]
        a, b = np.where(cortex[sel], test, test[::-1])
        strong = (a >= fold * b) & (a > b)
        ratio = test / fresh
        rows = []
        for r in (1.1, 1.25, 1.5, 2):
            within = (ratio.min(axis=0) >= 1 / r) & (ratio.max(axis=0) <= r)
            both_shift = (ratio.max(axis=0) < 1 / r) | (ratio.min(axis=0) > r)
            rows.append(dict(factor=r, within=int(within.sum()), retained=int(strong.sum()),
                             intersection=int((within & strong).sum()),
                             retained_outside=int((strong & ~within).sum()),
                             retained_both_shifted_same_way=int((strong & both_shift).sum())))
        result[key] = rows
    return result


def summarise(m, floor, fold):
    fresh = m[:, :, 0]
    mask, cortex = contrasts(fresh, floor, fold)
    result = dict(floor_cpm=floor, fold=fold,
                  meets_floor=int((fresh.min(axis=0) >= floor).sum()), selected=int(mask.sum()))
    for group, use in (("both_regions", mask), ("higher_cortex", mask & cortex),
                       ("higher_hippocampus", mask & ~cortex)):
        result[group] = dict(n=int(use.sum()), snap=compare(m[:, :, 1], use, cortex, fold),
                             vitrified=compare(m[:, :, 2], use, cortex, fold))
    return result


def analyse(cortex, hippocampus):
    c, a = load(cortex, "C")
    h, b = load(hippocampus, "H")
    common, ci, hi = np.intersect1d(c, h, return_indices=True)
    samples = np.stack((a[ci], b[hi])).reshape(2, len(common), 3, 3)
    avg = samples.mean(axis=3)
    out = dict(cortex=len(c), hippocampus=len(h), shared=len(common),
               matching_row_numbers=int((ci == hi).sum()), main=summarise(avg, 1, 2),
               sensitivity=[summarise(avg, cut, factor) for cut, factor in
                            ((.5, 2), (5, 2), (10, 2), (1, 1.5), (1, 4))],
               technical=leave_out(samples, 1, 2), within_region=levels(avg, 1, 2))
    # Changing the denominator to the sum on the intersection only.
    restricted = samples * 1e6 / samples.sum(axis=1, keepdims=True)
    out["rescaled_on_shared"] = summarise(restricted.mean(axis=3), 1, 2)
    return out


if __name__ == "__main__":
    inputs = files(__doc__, INPUTS)
    publish(analyse(inputs["cortex.xlsx"], inputs["hippocampus.xlsx"]))
