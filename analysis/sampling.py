"""Exact equal-subset pooling curves for repeat-averaged MICrONS movie responses.

The metric is a SINGLE correlation after concatenating all k-subsets (with
the same sender trace repeated for each). It is not a mean of correlations.
Averaging the k unit-length recipients or summing them gives the same score.
"""
from itertools import combinations

import numpy as np
import pandas as pd

from common import files, publish
from partners import INPUTS, anatomy, recordings, groups, corr


def pool(k, a, b):
    return np.sqrt(k) * a / np.sqrt(1 + (k - 1) * b)


def curve(x, y, sizes):
    n = len(y)
    s = y.sum(axis=0)
    a = float(x @ s / n)
    b = float((s @ s - n) / (n * (n - 1)))
    assert n >= max(sizes) and abs(pool(n, a, b) - corr(x, s)) < 1e-10
    return {"k" + str(k): float(pool(k, a, b)) for k in sizes} | {
        "b": b, "all": float(pool(n, a, b)), "gain": float(pool(max(sizes), a, b) - a),
        "factor": float(np.sqrt(max(sizes) / (1 + (max(sizes) - 1) * b)))}


def direct_check(x, y):
    # Independent small-panel check, without applying the analytic identity.
    y = y[:8]
    estimates = curve(x, y, range(1, 9))
    error = 0.
    for k in range(1, 9):
        idx = np.asarray(list(combinations(range(len(y)), k)))
        signal = y[idx].sum(axis=1).ravel()
        pooled = corr(np.tile(x, len(idx)) / np.sqrt(len(idx)), signal)
        error = max(error, abs(pooled - estimates["k" + str(k)]))
    assert error < 1e-10


def run(z, batch, sizes):
    cuts = [g for g in batch if len(g.recipients) >= max(sizes) and len(g.matched)]
    result = dict(senders=len(cuts), pairs=sum(len(g.recipients) for g in cuts))
    scores = {}
    for field in ("recipients", "matched", "nearest"):
        frame = pd.DataFrame([curve(z[g.sender], z[getattr(g, field)], sizes) for g in cuts])
        scores[field] = frame
        result[field] = dict(median=frame.median().to_dict(), positive=int((frame.k1 > 0).sum()),
                             positive_b=int((frame.b > 0).sum()))
    for name in ("matched", "nearest"):
        result["relative_to_" + name] = {}
        for key in ["k" + str(k) for k in sizes] + ["all", "gain", "b"]:
            diffs = scores["recipients"][key] - scores[name][key]
            result["relative_to_" + name][key] = dict(
                median=float(diffs.median()), higher=int((diffs > 1e-10).sum()),
                lower=int((diffs < -1e-10).sum()))
    return result


def main():
    paths = files(__doc__, INPUTS)
    a, listed, clean, same, _ = anatomy(paths)
    rows, z, _, _ = recordings(paths, a, listed)
    batch = list(groups(rows, clean, same))
    for g in batch:
        if len(g.recipients) >= 8:
            direct_check(z[g.sender], z[g.recipients])
    out = {}
    for maximum in (4, 8, 16, 32):
        sizes = [k for k in (1, 2, 4, 8, 16, 32) if k <= maximum]
        out[str(maximum)] = run(z, batch, sizes)
    publish(out)


if __name__ == "__main__":
    main()
