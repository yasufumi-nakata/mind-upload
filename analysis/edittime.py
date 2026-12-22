"""Matched replays of two computing stages of a split request.

Dorkenwald et al. doi:10.1038/s41592-021-01330-0 Fig. 3g–i.
Times in seconds. No time to identify errors is included here.
"""
import numpy as np

from common import files, publish

INPUTS = {
    "pcg_vs_naive.csv": (
        "https://raw.githubusercontent.com/seung-lab/FlyWirePaper/9fe2bb1ddb5d1c1e546610c8049da3f8f57bc19d/data/pcg_vs_naive.csv",
        "0809c5b295ee4a83e32eb26f253f17e579c04c7fb75bd577a2a26af5ae518e37",
    ),
}


def stats(x):
    return dict(total=float(x.sum()), median=float(np.median(x)),
                p95=float(np.quantile(x, .95)), largest=float(x.max()))


def compare(full, local):
    assert len(full) == len(local) and full.ndim == 1
    return dict(count=len(full), full=stats(full), local=stats(local),
                speedup_totals=float(full.sum()/local.sum()), median_ratio=float(np.median(full/local)),
                local_faster=int(np.sum(local < full)), same=int(np.sum(local == full)),
                full_faster=int(np.sum(full < local)))


def compute(paths):
    p = np.genfromtxt(paths['pcg_vs_naive.csv'], delimiter=',', names=True)
    assert len(p) == 15233 and all(np.all(np.isfinite(p[k]) & (p[k] > 0)) for k in p.dtype.names)
    full = p['read_naive'] + p['mincut_naive']
    local = p['read_pcg'] + p['mincut_pcg']
    grouped = []
    size = p['n_sv_global']
    assert np.all(p['n_sv_local'] <= size)
    for low, high in ((1, 1000), (1000, 10000), (10000, 100000), (100000, None)):
        mask = (size >= low) & ((size < high) if high else True)
        grouped.append(dict(low=low, high_excluded=high, **compare(full[mask], local[mask])))
    assert sum(g['count'] for g in grouped) == len(p)
    omit = np.arange(len(full)) != np.argmax(full)
    deadlines = []
    for sec in (.1, .5, 1, 2, 5, 10):
        a, b = full <= sec, local <= sec
        deadlines.append(dict(seconds=sec, both=int((a & b).sum()), local_only=int((~a & b).sum()),
                              full_only=int((a & ~b).sum()), neither=int((~a & ~b).sum())))
    return dict(read=compare(p['read_naive'], p['read_pcg']),
                cut=compare(p['mincut_naive'], p['mincut_pcg']),
                combined=compare(full, local), skip_longest_full=compare(full[omit], local[omit]),
                by_size=grouped, within=deadlines)


if __name__ == '__main__':
    publish(compute(files(__doc__, INPUTS)))
