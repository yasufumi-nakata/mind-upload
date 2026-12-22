"""Fit one gain to a 15-trial total, then probe timing and interventions.

The targets here are from the older v783 model, not measured behaviour.
This is an exploratory transfer between two ways to extract connections.
The examples include only the 20 common input IDs, using the same externally
specified events for each compared run. No biological measurements enter the fit.
"""
import numpy as np

from common import files, publish
from flymodel import read
from flyreplay import (CONTROL, INPUTS as EXAMPLES, MN9, locate, matching, source_ids,
                       target, trials, worker)
from transfer import INPUTS as GRAPHS, forced, with_new_contacts

ALT = 'sugarR.parquet'
INPUTS = {**GRAPHS, ALT: EXAMPLES[ALT]}
# Three examples in the archived tutorial. None are selected on fit performance.
SILENCE = [720575940622695448, 720575940621754367, 720575940617937543]
GAINS = range(400, 1001, 25)


def sensory(paths, common):
    g = read(paths, 630)
    rows = []
    for fn in [CONTROL, ALT]:
        for trial in trials(paths[fn], g.ids):
            out = trial[np.isin(g.ids[trial[:, 1]], common)]
            rows.append((out[:, 0], g.ids[out[:, 1]]))
    return rows


def rates(seq):
    return np.array(list(map(len, seq)))


def evaluate(before, after, a_mute, b_mute):
    def effects(c, d):
        a, b = rates(c) - rates(before), rates(d) - rates(after)
        return dict(old=int(a.sum()), fitted=int(b.sum()), same_direction=int(np.sum(np.sign(a) == np.sign(b))),
                    absolute_error=int(abs(a-b).sum()))
    off_diagonal = [matching(before, after[k:]+after[:k])['f1_10'] for k in range(1, len(after))]
    return dict(trials=len(before), **matching(before, after),
                other_trial_f1_10=round(float(np.mean(off_diagonal)), 7),
                absolute_error=int(abs(rates(before)-rates(after)).sum()),
                effects=[effects(a, b) for a, b in zip(a_mute, b_mute, strict=True)])


def exercise(sim, trains, gain=(1, 1), mute=None):
    out = locate(sim.g.ids, MN9)
    silent = -1 if mute is None else locate(sim.g.ids, mute)
    return [target(sim.run(x, gain=gain, mute=silent), out) for x in trains]


def compute(paths):
    original = read(paths, 783)
    common = np.intersect1d(original.ids, source_ids(paths['example.ipynb']))
    assert len(common) == 20
    sources = sensory(paths, common)
    fixed, data = forced(original, common, sources)
    with worker(original, fixed) as sim:
        fit = exercise(sim, data[:15])
        other = exercise(sim, data[15:])
        old_mute = [exercise(sim, data[15:], mute=cell) for cell in SILENCE]
    del sim
    altered, excluded = with_new_contacts(paths, original)
    del original
    fixed, data = forced(altered, common, sources)
    candidates = []
    with worker(altered, fixed) as sim:
        def measure(g):
            yy = exercise(sim, data[:15], gain=(g, 1000))
            delta = rates(yy)-rates(fit)
            candidates.append(dict(per_thousand=g, spikes=int(rates(yy).sum()), diff=int(delta.sum()),
                                   squared_count_error=int(delta@delta)))
        def select():
            return min(candidates, key=lambda x: (abs(x['diff']), x['squared_count_error'], x['per_thousand']))
        for g in GAINS:
            measure(g)
        coarse = select()['per_thousand']
        # Secondary resolution check. Preserve results of the original coarse search.
        for g in range(max(400, coarse-24), min(coarse+25, 1001)):
            if g not in GAINS:
                measure(g)
        best = select()['per_thousand']

        def probe(scale):
            gain = (scale, 1000)
            return (exercise(sim, data[15:], gain=gain),
                    [exercise(sim, data[15:], gain=gain, mute=cell) for cell in SILENCE])
        recovered, muted = probe(coarse)
        other_fit, other_mute = probe(best)
        plain = exercise(sim, data[15:])
    checks = []
    evaluations = []
    for name, sl in [('control', slice(0, 15)), ('alternate', slice(15, None))]:
        checks.append(dict(task=name,
                           **evaluate(other[sl], other_fit[sl], [x[sl] for x in old_mute],
                                      [x[sl] for x in other_mute])))
        evaluations.append(dict(task=name, plain=int(rates(plain[sl]).sum()),
                                plain_absolute_error=int(abs(rates(plain[sl])-rates(other[sl])).sum()),
                                **evaluate(other[sl], recovered[sl],
                                           [x[sl] for x in old_mute], [x[sl] for x in muted])))
    return dict(excluded=excluded, fit_total=int(rates(fit).sum()), selected_per_thousand=coarse,
                sensitivity=dict(selected_per_thousand=best, results=checks),
                grid=candidates, muted_cells=[str(k) for k in SILENCE], results=evaluations)


if __name__ == '__main__':
    publish(compute(files(__doc__, INPUTS)))
