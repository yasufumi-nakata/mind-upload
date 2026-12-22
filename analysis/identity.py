"""A deliberately lossy ID join on two FlyWire model releases.

Count ordered pairs of *edges* at a relay. Count parallel paths and
returns separately. Using equal rounded IDs only for the relay join keeps
both endpoints and all original edge records fixed.
"""
import numpy as np

from common import files, publish
from flymodel import read, versions

INPUTS = {
    "proofread_root_ids_783.npy": (
        "https://zenodo.org/api/records/10676866/files/proofread_root_ids_783.npy/content",
        "7c7b7e818e9232e5ab64793d52ba20574dbe9da3a6509fbc74193b0f259a01be",
    ),
}
INPUTS.update(versions(630, 783))


def keys(ids):
    # A single conversion round, IEEE-754 binary64. This is an induced error.
    converted = ids.astype(np.float64).astype(np.int64)
    _, label, count = np.unique(converted, return_inverse=True, return_counts=True)
    return dict(neurons=len(ids), keys=len(count), shared_keys=int((count > 1).sum()),
                largest_key=int(count.max()), cells_sharing=int((count[count > 1]).sum()),
                unchanged_value=int((converted == ids).sum())), label, count


def example(g, m, label, sizes):
    """An endpoint pair with neither a direct nor a genuine two-step path."""
    ok = g.count >= m
    pre, post = g.src[ok], g.dst[ok]
    rows = np.argsort(pre, kind='stable')
    cols = np.argsort(post, kind='stable')
    def ranges(x):
        return np.r_[0, np.cumsum(np.bincount(x, minlength=len(g.ids)))]
    r, c = ranges(pre), ranges(post)
    def targets(x):
        return post[rows[r[x]:r[x+1]]]
    def senders(x):
        return pre[cols[c[x]:c[x+1]]]
    # Scan two-member groups in ascending ID order; choose lowest qualifying IDs.
    for i in np.flatnonzero(sizes[label] == 2):
        if i and label[i] == label[i-1]:
            continue
        j = i + 1
        assert label[i] == label[j]
        for x in sorted(senders(i)):
            if sizes[label[x]] != 1:
                continue
            tx = targets(x)
            for y in sorted(targets(j)):
                if x == y or sizes[label[y]] != 1 or y in tx:
                    continue
                if np.intersect1d(tx, senders(y)).size == 0:
                    contacts = g.count[ok]
                    def weight(a, b):
                        idx, = rows[r[a]:r[a+1]][targets(a) == b]
                        return int(contacts[idx])
                    return dict(ids=[str(g.ids[v]) for v in (x, i, j, y)],
                                rounded_relay=str(int(float(g.ids[i]))),
                                contacts=[weight(x, i), weight(j, y)])
    return None


def count_relay(g, label, sizes, m):
    inc, out = g.degrees(m)
    bykey = []
    for v in (inc, out):
        total = np.zeros(len(sizes), dtype=np.int64)
        np.add.at(total, label, v)
        assert total.sum() == v.sum()
        bykey.append(total)
    true = int(inc @ out)
    joined = int(bykey[0] @ bykey[1])
    error = int(inc @ (bykey[1][label] - out))
    assert joined == true + error
    return dict(minimum=m, pairs=int(inc.sum()), contacts=int(g.count[g.count >= m].sum()),
                genuine=true, additional=error, joined=joined, fraction_added=error / joined,
                affected_relays=int(np.sum((inc > 0) & (bykey[1][label] > out))))


def model(paths, version):
    g = read(paths, version)
    assert not np.any(g.src == g.dst)
    assert np.unique(g.directed()).size == len(g.count)
    counts, label, size = keys(g.ids)
    rows = [count_relay(g, label, size, m) for m in (1, 3, 5, 10, 20)]
    one = example(g, 5, label, size)
    return dict(**counts, by_threshold=rows, example_at_five=one), g.ids


def compute(paths):
    wide = np.sort(np.load(paths['proofread_root_ids_783.npy'], allow_pickle=False).astype(np.int64))
    assert np.all(np.diff(wide) > 0)
    a, ca = model(paths, 630)
    b, cb = model(paths, 783)
    assert np.isin(cb, wide).all()
    return dict(public_783=keys(wide)[0], model_630=a, model_783=b,
                model_id_intersection=len(np.intersect1d(ca, cb)), outside_model_783=len(wide)-len(cb))


if __name__ == '__main__':
    publish(compute(files(__doc__, INPUTS)))
