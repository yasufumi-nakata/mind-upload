"""Freeze two thresholds, then try to link the other ten MICrONS scans.

The three scans used to develop and inspect the rule are excluded. Repeat
after excluding all of their nuclei as well. The animal and model are shared.
"""
from itertools import combinations

import numpy as np

from common import files, publish
from film import MANUAL, SCANS
from pairing import INPUTS as MANUALS
from recognition import FEATURES, collect
from rejection import search, evaluate

INPUTS = {**FEATURES, MANUAL: MANUALS[MANUAL]}
LEVELS = {"gap": .06, "score": .43}


def assess(scans, omitted):
    selected = {}
    for key, values in scans.items():
        if key in SCANS:
            continue
        keep = ~values["table"].index.isin(omitted)
        selected[key] = dict(table=values["table"][keep], weights=values["weights"][keep])
    assert len(selected) == 10
    pair_results, rows = {}, []
    for a, b in combinations(selected, 2):
        r = search(selected[a], selected[b], signals=False)
        rows.append(r)
        report = evaluate(r, LEVELS)
        pair_results[a + "-" + b] = dict(
            source=len(selected[a]["table"]), targets=len(r["present"]),
            shared=int(r["present"].sum()), proposed=report["both"]["accepted"],
            correct=report["both"]["hits"], wrong=report["both"]["wrong"],
            absent=report["both"]["absent_accepted"])
    all_rows = {k: np.concatenate([r[k] for r in rows]) for k in rows[0]}
    zero = [x for x in pair_results.values() if x["shared"] == 0]
    return dict(removed=len(omitted), nuclei=len(set.union(*(set(x["table"].index) for x in selected.values()))),
                pairs=pair_results, zero_pairs=len(zero), zero_queries=sum(x["targets"] for x in zero),
                zero_proposed=sum(x["proposed"] for x in zero), aggregate=evaluate(all_rows, LEVELS))


def main():
    scans = collect(files(__doc__, INPUTS), activity=False)
    old = set.union(*(set(scans[k]["table"].index) for k in SCANS))
    # The same reference experiment must be recovered by the lighter data loader.
    a, b, c = (scans[k] for k in SCANS)
    assert evaluate(search(a, b, signals=False), LEVELS)["both"]["hits"] == 117
    assert evaluate(search(a, c, signals=False), LEVELS)["both"]["hits"] == 272
    publish(dict(levels=LEVELS, held_scans=assess(scans, set()), held_nuclei=assess(scans, old)))


if __name__ == "__main__":
    main()
