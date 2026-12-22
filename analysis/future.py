"""Forecast first-bout duration after returning to normal feedback.

Freeze regressions fitted to Markov et al. Fig. 4, then evaluate the same
coefficients on the two populations in Fig. 5. This is an exploratory
transfer between cohorts in one study, not a prospective validation.
"""
import numpy as np

from common import files, publish
from adaptation import read, INPUTS, GROUPS


def design(rows, group):
    parts = []
    for condition, lag in [('normal', 0), ('lag', 1)]:
        means = rows[group, condition]['blocks'][:, [1, 2, 22, 23]]
        parts.append(np.column_stack([np.ones(len(means)), np.full(len(means), lag), means]))
    all_rows = np.vstack(parts)
    return all_rows[np.isfinite(all_rows).all(axis=1)]


def evaluate(test, beta, rng):
    x, y = test[:, :-1], test[:, -1]
    pred = np.column_stack([x[:, 2], x[:, 4], x @ beta.T])
    error = np.abs(pred - y[:, None])
    # Pair forecasts on the same animal. Stratify resampling by delay arm.
    gain = error[:, 3] - error[:, -1]
    swapped = []
    for arm in range(2):
        idx = x[:, 1] == arm
        one = x[idx]
        # Swap early and late measurements as a pair, within exposure and cohort.
        cross = (one[:, :3] @ beta[-1, :3])[:, None] + (one[:, 3:] @ beta[-1, 3:])[None, :]
        off = ~np.eye(len(one), dtype=bool)
        swapped.extend((np.abs(cross - y[idx, None])[off].reshape(len(one), -1).mean(axis=1)).tolist())
    sampled = []
    for arm in range(2):
        v = gain[x[:, 1] == arm]
        sampled.append(rng.choice(v, (10000, len(v)), replace=True).sum(axis=1))
    return dict(swapped_ms=float(np.mean(swapped)), n=len(x), arms=np.bincount(x[:, 1].astype(int)).tolist(),
                mae_ms=error.mean(axis=0).tolist(),
                mae_by_arm=[error[x[:, 1] == a].mean(axis=0).tolist() for a in (0, 1)],
                improvement_ms=float(gain.mean()), improvement_ci_ms=np.quantile(
                    (sampled[0] + sampled[1]) / len(x), [.025, .975]).tolist(),
                improved=int((gain > 0).sum()), worse=int((gain < 0).sum()))


def forecast(rows):
    train = design(rows, 'wild')
    assert len(train) == 203
    models = [[0, 1], [0, 1, 2], [0, 1, 2, 3], [0, 1, 4], [0, 1, 2, 4], [0, 1, 2, 3, 4]]
    beta = np.zeros((len(models), 5))
    for i, cols in enumerate(models):
        b, _, rank, _ = np.linalg.lstsq(train[:, cols], train[:, -1], rcond=None)
        assert rank == len(cols)
        beta[i, cols] = b
    rng = np.random.default_rng(11912)
    return dict(n_fit=len(train), terms=['intercept', 'delay', 'baseline', 'first', 'last'],
                prediction=['copy_baseline', 'copy_last', 'arm', 'baseline', 'early', 'recent', 'baseline_last', 'full'],
                coefficients=beta.tolist(), test={g: evaluate(design(rows, g), beta, rng) for g in GROUPS[1:]})


if __name__ == '__main__':
    publish(forecast(read(files(__doc__, INPUTS))))
