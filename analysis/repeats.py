"""How well does a repeated stimulation predict the later fluorescence change?

Exploratory reanalysis of the processed wild-type text archive of Randi et al.
(Nature 2023, doi:10.1038/s41586-023-06683-4). A recording is the scoring unit.
This test uses no response q-values or anatomical weights.
"""
from collections import Counter, defaultdict
import io
import re
import tarfile

import h5py
import numpy as np

from common import files, publish
from wiring import SOURCES as WIRING

SOURCES = {
    "exported_data.tar.gz": ("https://osf.io/download/9mecf/",
                             "d6e7b3d93175b40b7ae17bde2182835e9c2144388142c522ee9be3832f6ce836"),
    "funatlas.h5": WIRING["funatlas.h5"],
}
WEIGHTS = (0.05, 0.1, 0.2, 0.5, 1.0)


def read(paths):
    """Read only named text members into memory. Never unpack the archive to disk."""
    with h5py.File(paths["funatlas.h5"], "r") as handle:
        names = set(handle["neuron_ids"].asstr()[:])
    records = defaultdict(dict)
    with tarfile.open(paths["exported_data.tar.gz"], "r|gz") as archive:
        for item in archive:
            match = re.fullmatch(r"exported_data/(\d+)_(gcamp|t|labels|stim_volume_i|stim_neurons)\.txt", item.name)
            if not match or not item.isfile():
                continue
            number, key = match.groups()
            with archive.extractfile(item) as stream:
                blob = stream.read()
            if key == "labels":
                value = [x.strip() for x in blob.decode("utf-8").splitlines()]
            else:
                value = np.loadtxt(io.BytesIO(blob), dtype=float if key in ("gcamp", "t") else int)
            assert key not in records[int(number)]
            records[int(number)][key] = value
    assert set(records) == set(range(113))
    return names, dict(sorted(records.items()))


def direction(early, late):
    """Mean sign of the 100 cross-window differences, one value per column."""
    return np.sign(late[:, None, :] - early[None, :, :]).mean(axis=(0, 1))


def events(names, record):
    y, t, labels, times, sources = (record[k] for k in ("gcamp", "t", "labels", "stim_volume_i", "stim_neurons"))
    assert len(y) == len(t) and np.allclose(np.diff(t), .5)
    assert len(times) == len(sources)
    # Record 33 ends with a second entry at frame 39. Sort paired indices.
    # The separation rules below reject all events at duplicated times.
    order = np.argsort(times, kind="stable")
    times, sources = times[order], sources[order]
    assert min(times) >= 0 and max(times) < len(y) and max(sources) < y.shape[1]
    extra = len(labels) - y.shape[1]
    assert extra >= 0 and not any(labels[y.shape[1]:])
    labels = labels[:y.shape[1]]
    freq = Counter(labels)
    allowed = {j: name for j, name in enumerate(labels) if name in names and freq[name] == 1}
    trials = defaultdict(list)
    kept = 0
    for n, (at, source) in enumerate(zip(times, sources)):
        if source not in allowed or at < 20 or at + 10 >= len(y):
            continue
        if (n and at - times[n-1] < 40) or (n+1 < len(times) and times[n+1] - at <= 10):
            continue
        past, pre, post = y[at-20:at-10], y[at-10:at], y[at+1:at+11]
        finite = np.isfinite(np.vstack((past, pre, post))).all(axis=0)
        changes = np.stack([direction(pre, post), direction(past, pre)], axis=1)
        kept += 1
        for col, receiver in allowed.items():
            if source != col and finite[col]:
                trials[allowed[source], receiver].append((int(at), changes[col]))
    return dict(trials=trials, offered=len(times), kept=kept, padding=extra)


def target_trials(trials, minimum_gap, alternative_gap=None):
    """Fix the first and last usable trial of a pair. Match a different input to the same receiver."""
    alternative_gap = minimum_gap if alternative_gap is None else alternative_gap
    by_receiver = defaultdict(list)
    for (src, dst), items in trials.items():
        by_receiver[dst].extend((at, src, change) for at, change in items)
    for (src, dst), items in trials.items():
        if len(items) < 2:
            continue
        first, last = items[0], items[-1]
        if last[0] - first[0] < minimum_gap * 2:
            continue
        others = [entry for entry in by_receiver[dst]
                  if entry[1] != src and last[0] - entry[0] >= alternative_gap * 2]
        if others:
            near = min(others, key=lambda x: (abs(x[0] - first[0]), x[0]))
            yield (src, dst), first[1], near[2], last[1], (last[0]-first[0])/2, (last[0]-near[0])/2


