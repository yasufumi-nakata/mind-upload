"""Temporal validation from individually scored bouts in Markov et al. (2021).

A second analysis of the acute experiment. Discard fitted parameters when
making predictions. Split by trial number before averaging any measurements
used to predict the future. Equal weights for each condition and fish.
"""
import numpy as np
from scipy.io import loadmat

from common import files, publish
from swimming import INPUTS as TABLES, measurements
from ziprange import deflated

ARCHIVE = 'https://zenodo.org/api/records/5052785/files/behavioral_data.zip/content'
# behavioral_data/acute_reaction_experiment/WT_TL_group/pooled_data.mat
INPUTS = {**TABLES, 'acute.mat': (ARCHIVE, '620a7143f451f2e0961712b1ddc231d9a258325ec575f5390511958caa0d75df')}
READERS = {'acute.mat': deflated(12604420644, 2666860410, 100844558, 101443961)}
PARTS = ('bout_duration', 'next_interbout_duration')


def split(paths):
    table, _, _, c, _ = measurements(paths)
    fish = loadmat(paths['acute.mat'], simplify_cells=True)['behavior']
    assert len(fish) == len({f['fish_id'] for f in fish}) == len(table)
    # Shunted lags are stored as gain drops from 0 to the lag time.
    conditions = c[:, [0, 1, 3, 4]].astype(np.float32)
    conditions[6:10, 3] = conditions[6:10, 1]
    conditions[6:10, 1] = 0
    keys = ['gain', 'lag', 'gain_drop_start', 'gain_drop_end']
    sums = np.zeros((len(fish), 2, 2, 18))
    counts = np.zeros_like(sums, dtype=np.int64)
    for i, row in enumerate(fish):
        b = row['bouts']
        ok = b['good_bouts'].astype(bool)
        tr = b['trial'][ok]
        assert np.all((21 <= tr) & (tr <= 230))
        settings = np.column_stack([b[k][ok] for k in keys])
        assigned = (settings[:, None, :] == conditions).all(axis=2)
        assert np.all(assigned.sum(axis=1) == 1)
        values = np.column_stack([b[k][ok] for k in PARTS]).astype(float)
        for half, mask in enumerate((tr <= 125, tr > 125)):
            v = values[mask]
            sums[i, half] = np.nan_to_num(v).T @ assigned[mask]
            counts[i, half] = np.isfinite(v).astype(np.int64).T @ assigned[mask]
    assert counts.min() > 0
    complete = sums.sum(axis=1) / counts.sum(axis=1)
    # Check all 3,600 animal/condition/output cells. The original means are
    # stored at single precision in the MAT file. Do not use these in fitting.
    delta = abs(complete - table)
    assert delta.max() < 0.000001
    return counts, 1000 * sums / counts, float(delta.max() * 1000)


def panel(early, late, n, rng):
    size = len(early)
    means = early.mean(axis=1, keepdims=True)
    shape = early - means

    def others(x):
        return np.stack([np.median(np.delete(x, i, axis=0), axis=0) for i in range(size)])

    typical = others(shape)
    typical -= typical.mean(axis=1, keepdims=True)
    models = {'population': others(early), 'constant': means}
    for weight in (0, 25, 50, 75, 100):
        models[str(weight)] = means + typical + (weight / 100) * (shape - typical)
    np.testing.assert_allclose(models['100'], early, atol=1e-8, rtol=0)
    # Errors get equal weight per animal and condition. Below, bootstrap
    # animals with the fitted forecasts fixed. Each draw preserves all pairs.
    draws = rng.integers(size, size=(10000, size))
    loss = {k: abs(late - a) for k, a in models.items()}

    def summary(k):
        errors = loss[k].mean(axis=1)
        improvement = loss['0'].mean(axis=1) - errors
        reliable = (n.min(axis=1) >= 10).all(axis=1)
        return dict(mae_ms=float(errors.mean()), reliable_n=int(reliable.sum()),
                    reliable_mae_ms=float(errors[reliable].mean()), wins=int((improvement > 1e-8).sum()),
                    ties=int((abs(improvement) <= 1e-8).sum()), improvement_ms=float(improvement.mean()),
                    improvement_interval=np.quantile(improvement[draws].mean(axis=1), [.025, .975]).tolist())
    # Choose among the five weights on 99 other animals, leaving all records
    # of the test animal out of their templates as well as their scores.
    grid = np.linspace(0, 1, 5)
    chosen = []
    tuned = []
    for i in range(size):
        other = np.arange(size) != i
        other_shape = shape[other]
        # Each validation template omits both i and the validation fish.
        template = np.stack([np.median(np.delete(other_shape, j, axis=0), axis=0)
                             for j in range(size - 1)])
        template -= template.mean(axis=1, keepdims=True)
        candidate = (means[other] + template)[None, :, :] + grid[:, None, None] * (other_shape - template)
        index = int(np.argmin(np.mean(abs(candidate - late[other]), axis=(1, 2))))
        chosen.append(index)
        tuned.append(models[str(index * 25)][i])
    models['other_fish_choice'] = np.stack(tuned)
    loss['other_fish_choice'] = abs(late - models['other_fish_choice'])
    # How much room for a fish-specific contrast in the gap after the swim?
    def contrasts(x):
        return x[:, 1:5] - x[:, 6:10]
    effects = {k: float(abs(contrasts(late) - contrasts(v)).mean())
               for k, v in models.items() if k != 'constant'}
    return dict(selected_counts=np.bincount(chosen, minlength=5).tolist(), scores={k: summary(k) for k in models}, lag_contrast_mae_ms=effects)


def analysis(paths):
    counts, values, diff = split(paths)
    rng = np.random.default_rng(5529)
    return dict(fish=len(values), trials=[[21, 125], [126, 230]], counts=counts.sum(axis=(0, 3)).tolist(),
                min_per_cell=counts.min(axis=(0, 3)).tolist(), table_cells=len(values)*36,
                max_error_ms=diff, scores={key: panel(values[:, 0, i], values[:, 1, i], counts[:, :, i], rng)
                                           for i, key in enumerate(PARTS)})


if __name__ == '__main__':
    publish(analysis(files(__doc__, INPUTS, readers=READERS)))
