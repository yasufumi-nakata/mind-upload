"""Rebuild the variability statistic in cajal/fnn and use it to check trace order.

Compare all finite values with the released table. A one-column circular
shift in each scan provides a control. Do not deserialize learned weights.
"""
import numpy as np

from common import files, publish
from film import BURN, FILES as INPUTS, SCANS, readout, repeats


def variability(blocks, drop):
    """Vectorized counterpart of compute_cc_max_unit, with unequal repeat counts."""
    width = blocks[0].shape[1] - drop
    counts = np.array([len(b) for b in blocks])
    # Each movie contributes exactly width samples.
    n = np.sqrt((counts - 1).sum() / ((counts - 1) / counts**2).sum())
    parts = []
    for start in range(0, blocks[0].shape[-1], 128):
        x = np.full((max(counts), len(blocks) * width, 128), np.nan)
        for i, rows in enumerate(blocks):
            chunk = rows[:, drop:, start:start + 128]
            x[:len(rows), i * width:(i + 1) * width, :chunk.shape[-1]] = chunk
        x = x[:, :, :chunk.shape[-1]]
        average = np.nanmean(x, axis=0)
        p = np.var(average, axis=0, ddof=1)
        tp = np.nanvar(x, axis=1, ddof=1).mean(axis=0)
        sp = (n * p - tp) / (n - 1)
        # The release uses population variance in this last denominator.
        with np.errstate(invalid="ignore", divide="ignore"):
            parts.append(np.sqrt(sp / np.var(average, axis=0, ddof=0)))
    return np.concatenate(parts)


def compare(a, ref):
    valid = np.isfinite(a) & np.isfinite(ref)
    dif = np.abs(a[valid] - ref[valid])
    return dict(shared=int(valid.sum()), missing_same=int((~np.isfinite(a) & ~np.isfinite(ref)).sum()),
                missing_different=int((np.isfinite(a) != np.isfinite(ref)).sum()),
                within=int(np.sum(dif < 1e-5)), median=float(np.median(dif)), maximum=float(np.max(dif)))


def main():
    paths = files(__doc__, INPUTS)
    report = {}
    for key in SCANS:
        table = readout(paths, key)
        blocks = list(repeats(paths, key, len(table)))
        reference = table.cc_max.to_numpy()
        estimate = variability(blocks, BURN)
        report[key] = dict(columns=len(table), repeats=list(map(len, blocks)), offset=BURN,
                           available=int(np.isfinite(reference).sum()),
                           as_release=compare(estimate, reference),
                           shifted=compare(np.roll(estimate, 1), reference),
                           full_300=compare(variability(blocks, 0), reference))
    publish(report)


if __name__ == "__main__":
    main()
