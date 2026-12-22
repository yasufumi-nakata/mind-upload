"""Chemical wiring in two adults and evoked activity in a separate population.

Witvliet et al., Nature (2021), doi:10.1038/s41586-021-03778-8.
Randi et al., Nature (2023), doi:10.1038/s41586-023-06683-4.
Only derived counts are exported. Arrays are indexed [responding, stimulated].
Run with Python 3.11+, h5py, openpyxl and NumPy. See README.md.
"""
from collections import Counter, defaultdict
import csv

import h5py
import numpy as np
from openpyxl import load_workbook

from common import files, publish

TABLES = "https://raw.githubusercontent.com/dwitvliet/nature2021/0646af9d25896ae660f97d462eab2d67282f5625/tables/"
SIGNAL = "https://raw.githubusercontent.com/francescorandi/wormneuroatlas/b2e13d88b670efcb3438aeacba2ad4bd6c383933/wormneuroatlas/data/"
SOURCES = {
    "synapse_count_matrices.xlsx": (TABLES + "synapse_count_matrices.xlsx",
        "bd725d1f6121abeb8ec08d0b80edad94d9e0fea954a8704ee07c7f4be7cebfe6"),
    "synapse_list.csv": (TABLES + "synapse_list.csv",
        "36c431f25e72cd82946239a2eb555c1ed4494a2036092105bd37eb161ecf9340"),
    "randi_fig2.xlsx": ("https://pmc-oa-opendata.s3.amazonaws.com/PMC10632145.1/41586_2023_6683_MOESM5_ESM.xlsx",
        "f02c68c9a2d34fe7b5aa8c7d74d8aca9ea9676d647e794ba99abbbff1b6350e5"),
    "funatlas.h5": (SIGNAL + "funatlas.h5",
        "53a99055667b853e1d3d6be573ec2613d38c9f6989f302ec38ecd38dd50c7975"),
}


def wiring(paths):
    book = load_workbook(paths["synapse_count_matrices.xlsx"], read_only=True, data_only=True)
    with paths["synapse_list.csv"].open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    notes, graphs = [], []
    for name in ("Dataset7", "Dataset8"):
        table = list(book[name].values)
        assert table[0][3] == "Pre" and table[4][0] == "Post"
        pre = list(table[2][3:])
        post = [row[2] for row in table[4:]]
        assert len(pre) == len(set(pre)) == 180 and len(post) == len(set(post)) == 224
        assert set(pre) <= set(post)
        entries = {(src, dst): int(weight) for row, dst in zip(table[4:], post)
                   for src, weight in zip(pre, row[3:]) if weight}
        records = [r for r in rows if r["dataset"] == name]
        weights = Counter((r["pre"], r["post"]) for r in records)
        if entries != weights:
            raise ValueError("The published list and the counts matrix disagree.")
        # One site ID may occur more than once even for the same partner.
        # Model failures of a whole annotation group, preserving all list rows.
        groups = defaultdict(list)
        for row in records:
            groups[row["syn_id"]].append(row)
        assert all(len({r["pre"] for r in block}) == 1 for block in groups.values())
        number = Counter(len(v) for v in groups.values())
        partners = Counter(len({r["post"] for r in v}) for v in groups.values())
        notes.append(dict(dataset=name, rows=len(records), edges=len(entries), site_ids=len(groups),
                          rows_per_id=dict(sorted(number.items())), partners_per_id=dict(sorted(partners.items())),
                          sum_squares=sum(m*m*n for m, n in number.items()),
                          unique_id_partner=sum(m*n for m, n in partners.items()),
                          partner_sum_squares=sum(m*m*n for m, n in partners.items())))
        graphs.append(entries)
        if len(graphs) > 1:
            assert names == pre
        names = pre
    book.close()
    # Cross-check Extended Data 9a. All cells here, including muscles and glia.
    assert len(graphs[0].keys() & graphs[1].keys()) == 454 + 1015
    return names, graphs, notes


