"""Source Data Figs. 2, 4 and 5 of Markov et al. 2021 (doi:10.1038/s41467-021-26988-0).

Read only the numeric animal rows. A Fish # is local to a sheet and cohort.
The acute data and long-term data must never be joined on this column.
"""
from io import BytesIO
from zipfile import ZipFile

import numpy as np
import openpyxl
from scipy.io import loadmat

INPUTS = {
    "41467_2021_26988_MOESM8_ESM.xlsx": (
        "https://pmc-oa-opendata.s3.amazonaws.com/PMC8602262.1/41467_2021_26988_MOESM8_ESM.xlsx",
        "ef1f6fec664ddd7dcbe0ffd7ef393420c96c286243336ce32482249c5291f37f",
    ),
    "feedback_control_model.zip": (
        "https://zenodo.org/api/records/5052785/files/feedback_control_model.zip/content",
        "880f9ba3b76d836db409c4c6359f88d5dc796e8f8191e7bf24e345b9073cef2e",
    ),
}
WORKBOOK, CONTROLLER = INPUTS


def read_sheet(paths, sheet):
    book = openpyxl.load_workbook(paths[WORKBOOK], read_only=True, data_only=True)
    try:
        return list(book[sheet].values)
    finally:
        book.close()


def measurements(paths):
    """Return fish × (bout, rest) × 18 distinct conditions, in gt.mat order, seconds."""
    rows = read_sheet(paths, 'Fig. 2 & Extended Data Fig. 1')
    fish = [r for r in rows if type(r[0]) is int]
    assert [r[0] for r in fish] == list(range(1, 101))
    # Map workbook blocks using the column headers and the figure code (v1.1).
    data_cols = [15, 16, 17, 18, 19, 20, 28, 29, 30, 31, 2, 3, 5, 6, 7, 44, 45, 46]
    model_cols = [21, 22, 23, 24, 25, 26, 34, 35, 36, 37, 9, 10, 12, 13, 14, 52, 53, 54]
    assert rows[0][15].endswith('duration: lag)') and rows[0][27].endswith('shunted lag)')
    assert rows[0][69].endswith('duration: lag)') and 'interbout' in rows[0][69]
    expected = (['Lag 0', 'Lag 75', 'Lag 150', 'Lag 225', 'Lag 300', 'Lag ∞'] +
                ['Lag 75', 'Lag 150', 'Lag 225', 'Lag 300'] +
                ['Gain 0.33', 'Gain 0.66', 'Gain 1.33', 'Gain 1.66', 'Gain 2', '1110', '1100', '1000'])
    arr = np.array([r[1:] for r in fish], dtype=float)
    assert np.isfinite(arr).all()

    def select(cols):
        ix = np.array(cols)[None, :] + np.array([0, 54])[:, None]
        for line in ix:
            assert [str(rows[2][c]) for c in line] == expected
        return arr[:, ix - 1]

    observed, model = select(data_cols), select(model_cols)
    assert observed.shape == model.shape == (100, 2, 18)
    for c, a in [(1, 5), (4, 0), (27, 0), (32, 5), (39, 0), (40, 6), (41, 7), (42, 8), (43, 9)]:
        np.testing.assert_allclose(arr[:, [c - 1, c + 53]], observed[:, :, a], rtol=0, atol=1e-10)
    with ZipFile(paths[CONTROLLER]) as z:
        p = loadmat(BytesIO(z.read('feedback_control_model/fitted_parameters.mat')))['best_par'].T
        ground = loadmat(BytesIO(z.read('feedback_control_model/gt.mat')))
    np.testing.assert_allclose(p, arr[:, -8:], rtol=0, atol=1e-12)
    config = ground['reaf'].T
    np.testing.assert_array_equal(config[:18], config[18:])
    np.testing.assert_allclose(config[[1, 2, 3, 4, 6, 7, 8, 9], 1], [.075, .15, .225, .3] * 2)
    np.testing.assert_array_equal(config[1:10, 2], [0] * 5 + [1] * 4)
    assert np.unique(config, axis=0).shape == (18, 5)
    return observed, model, p, config[:18], ground['gt_train'].reshape(100, 2, 18)
