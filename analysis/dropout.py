"""Delete just one source-to-MN9 edge at a time in the v630 site replay.

Rank edges by absolute change of total spike count in the first 15 trials.
Report the second 15 separately. Same externally clamped spike trains for
both members of each pair. All 229 edges are covered, including silent ones.
"""
import numpy as np

from common import files, publish
from flyreplay import baseline, clamp, control_paths, matching, study, target, worker

INPUTS = control_paths()


def scores(control, changed):
    old, new = [np.array([len(t) for t in ev]) for ev in (control, changed)]
    return dict(**matching(control, changed), changed_trains=sum(not np.array_equal(u, v)
                for u, v in zip(control, changed, strict=True)),
                changed_counts=int((old != new).sum()), any_spikes=int((new > 0).sum()),
                absolute_count_difference=int(abs(new-old).sum()))


def halves(old, new):
    delta = [len(v)-len(u) for u, v in zip(old, new, strict=True)]
    return dict(first=sum(delta[:15]), second=sum(delta[15:]))


def compute(paths):
    g, fixed, output = study(paths)
    with worker(g, fixed) as sim:
        archived = baseline(paths, sim)
        before = [target(e, output) for e in archived]
        assert len(before) == 30 and all(len(x) for x in before)
        data = [clamp(sim, e) for e in archived]
        times = np.bincount(np.concatenate([ev[:, 1] for ev in archived]), minlength=len(g.ids))
        active = []
        silent = []
        incoming = np.flatnonzero(g.dst == output)
        for k in incoming:
            i = g.src[k]
            weight = int(g.count[k] * g.sign[k])
            if not times[i]:
                # Deterministic induction: a deleted edge from a silent source
                # cannot be responsible for a first change to any neuron.
                silent.append(abs(weight))
                continue
            edge = sim.edge(i, output)
            new = [target(sim.run(ev, remove=edge), output) for ev in data]
            active.append(dict(source=str(g.ids[i]), signed_contacts=weight, emitted=int(times[i]),
                               **scores(before, new), **halves(before, new)))
        active.sort(key=lambda d: (-abs(d['first']), d['source']))
        top = active[0]
        threshold = []
        for cut in (1, 2, 3, 4, 5, 10, 20):
            after = [target(sim.run(ev, minimum=cut), output) for ev in data]
            threshold.append(dict(minimum=cut, edges=int((g.count >= cut).sum()),
                                  **scores(before, after), **halves(before, after)))
    return dict(inputs=len(incoming), all_contacts=int(g.count[incoming].sum()),
                silent_sources=len(silent), silent_contacts=sum(silent), largest_silent=max(silent),
                firing_sources=len(active), changed_trains=sum(r['changed_trains'] > 0 for r in active),
                changed_counts=sum(r['changed_counts'] > 0 for r in active),
                largest_change_source=top['source'], high_contact_source=max(active, key=lambda v: abs(v['signed_contacts']))['source'],
                first_15=sum(map(len, before[:15])), last_15=sum(map(len, before[15:])),
                single_edge=active, threshold=threshold)


if __name__ == '__main__':
    publish(compute(files(__doc__, INPUTS)))
