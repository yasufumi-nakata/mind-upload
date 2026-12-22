"""Can postsynaptic recordings fill in a masked sender's response to the same movies?

All joins are within one mouse at release 1507. An absent edge in this sample is a
control selection rule, not anatomical evidence of absence. Controls never reuse
a sender nucleus. Every recipient contributes one unit vector regardless of scans.
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist

from common import files, publish
from film import SCANS, COORDS, nuclei, geometry, standard, INPUTS as MOVIES
from targets import source, senders, load_table, AREAS, STRATEGY, INPUTS as TABLES

INPUTS = {
    **MOVIES, **TABLES,
    "v1507_synapses_with_axon_proofreading.csv.gz": (
        "https://storage.googleapis.com/mat_dbs/public/minnie65_phase3_v1/v1507/synapses_with_axon_proofreading.csv.gz?generation=1754024770960547",
        "3f0841cafb39531e9b42d8a936211da66db9f09cea96c74ec88e0d05e3d06fd5",
    ),
    "v1507_synapses_with_axon_proofreading_header.csv": (
        "https://storage.googleapis.com/mat_dbs/public/minnie65_phase3_v1/v1507/synapses_with_axon_proofreading_header.csv?generation=1754021746518706",
        "e9265a2ba4537ebe095f8b3f9136b0f11d996b451a01884c9025a1652f8ef597",
    ),
}
SYNAPSES = 'synapses_with_axon_proofreading'
PRE, POST = 'pre_pt_root_id', 'post_pt_root_id'


def anatomy(paths):
    a = load_table(paths, AREAS)
    s = load_table(paths, STRATEGY).query("status_axon == 't'")
    syn = load_table(paths, SYNAPSES)
    assert a.target_id.is_unique and s.pt_root_id.is_unique and syn.id.is_unique
    assert set(syn[PRE]) == set(s.pt_root_id) and (syn[PRE] > 0).all()
    assert (syn.strategy_axon == syn[PRE].map(s.set_index("pt_root_id").strategy_axon)).all()
    equal = syn[PRE] == syn[POST]
    counts = dict(rows=len(syn), axons=len(s), same_root=int(equal.sum()),
                  missing=int((syn[POST] == 0).sum()))
    return (a.set_index('target_id'), senders(source(paths)).target_id,
            syn.loc[~equal & (syn[POST] != 0), [PRE, POST]], syn.loc[equal, PRE].value_counts(), counts)


def recordings(paths, areas, listed):
    scans, vectors = [], []
    for code in SCANS:
        rows, signals = nuclei(paths, code)
        scans.append(rows.assign(scan=code))
        vectors.append(standard(signals))
    table = pd.concat(scans)
    # Check co-registration keys and coordinates before dropping the single unmapped root.
    assert table.groupby(level=0)[COORDS + ['pt_root_id']].nunique().max().max() == 1
    rows = table[~table.index.duplicated()].copy()
    assert rows.pt_root_id.is_unique and (areas.loc[rows.index].pt_root_id == rows.pt_root_id).all()
    rows["area"] = areas.loc[rows.index].tag
    rows["listed"] = rows.index.isin(listed)
    rows["scans"] = table.groupby(level=0).scan.agg("|".join)
    raw = np.concatenate(vectors)
    z = np.zeros((len(rows), raw.shape[1]))
    np.add.at(z, rows.index.get_indexer(table.index), raw)
    valid = rows.pt_root_id.to_numpy() != 0
    pooled = standard(z[valid])
    return rows.loc[valid], pooled, [(b, u) for b, u in zip(scans, vectors)], dict(
        nuclei=len(rows), unmapped=int((~valid).sum()), valid=int(valid.sum()), listed=int(rows.listed[valid].sum()))


@dataclass
class Group:
    sender: int
    recipients: np.ndarray
    contacts: np.ndarray
    matched: np.ndarray
    nearest: np.ndarray
    displacement: np.ndarray
    self_rows: int


def groups(rows, clean, duplicates):
    roots = rows.pt_root_id
    ids = pd.Index(roots)
    links = clean[clean[PRE].isin(ids) & clean[POST].isin(ids)]
    coordinates = geometry(rows)
    strata = rows.area + "/" + rows.scans
    for root, block in links.groupby(PRE):
        sender = ids.get_loc(root)
        counts = block[POST].value_counts().sort_index()
        dest = ids.get_indexer(counts.index)
        assert (dest >= 0).all() and sender not in dest
        # Neither the sender nor any measured recipient is eligible as a control.
        pool = np.ones(len(rows), dtype=bool)
        pool[np.r_[sender, dest]] = False
        choices = np.flatnonzero(pool)
        dist = cdist(coordinates[dest], coordinates[choices])
        equal = strata.iloc[dest].to_numpy()[:, None] == strata.iloc[choices].to_numpy()
        # First maximize matches in the same area and scan set. For a sender with
        # insufficient support, record the lack of a complete matched control.
        chosen, other = linear_sum_assignment(np.where(equal, dist, 1e8))
        assert np.array_equal(chosen, np.arange(len(dest)))
        matched = choices[other] if equal[chosen, other].all() else np.array([], dtype=int)
        close = cdist(coordinates[[sender]], coordinates[choices])[0]
        nearest = choices[np.argsort(close, kind="stable")[:len(dest)]]
        yield Group(sender, dest, counts.to_numpy(), matched, nearest,
                    dist[chosen, other] if matched.size else np.array([]), int(duplicates.get(root, 0)))


def corr(x, y):
    return float(x @ y / np.linalg.norm(y))


def test(rows, z, sets):
    out = []
    total = np.sum(z, axis=0)
    for g in sets:
        x = z[g.sender]
        y = z[g.recipients]
        avg = y.sum(axis=0)
        weighted = g.contacts @ y
        rolled = np.roll(avg.reshape(6, -1), 1, axis=0).ravel()
        d = dict(listed=bool(rows.listed.iloc[g.sender]), k=len(y), n=int(g.contacts.sum()),
                 selected=corr(x, avg), mean_pair=float(np.mean(y @ x)), weighted=corr(x, weighted),
                 nearest=corr(x, z[g.nearest].sum(axis=0)), population=corr(x, total - x),
                 rotated=corr(x, rolled), self_rows=g.self_rows,
                 # Invalid benchmark. Use only to measure leakage from retaining same-ID rows.
                 leaked=corr(x, weighted + g.self_rows * x))
        if g.matched.size:
            d["matched"] = corr(x, z[g.matched].sum(axis=0))
            d["matched_pair"] = float(np.mean(z[g.matched] @ x))
        out.append(d)
    return pd.DataFrame(out)


def summarize(df):
    result = dict(senders=len(df), contacts=int(df.n.sum()), pairs=int(df.k.sum()),
                  median_k=float(df.k.median()), maximum=int(df.k.max()))
    for key in ("selected", "weighted", "nearest", "population", "rotated", "leaked", "mean_pair",
                "matched", "matched_pair"):
        sub = df.dropna(subset=[key])
        if not len(sub):
            continue
        base = "weighted" if key == "leaked" else "mean_pair" if key == "matched_pair" else "selected"
        diff = sub[base] - sub[key]
        result[key] = dict(n=len(sub), median=float(sub[key].median()), mean=float(sub[key].mean()),
                           baseline_median=float(sub[base].median()), median_difference=float(diff.median()),
                           baseline_higher=int((diff > 1e-10).sum()), baseline_lower=int((diff < -1e-10).sum()))
    return result


def main():
    paths = files(__doc__, INPUTS)
    a, listed, clean, same, counts = anatomy(paths)
    rows, z, _, n = recordings(paths, a, listed)
    sets = list(groups(rows, clean, same))
    results = test(rows, z, sets)
    distance = np.concatenate([g.displacement for g in sets])
    matched = dict(n=len(distance), median=float(np.median(distance)), p90=float(np.quantile(distance, .9)))
    out = dict(anatomy=counts, records=n, matched_distance_um=matched)
    for name, df in (("all", results), ("listed", results[results.listed]), ("others", results[~results.listed]),
                     ("has_same_root", results[results.self_rows > 0]),
                     ("complete", results.dropna(subset=["matched"])),
                     *((f"min{k}", results[results.k >= k]) for k in (2, 5, 8, 10, 20))):
        out[name] = summarize(df)
        out[name]["same_id_rows"] = int(df.self_rows.sum())
    publish(out)


if __name__ == "__main__":
    main()
