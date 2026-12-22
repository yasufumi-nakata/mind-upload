"""Count logical deliveries of spikes across process boundaries.

Combine a static version-783 map with an explicit allocation rule and
one spike per source. No communication timings or hardware assumptions.
Lin et al. 10.1038/s41586-024-07968-y. Fernandez-Musoles et al. 10.3389/fninf.2019.00019.
"""
import numpy as np

from common import files, publish
from flydata import INPUTS, source
from flymodel import read


def region_assignment(n, pre, post, count, labels, tag):
    """Most output contacts, else most inputs. Ties use alphabetical region order."""
    area = np.full(n, len(labels), dtype=np.int32)
    used = []
    known = tag != np.searchsorted(labels, 'UNASGD')
    for node in [pre, post]:
        take = known & (area[node] == len(labels))
        # Accumulate in integer blocks to avoid rounding counts.
        hits = np.zeros((n, len(labels)), np.int64)
        np.add.at(hits, (node[take], tag[take]), count[take])
        best = np.argmax(hits, axis=1)
        active = hits[np.arange(n), best] > 0
        used.append(int(active.sum()))
        area[active] = best[active]
    return area, dict(by_outputs=used[0], by_inputs=used[1], other=n-sum(used))


def groups(order, weights, k):
    """Place the midpoint of each cell's work on equal-length intervals."""
    w = weights[order].astype(np.int64)
    assert np.min(w) > 0
    code = np.empty(len(w), dtype=np.int32)
    code[order] = (2*w.cumsum()-w) * k // (2*w.sum())
    assert code.min() == 0 and code.max() == k-1
    return code


def random_mean(parts, degree):
    """Expected fan-out without replacement when group sizes stay fixed.

    A target is a distinct cell and cannot be the source. Average first over
    whether the source is outside group j, then over all possible target sets.
    """
    n = len(parts)
    sizes = np.bincount(parts).astype(np.int64)
    assert degree.max() <= n-1
    frequencies = np.bincount(degree)
    j = np.arange(len(frequencies)-1)
    recipients = 0.
    for m in sizes:
        miss = np.maximum(0, n-1-m-j) / (n-1-j)
        prob = 1 - np.r_[1., np.cumprod(miss)]
        recipients += (n-m)/n * (frequencies @ prob)
    cross = degree.sum() * (1 - (sizes @ (sizes-1))/(n*(n-1)))
    return dict(crossing_edges=round(float(cross), 6), recipients=round(float(recipients), 6))


def loads(parts, src, dst):
    k = int(parts.max()) + 1
    n = len(parts)
    target = parts[dst]
    remote = target != parts[src]
    routes = np.zeros((n, k), dtype=bool)
    routes[src, target] = True
    routes[np.arange(n), parts] = False
    delivered = routes.sum(axis=0)
    total = int(delivered.sum())
    # One connections-table edge per update. A contact count weights that edge.
    incoming = np.bincount(target, minlength=k)
    weight = incoming + np.bincount(parts, minlength=k)
    assert incoming.sum() == len(src) and weight.sum() == n + len(src)
    assert total <= remote.sum()
    return dict(crossing_edges=int(remote.sum()), recipients=total,
                peak_incoming=int(incoming.max()), peak_work=int(weight.max()),
                peak_over_mean=round(float(weight.max()/weight.mean()), 6),
                max_cells=int(np.bincount(parts).max()), max_recipients=int(delivered.max()))


def compute(paths):
    ids, pre, post, count, labels, tag = source(paths)
    n = len(ids)
    home, used = region_assignment(n, pre, post, count, labels, tag)
    del pre, post, count, tag
    graph = read(paths, 783)
    loc = np.searchsorted(ids, graph.ids)
    assert np.array_equal(ids[loc], graph.ids)
    order = np.lexsort((ids, home))
    results = []
    for cut in (1, 5):
        use = graph.count >= cut
        src = loc[graph.src[use]].astype(np.int32)
        dst = loc[graph.dst[use]].astype(np.int32)
        degree = np.bincount(src, minlength=n)
        work = 1 + np.bincount(dst, minlength=n)
        assert not np.any(src == dst)
        assert np.unique(src.astype(np.int64)*n + dst).size == len(dst)
        for k in (2, 4, 8, 16, 32, 64):
            row = dict(minimum=cut, groups=k, directed_pairs=len(src), active_senders=int((degree > 0).sum()))
            for name, weights in [('cells', np.ones(n, dtype=np.int64)), ('work', work)]:
                code = groups(order, weights, k)
                row[name] = loads(code, src, dst)
                row[name]['random_same_sizes'] = random_mean(code, degree)
            results.append(row)
    return dict(neurons=n, assignment=used, results=results)


if __name__ == '__main__':
    publish(compute(files(__doc__, INPUTS)))
