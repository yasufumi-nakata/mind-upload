"""Read Kurth et al.'s archived 2021 benchmark tables, log times and power traces.

This script neither imports nor executes code in the source ZIP. See the README
for the difference between benchmark records and the later journal aggregates.
"""
from bisect import bisect_left
import csv
from decimal import Decimal
from io import StringIO
from zipfile import ZipFile

from common import files, publish

INPUTS = {
    "figures_subreal.zip": (
        "https://zenodo.org/records/5637375/files/figures_subreal.zip",
        "6bd4e453f23231bcc19b3097911e7572eeaba356a1ebbb6c14e7df50d312e000",
    ),
}
ROOT = 'figures_subreal/figure_1/'
D = Decimal


def seconds(stamp):
    h, m, s = stamp.split(':')
    return D(h) * 3600 + D(m) * 60 + D(s)


def ten_seconds(z):
    configs = {}
    for job, layout in [(8, 'compact'), (10, 'spread'), (12, 'two_processes')]:
        path = ROOT + f'scaling_data/{job:06}/result/internal_results_csv.dat'
        rows = csv.DictReader(StringIO(z.read(path).decode()), delimiter=';')
        for row in rows:
            assert row['nodes'] == '1' and D(row['Tsim']) == 10000 and D(row['preTsim']) == 100
            n = int(row['cpuspertask']) * int(row['ntasks'])
            assert (layout, n) not in configs
            configs[layout, n] = (D(row['connection_time_avg']), D(row['simulation_time_avg']))
    assert len(configs) == 64 + 128 + 1
    examples = []
    for key in [('compact', 32), ('spread', 32), ('spread', 48), ('spread', 49),
                ('compact', 64), ('spread', 64), ('spread', 65), ('spread', 128),
                ('two_processes', 128)]:
        setup, run = configs[key]
        r = run / 10
        need = float(setup / (1 - r)) if r < 1 else None
        examples.append(dict(layout=key[0], threads=key[1], connections_s=float(setup),
                             run_s=float(run), rtf=float(r), sum_s=float(setup + run),
                             projected_model_seconds_to_cover_setup=need))
    a, b = configs['compact', 64], configs['spread', 64]
    # At fixed throughput and connection cost, a0 + a1*T/10 = b0 + b1*T/10.
    crossover = (b[0] - a[0]) * 10 / (a[1] - b[1])
    return dict(records=len(configs), examples=examples,
                first_spread_below_one=min(n for (k, n), (_, t) in configs.items() if k == 'spread' and t < 10),
                below_one=sum(run < 10 for _, run in configs.values()),
                below_one_with_setup=sum(setup + run < 10 for setup, run in configs.values()),
                crossover_64_model_seconds=float(crossover))


def measurement(z, job):
    """Two power channels in W. Match clock times to the most recent reading."""
    root = ROOT + f'energy_data/{job:06}/'
    log = z.read(root + 'stdout.app').decode().splitlines()
    meter = z.read(root + f'{job:06}_power').decode().splitlines()
    assert len(meter) % 3 == 0

    def clock(key):
        # The authors' Figure 1 code uses the later log message across processes.
        return max(seconds(x.split()[2]) for x in log if x.startswith(key))

    def duration(key):
        return max(D(x.split()[-2]) for x in log if x.startswith(key))

    setup_start, start, end = (clock(k) for k in ['Start NEST', 'Simulate network', 'End simulation'])
    built = duration('Time to create the connections:')
    run = duration('Time to simulate:')
    assert abs(end - start - run) < D('0.03')
    t = [seconds(x) for x in meter[::3]]
    w = [int(x.split()[-1]) + int(y.split()[-1]) for x, y in zip(meter[1::3], meter[2::3])]
    assert len(t) == len(w) and t[0] < setup_start < start < end + 2 < t[-1]
    assert all(x < y for x, y in zip(t, t[1:]))

    def integrate(left, right):
        """Left endpoint rule with clipping at the exact log boundaries, in kJ."""
        return sum(max(D(0), min(b, right) - max(a, left)) * watts
                   for a, b, watts in zip(t, t[1:], w)) / 1000

    # The published plot shifts job clocks by +1 s. Recreate its endpoint
    # indexing as well as testing a version clipped exactly to the two times.
    first = min(range(len(t)), key=lambda i: abs(t[i] - start - 1))
    last = bisect_left(t, end + 1)
    plotted = sum((t[i + 1] - t[i]) * w[i] for i in range(first + 1, last)) / 1000
    tests = []
    for offset in (0, 1, 2):
        active = integrate(start + offset, end + offset)
        full = integrate(setup_start + offset, end + offset)
        tests.append(dict(shift_s=offset, simulation_kj=float(active), since_nest_start_kj=float(full)))
    active = integrate(start + 1, end + 1)
    # Use one unvarying 200 W reference as an explicit scenario.
    return dict(job=job, samples=len(t), connection_s=float(built), logged_run_s=float(run),
                connection_plus_run_s=float(built + run), nest_to_end_s=float(end - setup_start),
                elapsed_simulation_s=float(end - start), simulated_seconds=100,
                figure_endpoint_kj=float(plotted), mean_watts=float(1000 * active / (end-start)),
                above_200w_kj=float(active - (end-start) / 5), by_shift=tests)


def compute(path):
    with ZipFile(path) as z:
        small = ten_seconds(z)
        large = {name: measurement(z, job) for job, name in
                 [(18, 'compact_64'), (17, 'spread_64'), (19, 'two_processes_128')]}
    return dict(record='10.5281/zenodo.5637375', model_10s=small, model_100s=large)


if __name__ == '__main__':
    publish(compute(files(__doc__, INPUTS)['figures_subreal.zip']))
