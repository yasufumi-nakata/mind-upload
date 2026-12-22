"""Read MICrONS static tables. Keep the full-width integer keys through every join."""
from itertools import combinations

import pandas as pd

# Column names checked against the separate *_merged_header.csv schema files.
UNIT = ["session", "scan_idx", "unit_id"]
SCAN = UNIT[:2]
FIELD = UNIT + ["field"]
PAIR = FIELD + ["target_id"]
MANUAL = "coregistration_manual_v4"
TWIN = "digital_twin_properties_bcm_coreg_v4"
SCHEMAS = {
    MANUAL: ["id", "target_id", "session", "scan_idx", "unit_id", "field", "residual", "score"],
    TWIN: ["id", "target_id", "session", "scan_idx", "unit_id", "pref_ori", "pref_dir", "gOSI", "gDSI",
           "cc_abs", "cc_max", "cc_norm", "OSI", "DSI", "readout_loc_x", "readout_loc_y"],
}
TAIL = ["volume", "pt_supervoxel_id", "pt_root_id", "pt_position_x", "pt_position_y", "pt_position_z"]


def frame(paths, version, table=MANUAL):
    columns = SCHEMAS[TWIN if table.startswith("digital_twin") else MANUAL] + TAIL
    path = paths[f"v{version}_{table}_merged.csv.gz"]
    result = pd.read_csv(path, header=None)
    result.columns = columns
    for key in UNIT + ["target_id", "pt_root_id", "pt_supervoxel_id"]:
        assert result[key].dtype == "int64"
    assert not result.duplicated(UNIT).any()
    return result.sort_values(UNIT).reset_index(drop=True)


def assignments(paths, version):
    suffix = "" if version == 1078 else "_v2"
    base = "coregistration_auto_phase3_fwd"
    a = frame(paths, version, base + suffix)
    b = frame(paths, version, "apl_functional_coreg_vess_fwd")
    c = frame(paths, version, base + "_apl_vess_combined" + suffix)
    # The intersection in Methods differs from the reconciled combined table.
    overlap = a.merge(b[PAIR], on=PAIR, validate="1:1")
    assert len(overlap.merge(c[PAIR], on=PAIR, validate="1:1")) == len(overlap)
    return {"fiducials": a, "vessels": b, "intersection": overlap, "combined": c}


def distinct_pairs(df, key):
    """Unordered pairs of observations with the same key in different scans."""
    scans = list(zip(df.session, df.scan_idx))
    return {(i, j) for group in df.groupby(key, sort=False).indices.values()
            for i, j in combinations(sorted(map(int, group)), 2) if scans[i] != scans[j]}
