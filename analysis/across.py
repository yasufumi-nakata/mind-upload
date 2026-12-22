"""Is the ordering of anatomical baselines stable when the recording session changes?

Within each scan pair keep the exact same nuclei in all four assignments. This
controls coverage while exchanging which scan supplies the candidate signals.
"""
from collections import Counter
from itertools import combinations

import numpy as np
import pandas as pd

from common import files, publish
from film import SCANS, standard
from microns import frame
from partners import INPUTS, PRE, POST, anatomy, recordings, groups, corr


def measure(x, y, group):
    return dict(recipients=corr(x, y[group.recipients].sum(axis=0)),
                matched=corr(x, y[group.matched].sum(axis=0)),
                nearest=corr(x, y[group.nearest].sum(axis=0)),
                population=corr(x, y.sum(axis=0) - y[group.sender]),
                same=corr(x, y[group.sender]))


def design(pair, masks):
    directions = ["first", "second", "first_to_second", "second_to_first"]
    rows = []
    for g in masks:
        if not g.matched.size:
            continue
        a, b = pair
        data = dict(zip(directions, [measure(x[g.sender], y, g) for x, y in
                                     [(a, a), (b, b), (b, a), (a, b)]]))
        rows.append(data)
    r = {name: pd.DataFrame([d[name] for d in rows]) for name in directions}
    r["within"] = (r["first"] + r["second"]) / 2
    r["across"] = (r["first_to_second"] + r["second_to_first"]) / 2
    summary = {}
    for name, t in r.items():
        rec = t.recipients
        summary[name] = {k: dict(median=float(u.median()), higher=int((rec > u + 1e-10).sum()),
                                 lower=int((rec < u - 1e-10).sum()),
                                 paired_median=float((rec - u).median())) for k, u in t.items()}
    for key in ["nearest", "matched", "population"]:
        d = [r[k].recipients - r[k][key] for k in ["within", "across"]]
        summary["shift_" + key] = dict(median=float((d[1] - d[0]).median()),
                                       improved=int((d[1] - d[0] > 1e-10).sum()),
                                       lost=int(((d[0] > 1e-10) & (d[1] < -1e-10)).sum()),
                                       gained=int(((d[0] < -1e-10) & (d[1] > 1e-10)).sum()))
    return summary


def demean(z):
    x = z.reshape(len(z), 6, -1)
    return standard(x - x.mean(axis=2, keepdims=True))


def manual_roots(paths):
    """Nuclei assigned manually before requiring any released movie-response columns."""
    table = frame(paths, 1507)
    valid = table[table.pt_root_id != 0]
    assert valid.groupby("target_id").pt_root_id.nunique().max() == 1
    assert valid.groupby("pt_root_id").target_id.nunique().max() == 1
    nuclei = valid.drop_duplicates("pt_root_id").set_index("pt_root_id").target_id
    counts = []
    for label in SCANS:
        a, b = map(int, label.split("_"))
        mask = (valid.session == a) & (valid.scan_idx == b)
        counts.append(valid.loc[mask, "pt_root_id"].value_counts())
    return counts, nuclei