def calibrated(records, peer_by_id, test_parity, scoring, minimum_gap, fixed_pairs):
    """Train the linear readout wholly inside the donor split, excluding self from each mean.

    Post-hoc diagnostic. Split definitions and raw summaries were inspected before fitting.
    """
    training = []
    for i, rec in records.items():
        if i % 2 == test_parity:
            continue
        trials = rec["trials"]
        subset = {x[0] for x in target_trials(trials, minimum_gap)} if fixed_pairs else set()
        rows = []
        for pair, same, other, actual, _, _ in target_trials(trials, minimum_gap, 20 if fixed_pairs else None):
            if fixed_pairs and pair not in subset:
                continue
            controls = [x for j, x in peer_by_id[pair].items() if i != j]
            if len(controls) >= 3:
                rows.append([actual, np.mean(controls, axis=0), same, other])
        if rows:
            training.append(np.asarray(rows))

    def fit(col, features):
        # Include an intercept. The rows for each recording have total weight one.
        def design(mat):
            x = np.column_stack([np.ones(len(mat)), *[mat[:, k, col] for k in features]])
            return x, mat[:, 0, col]

        mats = [design(m) for m in training]
        x = np.vstack([a / np.sqrt(len(a)) for a, _ in mats])
        y = np.concatenate([b / np.sqrt(len(b)) for _, b in mats])
        beta = np.linalg.lstsq(x, y, rcond=None)[0]
        errors = []
        for mat in scoring:
            xx, yy = design(mat)
            errors.append(float(np.mean((yy - xx @ beta)**2)))
        return beta, np.asarray(errors)

    def all_scores(col):
        out = {}
        base = fit(col, [1])[1]
        alt = fit(col, [1, 3])[1]
        for key, cols in {"intercept": [], "peer": [1], "same": [1, 2], "other": [1, 3], "both": [1, 2, 3]}.items():
            coef, errors = fit(col, cols)
            out[key] = dict(coefficients=[round(float(x), 8) for x in coef],
                            loss=round(float(errors.mean()), 8),
                            better_than_peer=int((errors < base).sum()),
                            better_than_other=int((errors < alt).sum()),
                            gain_over_other=round(float((alt-errors).mean()), 8))
        return out
    return dict(train_records=len(training), train_rows=sum(len(m) for m in training),
                response=all_scores(0), preceding=all_scores(1))


def split(records, test_parity=1, minimum_gap=20, include_padding=False, fixed_pairs=False):
    used = {i: r for i, r in records.items() if not r["padding"] or include_padding}
    donors = defaultdict(dict)
    for i, rec in used.items():
        if i % 2 != test_parity:
            for pair, items in rec["trials"].items():
                donors[pair][i] = np.mean([item[1] for item in items], axis=0)
    peer = {pair: np.mean(list(items.values()), axis=0) for pair, items in donors.items() if len(items) >= 3}
    scoring = []
    gaps = []
    initial = repeated = eligible = test_count = 0
    distinct = set()
    for i, rec in used.items():
        if i % 2 != test_parity:
            continue
        test_count += 1
        initial += len(rec["trials"])
        repeated += sum(len(v) > 1 for v in rec["trials"].values())
        samples = []
        items = rec["trials"]
        # Retain the same sample as the long-gap check but choose the control by
        # the short-gap rule. Separates the selection and control changes.
        long_pairs = {x[0] for x in target_trials(items, minimum_gap)} if fixed_pairs else set()
        for pair, same, other, actual, gap, other_gap in target_trials(items, minimum_gap, 20 if fixed_pairs else None):
            if fixed_pairs and pair not in long_pairs:
                continue
            eligible += 1
            if pair not in peer:
                continue
            samples.append([actual, peer[pair], same, other])
            gaps.append([gap, other_gap])
            distinct.add(pair)
        if samples:
            scoring.append(np.asarray(samples))

    def compare(column):
        # First average pairs in a recording. Each scored recording then has weight 1/N.
        def mse(mat, weight, which):
            y, p, same, other = mat[:, :, column].T
            prior = {"same": same, "other": other, "null": 0.0}[which]
            return float(np.mean((y - p - weight * (prior - p))**2))

        baseline = np.array([mse(mat, 0, "same") for mat in scoring])
        zero = np.mean([mse(mat, 1, "null") for mat in scoring])
        metrics = {}
        for w in WEIGHTS:
            a, b = [np.array([mse(mat, w, k) for mat in scoring]) for k in ("same", "other")]
            shrink = np.array([mse(mat, w, "null") for mat in scoring])
            metrics[str(w)] = dict(shrink=round(float(shrink.mean()), 8),
                                   same_beats_shrink=int((a < shrink).sum()),
                                   same=round(float(a.mean()), 8), other=round(float(b.mean()), 8),
                                   same_beats_mean=int((a < baseline).sum()),
                                   same_beats_other=int((a < b).sum()),
                                   advantage=round(float((b-a).mean()), 8))
        return dict(zero=round(float(zero), 8), peer=round(float(baseline.mean()), 8), mixed=metrics)

    return dict(donor_records=len(used)-test_count, target_records=test_count, scored_records=len(scoring),
                observed=initial, repeated=repeated, matched_alternative=eligible, scored=len(gaps),
                unique_pairs=len(distinct), median_gaps_s=list(np.median(gaps, axis=0)),
                response=compare(0), preceding=compare(1),
                calibrated=calibrated(used, donors, test_parity, scoring, minimum_gap, fixed_pairs))


def summarize(names, data):
    records = {i: events(names, v) for i, v in data.items()}
    return dict(padding={str(i): r["padding"] for i, r in records.items() if r["padding"]},
                offered=sum(r["offered"] for r in records.values() if not r["padding"]),
                eligible_stimuli=sum(r["kept"] for r in records.values() if not r["padding"]),
                primary=split(records), reverse=split(records, test_parity=0),
                gap_300=split(records, minimum_gap=300),
                same_subset=split(records, minimum_gap=300, fixed_pairs=True),
                gap_300_reverse=split(records, test_parity=0, minimum_gap=300),
                with_padding=split(records, include_padding=True))


if __name__ == "__main__":
    publish(summarize(*read(files("Repeated stimulation in the wild-type recordings", SOURCES))))