def signals(paths):
    book = load_workbook(paths["randi_fig2.xlsx"], data_only=True, read_only=True)
    df, opacity = [list(sheet.values) for sheet in book.worksheets[:2]]
    book.close()
    labels = list(df[0][1:])
    assert labels == list(opacity[0][1:]) == [r[0] for r in df[1:]] == [r[0] for r in opacity[1:]]
    assert len(labels) == len(set(labels))
    with h5py.File(paths["funatlas.h5"], "r") as atlas:
        ids = list(atlas["neuron_ids"].asstr()[:])
        assert len(ids) == len(set(ids))
        assert np.isclose(atlas["wt/q_eq_th"][()], 1.2)
        arrays = [atlas["wt/" + key][:] for key in ("q", "q_eq", "occ1")]
    # A separate audit of the entire figure. Identify the three differently
    # labelled *matrix slots* by matching their row/column opacity profiles to
    # the exactly named cells. This checks data ordering, not anatomical identity.
    intensity = np.array([r[1:] for r in df[1:]], dtype=float)
    opacities = np.array([r[1:] for r in opacity[1:]], dtype=float)
    shown = np.isfinite(intensity)
    np.fill_diagonal(shown, False)
    plain = [i for i, label in enumerate(labels) if label in ids]
    ids_plain = [ids.index(labels[i]) for i in plain]
    predicted = np.clip(1 - 2 * arrays[0], 0, 1)
    slots = {}
    for i, label in enumerate(labels):
        if label in ids:
            continue
        keep = np.r_[shown[i, plain], shown[plain, i]]
        observed = np.r_[opacities[i, plain], opacities[plain, i]][keep]
        matches = [other for j, other in enumerate(ids)
                   if np.allclose(observed, np.r_[predicted[j, ids_plain], predicted[ids_plain, j]][keep],
                                  rtol=0, atol=1e-12)]
        if len(matches) != 1:
            raise ValueError(f"Cannot uniquely reconcile figure slot {label}")
        slots[label] = matches[0]
    order = [ids.index(slots.get(label, label)) for label in labels]
    assert len(set(order)) == len(labels)
    plotted_q = arrays[0][np.ix_(order, order)]
    np.testing.assert_allclose(opacities[shown], np.clip(1 - 2*plotted_q[shown], 0, 1), atol=1e-12, rtol=0)
    np.testing.assert_array_equal(plotted_q[shown] < .05, opacities[shown] > .9)
    blank = ~np.isfinite(intensity) & ~np.eye(len(order), dtype=bool)
    whole = dict(matched_matrix_slots=slots, numeric=int(shown.sum()), blank=int(blank.sum()),
                 detected=int((shown & (plotted_q < .05)).sum()),
                 blank_detected=int((blank & (plotted_q < .05)).sum()),
                 alpha_above_095=int((shown & (opacities > .95)).sum()))
    # Literal name matching avoids silently assigning AWC ON/OFF to L/R.
    names = sorted(set(labels) & set(ids))
    s = np.ix_(*([[labels.index(x) for x in names]] * 2))
    a = np.ix_(*([[ids.index(x) for x in names]] * 2))
    measured = np.isfinite(np.array([r[1:] for r in df[1:]], dtype=float)[s])
    np.fill_diagonal(measured, False)
    alpha = np.array([r[1:] for r in opacity[1:]], dtype=float)[s]
    q, eq, occurrences = [x[a] for x in arrays]
    # Check the plotted alpha, not a second significance test. See the paper's
    # fig2_commands.txt (alpha min 0.5, max 1.0) and funatlas_plot_intensity_map.py.
    for x in (q, eq, alpha):
        assert np.isfinite(x[measured]).all() and 0 <= x[measured].min() <= x[measured].max() <= 1
    np.testing.assert_allclose(alpha[measured], np.clip(1 - 2*q[measured], 0, 1), atol=1e-12, rtol=0)
    assert (occurrences[measured] > 0).all()
    audit = dict(figure_labels=len(labels), whole_figure=whole, matched_atlas_labels=len(names),
                 checked_opacities=int(measured.sum()), detected=int((measured & (q < .05)).sum()),
                 alpha_above_095=int((measured & (alpha > .95)).sum()))
    return names, (measured, q, eq, occurrences), audit


