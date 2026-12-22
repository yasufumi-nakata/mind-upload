"""How far does a saved choice history help after the model takes over?

This is a retrospective fixed-cue replay, using the same IBL tables and
calendar splits as choices.py. All 2**k intermediate actions are integrated.
No realized intermediate choices or rewards enter those predictions.
"""
import numpy as np
from scipy.special import expit

from choices import CARRY, DEFAULT, SOURCES, fit, load, paired, rounded
from common import files, publish


HORIZONS = (1, 2, 3, 4, 5)
LEVELS = (.0625, .125, .25, 1.)


def model_matrix(df):
    # Left and right share a strength parameter at each nonzero contrast.
    c = df.cue.to_numpy()
    signs = np.sign(c)
    assert np.isin(np.abs(c), [0., *LEVELS]).all()
    return np.column_stack((np.ones(len(c)), df.action_mean,
                            *(signs * (abs(c) == level) for level in LEVELS)))


def marginal(weights, initial, cues):
    """Return right-choice probabilities at zero contrast after hiding k actions.

    'cues' contains the model's fixed stimulus contribution for each
    unobserved action in chronological order. No sampling or binning.
    """
    bias, slope = weights[:2]
    states = initial[:, None]
    masses = np.ones_like(states)
    for evidence in cues.T:
        prob = expit(bias + slope * states + evidence[:, None])
        masses = np.concatenate((masses * (1 - prob), masses * prob), axis=1)
        states = np.concatenate((CARRY * states - (1 - CARRY),
                                 CARRY * states + (1 - CARRY)), axis=1)
    assert np.allclose(masses.sum(axis=1), 1, rtol=0, atol=1e-12)
    return (expit(bias + slope * states) * masses).sum(axis=1)


def windows(frame, strict=False):
    """Find targets with at least five preceding responses in the same session."""
    h = max(HORIZONS)
    valid = frame.action.ne(0)
    if strict:
        valid &= frame.timed
    same = frame.session.eq(frame.session.shift(h))
    all_good = valid.rolling(h + 1).sum().eq(h + 1)
    target = frame.cue.eq(0) & all_good & same
    if strict:
        target &= frame.qc
    return np.flatnonzero(target)


def predict(frame, weights, common, strict=False):
    ids = windows(frame, strict)
    if not len(ids):
        return None
    x = model_matrix(frame)
    y = frame.right.to_numpy()[ids]

    def loss(p):
        return float(np.mean((p - y) ** 2))

    scores = dict(n=len(ids), shared=loss(expit(x[ids] @ common)),
                  observed=loss(expit(x[ids] @ weights)), fixed=loss(expit(weights[0])))
    evidence = x[:, 2:] @ weights[2:]
    for k in HORIZONS:
        before = ids - k
        initial = x[before, 1]
        partial = evidence[before[:, None] + np.arange(k)]
        saved = marginal(weights, initial, partial)
        reset = marginal(weights, np.zeros_like(initial), partial)
        scores["saved_" + str(k)] = loss(saved)
        scores["reset_" + str(k)] = loss(reset)
        scores["separation_" + str(k)] = float(np.mean(np.abs(saved - reset)))
    return scores


def parameters(train):
    # Train on ALL answered trials. No target date or test label is used.
    train = train[train.action.ne(0)]
    out = {}
    for site in sorted(set(train.site)):
        pool = train[train.site != site]
        common = fit(model_matrix(pool), pool.right.to_numpy())
        for mouse, sub in train[train.site == site].groupby("mouse"):
            weights = fit(model_matrix(sub), sub.right.to_numpy(), DEFAULT, common)
            out[mouse] = (site, weights, common)
    return out


def evaluate(split, learned, strict=False):
    rows, sites = [], []
    for mouse, sub in split.test.groupby("mouse"):
        site, weights, common = learned[mouse]
        result = predict(sub, weights, common, strict)
        if result is None:
            assert strict
            continue
        sites.append(site)
        rows.append(result)
    out = dict(n=len(rows), targets=sum(r["n"] for r in rows), groups=len(set(sites)))
    for key in rows[0]:
        if key != "n":
            out[key] = rounded(np.mean([r[key] for r in rows]))
    out["paired"] = {}
    for k in HORIZONS:
        for a, b in [("saved_" + str(k), "observed"),
                     ("reset_" + str(k), "saved_" + str(k))]:
            out["paired"][a + "_minus_" + b] = paired([r[a] - r[b] for r in rows], sites)
    return out


def run(inputs):
    _, splits = load(inputs)
    out = {}
    base = parameters(splits["third"].train)
    for name in ("third", "matched", "later", "other"):
        split = splits[name]
        learned = parameters(split.train) if name == "other" else base
        out[name] = evaluate(split, learned)
        out[name]["timed_qc"] = evaluate(split, learned, True)
    return out


if __name__ == "__main__":
    publish(run(files(__doc__, SOURCES)))
