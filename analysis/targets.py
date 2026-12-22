"""Follow the identities and comparison units in Ding et al., Supplementary Tables 1, 2, 21 and 22.

The source workbook contains summary tests. The arithmetic below neither refits the
author models nor constructs new p-values from the neurons.
"""
import numpy as np
import openpyxl
import pandas as pd
from scipy.stats import false_discovery_control

from common import files, publish

INPUTS = {
    "41586_2025_8840_MOESM3_ESM.xlsx": (
        "https://pmc-oa-opendata.s3.amazonaws.com/PMC11981947.1/41586_2025_8840_MOESM3_ESM.xlsx",
        "7c23d1c533a4f175802d00418509bddc24e6b8918c9a67e6a098f2d1ca694a49",
    ),
    "v1507_proofreading_status_and_strategy_merged.csv.gz": (
        "https://storage.googleapis.com/mat_dbs/public/minnie65_phase3_v1/v1507/proofreading_status_and_strategy_merged.csv.gz?generation=1782443897583585",
        "d10300976fc3dd5fdb411dd0308dff75ee1385bc08b69639c9f8d7e970a1c4b1",
    ),
    "v1507_proofreading_status_and_strategy_merged_header.csv": (
        "https://storage.googleapis.com/mat_dbs/public/minnie65_phase3_v1/v1507/proofreading_status_and_strategy_merged_header.csv?generation=1782443897550414",
        "0576b8b864f3441bcd9ca1a40915dbd76bcbb54c9bb7d8758318b796cfdb621c",
    ),
    "v1507_nucleus_functional_area_assignment_merged.csv.gz": (
        "https://storage.googleapis.com/mat_dbs/public/minnie65_phase3_v1/v1507/nucleus_functional_area_assignment_merged.csv.gz?generation=1782443896954699",
        "74af67fa38ba63e1e51d24910ab5c27049e4930e1ef3233f5a760a46a0db74dd",
    ),
    "v1507_nucleus_functional_area_assignment_merged_header.csv": (
        "https://storage.googleapis.com/mat_dbs/public/minnie65_phase3_v1/v1507/nucleus_functional_area_assignment_merged_header.csv?generation=1782443896573235",
        "bdecbf48432f08e07382ad37bc0b42eee9d6178a21074ec07ef6c38a671a8377",
    ),
}
BOOK = '41586_2025_8840_MOESM3_ESM.xlsx'
AREAS = 'nucleus_functional_area_assignment_merged'
STRATEGY = 'proofreading_status_and_strategy_merged'


def load_table(paths, name):
    stem = "v1507_" + name
    headers = paths[stem + "_header.csv"].read_text().splitlines()
    df = pd.read_csv(paths[stem + ".csv.gz"], names=[s.split(",")[0] for s in headers])
    for key in set(df) & {"id", "pt_root_id", "pre_pt_root_id", "post_pt_root_id", "target_id"}:
        assert df[key].dtype == "int64"
    return df


def source(paths):
    book = openpyxl.load_workbook(paths[BOOK], read_only=True, data_only=True)
    sheets = {i: list(book[f"Supplemental Table {i}"].values) for i in (1, 2, 21, 22)}
    book.close()
    return sheets


def senders(sheets):
    head = sheets[1][2]
    assert head == ("nucleus_id", "area", "layer", "proofreading_method_desc")
    return pd.DataFrame(sheets[1][3:], columns=("target_id", "area", "layer", "status"))


def compared(sheets):
    assert "presyn-postsyn" in sheets[21][0][0] and "postsyn-postsyn" in sheets[22][0][0]
    pre, post = [pd.DataFrame(sheets[i][3:], columns=sheets[i][2]) for i in (21, 22)]
    diff = pd.DataFrame(sheets[2][3:], columns=sheets[2][2])
    for df in (diff, post):
        assert len(df) == 12 and len(df["Comparison"].unique()) == 3
        corrected = false_discovery_control(df["p-value"].to_numpy(), method="bh")
        np.testing.assert_allclose(corrected, df["adjusted p-value"], rtol=1e-11, atol=1e-15)
    out = {}
    for area, g in diff.groupby("Projection type", sort=True):
        values = g.set_index("Comparison")["Mean pairwise difference"]
        a, b, c = values["ADP vs Same region"], values["Connected vs ADP"], values["Connected vs Same region"]
        assert abs(a + b - c) < 1e-12 and g.iloc[:, -1].nunique() == 1
        total = [t[(t["Projection type"] == area) &
                   (t["Comparison"] == "observed vs expected")] for t in (pre, post)]
        assert all(len(t) == 1 for t in total)
        x, y = [t.iloc[0] for t in total]
        size = "# of presynaptic neurons"
        assert x[size] == y[size]
        out[area] = dict(n_pair=int(g.iloc[0, -1]), proximity=float(a), contact=float(b),
                         total=float(c), contact_share=float(b / c), n_model=int(y[size]),
                         pre_post_p=float(x["p-value"]), post_post_p=float(y["p-value"]),
                         post_post_adjusted=float(y["adjusted p-value"]))
    return out


def identify(paths, listed):
    areas = load_table(paths, AREAS)
    current = load_table(paths, STRATEGY)
    paired = listed.merge(areas, on="target_id", validate="1:1")
    result = paired.merge(current, on="pt_root_id", validate="1:1")
    assert len(result) == len(listed) and (result.status_axon == "t").all()
    main = (result.area == "V1") == (result.tag == "V1")
    return dict(n=len(result), different=int((result.area != result.tag).sum()),
                same_broad=int(main.sum()), labels=pd.crosstab(result.area, result.tag).to_dict("index"),
                strategy=pd.crosstab(result.status, result.strategy_axon).to_dict("index"))


if __name__ == "__main__":
    inputs = files(__doc__, INPUTS)
    tabs = source(inputs)
    publish(dict(mapping=identify(inputs, senders(tabs)), by_projection=compared(tabs)))
