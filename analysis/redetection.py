"""Hold FlyWire cell identifiers fixed and vary the detector and edge budget.

Source: two Codex exports for the same FAFB v783 snapshot. Count individual
directed neuron pairs after summing over all neuropils. Neither table is a
ground truth. Do not infer synapse-level matches from a pair-level match.
"""
from dataclasses import dataclass

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.csv as csv

from common import files, publish
from flymodel import read, versions

INPUTS = {
    "codex783_neurons.csv.gz": (
        "https://storage.googleapis.com/flywire-data/codex/data/fafb/783/neurons.csv.gz",
        "6a6b3759e635f0f35a677d169052362131ec61d95f55919298b55c43fce4e719",
    ),
    "codex783_connections_no_threshold.csv.gz": (
        "https://storage.googleapis.com/flywire-data/codex/data/fafb/783/connections_no_threshold.csv.gz",
        "e40e028b47f9bfc9b6b5a8da534be307eaded1f716b9a39e2c4a586c9f7fc67e",
    ),
    "codex783_connections.csv.gz": (
        "https://storage.googleapis.com/flywire-data/codex/data/fafb/783/connections.csv.gz",
        "d49dd692e59e153aa3c83f5257bfc0eff51247b86d7bb183386c6d1622c70fc9",
    ),
    "codex783_connections_princeton_no_threshold.csv.gz": (
        "https://storage.googleapis.com/flywire-data/codex/data/fafb/783/connections_princeton_no_threshold.csv.gz",
        "62c2e562a7470bfd32cbb98e36af3daa607ba0822b37223b34f2aa45250a920e",
    ),
    "codex783_connections_princeton.csv.gz": (
        "https://storage.googleapis.com/flywire-data/codex/data/fafb/783/connections_princeton.csv.gz",
        "445f996bf6c4b1803b9ba186189138a3061ff8623aa94c0abcf38af30a5bd48b",
    ),
}
INPUTS.update(versions(783))


@dataclass
class PairTable:
    key: np.ndarray
    weight: np.ndarray
    rows: int

    def cut(self, minimum):
        mask = self.weight >= minimum
        return PairTable(self.key[mask], self.weight[mask], self.rows)


def neurons(inputs):
    ids = csv.read_csv(str(inputs['codex783_neurons.csv.gz']),
                       convert_options=csv.ConvertOptions(include_columns=['root_id']))['root_id'].to_numpy()
    assert ids.dtype == np.int64 and len(np.unique(ids)) == len(ids)
    return np.sort(ids)


def aggregate(path, ids):
    columns = ['pre_root_id', 'post_root_id', 'syn_count']
    raw = csv.read_csv(str(path), convert_options=csv.ConvertOptions(include_columns=columns))
    assert all(c.null_count == 0 for c in raw.columns)

    def index(name):
        x = pc.index_in(raw[name], value_set=pa.array(ids))
        assert x.null_count == 0
        return x.to_numpy()

    a, b = index(columns[0]), index(columns[1])
    assert np.all(a != b)
    weight = raw['syn_count'].to_numpy()
    assert weight.dtype == np.int64 and np.all(weight > 0)
    k = a.astype(np.int64)*len(ids) + b
    order = np.argsort(k, kind='stable')
    k = k[order]
    start = np.r_[0, np.flatnonzero(np.diff(k))+1]
    total = np.add.reduceat(weight[order], start)
    assert total.min() >= 1 and total.max() < 2**31 and total.sum() == weight.sum()
    return PairTable(k[start], total.astype(np.int32), len(k))


def checked(inputs, ids, suffix):
    base = 'codex783_connections' + suffix
    raw = aggregate(inputs[base + '_no_threshold.csv.gz'], ids)
    five = aggregate(inputs[base + '.csv.gz'], ids)
    for_test = raw.cut(5)
    same = bool(np.array_equal(for_test.key, five.key) and np.array_equal(for_test.weight, five.weight))
    if not same:
        raise ValueError('Supplied five-contact table differs from pair-first aggregation')
    return raw, dict(rows=raw.rows, pairs=len(raw.key), contacts=int(raw.weight.sum()),
                     rows_at_five=five.rows, pairs_at_five=len(five.key),
                     contacts_at_five=int(five.weight.sum()), matches_file_at_five=same)


def common_counts(a, b):
    """For each key in a, return b's count (or zero for a missing pair)."""
    where = np.searchsorted(b.key, a.key)
    where[where == len(b.key)] = 0
    return np.where(b.key[where] == a.key, b.weight[where], 0)


def walks(k, n):
    incoming = np.bincount(k % n, minlength=n)
    outgoing = np.bincount(k // n, minlength=n)
    return int(incoming @ outgoing)


def compare(a, b, matches, n, t):
    am, bm = a.weight >= t, b.weight >= t
    common = am & (matches >= t)
    union = int(am.sum()+bm.sum()-common.sum())
    na, nb, ab = walks(a.key[am], n), walks(b.key[bm], n), walks(a.key[common], n)
    return dict(minimum=t, first=int(am.sum()), second=int(bm.sum()), both=int(common.sum()),
                only_first=int(am.sum() - common.sum()), only_second=int(bm.sum() - common.sum()),
                jaccard=float(common.sum()/union), first_walks=na, second_walks=nb, shared_walks=ab,
                walk_jaccard=ab/(na+nb-ab))


def matched_budget(a, b, matches):
    """Best and worst possible overlap if all tie-breaking is adversarial."""
    ref = a.weight >= 5
    k = int(ref.sum())
    bins = np.bincount(b.weight)
    cutoff = int(np.flatnonzero(np.cumsum(bins[::-1])[::-1] >= k)[-1])
    above, equal = int(bins[cutoff+1:].sum()), int(bins[cutoff])
    already = int((ref & (matches > cutoff)).sum())
    available = int((ref & (matches == cutoff)).sum())
    choose = k - above
    lo = already + max(0, choose - (equal - available))
    hi = already + min(choose, available)
    assert 0 <= lo <= hi <= k and 0 < choose <= equal
    return dict(budget=k, cutoff=cutoff, strictly_above=above, tied=equal,
                slots=choose, certain_overlap=already, available=available, overlap=[lo, hi],
                jaccard_range=[x/(2*k-x) for x in (lo, hi)])


def model_agrees(inputs, ids, a):
    g = read(inputs, 783)
    index = np.searchsorted(ids, g.ids)
    assert np.array_equal(ids[index], g.ids)
    pair = index[g.src] * len(ids) + index[g.dst]
    order = np.argsort(pair, kind='stable')
    return bool(np.array_equal(pair[order], a.key) and np.array_equal(g.count[order], a.weight))


def compute(inputs):
    ids = neurons(inputs)
    a, old = checked(inputs, ids, '')
    agrees = model_agrees(inputs, ids, a)
    if not agrees:
        raise ValueError('Shiu model and first detector inputs differ')
    b, new = checked(inputs, ids, '_princeton')
    matches = common_counts(a, b)
    return dict(neurons=len(ids), first=old, second=new, model_agrees_with_first=agrees,
                comparison=[compare(a, b, matches, len(ids), t) for t in [1, 3, 5, 10, 20]],
                fixed_size=matched_budget(a, b, matches))


if __name__ == '__main__':
    publish(compute(files(__doc__, INPUTS)))
