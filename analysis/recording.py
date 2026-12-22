"""Last available frame versus spike discrimination in mouse visual cortex.

Use DS10–13 (Allen Institute recordings in the CASCADE archive).
Compare with X-DS09–12 only where the clocks and event lists match exactly.
The fluorescence series are already preprocessed. This is a transparent
contrast on these files, independent of CASCADE's neural network.
"""
from collections import Counter
import json
from pathlib import Path

import numpy as np
from scipy.io import loadmat

from common import files, publish

MANIFEST = json.loads(Path(__file__).with_name("cascade-files.json").read_text())
BASE = ("https://raw.githubusercontent.com/HelmchenLabSoftware/Cascade/"
        + MANIFEST["revision"] + "/Ground_truth/")
SOURCES = {Path(path).name: (BASE + path, digest) for path, digest in MANIFEST["files"].items()}
assert len(SOURCES) == len(MANIFEST["files"]) == 161
WIDTHS = (50, 100, 200, 500, 1000)
LAGS = (0, 50, 100, 200, 500)


def read(paths):
    corrected, alternative = {}, {}
    for key in sorted(MANIFEST["files"]):
        group, name = key.split("/")
        series = loadmat(paths[name], simplify_cells=True)["CAttached"]
        t = series["fluo_time"] * 1000.0
        y = series["fluo_mean"]
        # CASCADE's uniform events_AP unit, as in cascade2p/utils.py. This is
        # independent of the electrophysiology acquisition rate in the original study.
        spikes = np.atleast_1d(series["events_AP"]) / 10000.0 * 1000
        assert len(t) == len(y) and np.all(np.diff(t) > 0) and np.isfinite(y).all()
        assert spikes.min() >= 0 and spikes.max() <= t[-1] and np.all(np.diff(spikes) > 0)
        target = alternative if group.startswith("X-") else corrected
        number = name.split("_")[3]
        assert number not in target
        target[number] = (group.split("-GCaMP")[0], t, y, spikes)
    return corrected, alternative


def auc(positive, score):
    """Probability a positive outranks a negative. Ties count as a half."""
    yes = score[positive]
    no = np.sort(score[~positive])
    if not len(yes) or not len(no):
        return np.nan
    left = np.searchsorted(no, yes, side="left")
    right = np.searchsorted(no, yes, side="right")
    return float((left + right).mean() / (2 * len(no)))


def contrast(record, width, lag, calibration=.9, quiet_after=0):
    """Return spike counts and differences of two 50 ms means. All units in ms."""
    _, t, y, spikes = record
    cum = np.r_[0.0, np.cumsum(y, dtype=float)]

    def trailing(end):
        # Half-open [end−50, end). No sample at or beyond the chosen deadline.
        left, right = np.searchsorted(t, [end-50, end], side="left")
        assert (right > left).all()
        return (cum[right] - cum[left]) / (right - left)

    def windows(lo, hi):
        # Use whole bins, 1 s away from either boundary of each half.
        starts = np.arange(lo+1000, hi-1000-width+1, width)
        ends = starts + width
        hits = np.searchsorted(spikes, ends) - np.searchsorted(spikes, starts)
        values = trailing(ends + lag) - trailing(starts)
        # For a diagnostic subset only. This uses the target electrical signal,
        # so it cannot be used to decide which windows to score in deployment.
        if quiet_after:
            keep = np.searchsorted(spikes, ends + quiet_after) == np.searchsorted(spikes, ends)
            hits, values = hits[keep], values[keep]
        return hits, values

    stop = int(t[-1])
    split = stop // 2
    train, test = windows(0, split), windows(split, stop)
    threshold = np.quantile(train[1][train[0] == 0], calibration, method="higher")
    return test[0], test[1], threshold


