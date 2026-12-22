"""From structural agreement to a paired motor-neuron test.

Reuse the same externally clamped trains of the 20 input IDs common to
Shiu's example and both releases. In v783, fix the sign of every source
with an outgoing edge in the original graph. Drop new outgoing edges from
sources without an identifiable sign. Compare a fixed per-contact gain and
a gain normalized to the original total unsigned contact count.
"""
import numpy as np

from common import files, publish
from flymodel import Graph, read, versions
from flyreplay import (CONTROL, MN9, baseline, control_paths, locate, source_ids,
                       target, worker)
from redetection import INPUTS as CODEX, aggregate, neurons
from replay import paired

INPUTS = control_paths()
INPUTS.update(versions(783))
INPUTS.update({k: v for k, v in CODEX.items()
               if k in ('codex783_neurons.csv.gz', 'codex783_connections_princeton_no_threshold.csv.gz')})


def with_new_contacts(paths, original):
    ids = neurons(paths)
    signs = np.zeros(len(ids), np.int8)
    codes = locate(ids, original.ids)
    signs[codes[original.src]] = original.sign
    assert np.array_equal(signs[codes[original.src]], original.sign)
    table = aggregate(paths['codex783_connections_princeton_no_threshold.csv.gz'], ids)
    pre = (table.key // len(ids)).astype(np.int32)
    post = (table.key % len(ids)).astype(np.int32)
    keep = signs[pre] != 0
    exc = dict(pairs=int((~keep).sum()), contacts=int(table.weight[~keep].sum()),
               sources=len(np.unique(pre[~keep])))
    return Graph(ids, pre[keep], post[keep], table.weight[keep], signs[pre[keep]]), exc


def forced(graph, common, spike_ids):
    fixed = locate(graph.ids, common)
    batches = [np.column_stack((t, locate(graph.ids, ids))).astype(np.int32) for t, ids in spike_ids]
    return fixed, batches


def simulate(graph, common, spike_ids, total=None):
    fixed, data = forced(graph, common, spike_ids)
    output = locate(graph.ids, MN9)
    count = int(graph.count.sum())
    gain = (total, count) if total else (1, 1)
    with worker(graph, fixed) as sim:
        changes = [sim.run(x, gain=gain) for x in data]
    beta = [target(t, output) for t in changes]
    return beta, dict(pairs=len(graph.count), contacts=count, gain=list(gain),
                      mn9=sum(map(len, beta)), per_trial=[len(t) for t in beta],
                      active_cells=len(np.unique(np.concatenate([t[:, 1] for t in changes]))))


def compute(paths):
    g = read(paths, 630)
    stim = source_ids(paths['example.ipynb'])
    with worker(g, locate(g.ids, stim)) as sim:
        reference = baseline(paths, sim)
    mn9 = locate(g.ids, MN9)
    full = [target(t, mn9) for t in reference]
    old = read(paths, 783)
    common = np.intersect1d(stim, old.ids)
    fixed = locate(g.ids, common)
    events = [x[np.isin(x[:, 1], fixed)] for x in reference]
    spike_ids = [(x[:, 0], g.ids[x[:, 1]]) for x in events]
    v, vstats = simulate(g, common, spike_ids)
    del g
    o, ostats = simulate(old, common, spike_ids)
    new, excluded = with_new_contacts(paths, old)
    assert np.isin(common, new.ids).all()
    del old
    p, pstats = simulate(new, common, spike_ids)
    scaled, sstats = simulate(new, common, spike_ids, total=ostats['contacts'])
    return dict(common=len(common), absent=[str(x) for x in np.setdiff1d(stim, common)],
                clamped_events=sum(map(len, events)), excluded=excluded,
                inputs_21=sum(map(len, full)), v630=vstats, earlier=ostats, later=pstats, scaled=sstats,
                remove_input=paired(full, v), change_release=paired(v, o),
                change_detector=paired(o, p), change_and_scale=paired(o, scaled))


if __name__ == '__main__':
    publish(compute(files(__doc__, INPUTS)))
