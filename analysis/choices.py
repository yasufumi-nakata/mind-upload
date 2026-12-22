"""Does an individual choice model carry across days? An analysis of two IBL releases.

Use the 2021 paper's Figure 4 table and the BWM 2023 Q4 trial release.
The outcome is a mouse's rightward report, not correctness. The model sees
preceding choices. It never receives the current block, choice, or reward.
All model comparisons are retrospective, with equal weight per mouse.
"""
from dataclasses import dataclass
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
from scipy.special import expit

from common import files, publish


SOURCES = json.loads(Path(__file__).with_name("choice-files.json").read_text())
MEASURES = ["bias", "last", "side", "action"]
STRENGTHS = (4, 16, 64)
DEFAULT = 16
CARRY = 0.8


def figure4(inputs):
    """Read only the plain CSV. Do not load any pickles in the archive."""
    columns = ["subject_uuid", "session_uuid", "subject_nickname", "trial_id", "choice",
               "institution_code", "lab_name", "session_start_time", "trial_stim_on_time",
               "trial_feedback_type", "probabilityLeft", "signed_contrast", "choice_right"]
    with ZipFile(inputs["behavior_paper_data.zip"]) as archive, archive.open("Fig4.csv") as stream:
        df = pd.read_csv(stream, usecols=columns, low_memory=False)
    assert df.groupby("subject_nickname").subject_uuid.nunique().max() == 1
    assert df.groupby("subject_uuid").subject_nickname.nunique().max() == 1
    assert df.groupby("session_uuid").trial_id.min().eq(1).all()
    assert df.groupby("session_uuid").trial_id.max().equals(df.groupby("session_uuid").size())
    assert not df.duplicated(["session_uuid", "trial_id"]).any()
    assert df.choice_right.fillna(.5).eq((df.choice + 1) / 2).all()
    return pd.DataFrame(dict(mouse=df.subject_nickname, site=df.institution_code, lab=df.lab_name,
                             session=df.session_uuid, date=df.session_start_time.str[:10],
                             order=df.trial_id, cue=df.signed_contrast / 100, action=df.choice,
                             outcome=df.trial_feedback_type, left=df.probabilityLeft.astype(int),
                             timed=df.trial_stim_on_time.notna(), qc=True))


def brain_map(inputs):
    """The BWM trial file codes a rightward report as -1, the Figure 4 CSV as +1."""
    release = pd.read_csv(inputs["bwm_release.csv"])
    # Several probes in one session share the same trials. Use the session id once.
    meta = release[["eid", "subject", "lab", "date"]].drop_duplicates()
    assert not meta.eid.duplicated().any()
    df = pd.read_parquet(inputs["bwm_trials.pqt"])
    assert set(df.eid) == set(meta.eid)
    df = df.merge(meta, on="eid", validate="m:1")
    assert (df.contrastLeft.isna() ^ df.contrastRight.isna()).all()
    assert not df.duplicated(["eid", "intervals_0"]).any()
    return pd.DataFrame(dict(mouse=df.subject, site=df.lab, lab=df.lab, session=df.eid,
                             date=df.date, order=df.intervals_0,
                             cue=df.contrastRight.fillna(0) - df.contrastLeft.fillna(0),
                             action=-df.choice.astype(int), outcome=df.feedbackType,
                             left=(100 * df.probabilityLeft).round().astype(int),
                             timed=df.stimOn_times.notna(), qc=df.bwm_include))


def prepare(df):
    assert df.left.isin([20, 50, 80]).all() and df.action.isin([-1, 0, 1]).all()
    assert not df[["cue", "mouse", "session", "order", "site", "date"]].isna().any().any()
    assert df.groupby("mouse").site.nunique().max() == 1
    assert df.groupby("session")[["mouse", "date"]].nunique().max().max() == 1
    directional = df.action.ne(0) & df.cue.ne(0)
    assert (df.loc[directional, "action"] * np.sign(df.loc[directional, "cue"])
            == df.loc[directional, "outcome"]).all()
    assert df.loc[df.action.ne(0), "outcome"].isin([-1, 1]).all()
    df = df.sort_values(["session", "order"]).reset_index(drop=True)
    df["day"] = df.groupby("mouse").date.rank(method="dense").astype(int)
    df["days"] = df.groupby("mouse").day.transform("max")
    df["right"] = (1 + df.action) / 2
    history = np.empty((len(df), 4))
    for _, group in df.groupby("session", sort=False):
        history[group.index] = previous(group.action.to_numpy(), group.outcome.to_numpy(),
                                        group.left.to_numpy())
    df[["last", "side", "action_mean", "since"]] = history
    return df


