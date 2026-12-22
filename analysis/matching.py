"""Is a controller specific to a fish, beyond the average length of its swim?

A finite-panel comparison of the authors' 100 parameter sets and figure
summaries. The animals were involved in fitting. A rank or a paired count
here is neither an identification probability nor a test in new animals.
"""
import numpy as np

from common import files, publish
from swimming import INPUTS, measurements


def scores(y, prediction):
    """One row per fish, one column per controller. Use MAE in milliseconds."""
    n = len(y)
    assert y.shape == prediction.shape and np.isfinite(y).all() and np.isfinite(prediction).all()
    # Integer nanoseconds for reproducible ties in MAE. Input tables are in seconds.
    loss = np.rint(1e9 * np.abs(y[:, None, :] - prediction[None, :, :]).mean(axis=2)).astype(np.int64)
    same = np.diag(loss)
    other = loss[~np.eye(n, dtype=bool)].reshape(n, n - 1)
    # Fair baselines given a row's matched measurement: one controller, a
    # condition-wise median of other controllers, or a median of other fish.
    medians = []
    for arr in (prediction, y):
        typical = np.stack([np.median(np.delete(arr, i, axis=0), axis=0) for i in range(n)])
        error = np.abs(y - typical).mean(axis=1)
        medians.append(dict(mae_ms=float(error.mean() * 1000),
                            wins=int((same < np.rint(1e9 * error)).sum())))
    ahead = (other < same[:, None]).sum(axis=1)
    ties = (other == same[:, None]).sum(axis=1)
    win = int((other > same[:, None]).sum())
    return dict(n=n, features=y.shape[1], matched_ms=float(same.mean() / 1e6),
                swapped_ms=float(other.mean() / 1e6), stricter_wins=win,
                tied_pairs=int(ties.sum()), pairs=n * (n - 1),
                first=int(((ahead + ties) == 0).sum()), median_midrank=float(np.median(1 + ahead + ties / 2)),
                better_than_mean_swap=int((same < other.mean(axis=1)).sum()),
                other_controller_median=medians[0], other_fish_median=medians[1])


def compare(y, pred):
    def profile(a):
        return a - a.mean(axis=1, keepdims=True)

    def contrast(a):
        return a[:, 1:5] - a[:, 6:10]

    return dict(durations=scores(y, pred), centred=scores(profile(y), profile(pred)),
                after_swim=scores(contrast(y), contrast(pred)))


def run(paths):
    observed, model, _, _, train = measurements(paths)
    assert not np.array_equal(train, observed)
    return dict(observed=dict(swim=compare(observed[:, 0], model[:, 0]),
                              rest=compare(observed[:, 1], model[:, 1])),
                training=dict(swim=compare(train[:, 0], model[:, 0]),
                              rest=compare(train[:, 1], model[:, 1])))


if __name__ == '__main__':
    publish(run(files(__doc__, INPUTS)))
