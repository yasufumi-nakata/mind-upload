"""Recompute the three first-bout contrasts from 240-trial records in Figs. 4 and 5.

The later comparison of the groups is descriptive. Bootstrap entire animals
within each arm. The two arms of a contrast are distinct animals.
"""
from collections import defaultdict
from itertools import permutations

import numpy as np

from common import files, publish
from swimming import INPUTS as ALL, WORKBOOK, read_sheet

INPUTS = {WORKBOOK: ALL[WORKBOOK]}
ENDPOINTS = ('onset', 'change', 'return')
GROUPS = ('wild', 'control', 'pc')


def read(paths):
    collected = defaultdict(list)
    for tab, offset in [('Fig. 4', 2), ('Fig. 5', 3)]:
        sheet = read_sheet(paths, tab)
        assert sheet[1][offset:offset + 240] == tuple(range(1, 241))
        for r in sheet[2:]:
            if type(r[0]) is not int:
                continue
            group = 'wild' if offset == 2 else {'PC-ablated': 'pc', 'treatment control': 'control'}[r[1]]
            arm = {'normal reafference control': 'normal', 'lag-trained': 'lag'}[r[offset - 1]]
            rows = collected[group, arm]
            assert r[0] == len(rows) + 1
            rows.append(r[offset:offset + 243])
    output = {}
    for key, records in collected.items():
        values = np.array(records, dtype=float)
        y = values[:, :240].reshape(len(values), 24, 10)
        assert (y[np.isfinite(y)] > 0).all()
        n = np.isfinite(y).sum(axis=2)
        mean = np.nansum(y, axis=2) / np.where(n, n, np.nan)
        base, start, end, post = mean[:, [1, 2, 22, 23]].T
        # Published differences (s), stored immediately after the time series.
        raw = np.stack((start - base, end - start, post - base), axis=1)
        np.testing.assert_allclose(raw, values[:, 240:243], rtol=0, atol=1e-12, equal_nan=True)
        # Use distinct trials for each occurrence of the shared baseline
        # and early block. End and return already occur only once each.
        split = []
        for i in (0, 1):
            pre = y[:, 1]
            first = y[:, 2]
            def avg(z):
                return np.nansum(z, 1) / np.where(np.isfinite(z).any(1), np.isfinite(z).sum(1), np.nan)
            independent = np.column_stack([avg(first[:, i::2]) - avg(pre[:, i::2]),
                                           end - avg(first[:, 1-i::2]), post - avg(pre[:, 1-i::2])])
            split.append(dict(assessable=int(np.isfinite(independent).all(1).sum()),
                              sequence=int(((independent[:, 0] > 0) & (independent[:, 1] < 0) &
                                            (independent[:, 2] < 0)).sum())))
        output[key] = dict(n=n, blocks=1000 * mean, diff=1000 * raw, split=split)
    assert [len(output[g, a]['n']) for g in GROUPS for a in ('normal', 'lag')] == [103, 100, 85, 85, 83, 90]
    return output


def aggregate(rows, rng):
    parts, deltas = {}, {}
    for g in GROUPS:
        out = {}
        for arm in ('normal', 'lag'):
            row = rows[g, arm]
            diff = row['diff']
            out[arm] = dict(n=len(diff), split=row['split'], missing=int((10 - row['n']).sum()),
                            blocks_ms=np.nanmedian(row['blocks'][:, 1:], axis=0).tolist(),
                            valid=np.isfinite(diff).sum(axis=0).tolist(),
                            positive=(diff > 0).sum(axis=0).tolist(), negative=(diff < 0).sum(axis=0).tolist(),
                            medians_ms=np.nanmedian(diff, axis=0).tolist(),
                            sequence=int(((diff[:, 0] > 0) & (diff[:, 1] < 0) & (diff[:, 2] < 0)).sum()),
                            all_three=int(np.isfinite(diff).all(axis=1).sum()))
        arms = [rows[g, arm]['diff'] for arm in ('lag', 'normal')]
        # Preserve missing endpoints by resampling whole rows within each arm.
        bootstrap = [np.nanmedian(a[rng.integers(len(a), size=(10000, len(a)))], axis=1) for a in arms]
        deltas[g] = bootstrap[0] - bootstrap[1]
        lo, hi = np.quantile(deltas[g], [.025, .975], axis=0)
        complete = []
        for arm in ('lag', 'normal'):
            row = rows[g, arm]
            mask = (row['n'][:, [1, 2, 22, 23]] >= 8).all(axis=1)
            complete.append(row['diff'][mask])
        out['between'] = dict(medians_ms=(np.nanmedian(arms[0], 0) - np.nanmedian(arms[1], 0)).tolist(),
                              low=lo.tolist(), high=hi.tolist(), sensitivity_n=list(map(len, complete)),
                              sensitivity_ms=(np.median(complete[0], 0) - np.median(complete[1], 0)).tolist())
        parts[g] = out
    # Reference calculation only. Time order in the actual experiment matters.
    orders = list(permutations(range(4)))
    count = sum(b > a and c < b and d < a for a, b, c, d in orders)
    diff = deltas['pc'] - deltas['control']
    point = np.array(parts['pc']['between']['medians_ms']) - parts['control']['between']['medians_ms']
    contrast = dict(pc_minus_control_ms=point.tolist(),
                    intervals_ms=np.quantile(diff, [.025, .975], axis=0).T.tolist())
    return dict(contrasts=ENDPOINTS, bootstrap=10000, exchangeable=[count, len(orders)],
                panels=parts, interaction=contrast)


if __name__ == '__main__':
    publish(aggregate(read(files(__doc__, INPUTS)), np.random.default_rng(12893)))
