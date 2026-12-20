"""Check Smith et al. (2022), Fig. 1e, from the archived position tracks.

    python3 reversal.py individualityLearningV2.zip

Download the original ZIP from https://doi.org/10.5281/zenodo.4458572
(Smith et al., CC BY 4.0, https://creativecommons.org/licenses/by/4.0/).
Paper: https://doi.org/10.1098/rsbl.2021.0424. This is a Python reimplementation
of the relevant calculations in figure1_updated.m and lrnScoreUpdate.m plus
a sensitivity analysis. No MATLAB code is executed. Requires NumPy and SciPy
(>=1.9). Reports unadjusted two-sided p values and approximate 95% Fisher
intervals treating pairs from different flies as independent.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.io import loadmat
from scipy.stats import pearsonr

DIGEST = 'b2acc225d7a41827a74fc9ad88a42e8c9845f07a22974c2762cea9763fe4568a'


def read_flies(path):
    with path.open('rb') as stream:
        digest = hashlib.sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
        if digest.hexdigest() != DIGEST:
            raise ValueError('Use the original archive from Zenodo record 4458572')
        stream.seek(0)
        with ZipFile(stream) as archive:
            data = archive.read('individualityLearning/fig1_flyData.mat')
    return loadmat(io.BytesIO(data), simplify_cells=True, variable_names=['flyStruct'])['flyStruct']


def interval(record, column, oct_paired):
    start, end = record['stimulus'][1, column][[0, -1]]
    time = np.floor(record['realTime'])
    y = record['centroid'][(time > start) & (time < end), 1]
    counts = np.array([np.sum(y < 90), np.sum(y > 110)])
    # Occupancy excludes the central corridor. Distance uses all measured positions.
    fraction = counts[0] / counts.sum() if counts.sum() else np.nan
    return (fraction if oct_paired else 1 - fraction), np.nansum(abs(np.diff(y)))


def phase(record, oct_paired):
    track = record['centroid']
    if np.ndim(track) != 2 or np.isnan(track).all():
        return np.nan, np.nan, np.nan
    pre, pre_distance = interval(record, 0, oct_paired)
    post, post_distance = interval(record, -1, oct_paired)
    change = post - pre
    possible = pre if change <= 0 else 1 - pre
    return change / possible if possible else np.nan, pre_distance, post_distance


def analyze(flies):
    # The archived Figure 1 protocol pairs MCH first, then OCT in the reversal.
    scores = np.array([[phase(f['forwardLrn'], False), phase(f['reverseLrn'], True)]
                       for f in flies])
    valid = np.isfinite(scores[:, :, 0]).all(axis=1)
    # The archived MATLAB condition uses postDist(i) and the entire preDist vector.
    # For this archive the vector is not uniformly below 500 in either phase.
    if (scores[:, :, 1] < 500).all(axis=0).any():
        raise ValueError('Unexpected pre-test distance pattern')
    post = valid & (scores[:, :, 2] >= 500).all(axis=1)
    both = post & (scores[:, :, 1] >= 500).all(axis=1)
    result = {}
    for label, keep in [('archived_rule', post), ('both_windows', both), ('no_distance_filter', valid)]:
        corr = pearsonr(*scores[keep, :, 0].T)
        ci = corr.confidence_interval(confidence_level=0.95)
        result[label] = dict(n=int(keep.sum()), r=float(corr.statistic), p=float(corr.pvalue),
                             fisher_95=[float(ci.low), float(ci.high)])
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    print(json.dumps(analyze(read_flies(parser.parse_args().archive)), indent=2))
