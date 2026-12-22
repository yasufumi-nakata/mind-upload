"""Revisit 183 neuronal reconstructions and 60 matched fast reviews.

Dorkenwald et al. doi:10.1038/s41592-021-01330-0 Fig. 5 and Extended Data
Fig. 6. Use the third review as a reference, not independent ground truth.
"""
from statistics import mean, median

from common import files, publish
from flycounts import counts

INPUTS = {
    "nvx_performance_dict.dl": (
        "https://raw.githubusercontent.com/seung-lab/FlyWirePaper/9fe2bb1ddb5d1c1e546610c8049da3f8f57bc19d/data/nvx_performance_dict.dl",
        "b012ef7a1eca8e07d5fad5dda4962ab286ad44bc6622aa27d4cafc238381fda0",
    ),
    "nsyn_performance_dict.dl": (
        "https://raw.githubusercontent.com/seung-lab/FlyWirePaper/9fe2bb1ddb5d1c1e546610c8049da3f8f57bc19d/data/nsyn_performance_dict.dl",
        "00cacae616577c432037c177285618f41dd81a6300a864de7680d59e5763d565",
    ),
    "nvx_fast_performance_dict.dl": (
        "https://raw.githubusercontent.com/seung-lab/FlyWirePaper/9fe2bb1ddb5d1c1e546610c8049da3f8f57bc19d/data/nvx_fast_performance_dict.dl",
        "fc3bad36ac44fee3a9a357ae08bbd7acd5d7fac6b7d592c39f0461701f753e1a",
    ),
    "nsyn_fast_performance_dict.dl": (
        "https://raw.githubusercontent.com/seung-lab/FlyWirePaper/9fe2bb1ddb5d1c1e546610c8049da3f8f57bc19d/data/nsyn_fast_performance_dict.dl",
        "bc7c0542ea3c7f1f71b59d4f32114759e3b856d78eb62d46da8bec76535c93b4",
    ),
    "proofreading_round_vx_change_dict.dl": (
        "https://raw.githubusercontent.com/seung-lab/FlyWirePaper/9fe2bb1ddb5d1c1e546610c8049da3f8f57bc19d/data/proofreading_round_vx_change_dict.dl",
        "ba51504414a2a0082461a4353eb4d425dc15d00eeb345867b903aa89acdc4f7b",
    ),
}


def collapse(row, kind):
    def total(label):
        n = row[label + '_' + kind]
        return sum(n) if isinstance(n, (tuple, list)) else n

    tp, fp, fn = map(total, ('tp', 'fp', 'fn'))
    assert min(tp, fp, fn) >= 0
    den = 2*tp + fp + fn
    return dict(tp=tp, fp=fp, fn=fn, f1=2*tp/den if den else None)


def pair(v, s):
    return {'voxel': collapse(v, 'nvx'), 'synapse': collapse(s, 'nsyn')}


def scores(data):
    # The original notebook assigns zero to an undefined F1.
    def stats(xs):
        vals = [0 if v is None else v for v in xs]
        return dict(mean=mean(vals), median=median(vals), undefined=xs.count(None))
    return {k: stats([v[k]['f1'] for v in data.values()]) for k in ('voxel', 'synapse')}


def cross(data, cut):
    pass_v = {i for i in data if data[i]['voxel']['f1'] >= cut}
    pass_s = {i for i in data if data[i]['synapse']['f1'] >= cut}
    return dict(minimum=cut, both=len(pass_v & pass_s), voxel_only=len(pass_v - pass_s),
                synapse_only=len(pass_s - pass_v), neither=len(data) - len(pass_s | pass_v))


def edits(vx):
    work = []
    for r in (1, 2, 3):
        edits = [cell.get(r, []) for cell in vx.values()]
        # Physical change strictly greater than one cubic micrometre.
        large = [sum(abs(delta)*16*16*40 > 10**9 for delta in batch) for batch in edits]
        sizes = [len(batch) for batch in edits]
        work.append(dict(round=r, edits=sum(sizes), median=median(sizes),
                         large=sum(large), median_large=median(large), none=sum(n == 0 for n in sizes)))
    return work


def change(a, b, cut):
    def low(x):
        return {i for i, v in x.items() if v['synapse']['f1'] < cut}
    lo, after = low(a), low(b)
    return dict(minimum=cut, below_twice=len(lo & after), rise=len(lo - after),
                fall=len(after - lo), high_twice=len(a) - len(lo | after))


def compute(paths):
    v, s, fv, fs, vx = (counts(paths[k]) for k in INPUTS)
    assert v.keys() == s.keys() == vx.keys()
    assert fv.keys() == fs.keys() and set(fv) <= set(v)
    assert len(v) == 183 and len(fv) == 60
    standard = [{i: pair(v[i][r], s[i][r]) for i in sorted(v)} for r in range(3)]
    fast = {i: pair(fv[i], fs[i]) for i in sorted(fv)}
    # Validate reference totals by measurement, not merely by label.
    different = {}
    for label, table in [('one', standard[1]), ('two', standard[2]), ('fast', fast)]:
        different[label] = {}
        for field in ('voxel', 'synapse'):
            def final(x):
                return x[field]['tp'] + x[field]['fn']
            different[label][field] = sum(final(table[i]) != final(standard[0][i]) for i in table)

    cuts = (.9, .95, .98, .99)
    defined = [{i: row for i, row in data.items() if row['synapse']['f1'] is not None} for data in standard]
    assert defined[0].keys() == defined[1].keys() == defined[2].keys()
    subset = [{i: row[i] for i in fast} for row in standard]
    assert all(row['synapse']['f1'] is not None for row in fast.values())
    high_volume = [i for i, cell in defined[1].items() if cell['voxel']['f1'] >= .95]
    gap = max(high_volume, key=lambda i: defined[1][i]['voxel']['f1'] - defined[1][i]['synapse']['f1'])
    return dict(cells=len(v), fast_cells=len(fast), measured=len(defined[0]),
                reference_check=different, recorded_edits=edits(vx), paper_f1=[scores(t) for t in standard],
                matched_f1=[scores(t) for t in subset + [fast]],
                cross_tab=[[cross(t, c) for c in cuts] for t in defined],
                synapse_transitions=[change(defined[1], defined[2], c) for c in cuts],
                fast_vs_one=[change(subset[1], fast, c) for c in cuts],
                example=dict(cell=gap, after_one=defined[1][gap], after_two=defined[2][gap]))


if __name__ == '__main__':
    publish(compute(files(__doc__, INPUTS)))