def previous(actions, outcomes, blocks):
    """State *before* each trial. A nonresponse or new session clears the traces.

    'side' tracks the rewarded alternative inferred after each trial. This uses
    choice times feedback, including at zero contrast, and is never a predictor
    on the trial where it is revealed. Block identity is for stratification only.
    """
    last = side = action = 0.
    age = -1
    history = np.empty((len(actions), 4))
    for t, (a, reward, left) in enumerate(zip(actions, outcomes, blocks)):
        if t and blocks[t - 1] != left:
            age = 1 if {blocks[t - 1], left} == {20, 80} else -1
        elif age > 0:
            age += 1
        history[t] = (last, side, action, age)
        if a == 0:
            last = side = action = 0.
        else:
            last = a
            action = CARRY * action + (1 - CARRY) * a
            side = CARRY * side + (1 - CARRY) * a * reward
    return history


def linkage(inputs, first, later):
    # For every name in common, also check the lab, subject-level session
    # catalogue, calendar date and both session ids used on the later test.
    names = set(first.mouse).intersection(later.mouse)
    assert len(names) == len(set(first.mouse.str.casefold()) & set(later.mouse.str.casefold()))
    assert set(first.session).isdisjoint(later.session)
    tables = [pd.read_parquet(inputs[k]) for k in SOURCES if k.startswith("sessions_")]
    catalog = pd.concat(tables)
    assert catalog.index.is_unique and set(catalog.subject) == names
    matches = []
    for frame in (first, later):
        sessions = frame[frame.mouse.isin(names)].drop_duplicates("session").set_index("session")
        # The third training-paper date is not used for the cross-release forecast.
        assert sessions[sessions.day <= 2].index.isin(catalog.index).all()
        known = sessions[sessions.index.isin(catalog.index)]
        check = catalog.loc[known.index]
        assert known.mouse.eq(check.subject).all() and known.lab.eq(check.lab).all()
        assert known.date.eq(check.date.astype(str)).all()
        matches.append([len(known), len(sessions)])
    a = first[first.mouse.isin(names)].groupby("mouse")
    b = later[later.mouse.isin(names)].groupby("mouse")
    assert a.days.min().eq(3).all() and a.lab.first().equals(b.lab.first())
    assert (a.date.max() < b.date.min()).all()
    gap = (pd.to_datetime(b.date.min()) - pd.to_datetime(a.date.max())).dt.days
    return dict(names=len(names), catalog_matches=matches,
                gap_from_third=[int(gap.min()), float(gap.median()), int(gap.max())])


@dataclass
class Split:
    train: pd.DataFrame
    test: pd.DataFrame


def load(inputs):
    a, b = prepare(figure4(inputs)), prepare(brain_map(inputs))
    link = linkage(inputs, a, b)
    original = a[a.days == 3]
    overlap = b[b.mouse.isin(a.mouse)]
    new = b[(b.days >= 3) & ~b.mouse.isin(a.mouse)]
    assert new.mouse.nunique() + b[~b.mouse.isin(a.mouse) & (b.days < 3)].mouse.nunique() + link["names"] == b.mouse.nunique()
    training = original[original.day <= 2]
    splits = {
        "third": Split(training, original[original.day == 3]),
        "matched": Split(training, original[(original.day == 3) & original.mouse.isin(overlap.mouse)]),
        "later": Split(training, overlap[overlap.day == 1]),
        "other": Split(new[new.day <= 2], new[new.day == 3]),
    }
    for split in splits.values():
        end = split.train.groupby("mouse").date.max()
        start = split.test.groupby("mouse").date.min()
        assert (end.loc[start.index] < start).all()
        assert set(split.train.session).isdisjoint(split.test.session)
    zero = a[a.cue.eq(0) & a.action.ne(0)]
    probs = zero.groupby(["mouse", "left"]).right.mean().unstack()
    assert probs[[20, 80]].notna().all().all()
    metadata = dict(behavior=totals(a), bwm=totals(b), link=link,
                    raw_zero_shift=rounded((probs[20] - probs[80]).mean()))
    return metadata, splits


def totals(df):
    return dict(mice=df.mouse.nunique(), groups=df.site.nunique(), sessions=df.session.nunique(),
                trials=len(df), omissions=int(df.action.eq(0).sum()),
                zero_responses=int((df.cue.eq(0) & df.action.ne(0)).sum()))


def rounded(v):
    return round(float(v), 7)


def fit(x, y, strength=0., center=None):
    """Binomial logit with strength / 2 times squared distance to a fixed center."""
    if center is None:
        center = np.zeros(x.shape[1])
    weights = center.copy()
    for _ in range(80):
        p = expit(x @ weights)
        gradient = x.T @ (p - y) + strength * (weights - center)
        hessian = x.T @ ((p * (1 - p))[:, None] * x) + strength * np.eye(x.shape[1])
        change = np.linalg.solve(hessian, gradient)
        weights -= change
        if np.max(np.abs(change)) < 1e-10:
            return weights
    raise ValueError("Check logistic convergence")


def design(df, model):
    x = np.ones((len(df), 1))
    if model != "bias":
        x = np.column_stack((x, df["action_mean" if model == "action" else model]))
    return x


def zero_trials(df):
    return df[df.cue.eq(0) & df.action.ne(0)]


