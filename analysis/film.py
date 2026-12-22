"""MICrONS mouse 17797. Match observation columns without loading any learned weights."""
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from microns import SCAN, UNIT, frame
from pairing import INPUTS as TABLES

FILES = json.loads(Path(__file__).with_name("movie-files.json").read_text())
MANUAL = "v1507_coregistration_manual_v4_merged.csv.gz"
INPUTS = {**FILES, MANUAL: TABLES[MANUAL]}
SCANS = ("4_7", "7_5", "8_5")
BURN = 10
REPEATS = {"4_7": [7, 8, 6, 7, 8, 7], "7_5": [9, 7, 10, 9, 8, 10], "8_5": [10] * 6}
COORDS = ["pt_position_x", "pt_position_y", "pt_position_z"]


def readout(paths, key):
    session, scan = map(int, key.split("_"))
    meta = pd.read_csv(paths[f"m{key}_metadata.csv"])
    assert len(meta) == 1 and tuple(meta.loc[0, ["animal_id", *SCAN]]) == (17797, session, scan)
    with ZipFile(paths["model-weights-v1.zip"]) as z:
        # The two mapping tables suffice. Never deserialize .pt data.
        scans = pd.read_csv(BytesIO(z.read("scans.csv")))
        units = pd.read_csv(BytesIO(z.read("units.csv")))
    selected = scans[scans.data_id == meta.data_id.iat[0]]
    assert len(selected) == 1 and tuple(selected[SCAN].iloc[0]) == (session, scan)
    cols = units[(units.session == session) & (units.scan_idx == scan)].copy()
    assert cols.readout_id.tolist() == list(range(int(selected.units.iat[0])))
    source = pd.read_csv(paths["twin-performance-meta.csv"])
    keys = ["animal_id", *SCAN, "data_id", "network_id", "instance_id", "trial_filterset_id", "videoset_id"]
    verified = source.merge(meta, on=keys, validate="1:1")
    assert len(verified) == 1 and verified.burnin.iat[0] == BURN
    perf = pd.read_csv(paths["twin-performance.csv"])
    table = cols.merge(perf, on=UNIT, validate="1:1").sort_values("readout_id").reset_index(drop=True)
    assert len(table) == len(cols)
    return table


def repeats(paths, key, n):
    for video, count in enumerate(REPEATS[key]):
        trials = []
        for t in range(count):
            p = paths[f"m{key}_units-video{video}-repeat{t}.npy"]
            a = np.load(p, allow_pickle=False)
            assert a.shape == (300, n) and a.dtype == np.float32 and np.isfinite(a).all()
            trials.append(a)
        yield np.stack(trials)


def mapped(paths, key):
    table = readout(paths, key)
    m = frame(paths, 1507)
    mapped = table.merge(m, on=UNIT, validate="1:1").sort_values("readout_id").reset_index(drop=True)
    raw = []
    for r in repeats(paths, key, len(table)):
        block = r[:, BURN:, :][:, :, mapped.readout_id.to_numpy()]
        raw.append(block.mean(axis=0, dtype=np.float64).T)
    # Use each trial once within a movie. All movies contribute the same number of frames.
    return mapped, np.stack(raw, axis=1)


def nuclei(paths, key):
    """Collapse multiple ROIs per nucleus to one trace *within* each scan."""
    table, raw = mapped(paths, key)
    ids, first, idx, count = np.unique(table.target_id.to_numpy(), return_index=True,
                                        return_inverse=True, return_counts=True)
    assert table.groupby("target_id")[COORDS + ["pt_root_id"]].nunique().max().max() == 1
    means = np.zeros((len(ids), *raw.shape[1:]))
    np.add.at(means, idx, raw)
    means /= count[:, None, None]
    return table.iloc[first].set_index("target_id").assign(records=count), means


def standard(series):
    """Centre and rescale each row so dot products yield Pearson correlations."""
    data = series.reshape(len(series), -1)
    v = data - data.mean(axis=1, keepdims=True)
    length = np.linalg.norm(v, axis=1)
    assert np.all(np.isfinite(length) & (length > 0))
    return v / length[:, None]


def geometry(rows):
    """MICrONS annotation points in the default 4 x 4 x 40 nm grid. Return micrometres."""
    return rows[COORDS].to_numpy(float) * np.array([.004, .004, .040])
