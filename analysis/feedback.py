"""Independent deterministic replay of 100 fish controllers × 18 feedback conditions.

Methods & Supplementary Fig. 1, Markov et al. 2021. The 5 ms figure clock,
previous motor command, step endpoints and the environment's one-frame
update order follow the v1.1 code (doi:10.5281/zenodo.5147934).
Only numeric inputs are loaded. No external code is executed.
"""
import numpy as np

from common import files, publish
from swimming import INPUTS, measurements

DT = 0.005
DELAY = 44
END = 2000


def advance(params, velocity, vision, motor, active):
    """One Euler step. The self-excitation term uses the preceding swim command."""
    forth, back, tau_v, inhibit, excite, threshold, effort, tau_m = params
    a, b = DT / tau_v, DT / tau_m
    vision = np.clip((1 - a) * vision + a * forth * np.maximum(velocity, 0)
                     - a * back * np.maximum(-velocity, 0), 0, 1)
    active = np.maximum(vision - inhibit * motor, 0) + excite * active > threshold
    motor = np.minimum((1 - b) * motor + b * effort * active, 1)
    return vision, motor, active


def play(params, config):
    """Record a checkpoint at the first silent frame after the second bout."""
    n, k = len(params), len(config)
    p = params.T[:, :, None]
    gain, lag, shunt, start, end = config.T
    lag, start, end = np.rint(np.array([lag, start, end]) / DT).astype(int)
    shape = (n, k)
    vision = np.zeros(shape)
    motor = np.zeros(shape)
    active = np.zeros(shape, dtype=bool)
    count = np.zeros(shape, dtype=int)
    elapsed = np.zeros(shape, dtype=int)
    inp = np.zeros((DELAY, n, k))
    on, off, third = np.zeros((3, n, k), dtype=int)
    v0, m0 = np.zeros((2, n, k))
    past = np.zeros_like(inp)

    for t in range(DELAY + 1, END + 1):
        elapsed += 1
        # At the first bout, gain is 1 and there is no added delay.
        # During bout 2 the same motor command can return at different times.
        flowing = np.where(active, (elapsed > lag) & ((elapsed < start) | (elapsed > end)),
                           (shunt == 0) & (elapsed <= lag))
        flow = np.where(count == 2, gain * flowing, active.astype(float))
        slot = t % DELAY
        prev = active
        vision, motor, active = advance(p, inp[slot], vision, motor, active)
        inp[slot] = (10.0 if t >= 60 else 0.0) - 20 * flow
        elapsed[active != prev] = 0
        onset = active & ~prev
        stop = ~active & prev & (count == 2)
        count += onset
        on[onset & (count == 2)] = t
        third[onset & (count == 3)] = t
        if stop.any():
            off[stop], v0[stop], m0[stop] = t, vision[stop], motor[stop]
            past[:, stop] = np.roll(inp[:, stop], -slot - 1, axis=0)
        if np.all(third > 0):
            break

    assert np.all((third > off) & (off > on) & (on > 0))
    tail = np.where(shunt, 0, lag)
    return (off - on, third - off), (off, v0, m0, past, gain, tail)


def resume(params, saved, omit):
    """Replay the interval up to the next onset. Never use future motor observations."""
    off, v0, m0, history, gain, tail = saved
    vision = np.zeros_like(v0) if omit & 1 else v0.copy()
    motor = np.zeros_like(m0) if omit & 2 else m0.copy()
    active = np.zeros_like(v0, dtype=bool)
    queue = np.full_like(history, 10) if omit & 4 else history.copy()
    remaining = np.zeros_like(tail) if omit & 8 else tail
    duration = np.zeros_like(off)
    for t in range(1, END - int(off.min()) + 1):
        # No new swim has started yet for the cells still being scored.
        velocity = queue[t - 1] if t <= DELAY else 10 - 20 * gain * (t - DELAY <= remaining)
        vision, motor, active = advance(params.T[:, :, None], velocity, vision, motor, active)
        duration[(duration == 0) & active & (t + off <= END)] = t
        if duration.all():
            break
    return duration


def stats(values):
    return dict(mean_ms=float(np.mean(values)), median_ms=float(np.median(values)),
                positive=int(np.sum(values > 0)), negative=int(np.sum(values < 0)))


def experiment(paths):
    observed, reference, params, config, _ = measurements(paths)
    (bout, rest), state = play(params, config)
    replay = np.stack([bout, rest], axis=1)
    same = np.isclose(replay * DT, reference, atol=1e-7, rtol=0)
    result = dict(fish=len(bout), cases=bout.size, dt_ms=int(DT * 1000),
                  delay_frames=DELAY, checks=int(same.size), agreements=int(same.sum()),
                  maximum_ms=float(np.max(abs(replay * DT - reference))) * 1000)
    effects = []
    for i in range(1, 5):
        j = i + 5
        assert np.all(bout[:, i] == bout[:, j])
        effects.append(dict(lag_ms=75 * i,
                            measured_bout=stats(1000 * (observed[:, 0, i] - observed[:, 0, j])),
                            measured_rest=stats(1000 * (observed[:, 1, i] - observed[:, 1, j])),
                            model_rest=stats(5 * (rest[:, i] - rest[:, j]))))
    result['paired'] = effects
    cases = []
    # Only the conditions with a delayed signal after the bout.
    subset = tuple(x[..., 1:5] for x in state)
    base = rest[:, 1:5]
    for mask in range(16):
        actual = resume(params, subset if mask else state, mask)
        if not mask:
            np.testing.assert_array_equal(actual, rest)
            actual = actual[:, 1:5]
        ok = actual > 0
        if mask == 8:
            np.testing.assert_array_equal(actual, rest[:, 6:10])
        error = (actual - base)[ok] * 5
        cases.append(dict(omitted=mask, cases=int(ok.size), matched=int(np.sum(actual == base)),
                          censored=int(np.sum(~ok)), shorter=int(np.sum(error < 0)),
                          longer=int(np.sum(error > 0)), mae_ms=float(np.mean(abs(error))),
                          median_abs_ms=float(np.median(abs(error)))))
    result['restart'] = cases
    return result


if __name__ == '__main__':
    publish(experiment(files(__doc__, INPUTS)))
