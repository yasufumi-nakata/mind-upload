"""Independently step every model cell on small deterministic test graphs.

Run from the repository as python3 analysis/test_replay.py. This check
does not download data or depend on the large reference files.
"""
import unittest

import numpy as np

from flymodel import Graph
from flyreplay import match, worker


def dense(g, steps, fixed, inputs, split=-1, omit=0, minimum=1, mute=-1,
          remove=-1, gain=(1, 1)):
    """State for every cell at every tick. Signals are scheduled at emission."""
    n = len(g.ids)
    u = np.zeros(n)
    drive = np.zeros(n)
    wait = np.zeros(n, dtype=np.int64)
    queue = np.zeros((steps+18, n))
    outputs = np.zeros((steps, n), bool)
    a, b = np.exp(-0.1/20), np.exp(-0.1/5)
    edge = (g.count >= minimum) & (g.src != mute)
    if remove >= 0:
        order = np.argsort(g.src, kind='stable')
        edge[order[remove]] = False
    for tick in range(steps):
        if tick == split:
            if omit & 1:
                u.fill(0)
            if omit & 2:
                drive.fill(0)
            if omit & 4:
                wait.fill(0)
            if omit & 8:
                queue[tick:].fill(0)
        able = wait <= tick
        able[fixed] = False
        u[able] = a*u[able] + ((a-b)/3)*drive[able]
        drive[able] *= b
        fired = u > 7
        fired[inputs[inputs[:, 0] == tick, 1]] = True
        outputs[tick] = fired
        drive[able] += queue[tick, able] * 0.275 * gain[0]/gain[1]
        drive[fired] = 0
        u[fired] = 0
        wait[fired] = tick + 22
        send = fired[g.src] & edge
        np.add.at(queue[tick+18], g.dst[send], g.sign[send] * g.count[send])
    return np.argwhere(outputs)


class ReplayTests(unittest.TestCase):
    def test_replay(self):
        rng = np.random.default_rng(31312)
        n, steps = 30, 1110
        # Include inhibition, recurrence, clamped cells, unequal delays
        # between sensory spikes and many arrivals in the same tick.
        pre, post = np.nonzero((rng.random((n, n)) < .22) & ~np.eye(n, dtype=bool))
        sign = np.where(pre % 4 == 3, -1, 1)
        weights = rng.integers(1, 371, size=len(pre))
        g = Graph(np.arange(n, dtype=np.int64), pre, post, weights, sign)
        fixed = np.arange(6)
        signals = np.argwhere(rng.random((steps, len(fixed))) < .056)
        scenarios = [{}] + [dict(split=543, omit=m) for m in range(16)]
        scenarios.extend([dict(minimum=160), dict(mute=4), dict(remove=9), dict(gain=(681, 1000)),
                          dict(split=1), dict(split=18, omit=8), dict(split=steps-1, omit=1)])
        with worker(g, fixed) as sim:
            for choices in scenarios:
                expected = dense(g, steps, fixed, signals, **choices)
                self.assertGreater(len(expected), len(signals))
                actual = sim.run(signals, duration=steps, **choices)
                np.testing.assert_array_equal(actual, expected, err_msg=str(choices))

    def test_matching_one_to_one(self):
        self.assertEqual(match([1, 2, 4], [2, 4], 1), 2)
        self.assertEqual(match([], [2, 4], 5), 0)
        self.assertEqual(match([1, 2], [0, 1], 0), 1)
        self.assertEqual(match([1, 2], [0, 1], 1), 2)


if __name__ == '__main__':
    unittest.main()