def score(cells, width, lag, calibration=.9, quiet_after=0):
    """Fit a threshold on the early half, then test the later half."""
    samples = {key: contrast(r, width, lag, calibration, quiet_after) for key, r in cells.items()}
    records = []
    for name, (n, s, cutoff) in samples.items():
        neighbors = [cut for key, (_, _, cut) in samples.items()
                     if cells[key][0] == cells[name][0] and name != key]
        pr = s > cutoff
        transfer = s > np.median(neighbors)
        def fraction(mask, prediction):
            return float(prediction[mask].mean()) if mask.any() else np.nan
        records.append(dict(bins=len(n), active=int((n > 0).sum()), spikes=int(n.sum()),
                            tp=int(((n > 0) & pr).sum()), fp=int(((n == 0) & pr).sum()),
                            auc=auc(n > 0, s), shift=np.nan if quiet_after else auc(n > 0, np.roll(s, 2000//width)),
                            tpr=fraction(n > 0, pr), fpr=fraction(n == 0, pr),
                            single=fraction(n == 1, pr), multiple=fraction(n > 1, pr),
                            transfer_tpr=fraction(n > 0, transfer), transfer_fpr=fraction(n == 0, transfer)))
    return {key: np.array([row[key] for row in records]) for key in records[0]}


def quantile(values, p=.5):
    valid = values[np.isfinite(values)]
    return round(float(np.quantile(valid, p)), 6) if valid.size else None


def metrics(rows):
    rates = ("auc", "shift", "tpr", "fpr", "single", "multiple", "transfer_tpr", "transfer_fpr")
    counts = ("bins", "active", "spikes", "tp", "fp")
    return dict(total={key: int(rows[key].sum()) for key in counts},
                median={key: quantile(rows[key]) for key in rates},
                support={key: int(np.isfinite(rows[key]).sum()) for key in rates},
                auc_quartiles=[quantile(rows["auc"], q) for q in (.25, .75)],
                fpr_quartiles=[quantile(rows["fpr"], q) for q in (.25, .75)],
                transfer_fpr_quartiles=[quantile(rows["transfer_fpr"], q) for q in (.25, .75)])


def differences(a, b):
    diff = a - b
    return dict(median=quantile(diff), n=int(np.isfinite(diff).sum()),
                higher=int((diff > 0).sum()), lower=int((diff < 0).sum()))


def summarize(paths):
    cells, alt = read(paths)
    paired = sorted(key for key in cells.keys() & alt.keys()
                    if all(np.array_equal(cells[key][j], alt[key][j]) for j in (1, 3)))
    assert len(cells) == 80 and len(alt) == 81 and len(paired) == 77
    results = []
    for width in WIDTHS:
        initial = score(cells, width, 0)
        for lag in LAGS:
            now = score(cells, width, lag) if lag else initial
            results.append(dict(width=width, lag=lag, **metrics(now),
                                vs_no_wait=differences(now["auc"], initial["auc"])))
    variants = []
    for lag in (0, 100):
        for group in ("all", "DS10", "DS11", "DS12", "DS13"):
            use = [k for k in paired if group == "all" or cells[k][0] == group]
            a, b = [score({k: archive[k] for k in use}, 100, lag)["auc"] for archive in (cells, alt)]
            variants.append(dict(group=group, lag=lag, primary=quantile(a), alternative=quantile(b),
                                 difference=differences(a, b)))
    # Post-hoc checks for a subsequent event entering the readout window and
    # for the positive predictive value at more stringent operating points.
    isolation = []
    reference = score(cells, 100, 0, quiet_after=100)
    for lag in (0, 50, 100):
        row = score(cells, 100, lag, quiet_after=100)
        isolation.append(dict(lag=lag, bins=int(row["bins"].sum()), active=int(row["active"].sum()),
                              auc=quantile(row["auc"]), vs_no_wait=differences(row["auc"], reference["auc"])))
    operating = []
    for q in (.9, .95, .99):
        for lag in (0, 50, 100):
            row = score(cells, 100, lag, calibration=q)
            operating.append(dict(calibration=q, lag=lag,
                                  tp=int(row["tp"].sum()), fp=int(row["fp"].sum()),
                                  median_tpr=quantile(row["tpr"]), median_fpr=quantile(row["fpr"])))
    return dict(datasets=dict(sorted(Counter(r[0] for r in cells.values()).items())),
                total_spikes=sum(len(r[3]) for r in cells.values()), series=len(cells),
                alternative_series=len(alt), aligned=len(paired), grid=results, variants=variants,
                isolation=isolation, operating=operating)


if __name__ == "__main__":
    publish(summarize(files("Fluorescence timing in CASCADE DS10–13", SOURCES)))
