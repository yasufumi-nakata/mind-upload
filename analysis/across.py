"""Is the ordering of anatomical baselines stable when the recording session changes?

Within each scan pair keep the exact same nuclei in all four assignments. This
controls coverage while exchanging which scan supplies the candidate signals.
"""
from itertools import combinations

import numpy as np
import pandas as pd

from common import files, publish
from film import SCANS, standard
from partners import INPUTS, anatomy, recordings, groups, corr


def measure(x, y, group):
    return dict(recipients=corr(x, y[group.recipients].sum(axis=0)),
                matched=corr(x, y[group.matched].sum(axis=0)),
                nearest=corr(x, y[group.nearest].sum(axis=0)),
                population=corr(x, y.sum(axis=0) - y[group.sender]),
                same=corr(x, y[group.sender]))


def design(pair, masks):
    directions = ["first", "second", "first_to_second", "second_to_first"]
    rows = []
    for g in masks:
        if not g.matched.size:
            continue
        a, b = pair
        data = dict(zip(directions, [measure(x[g.sender], y, g) for x, y in
                                     [(a, a), (b, b), (b, a), (a, b)]]))
        rows.append(data)
    r = {name: pd.DataFrame([d[name] for d in rows]) for name in directions}
    r["within"] = (r["first"] + r["second"]) / 2
    r["across"] = (r["first_to_second"] + r["second_to_first"]) / 2
    summary = {}
    for name, t in r.items():
        rec = t.recipients
        summary[name] = {k: dict(median=float(u.median()), higher=int((rec > u + 1e-10).sum()),
                                 lower=int((rec < u - 1e-10).sum()),
                                 paired_median=float((rec - u).median())) for k, u in t.items()}
    for key in ["nearest", "matched", "population"]:
        d = [r[k].recipients - r[k][key] for k in ["within", "across"]]
        summary["shift_" + key] = dict(median=float((d[1] - d[0]).median()),
                                       improved=int((d[1] - d[0] > 1e-10).sum()),
                                       lost=int(((d[0] > 1e-10) & (d[1] < -1e-10)).sum()),
                                       gained=int(((d[0] < -1e-10) & (d[1] > 1e-10)).sum()))
    return summary


def demean(z):
    x = z.reshape(len(z), 6, -1)
    return standard(x - x.mean(axis=2, keepdims=True))


def main():
    paths = files(__doc__, INPUTS)
    a, listed, clean, same, _ = anatomy(paths)
    rows, _, scans, _ = recordings(paths, a, listed)
    out = {}
    for i, j in combinations(range(len(scans)), 2):
        mask = rows.index.isin(scans[i][0].index) & rows.index.isin(scans[j][0].index)
        selection = rows[mask].copy()
        # All nuclei used in this comparison share the same two selected scans.
        selection["scans"] = "both"
        pair = [z[b.index.get_indexer(selection.index)] for b, z in (scans[i], scans[j])]
        sets = list(groups(selection, clean, same))
        keep = [g for g in sets if g.matched.size]
        out[SCANS[i] + "-" + SCANS[j]] = dict(
            nuclei=len(selection), senders=len(sets), complete=len(keep),
            listed=int(selection.listed.iloc[[g.sender for g in keep]].sum()),
            pairs=sum(len(g.recipients) for g in keep),
            contacts=sum(int(g.contacts.sum()) for g in keep),
            all_movies=design(pair, keep), centered=design(list(map(demean, pair)), keep))
    publish(out)


if __name__ == "__main__":
    main()
