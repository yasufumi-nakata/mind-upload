"""Can an earlier recording supply missing visual responses from a later scan?

Select a source cell from the first three movies, then score the three other movies.
Also rotate through all 20 possible three-movie subsets without retuning.
This is transfer of recorded responses to repeated stimuli in the same animal.
"""
from itertools import combinations

import numpy as np

from common import files, publish
from film import SCANS, standard
from recognition import INPUTS, collect, compare


def report(pred, ref):
    change = pred - ref
    return dict(median=float(np.median(pred)), mean=float(np.mean(pred)),
                median_difference=float(np.median(change)), higher=int((change > 1e-10).sum()),
                lower=int((change < -1e-10).sum()))


def score(first, second, match, select, remove_movie_means=False):
    test = sorted(set(range(6)) - set(select))
    q, ref = match["q"], match["reference"]
    source, target = first["trace"], second["trace"][q]
    # Each target is queried independently, including alternative nuclei that
    # are not measured in the later scan. Only each query must have a match.
    train_score = standard(target[:, select]) @ standard(source[:, select]).T
    row = np.arange(len(ref))
    d = match["spatial"].copy()
    d[row, ref] = np.inf
    picks = dict(reference=ref, nearest=np.argmin(d, axis=1),
                 location=match["scores"]["location"].argmax(axis=1),
                 feature=match["scores"]["feature"].argmax(axis=1),
                 response=train_score.argmax(axis=1))
    x, y = source[:, test].copy(), target[:, test].copy()
    if remove_movie_means:
        x -= x.mean(axis=-1, keepdims=True)
        y -= y.mean(axis=-1, keepdims=True)
    baseline = (x.sum(axis=0) - x[ref]) / (len(x) - 1)
    sx, sy = standard(x), standard(y)
    r = {key: np.sum(sx[idx] * sy, axis=1) for key, idx in picks.items()}
    r["population"] = np.sum(standard(baseline) * sy, axis=1)
    r["permuted"] = np.sum(standard(x[ref][:, [1, 2, 0]]) * sy, axis=1)
    summary = {k: report(v, r["reference"]) for k, v in r.items()}
    mismatch = {}
    for k in ("response", "feature"):
        mask = picks[k] != ref
        mismatch[k] = dict(n=int(mask.sum()), reference=float(np.median(r["reference"][mask])),
                           **report(r[k][mask], r["reference"][mask]))
    return dict(select=list(select), test=test, summary=summary, different=mismatch,
                response_hits=int((picks["response"] == ref).sum()))


def main():
    scans = collect(files(__doc__, INPUTS))
    out = {}
    for i, j in combinations(SCANS, 2):
        a, b = scans[i], scans[j]
        link = compare(a, b)
        base = score(a, b, link, [0, 1, 2])
        centered = score(a, b, link, [0, 1, 2], True)
        panels = []
        for qs in combinations(range(6), 3):
            z = score(a, b, link, list(qs)) if qs != (0, 1, 2) else base
            panels.append(dict(select=list(qs), correct=z["response_hits"],
                               **{k: v["median"] for k, v in z["summary"].items()}))
        out[i + "-" + j] = dict(n=len(link["reference"]), fixed=base, within_movie=centered, panels=panels)
    publish(out)


if __name__ == "__main__":
    main()
