"""Retrieve the reference nucleus from every candidate in a separate scan.

The archive contains in-vivo response estimates and separately trained feature
weights. The labels are expert anatomical matches. Query cells have a match
by design. Selection is independent per query, allowing repeated guesses.
"""
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist

from common import files, publish
from film import INPUTS as RAW, SCANS, geometry, nuclei, standard
from microns import UNIT, frame

FEATURES = {
    "readout-units.csv": (
        "https://bossdb-open-data.s3.amazonaws.com/iarpa_microns/minnie/functional_data/digital_twin_properties/v2/readout/units.csv",
        "442806a28efb1759d18d5017c0c8e8eeb00fa87a7cec37c6aa265995433c0b86",
    ),
    "readout-metadata.csv": (
        "https://bossdb-open-data.s3.amazonaws.com/iarpa_microns/minnie/functional_data/digital_twin_properties/v2/readout/metadata.csv",
        "59c4845bf49e3afa837980a8420d1035e8c664c0fff058ebd562441da2b8ca70",
    ),
    "readout-readout_weights.npy": (
        "https://bossdb-open-data.s3.amazonaws.com/iarpa_microns/minnie/functional_data/digital_twin_properties/v2/readout/readout_weights.npy",
        "bc4a93efd627b55c7a9df7d22ae219fbafccbbd921766a283c5720299b6ab5aa",
    ),
    "readout-readout_locations.npy": (
        "https://bossdb-open-data.s3.amazonaws.com/iarpa_microns/minnie/functional_data/digital_twin_properties/v2/readout/readout_locations.npy",
        "4cc563c2c774848108944d81fcebc6f674b025ac5fd05caea5c963ed4f43fc31",
    ),
}

INPUTS = {**FEATURES, **RAW}


def collect(paths, activity=True):
    units = pd.read_csv(paths["readout-units.csv"]).reset_index(names="index_in_model")
    data = pd.read_csv(paths["readout-metadata.csv"])
    weights = np.load(paths["readout-readout_weights.npy"], allow_pickle=False, mmap_mode="r")
    location = np.load(paths["readout-readout_locations.npy"], allow_pickle=False)
    assert weights.shape == (len(units), 512) and location.shape == (len(units), 2)
    manual = frame(paths, 1507)
    features = units.merge(manual[UNIT + ["target_id"]], on=UNIT, validate="1:1")
    result = {}
    for ses, scan in sorted(data[["session", "scan_idx"]].itertuples(index=False, name=None)):
        key = f"{ses}_{scan}"
        if activity and key not in SCANS:
            continue
        selected = features[(features.session == ses) & (features.scan_idx == scan)]
        if activity:
            meta = pd.read_csv(paths[f"m{key}_metadata.csv"])
            assert len(meta.merge(data, validate="1:1")) == 1
            table, trace = nuclei(paths, key)
        else:
            trace = None
            table = selected.groupby("target_id").size().to_frame("records")
        idx = table.index.get_indexer(selected.target_id)
        assert np.all(idx >= 0) and np.all(np.bincount(idx) == table.records)

        def group(array):
            y = np.zeros((len(table), array.shape[1]))
            np.add.at(y, idx, array[selected.index_in_model.to_numpy()])
            return y / table.records.to_numpy()[:, None]

        fw = group(weights)
        result[key] = dict(table=table, trace=trace, xyz=geometry(table) if activity else None,
                           location=group(location),
                           weights=fw / np.linalg.norm(fw, axis=1, keepdims=True))
    return result


def compare(earlier, later):
    first, second = earlier["table"], later["table"]
    q = np.flatnonzero(second.index.isin(first.index))
    reference = first.index.get_indexer(second.index[q])
    assert (reference >= 0).all()
    a, b = earlier["trace"], later["trace"][q]
    spatial = cdist(later["xyz"][q], earlier["xyz"])
    assert np.all(spatial[np.arange(len(q)), reference] == 0)
    scores = {
        "location": -cdist(later["location"][q], earlier["location"]),
        "response": standard(b[:, :3]) @ standard(a[:, :3]).T,
        "feature": later["weights"][q] @ earlier["weights"].T,
    }
    return dict(q=q, reference=reference, spatial=spatial, scores=scores,
                single=(first.records.to_numpy()[reference] == 1) & (second.records.to_numpy()[q] == 1))


def summarize(x):
    ref = x["reference"]
    row = np.arange(len(ref))
    close = x["spatial"] <= 100
    alternatives = close.sum(axis=1) - 1
    out = {}
    for name, s in x["scores"].items():
        true = s[row, ref]
        better = s > true[:, None]
        ties = (s == true[:, None]).sum(axis=1)
        # Stable ID order breaks exact ties in retrieval, but report any ties for auditing.
        rank = 1 + better.sum(axis=1)
        best = s.argmax(axis=1)
        local = np.where(close, s, -np.inf).argmax(axis=1)
        nearby = (better & close).sum(axis=1)
        out[name] = dict(top1=int((best == ref).sum()), top5=int((rank <= 5).sum()),
                         median_rank=float(np.median(rank)), ties_for_true=int((ties > 1).sum()),
                         unique_picks=len(np.unique(best)), among_singles=int(((best == ref) & x["single"]).sum()),
                         local_top1=int(((local == ref) & (alternatives > 0)).sum()),
                         local_under5pct=int(((20 * nearby < alternatives) & (alternatives > 0)).sum()))
    agree = x["scores"]["feature"].argmax(axis=1) == x["scores"]["response"].argmax(axis=1)
    pairs = x["scores"]["feature"].argmax(axis=1) == ref
    return dict(queries=len(ref), candidates=close.shape[1], single_queries=int(x["single"].sum()),
                with_neighbors=int((alternatives > 0).sum()), median_neighbors=float(np.median(alternatives)),
                methods=out, same_choice=int(agree.sum()), same_choice_correct=int((agree & pairs).sum()))


def main():
    p = files(__doc__, INPUTS)
    scans = collect(p)
    groups = {i: s["table"] for i, s in scans.items()}
    report = {i: dict(records=int(t.records.sum()), nuclei=len(t), multiple=int((t.records > 1).sum()))
              for i, t in groups.items()}
    shared = [set(t.index) for t in groups.values()]
    result = {i + "-" + j: summarize(compare(scans[i], scans[j])) for i, j in combinations(SCANS, 2)}
    publish(dict(scans=report, in_all=len(set.intersection(*shared)), unique=len(set.union(*shared)), pairs=result))


if __name__ == "__main__":
    main()