def summarize(paths):
    names, graphs, notes = wiring(paths)
    signal_names, data, audit = signals(paths)
    endpoints = sorted(set(names) & set(signal_names))
    def indices(full):
        idx = [full.index(n) for n in endpoints]
        return np.ix_(idx, idx)

    valid, q, eq, occurrences = [a[indices(signal_names)] for a in data]
    significant = q < .05
    equivalent = eq < .05
    forward = indices(names)

    def count(m):
        return int(np.count_nonzero(m))

    def describe(mask):
        m = valid & mask
        return dict(pairs=count(m), detected=count(m & significant), equivalent=count(m & equivalent),
                    overlap=count(m & significant & equivalent))

    full = [np.array([[g.get((source, target), 0) for source in names] for target in names])
            for g in graphs]
    for a in full:
        np.fill_diagonal(a, 0)
    n7, n8 = [x[forward] for x in full]
    one, both, neither = ((n7 > 0) ^ (n8 > 0)), (n7 > 0) & (n8 > 0), (n7+n8 == 0)
    tiers = {"both": both, "one": one, "neither": neither}
    thresholds = []
    for minimum in range(1, 13):
        left, right = n7 >= minimum, n8 >= minimum
        thresholds.append(dict(minimum=minimum, either=describe(left | right), both=describe(left & right)))

    # Keep all 180 possible relay names, including cells outside the imaging panel.
    def via(graph):
        x = graph.astype(int)
        return (x @ x)[forward] > 0

    a, b = [x > 0 for x in full]
    p, r, same, merged = via(a), via(b), via(a & b), via(a | b)
    groups = {
        "direct": ~neither, "same_relay": neither & same,
        "different_relays": neither & p & r & ~same,
        "one_map": neither & (p ^ r), "mixed_only": neither & merged & ~p & ~r,
        "beyond_two": neither & ~merged,
    }
    assert (sum(groups.values()) == 1).all()
    def example(source, relay, target):
        i, j = endpoints.index(target), endpoints.index(source)
        assert valid[i,j] and groups["mixed_only"][i,j]
        legs = [dict(first=g.get((source, relay), 0), second=g.get((relay, target), 0)) for g in graphs]
        assert legs[0]["first"] and legs[1]["second"]
        return dict(source=source, relay=relay, target=target, legs=legs,
                    observations=int(occurrences[i,j]), q=round(float(q[i,j]), 8))

    # Sensitivity checks describe these measurements, without treating pairs
    # that share the same neuron or animal as independent replicates.
    repeated = {str(k): {key: describe(mask & (occurrences >= k)) for key,mask in tiers.items()}
                for k in (1, 3, 5, 10)}
    fixed_total = {str(k): {key: describe(mask & (n7+n8 == k)) for key,mask in tiers.items() if key != "neither"}
                   for k in (2, 3, 4)}
    changes = []
    for idx in range(len(endpoints)):
        keep = np.ones_like(valid)
        keep[idx,:] = keep[:,idx] = False
        u, v = describe(both & keep), describe(one & keep)
        changes.append(100 * (u["detected"]/u["pairs"] - v["detected"]/v["pairs"]))
    return dict(audit=audit, matrices=notes, relays=len(names), endpoints=len(endpoints),
                all=describe(True), direct={key: describe(m) for key,m in tiers.items()},
                thresholds=thresholds, paths={key: describe(m) for key,m in groups.items()},
                example=example("RMDR", "RIMR", "AVAR"), minimum_observations=repeated,
                total_synapses=fixed_total,
                leave_one_endpoint_out_pp=[round(min(changes),4),round(max(changes),4)])


if __name__ == "__main__":
    publish(summarize(files("Two adult connectomes and an evoked response map", SOURCES)))
