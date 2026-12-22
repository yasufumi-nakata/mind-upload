"""Reconcile the public FlyWire 783 pairs with input to the Shiu model.

Lin et al. 10.1038/s41586-024-07968-y, Methods and Extended Data Table 2.
Use 64-bit integer identifiers and group by ordered pair before thresholding.
"""
import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.feather as ft
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

from common import files, publish
from flymodel import read, versions

INPUTS = {
    "proofread_root_ids_783.npy": (
        "https://zenodo.org/api/records/10676866/files/proofread_root_ids_783.npy/content",
        "7c7b7e818e9232e5ab64793d52ba20574dbe9da3a6509fbc74193b0f259a01be",
    ),
    "proofread_connections_783.feather": (
        "https://zenodo.org/api/records/10676866/files/proofread_connections_783.feather/content",
        "24f960ae3e7d4f8cd30db3b62e99fb5179cc3d1e76d8c155bfb441e9737d3faf",
    ),
}
INPUTS.update(versions(783))


def source(paths):
    root = np.load(paths['proofread_root_ids_783.npy'], allow_pickle=False)
    assert root.max() <= np.iinfo(np.int64).max
    ids = np.sort(root.astype(np.int64))
    assert np.all(ids[1:] > ids[:-1])
    col = ['pre_pt_root_id', 'post_pt_root_id', 'neuropil', 'syn_count']
    raw = ft.read_table(paths['proofread_connections_783.feather'], columns=col)
    assert all(x.null_count == 0 for x in raw.columns)

    def index(k):
        code = pc.index_in(raw.column(k), value_set=pa.array(ids))
        assert code.null_count == 0
        return code.to_numpy()

    a, b = index(col[0]), index(col[1])
    assert np.all(a != b)
    labels = np.array(sorted(pc.unique(raw.column(col[2])).to_pylist()))
    tag = pc.index_in(raw.column(col[2]), value_set=pa.array(labels.tolist())).to_numpy()
    w = raw.column(col[3]).to_numpy()
    assert 0 < w.min() <= w.max() < 32768
    return ids, a, b, w.astype(np.int32), labels, tag


def topology(n, a, b, count, threshold):
    take = count >= threshold
    u, v, c = a[take], b[take], count[take]
    mat = csr_matrix((np.ones(len(u), np.int8), (u, v)), shape=(n, n))
    assert mat.nnz == len(c)
    indeg = np.bincount(v, minlength=n)
    outdeg = np.bincount(u, minlength=n)
    _, groups = connected_components(mat, directed=True, connection='strong')
    rec = int(mat.multiply(mat.T).nnz)
    return dict(minimum=threshold, pairs=len(c), contacts=int(c.sum()), reciprocal_pairs=rec // 2,
                largest_strong=int(np.bincount(groups).max()), isolates=int(((indeg+outdeg) == 0).sum()),
                input_only=int(((outdeg == 0) & (indeg > 0)).sum()),
                output_only=int(((indeg == 0) & (outdeg > 0)).sum()))


def compute(paths):
    ids, pre, post, weight, labels, tag = source(paths)
    n = len(ids)
    region_keys = (pre.astype(np.int64)*n + post)*len(labels) + tag
    order = np.argsort(region_keys, kind='stable')
    key = region_keys[order]
    assert np.all(key[1:] > key[:-1])
    key //= len(labels)
    first = np.r_[0, 1 + np.flatnonzero(np.diff(key))]
    cells = key[first]
    total = np.add.reduceat(weight[order], first, dtype=np.int64)
    peak = np.maximum.reduceat(weight[order], first)
    assert 'UNASGD' in labels
    keep = tag != np.searchsorted(labels, 'UNASGD')
    bound = np.add.reduceat((weight * keep)[order], first, dtype=np.int64)
    multi = np.diff(np.r_[first, len(key)]) > 1
    u = (cells // n).astype(np.int32)
    v = (cells % n).astype(np.int32)
    assert np.all(total >= peak) and total.sum() == weight.sum()
    example = int(np.flatnonzero((total == 5) & (peak == 3) & (bound == 5))[0])
    lo, hi = first[example:example+2]
    ix = order[lo:hi]
    e = dict(pre=str(ids[u[example]]), post=str(ids[v[example]]),
             regions={labels[tag[i]].item(): int(weight[i]) for i in ix})
    del key, region_keys, pre, post, order
    g = read(paths, 783)
    mapping = np.searchsorted(ids, g.ids)
    assert np.array_equal(ids[mapping], g.ids)
    missing = np.setdiff1d(np.arange(n), mapping)
    involved = np.zeros(n, bool)
    involved[u], involved[v] = True, True
    absent = int(involved[missing].sum())
    model = mapping[g.src]*n + mapping[g.dst]
    order = np.argsort(model, kind='stable')
    same_edges = np.array_equal(model[order], cells)
    same_counts = same_edges and np.array_equal(g.count[order], total)
    agreement = dict(model_cells=len(g.ids), not_listed=len(missing), not_listed_with_partners=absent,
                     isolates_in_model=int((~involved[mapping]).sum()), same_ordered_pairs=bool(same_edges),
                     same_contact_counts=bool(same_counts))
    del g, model, order
    methods = []
    for minimum in (1, 3, 5, 10, 20):
        kept = total >= minimum
        hit = peak >= minimum
        local = int((weight >= minimum).sum())
        methods.append(dict(**topology(n, u, v, total, minimum),
                            row_first_rows=local, row_first_pairs=int(hit.sum()),
                            row_first_contacts=int(weight[weight >= minimum].sum()),
                            row_first_lost=int((kept & ~hit).sum()),
                            only_assigned=int((bound >= minimum).sum()),
                            multiple_regions=int((kept & multi).sum())))
    return dict(release='10.5281/zenodo.10676866', neurons=n, rows=len(weight),
                regions=len(labels)-1, unassigned_rows=int((~keep).sum()),
                unassigned_contacts=int(weight[~keep].sum()), match=agreement,
                by_threshold=methods, example=e)


if __name__ == '__main__':
    publish(compute(files(__doc__, INPUTS)))
