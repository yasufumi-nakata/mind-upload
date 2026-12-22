"""Use printed aggregates to audit units and scheduling assumptions.

Rhodes et al., 10.1098/rsta.2019.0160, Table 1 and §3c.
Kurth et al., 10.1088/2634-4386/ac55fc, Table 1.
No raw traces, machine extrapolation or user data are required.
"""
from common import publish


def energy():
    duration_h = 12
    # kWh across 12 h, estimated kWh for 10 s, events in 10 s, quoted microjoules/event
    inputs = {'dc': (6.59, 0.001525, 9_135_000_000, 0.601),
              'poisson': (7.11, 0.001646, 9_343_000_000, 0.628)}
    auxiliary, idle = 0.93, 4.93
    output = {}
    for name, (kwh, printed, events, reported) in inputs.items():
        by_baseline = {}
        for label, reference in [('wall', 0), ('above_auxiliaries', auxiliary), ('above_idle', idle)]:
            watts = (kwh - reference) * 1000 / duration_h
            by_baseline[label] = dict(watts=watts, joules_10s=watts * 10,
                                      microjoules_per_event=watts * 10 * 1e6 / events)
        # Treat each printed value as rounded to the last shown digit.
        # These intervals describe display precision, not instrument accuracy.
        bounds = [(kwh + s * 0.005) * 1000 / duration_h * 10 * 1e6 / (events - s * 500_000)
                  for s in (-1, 1)]
        short = [(printed + s * 0.0000005) * 3.6e12 / (events - s * 500_000)
                 for s in (-1, 1)]
        output[name] = dict(kwh=kwh, events=events, reported=reported,
                            printed_10s_kwh=printed, from_10s=printed * 3.6e12 / events,
                            bounds_12h=bounds, bounds_10s=short, **by_baseline)
    return dict(hours=duration_h, auxiliary_kwh=auxiliary, idle_kwh=idle, inputs=output)


def schedule():
    # Four different jobs, 10 simulated seconds per job. No construction time
    # included. Times are across the four jobs, not latencies for one job.
    parallel, isolated, series = 72.64, 49.43, 30.60
    margin = parallel - series
    return dict(four_parallel_s=parallel, one_quarter_s=isolated, four_serial_s=series,
                ratio=parallel / series, extra_serial_budget_s=margin,
                equal_setup_break_even_s=margin / 3,
                cases=[dict(setup_s=s, serial_s=series + 4*s, parallel_s=parallel + s)
                       for s in (0, 5, 10, 15, 20)])


if __name__ == '__main__':
    publish(dict(energy=energy(), schedule=schedule()))
