"""Recompute the archived fly activity from the sensory spikes alone.

Shiu et al., doi:10.1038/s41586-024-07763-9 and the v630 example at
91bdd1e7dc. This is a conditional model replay on the authors' saved
realizations, not an independent physiological validation.
"""
import numpy as np

from common import files, publish
from flyreplay import (INPUTS, CONTROL, MN9, TRIALS, clamp, locate, matching,
                       study, target, trials, worker)


def summary(rows, cell):
    v = [target(ev, cell) for ev in rows]
    count = np.array([len(train) for train in v])
    first = [int(train[0]) for train in v if len(train)]
    return dict(spikes=int(count.sum()), min=int(count.min()), max=int(count.max()),
                mean=float(count.mean()), median=float(np.median(count)),
                sample_sd=float(count.std(ddof=1)), respond=len(first),
                first_median_ticks=float(np.median(first)) if first else None)


def paired(a, b):
    changes = np.array([len(y)-len(x) for x, y in zip(a, b, strict=True)])
    return dict(**matching(a, b), more=int((changes > 0).sum()), fewer=int((changes < 0).sum()),
                identical=sum(np.array_equal(x, y) for x, y in zip(a, b)),
                difference=int(changes.sum()), min=int(changes.min()), max=int(changes.max()))


def compute(paths):
    g, fixed, output = study(paths)
    archive = {k: trials(v, g.ids) for k, v in paths.items() if k.startswith('sugarR')}
    ref = archive[CONTROL]
    freq = np.bincount(np.concatenate([e[:, 1] for e in ref]), minlength=len(g.ids))
    top = np.argsort(-freq, kind='stable')[:3]
    mute_files = {int(locate(g.ids, int(f.split('-')[1].split('.')[0]))): f
                  for f in archive if '-' in f}
    assert set(mute_files) == set(top)
    runs, interventions = [], []
    with worker(g, fixed) as sim:
        for name, events in archive.items():
            muted = next((i for i in mute_files if mute_files[i] == name), -1)
            # Only these 21 sources cross into the solver.
            forced = [clamp(sim, z) for z in events]
            predicted = [sim.run(x, mute=muted) for x in forced]
            correct = sum(np.array_equal(a, b) for a, b in zip(predicted, events, strict=True))
            if correct != TRIALS:
                raise ValueError(f'{name} matched in {correct}/{TRIALS} trials')
            active = np.unique(np.concatenate([z[:, 1] for z in predicted]))
            total = sum(map(len, predicted))
            inputs = sum(map(len, forced))
            runs.append(dict(label=name[:-8], exact_trials=correct, active_cells=len(active),
                             spikes=total, forced=inputs, computed=total-inputs,
                             mn9=summary(predicted, output)))

        for i in top:
            # Paired contrasts on each set of saved sensory events, independently
            # of any order relationship between the two archives.
            muted = archive[mute_files[i]]
            def run_with(other, silence):
                return [target(sim.run(clamp(sim, z), mute=silence), output) for z in other]
            adj = [target(e, output) for e in muted]
            base = [target(e, output) for e in ref]
            ref_on = run_with(ref, int(i))
            alt_off = run_with(muted, -1)
            paths_direct = g.count[(g.src == i) & (g.dst == output)]
            interventions.append(dict(cell=str(g.ids[i]), clamped=bool(sim.fixed[i]), baseline_spikes=int(freq[i]),
                                      muted_spikes=summary(muted, i)['spikes'],
                                      direct_contacts=int(paths_direct.sum()), outgoing=int((g.src == i).sum()),
                                      observed_difference=sum(map(len, adj))-sum(map(len, base)),
                                      matched_baseline=paired(base, ref_on), matched_alternate=paired(alt_off, adj)))
    return dict(cells=len(g.ids), edges=len(g.count), source_cells=len(fixed), mn9=str(MN9),
                trials=TRIALS, sets=runs, interventions=interventions)


if __name__ == '__main__':
    publish(compute(files(__doc__, INPUTS)))
