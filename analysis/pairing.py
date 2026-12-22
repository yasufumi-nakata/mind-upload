"""Reconcile acquisition units, persistent nuclei and snapshot-specific segments."""
from collections import Counter
from math import fsum

from common import files, publish
from microns import frame, UNIT, SCAN, distinct_pairs

INPUTS = {
    "v1078_coregistration_manual_v4_merged.csv.gz": (
        "https://storage.googleapis.com/mat_dbs/public/minnie65_phase3_v1/v1078/coregistration_manual_v4_merged.csv.gz?generation=1771460591563123",
        "030ef723b889e9f7ec0dc8b3e335851c5907be256fe8646a444d41a23d7b475b",
    ),
    "v1412_coregistration_manual_v4_merged.csv.gz": (
        "https://storage.googleapis.com/mat_dbs/public/minnie65_phase3_v1/v1412/coregistration_manual_v4_merged.csv.gz?generation=1778276550543740",
        "ee3b1fc87ca0a07d9fe7f2e89e40c6efbe9064efcc41be4cde49b46fdbbee97e",
    ),
    "v1507_coregistration_manual_v4_merged.csv.gz": (
        "https://storage.googleapis.com/mat_dbs/public/minnie65_phase3_v1/v1507/coregistration_manual_v4_merged.csv.gz?generation=1782443887853695",
        "4a76bb4be1bf77a3b077ec286deffb5f07a0088b84dda0f4414c3753c8c9ad71",
    ),
}

# MICrONS Consortium (Nature 2025), Extended Data Fig. 4a. Scans indexed by (session, scan).
PRINTED = {(4, 7): 1322, (5, 6): 1359, (5, 7): 1348, (6, 2): 1354, (6, 4): 1517, (6, 6): 1384,
           (6, 7): 1493, (7, 3): 1094, (7, 4): 1529, (7, 5): 892, (8, 5): 1537, (9, 3): 1558,
           (9, 4): 1231, (9, 6): 743}


def overlap(m, by):
    # Condition on a uniformly sampled observation being in test. All other
    # independent blocks of its nucleus go to test with probability p**(n-1).
    counts = m[["target_id", *by]].drop_duplicates().groupby("target_id").size()
    hist = dict(sorted(Counter(map(int, m.target_id.map(counts))).items()))
    risk = {str(t): fsum(n * (1 - (1 - t / 100)**(k - 1)) for k, n in hist.items()) / len(m)
            for t in (50, 80, 90)}
    return dict(nuclei_repeated=int((counts > 1).sum()), rows_by_blocks=hist, conditional=risk)


def main():
    paths = files(__doc__, INPUTS)
    tables = {v: frame(paths, v) for v in (1078, 1412, 1507)}
    m = tables[1507]
    versions = []
    for a, b in ((1078, 1412), (1412, 1507), (1078, 1507)):
        old, new = tables[a], tables[b]
        assert old.drop(columns="pt_root_id").equals(new.drop(columns="pt_root_id"))
        assert new.groupby("target_id").pt_root_id.nunique().max() == 1
        assert new[new.pt_root_id != 0].groupby("pt_root_id").target_id.nunique().max() == 1
        moved = new[old.pt_root_id != new.pt_root_id]
        versions.append(dict(start=a, end=b, rows_changed=len(moved), nuclei_changed=moved.target_id.nunique()))
    scans = []
    for key, sub in m.groupby(SCAN):
        session, index = map(int, key)
        n = sub.target_id.nunique()
        if key in PRINTED:
            assert PRINTED[key] == n
        scans.append(dict(session=session, scan=index, printed=PRINTED.get(key), rows=len(sub), nuclei=n,
                          repeats=len(sub) - n))
    n_printed = sum(PRINTED.values())
    extra = sum(x["nuclei"] for x in scans if x["printed"] is None)
    repeats = sum(x["repeats"] for x in scans)
    assert n_printed + extra + repeats == len(m)
    sums = {k: overlap(m, group) for k, group in (("unit", UNIT), ("scan", SCAN), ("session", ["session"]),
                                                ("nucleus", []))}
    publish(dict(rows=len(m), nuclei=m.target_id.nunique(), roots=m.pt_root_id.nunique(),
                 zero_rows=int((m.pt_root_id == 0).sum()), per_nucleus=dict(sorted(Counter(map(int,
                     m.groupby("target_id").size())).items())), cross_scan_pairs=len(distinct_pairs(m, "target_id")),
                 printed=n_printed, additional=extra, repeated_in_scan=repeats, scans=scans, splits=sums,
                 version_changes=versions))


if __name__ == "__main__":
    main()
