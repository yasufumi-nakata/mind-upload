"""Compare automatic anatomical and functional proposals on the very same unit pairs.

Never merge functional observations using manual labels before matching.
Manual labels define the benchmark and score the proposals afterward.
"""
from collections import Counter
from itertools import combinations

import numpy as np
import pandas as pd

from alignment import INPUTS as LINK_TABLES
from catalogue import LEVELS
from common import files, publish
from film import SCANS, MANUAL
from microns import UNIT, frame
from recognition import FEATURES

COMBINED = "coregistration_auto_phase3_fwd_apl_vess_combined_v2"
AUTO = "v1507_" + COMBINED + "_merged.csv.gz"
INPUTS = {**{k: v for k, v in FEATURES.items() if "locations" not in k},
          **{k: LINK_TABLES[k] for k in (MANUAL, AUTO)}}


def rates(value):
    v = dict(value)
    v["precision"] = v["hits"] / v["links"] if v["links"] else None
    v["recall"] = v["hits"] / v["reference"] if v["reference"] else None
    return v


def score(a, b):
    x, y = a[0], b[0]
    sim = b[1] @ a[1].T
    row = np.arange(len(y))
    best = np.argmax(sim, axis=1)
    reverse = np.argmax(sim, axis=0)
    best_value = sim[row, best].copy()
    sim[row, best] = -np.inf
    gap = best_value - sim.max(axis=1)
    feature = np.zeros_like(sim, dtype=bool)
    feature[row, best] = (gap >= LEVELS["gap"]) & (reverse[best] == row)
    auto = y.auto.to_numpy()[:, None] == x.auto.to_numpy()[None, :]
    # Reveal manual labels for scoring, including simultaneous links to a different nucleus.
    reference = y.manual.to_numpy()[:, None] == x.manual.to_numpy()[None, :]
    anchored = (y.manual == y.auto).to_numpy()[:, None] & (x.manual == x.auto).to_numpy()[None, :]
    r = int(reference.sum())
    groups = dict(anatomy=auto, function=feature, agree=auto & feature, either=auto | feature,
                  anatomy_only=auto & ~feature, function_only=feature & ~auto)
    out = {k: dict(reference=r, links=int(sel.sum()), hits=int((sel & reference).sum()),
                   wrong_anchor=int((sel & auto & reference & ~anchored).sum())) for k, sel in groups.items()}
    assert out["either"]["hits"] <= r
    return out


def load(paths):
    model = pd.read_csv(paths["readout-units.csv"]).reset_index(names="readout")
    data = pd.read_csv(paths["readout-metadata.csv"])
    assert data.animal_id.unique().tolist() == [17797] and len(data) == 13
    features = np.load(paths["readout-readout_weights.npy"], mmap_mode="r", allow_pickle=False)
    assert features.shape == (len(model), 512)
    m = frame(paths, 1507)
    auto = frame(paths, 1507, COMBINED)
    both = model.merge(m[UNIT + ["target_id"]], on=UNIT, validate="1:1").merge(
        auto[UNIT + ["target_id"]], on=UNIT, validate="1:1")
    both = both.rename(columns={"target_id_x": "manual", "target_id_y": "auto"})
    scans = {}
    for (s, k), x in both.groupby(UNIT[:2]):
        w = features[x.readout.to_numpy()].astype(np.float64)
        scans[f"{s}_{k}"] = (x, w / np.linalg.norm(w, axis=1, keepdims=True))
    assert len(scans) == 13
    return scans


def evaluate(scans, omit=False):
    old = set().union(*(set(scans[k][0].manual) for k in SCANS)) if omit else set()
    later = {}
    for k, (table, vec) in scans.items():
        if k in SCANS:
            continue
        keep = ~table.manual.isin(old)
        later[k] = table.loc[keep], vec[keep.to_numpy()]
    summaries = {}
    for i, j in combinations(later, 2):
        summaries[i + "-" + j] = score(later[i], later[j])
    assert len(summaries) == 45
    total = {name: Counter() for name in next(iter(summaries.values()))}
    zero = {name: 0 for name in total}
    size = 0
    for row in summaries.values():
        if row["agree"]["reference"] == 0:
            size += 1
            for name in total:
                zero[name] += row[name]["links"]
        for name, data in row.items():
            total[name].update(data)
    return dict(observations=sum(len(z[0]) for z in later.values()),
                nuclei=len(set().union(*(set(z[0].manual) for z in later.values()))),
                no_shared=size, proposals_without_reference=zero,
                aggregate={name: rates(count) for name, count in total.items()}, by_pair=summaries)


def main():
    scans = load(files(__doc__, INPUTS))
    publish(dict(all_observations=evaluate(scans), new_nuclei=evaluate(scans, True),
                 development_example=score(scans["4_7"], scans["8_5"])))


if __name__ == "__main__":
    main()