def coverage(manual, available, selected, clean, masks, pair, nuclei):
    """Hold the published traces and synapse table fixed. Add only missing nuclei.

    One comparison uses the sender and every directly detected recipient within
    the manually shared set. A larger pool can change a comparison even if its
    sender was already included. The bounds allow every affected score to vary.
    """
    shared = set(manual[0].index) & set(manual[1].index)
    first, second = (shared.intersection(df.pt_root_id) for df in available)
    roots = selected.pt_root_id.to_numpy()
    seen = set(roots)
    assert first & second == seen
    missing = shared - seen
    # One response per nucleus per scan. Freeze averages where at least one column exists.
    partial = set()
    for count_by_root, frame0 in zip(manual, available, strict=True):
        for root, n in frame0[["pt_root_id", "records"]].itertuples(index=False, name=None):
            if root in seen:
                assert n <= count_by_root[root]
                if n < count_by_root[root]:
                    partial.add(root)

    edges = clean[clean[PRE].isin(shared) & clean[POST].isin(shared)]
    targets = edges.groupby(PRE)[POST].agg(set).to_dict()
    subsets = {roots[g.sender]: g for g in masks}
    assert set(subsets) == {s for s, t in targets.items() if s in seen and t & seen}
    assert all(set(roots[g.recipients]) == targets[s] & seen for s, g in subsets.items())
    # Across these three pairs, every incomplete comparison lacks one nucleus
    # and that nucleus has a trace on exactly one side. Check before ranking.
    required = {s: ({s} | t) & missing for s, t in targets.items()}
    assert all(len(need) <= 1 for need in required.values())
    counts = Counter(next(iter(need)) for need in required.values() if need)
    assert all(key in first ^ second for key in counts)
    fixed = {s for s, need in required.items() if not need}
    assert all(not ((targets[s] | {s}) & partial) for s in fixed)
    a, b = pair
    victories = set()
    for s, g in subsets.items():
        # Average the two cross-scan correlations, as in design().
        score = (corr(a[g.sender], b[g.recipients].sum(axis=0)) +
                 corr(b[g.sender], a[g.recipients].sum(axis=0))) / 2
        if corr(a[g.sender], b[g.sender]) > score + 1e-10:
            victories.add(s)
    # Counts are additive here precisely because each incomplete comparison
    # needs a single nucleus. With larger missing sets this rule would change.
    priorities = []
    for key in sorted(counts, key=lambda x: (-counts[x], nuclei[x])):
        senders = sorted(int(nuclei[s]) for s, need in required.items() if key in need)
        priorities.append(dict(nucleus=int(nuclei[key]), needed_in="second" if key in first else "first",
                               is_sender=key in targets, for_senders=senders))
    gains = [len(entry["for_senders"]) for entry in priorities]
    pair_gains = Counter(a + b for a, b in combinations(gains + [0] * (len(missing) - len(gains)), 2))
    curve = []
    for n in range(len(missing) + 1):
        mean_gain = n * sum(gains) / len(missing) if missing else 0.
        curve.append(dict(n=n, prioritized=len(fixed) + sum(gains[:n]),
                          uniform_mean=len(fixed) + mean_gain))
    extra = set(targets) - set(subsets)
    return dict(manual=len(shared), only_first=len(first - second), only_second=len(second - first),
                neither=len(shared - first - second), both=len(seen), partial_columns=len(partial),
                manual_pairs=sum(map(len, targets.values())), manual_contacts=len(edges),
                manual_senders=len(targets), unchanged=len(fixed), expanded=len(subsets) - len(fixed),
                extra=len(extra), extra_sender=len(extra - seen), extra_recipients=len(extra & seen),
                recorded_wins=len(victories), fixed_wins=len(fixed & victories),
                upper=len(targets) - len(fixed - victories), needed_nuclei=len(counts),
                missing_first=len(set(counts) - first), missing_second=len(set(counts) - second),
                priorities=priorities, curve=curve,
                two_trace_gains={str(n): pair_gains[n] for n in sorted(pair_gains)})


def main():
    paths = files(__doc__, INPUTS)
    a, listed, clean, same, _ = anatomy(paths)
    rows, _, scans, _ = recordings(paths, a, listed)
    manual, nuclei = manual_roots(paths)
    out = {}
    for i, j in combinations(range(len(scans)), 2):
        mask = rows.index.isin(scans[i][0].index) & rows.index.isin(scans[j][0].index)
        selection = rows[mask].copy()
        # All nuclei used in this comparison share the same two selected scans.
        selection["scans"] = "both"
        pair = [z[b.index.get_indexer(selection.index)] for b, z in (scans[i], scans[j])]
        sets = list(groups(selection, clean, same))
        keep = [g for g in sets if g.matched.size]
        support = coverage((manual[i], manual[j]), (scans[i][0], scans[j][0]),
                           selection, clean, keep, pair, nuclei)
        scores = design(pair, keep)
        assert support["recorded_wins"] == scores["across"]["same"]["lower"]
        out[SCANS[i] + "-" + SCANS[j]] = dict(
            nuclei=len(selection), senders=len(sets), complete=len(keep),
            listed=int(selection.listed.iloc[[g.sender for g in keep]].sum()),
            pairs=sum(len(g.recipients) for g in keep),
            contacts=sum(int(g.contacts.sum()) for g in keep),
            all_movies=scores, centered=design(list(map(demean, pair)), keep), coverage=support)
    publish(out)


if __name__ == "__main__":
    main()
