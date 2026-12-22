"""Do two automatically linked recordings keep the same physical target?"""
from math import fsum

from common import files, publish
from microns import assignments, frame, FIELD, PAIR, SCAN, distinct_pairs

INPUTS = {
    "v1078_coregistration_manual_v4_merged.csv.gz": (
        "https://storage.googleapis.com/mat_dbs/public/minnie65_phase3_v1/v1078/coregistration_manual_v4_merged.csv.gz?generation=1771460591563123",
        "030ef723b889e9f7ec0dc8b3e335851c5907be256fe8646a444d41a23d7b475b",
    ),
    "v1078_coregistration_auto_phase3_fwd_merged.csv.gz": (
        "https://storage.googleapis.com/mat_dbs/public/minnie65_phase3_v1/v1078/coregistration_auto_phase3_fwd_merged.csv.gz?generation=1771460590481919",
        "bcf1691b356dd8b6a9040a99375eee38f09df7e58e66f1bcc703650f06ee617b",
    ),
    "v1078_apl_functional_coreg_vess_fwd_merged.csv.gz": (
        "https://storage.googleapis.com/mat_dbs/public/minnie65_phase3_v1/v1078/apl_functional_coreg_vess_fwd_merged.csv.gz?generation=1771460588786724",
        "bb4b92a40edcc6e9359549eb3fcf70ccc8d25874905cfb1273acd5bdbc276ca3",
    ),
    "v1078_coregistration_auto_phase3_fwd_apl_vess_combined_merged.csv.gz": (
        "https://storage.googleapis.com/mat_dbs/public/minnie65_phase3_v1/v1078/coregistration_auto_phase3_fwd_apl_vess_combined_merged.csv.gz?generation=1771460590317702",
        "69aad6a51d1189874833a8163721929c11914584c8a930768f18466b87863cf0",
    ),
    "v1507_coregistration_manual_v4_merged.csv.gz": (
        "https://storage.googleapis.com/mat_dbs/public/minnie65_phase3_v1/v1507/coregistration_manual_v4_merged.csv.gz?generation=1782443887853695",
        "4a76bb4be1bf77a3b077ec286deffb5f07a0088b84dda0f4414c3753c8c9ad71",
    ),
    "v1507_coregistration_auto_phase3_fwd_v2_merged.csv.gz": (
        "https://storage.googleapis.com/mat_dbs/public/minnie65_phase3_v1/v1507/coregistration_auto_phase3_fwd_v2_merged.csv.gz?generation=1782443888578864",
        "17a197c1a9edebdea033200db516b85d7e9b8578667a8ebf4e793a19d49f153e",
    ),
    "v1507_apl_functional_coreg_vess_fwd_merged.csv.gz": (
        "https://storage.googleapis.com/mat_dbs/public/minnie65_phase3_v1/v1507/apl_functional_coreg_vess_fwd_merged.csv.gz?generation=1782443885107443",
        "547e44296a103fe447c5b81ac697a3418fb8a6491763856fcbed67c7c48e683b",
    ),
    "v1507_coregistration_auto_phase3_fwd_apl_vess_combined_v2_merged.csv.gz": (
        "https://storage.googleapis.com/mat_dbs/public/minnie65_phase3_v1/v1507/coregistration_auto_phase3_fwd_apl_vess_combined_v2_merged.csv.gz?generation=1782443888674510",
        "5aa944d988bbb70a989839efbf2b1a4f2d32fd82532c4a2f97ca4944115e7a9b",
    ),
}


def audit(m, method, reference):
    # First, use an OR rule for attempted matches inside a session/scan/field.
    # Then restrict to common functional units to examine repeated measurements.
    common = method.set_index(FIELD).index.isin(m.set_index(FIELD).index)
    pos = SCAN + ["field", "target_id"]
    attempted = common | method.set_index(pos).index.isin(m.set_index(pos).index)
    joined = m[FIELD + ["target_id", "row"]].merge(method[PAIR], on=FIELD, validate="1:1",
                                                  suffixes=("_manual", "_auto"))
    assert len(joined) == int(common.sum())
    matches = joined.target_id_manual == joined.target_id_auto
    correct = set(joined.row[matches])
    hits = len(correct)
    # Pairs are counted once, even when multiple measurements exist in one field.
    def by(key):
        return {(int(joined.row.iat[i]), int(joined.row.iat[j])) for i, j in distinct_pairs(joined, key)}
    auto, manual = by("target_id_auto"), by("target_id_manual")
    assert manual <= reference
    same = auto & manual
    both_ok = sum(i in correct and j in correct for i, j in same)
    groups = joined.groupby("target_id_manual").target_id_auto.nunique()
    p = fsum(1 - 0.2**(int(x) - 1) for x in joined.target_id_manual.map(groups)) / len(joined)
    return dict(rows=len(method), targets=method.target_id.nunique(), union_attempts=int(attempted.sum()),
                shared=len(joined), hits=hits, precision=hits / int(attempted.sum()), agreement=hits / len(joined),
                available=len(manual), retained=len(same), both_correct=both_ok, coassigned_elsewhere=len(same) - both_ok,
                split=len(manual - auto), extra=len(auto - manual), auto_pairs=len(auto), lost=len(reference - manual),
                overlap_by_auto_id=p)


def main():
    paths = files(__doc__, INPUTS)
    result = {}
    for version in (1078, 1507):
        m = frame(paths, version)
        m["row"] = range(len(m))
        reference = distinct_pairs(m, "target_id")
        methods = assignments(paths, version)
        a, b = methods["fiducials"], methods["vessels"]
        # An illustrative filter defined here on the entire respective version.
        # For agreement, require the separation threshold independently on both.
        for name, x in (("fiducials", a), ("vessels", b)):
            assert x.score.notna().all()
            methods[name + "_70"] = x.loc[x.score >= x.score.quantile(.30)]
        methods["intersection_70"] = methods["fiducials_70"].merge(
            methods["vessels_70"][PAIR], on=PAIR, validate="1:1")
        # Compare alternative label assignments on identical functional observations.
        common = a[FIELD].merge(b[FIELD], on=FIELD, validate="1:1").merge(
            methods["combined"][FIELD], on=FIELD, validate="1:1")
        for name in ("fiducials", "vessels", "combined"):
            methods[name + "_shared"] = methods[name].merge(common, on=FIELD, validate="1:1")
        result[version] = dict(manual=len(m), pairs=len(reference),
                               methods={name: audit(m, x, reference) for name, x in methods.items()})
    publish(result)


if __name__ == "__main__":
    main()
