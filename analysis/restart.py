"""Restore a frozen fly circuit with and without four kinds of state.

Replay identical sensory spike trains. A split at tick s is after tick s-1
and before integration at s. Full state passes through a local binary file.
"""
import numpy as np

from common import files, publish
from flyreplay import TICKS, baseline, clamp, control_paths, matching, study, target, worker

INPUTS = control_paths()
SPLITS = (2500, 5000, 7500)


def compare(reference, events, fixed, output, start, omit):
    def keys(ev):
        use = (ev[:, 0] >= start) & ~fixed[ev[:, 1]]
        return ev[use, 0].astype(np.int64) * len(fixed) + ev[use, 1]
    divergence = []
    both = origin = new = 0
    for x, y in zip(reference, events, strict=True):
        assert np.array_equal(x[x[:, 0] < start], y[y[:, 0] < start])
        p, q = keys(x), keys(y)
        missing = np.setxor1d(p, q, assume_unique=True)
        if len(missing):
            divergence.append(int(missing[0]//len(fixed)) - start)
        origin += len(p)
        new += len(q)
        both += (len(p)+len(q)-len(missing))//2
    if not omit and divergence:
        raise ValueError('Full restart differs from the uninterrupted run')
    a, b = [[target(z, output, start) - start for z in rows] for rows in (reference, events)]
    identical = sum(np.array_equal(x, y) for x, y in zip(a, b))
    count_equal = sum(len(x) == len(y) for x, y in zip(a, b))
    next_tick = [int(y[0]-x[0]) for x, y in zip(a, b) if len(x) and len(y)]
    # Pool all off-diagonal trial pairs, using each train 29 times.
    # This is a descriptive baseline. These pairs are not independent.
    rotated = [matching(a, b[shift:] + b[:shift]) for shift in range(1, len(b))]
    control = {k: round(float(np.mean([m[k] for m in rotated])), 7) for k in ('f1_0', 'f1_10', 'f1_50')}
    windows = []
    for lo, hi in [(0, 100), (100, 500), (500, 1000), (1000, TICKS-start)]:
        u, v = [[x[(x >= lo) & (x < hi)] for x in xs] for xs in (a, b)]
        windows.append(dict(start_ticks=lo, stop_ticks=hi, **matching(u, v)))
    return dict(omitted=omit, changed_trials=len(divergence), network_before=origin, network_after=new,
                network_both=both, network_f1=round(2*both/(origin+new), 8),
                earliest_change_ticks=min(divergence, default=None),
                output=dict(**matching(a, b), other_trial=control, exact_trials=identical, equal_counts=count_equal,
                            first_paired=len(next_tick), shift_median_ticks=float(np.median(next_tick)),
                            first_changed=int(np.count_nonzero(next_tick)), windows=windows))


def compute(paths):
    g, fixed, output = study(paths)
    results = []
    with worker(g, fixed) as sim:
        reference = baseline(paths, sim)
        forced = [clamp(sim, x) for x in reference]
        for step in SPLITS:
            block = []
            for mask in (range(16) if step == 5000 else (0, 1, 2, 4, 8, 15)):
                events = [sim.run(x, split=step, omit=mask) for x in forced]
                block.append(compare(reference, events, sim.fixed, output, step, mask))
            results.append(dict(tick=step, cases=block))
    return dict(omit_bits=dict(voltage=1, synaptic_drive=2, refractory_deadline=4, pending=8),
                trial_ticks=TICKS, trials=len(reference), splits=results)


if __name__ == '__main__':
    publish(compute(files(__doc__, INPUTS)))