def paired(gains, groups):
    """An animal is the unit. Report sensitivity to dropping each test group.

    These ranges condition on the fitted predictors. They are not confidence
    intervals, and exclude re-fitting or a claim of exchangeability.
    """
    gains = np.asarray(gains)
    groups = np.asarray(groups)
    leave_out = [gains[groups != key].mean() for key in sorted(set(groups))]
    return dict(n=len(gains), mean=rounded(gains.mean()), median=rounded(np.median(gains)),
                better=int((gains > 0).sum()), groups=len(leave_out),
                drop_group=[rounded(min(leave_out)), rounded(max(leave_out))])


def summarize(results):
    out = pd.DataFrame(results)
    scores = dict(n=len(out), trials=int(out.n.sum()), groups=out.group.nunique())
    for name in out.columns.difference(["n", "group"]):
        scores[name] = rounded(out[name].mean())
    scores["paired"] = {}
    for reference, comparison in [("bias", "action"), ("last", "action"), ("side", "action"),
                                  ("action", "own"), ("swap", "own"), ("action", "intercept"),
                                  ("action", "slope"), ("intercept", "own"), ("slope", "own")]:
        keep = out.dropna(subset=[reference, comparison])
        scores["paired"][reference + "_minus_" + comparison] = paired(
            (keep[reference] - keep[comparison]).values, keep.group.values)
    return scores


def analyze(split, strength=DEFAULT, clean=False, by_mouse=False):
    """Use the same group-excluded predictor for a target and its swap set."""
    train, test = zero_trials(split.train), zero_trials(split.test)
    if clean:
        train = train[train.timed & train.qc]
        test = test[test.timed & test.qc]
    groups = train.groupby("mouse").site.first()
    rows = []
    for site in sorted(groups.unique()):
        donors = sorted(groups[groups == site].index)
        pool = train[train.site != site]
        common = {m: fit(design(pool, m), pool.right.to_numpy()) for m in MEASURES}
        center = common["action"]
        profiles = {}
        for name, frame in train[train.site == site].groupby("mouse"):
            profiles[name] = fit(design(frame, "action"), frame.right.to_numpy(), strength, center)
        # Use the TRAINING site in the paired contrast, including on transfer.
        for name, frame in test[test.mouse.isin(donors)].groupby("mouse"):
            y = frame.right.to_numpy()
            x = design(frame, "action")

            def loss(model, w):
                return np.mean((expit(design(frame, model) @ w) - y) ** 2)

            losses = {model: loss(model, w) for model, w in common.items()}
            beta = profiles[name]
            losses.update(group=site, mouse=name, n=len(y), own=loss("action", beta),
                          intercept=loss("action", [beta[0], center[1]]),
                          slope=loss("action", [center[0], beta[1]]))
            alternatives = np.array([w for mouse, w in profiles.items() if mouse != name])
            if len(alternatives):
                # Average losses for assigning one wrong mouse, not predictions.
                donor_loss = ((expit(x @ alternatives.T) - y[:, None]) ** 2).mean(axis=0)
                losses["swap"] = donor_loss.mean()
                losses["own_matched"] = losses["own"]
                losses["donors_beaten"] = (donor_loss > losses["own"]).mean()
            rows.append(losses)
    assert len(rows) == test.mouse.nunique()
    if by_mouse:
        return pd.DataFrame(rows).set_index("mouse").sort_index()
    for row in rows:
        del row["mouse"]
    return summarize(rows)


def reversal(split):
    test = zero_trials(split.test)
    observed = test[(test.since >= 1) & (test.since <= 20)].copy()
    observed["aligned"] = np.where(observed.left == 20, observed.right, 1 - observed.right)
    windows = [(1, 2), (3, 5), (6, 10), (11, 20)]
    out = []
    for start, stop in windows:
        sample = observed[observed.since.between(start, stop)]
        means = sample.groupby("mouse").aligned.mean()
        out.append(dict(first=start, last=stop, mice=len(means), trials=len(sample),
                        toward_new_side=rounded(means.mean())))
    return out


def run(inputs):
    meta, splits = load(inputs)
    for key, split in splits.items():
        train_end = pd.to_datetime(split.train.groupby("mouse").date.max())
        test_start = pd.to_datetime(split.test.groupby("mouse").date.min())
        days = (test_start - train_end.loc[test_start.index]).dt.days
        meta[key] = dict(training=totals(split.train), testing=totals(split.test),
                         gap=[int(days.min()), float(days.median()), int(days.max())],
                         reversal=reversal(split),
                         priors={str(s): analyze(split, s) for s in STRENGTHS},
                         timed_qc=analyze(split, clean=True))
    a = analyze(splits["matched"], by_mouse=True)
    b = analyze(splits["later"], by_mouse=True)
    assert a.group.equals(b.group)
    change = (a.action - a.own) - (b.action - b.own)
    meta["change_in_gain"] = paired(change.values, a.group.values)
    return meta


if __name__ == "__main__":
    publish(run(files(__doc__, SOURCES)))
