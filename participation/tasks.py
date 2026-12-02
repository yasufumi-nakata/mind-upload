"""Contributor-side reference computations for the public, synthetic work units.

All probabilities, counts and features are computed with integers. Each project
numbers its synthetic cases from 0, and a project and case number fully determine
one input instance. A catalogue version serves the cases first_seed to
first_seed + seeds - 1, so a later version moves on to cases no earlier version served.
"""

from collections import Counter, defaultdict
from importlib.resources import files
from itertools import combinations, product
import json
from math import comb, gcd

_CATALOGUE = json.loads(files("participation").joinpath("catalog.json").read_text(encoding="utf-8"))
# The catalogue fixes each project's block of cases for its version; the verifier reads the same fields.
SEEDS = {card["id"]: card["seeds"] for card in _CATALOGUE["projects"]}
FIRST_SEEDS = {card["id"]: card["first_seed"] for card in _CATALOGUE["projects"]}
# Enumerated spaces are visited in an order that mixes their parameters. The multiplier is a prime
# larger than every space, so case -> case * _ORDER % size is a bijection on 0..size-1.
_ORDER = 1_000_003


def _draws(case):
    """Park-Miller minimal standard generator, seeded by the case number."""
    state = (case + 1) * 2_654_435_761 % 2_147_483_647
    while True:
        state = state * 48_271 % 2_147_483_647
        yield state


# 8 matrix sizes (9..16 sites) x 101 amplitude offsets x 101 q offsets x 11 missing-q offsets.
# The 2026-11-30.1 matrices had 5..8 sites. The result names its matrix, so no two cases print alike.
_UNSOLVED_CASES = 8 * 101 * 101 * 11


def _unsolved(case):
    """Audit denominators in paired synthetic amplitude and q-value matrices."""
    k = case * _ORDER % _UNSOLVED_CASES
    size, k = 9 + k % 8, k // 8
    amplitude_offset, k = k % 101, k // 101
    q_offset, missing_offset = k % 101, k // 101
    result = {
        "matrix": {"sites": size, "amplitude_offset": amplitude_offset, "q_offset": q_offset,
                   "missing_q_offset": missing_offset},
        "ordered_pairs": size * (size - 1), "observed_amplitude": 0, "zero_amplitude": 0,
        "jointly_observed": 0, "joint_significant": 0, "significant_without_amplitude": 0,
    }
    for source, target in product(range(size), repeat=2):
        if source == target:
            continue
        code = (29 * source + 17 * target + 7 * source * target + amplitude_offset) % 101
        amplitude = None if code % 5 == 0 else code % 9 - 4
        q = (53 * source + 31 * target + 11 * source * target + q_offset) % 101
        if (source + 2 * target + missing_offset) % 11 == 0:
            q = None
        if amplitude is None:
            result["significant_without_amplitude"] += int(q is not None and q < 50)
            continue
        result["observed_amplitude"] += 1
        result["zero_amplitude"] += int(amplitude == 0)
        if q is not None:
            result["jointly_observed"] += 1
            result["joint_significant"] += int(q < 50)  # q is in thousandths.
    return result


# 8 radii (6..13) x 6 first inputs (1..6) x 12 second inputs (-6..6 except 0) x 4 bin widths (1..4).
# Negating both inputs mirrors a case, so the first input stays positive. 2026-11-30.1 used radii 2..5.
_THEORY_SECOND = tuple(u for u in range(-6, 7) if u)
_THEORY_CASES = 8 * 6 * len(_THEORY_SECOND) * 4


def _theory(case):
    """Count collisions among quantized predictions at two input strengths."""
    k = case * _ORDER % _THEORY_CASES
    width, k = 1 + k % 4, k // 4
    second, k = _THEORY_SECOND[k % len(_THEORY_SECOND)], k // len(_THEORY_SECOND)
    first, radius = 1 + k % 6, 6 + k // 6
    first_bins, joint_bins = Counter(), Counter()
    for a, b in product(range(-radius, radius + 1), repeat=2):
        y1 = (a * first + b * first**2) // width
        y2 = (a * second + b * second**2) // width
        first_bins[y1] += 1
        joint_bins[y1, y2] += 1
    return {
        "inputs": [first, second], "bin_width": width,
        "models": sum(first_bins.values()),
        "first_pairs": sum(comb(n, 2) for n in first_bins.values()),
        "joint_pairs": sum(comb(n, 2) for n in joint_bins.values()),
        "largest_joint_class": max(joint_bins.values()),
    }


# State sets of 3..7 states from 0..7, except the four sets 2026-11-30.1 used. Masks b and a^b
# split the states into the same fibers once mask a is known, so only the smaller one is used.
_LEAN_USED = (0b11111111, 0b01101001, 0b00001111, 0b01111110)
_LEAN_SETS = tuple(m for m in range(256) if 3 <= m.bit_count() <= 7 and m not in _LEAN_USED)
_LEAN_MASKS = tuple((a, b) for a in range(1, 8) for b in range(1, 8) if b != a and b < a ^ b)
_LEAN_CASES = len(_LEAN_SETS) * len(_LEAN_MASKS)


def _leanneuro(case):
    """Check finite noiseless observation maps by enumerating distinct pairs."""
    k = case * _ORDER % _LEAN_CASES
    members = _LEAN_SETS[k // len(_LEAN_MASKS)]
    first_mask, second_mask = _LEAN_MASKS[k % len(_LEAN_MASKS)]
    states = tuple(state for state in range(8) if members >> state & 1)
    first_pairs = joint_pairs = 0
    witness = []
    for left, right in combinations(states, 2):
        different_bits = left ^ right
        if (different_bits & first_mask).bit_count() % 2:
            continue
        first_pairs += 1
        if (different_bits & second_mask).bit_count() % 2 == 0:
            joint_pairs += 1
            if not witness:
                witness = [left, right]
    return {
        "state_set": list(states), "masks": [first_mask, second_mask],
        "states": len(states), "first_pairs": first_pairs, "joint_pairs": joint_pairs,
        "exact_decoder_exists": int(joint_pairs == 0), "first_counterexample": witness,
    }


# The 2026-11-30.1 formula repeats every 1,224 cases; it served cases 0..255 of the first cycle.
# Each later cycle adds one window per participant, so the cycles' total window counts never meet.
_NEUROCORE_CYCLE = 1224
_NEUROCORE_CASES = 4 * _NEUROCORE_CYCLE


def _neurocore(case):
    """Demodulate synthetic windows and count decisions by participant overlap."""
    seed, cycle = case % _NEUROCORE_CYCLE, case // _NEUROCORE_CYCLE
    groups = {"train_overlap": [0, 0, 0, 0], "validation_only": [0, 0, 0, 0],
              "unseen": [0, 0, 0, 0]}
    template = (1, 1, -1, -1) * 8
    for person in range(24):
        split = (5 * person + seed) % 24
        group = "train_overlap" if split < 9 else "validation_only" if split < 15 else "unseen"
        counts = groups[group]
        counts[0] += 1
        for window in range(16 + cycle + (person + seed) % 9):
            counts[1] += 1
            truth = (person + window + seed // 4) % 2
            amplitude = (2 * truth - 1) * (1 + (person + 3 * window + seed) % 4)
            bias = (7 * person + 3 * seed) % 9 - 4
            score = 0
            for tick, basis in enumerate(template):
                noise = (19 * person + 7 * window + 13 * tick + seed * (tick % 5 + 1)) % 17 - 8
                sample = (amplitude + bias) * basis + noise
                score += sample * basis
            if abs(score) > 16:
                counts[2] += 1
                counts[3] += int((score > 0) == truth)
    return groups


# Eight EEG and two EOG channels; 2026-11-30.1 recorded four EEG channels and one EOG channel.
_MONTAGE = ("Fz", "Cz", "Pz", "Oz", "C3", "C4", "P3", "P4", "VEOG", "HEOG")
_RESOURCES_CASES = 8192


def _resources(case):
    """Match synthetic sidecar rows by name and compare calibrated templates."""
    draws = _draws(case)
    m1_channel = next(draws) % 8
    offset = next(draws) % len(_MONTAGE)
    waves, rows = {}, []
    for index, name in enumerate(_MONTAGE):
        quality = next(draws) % 7
        unit = "nV" if next(draws) % 2 else "uV"
        ten = next(draws) % 7 - 3
        five = next(draws) % 5 - 2
        reference = "M1" if index == m1_channel else "FCz"
        rows.append((name, "EOG" if name.endswith("EOG") else "EEG", quality, unit, reference))
        multiplier = 1000 if unit == "nV" else 1
        waves[name] = [multiplier * (ten * (1 if t % 8 < 4 else -1)
                                     + five * (1 if t % 16 < 8 else -1)) for t in range(32)]

    sidecar = {row[0]: row[1:] for row in rows[offset:] + rows[:offset]}
    retained, excluded = [], {"non_eeg": 0, "bad": 0, "unknown": 0}
    for name in _MONTAGE:
        kind, quality, unit, reference = sidecar[name]
        if kind != "EEG":
            excluded["non_eeg"] += 1
        elif quality in (0, 1):
            excluded["bad" if quality == 0 else "unknown"] += 1
        else:
            # At 80 Hz, these zero-mean square templates complete 4 and 2
            # cycles in 32 samples. Normalize both to a coefficient in µV.
            denominator = 32 * (1000 if unit == "nV" else 1)
            ten_uv = sum(x * (1 if i % 8 < 4 else -1) for i, x in enumerate(waves[name])) // denominator
            five_uv = sum(x * (1 if i % 16 < 8 else -1) for i, x in enumerate(waves[name])) // denominator
            retained.append([name, reference, ten_uv, five_uv])
    return {"retained": retained, "excluded": excluded}


# Grids with 9..16 points a side (2026-11-30.1: 3..8) x 3..8 shards x strengths +-1..+-3 x the number
# of faulty shards. The result names the strength, so no two plans print alike.
_DISTRIBUTED_PLANS = tuple(
    (side, shards, strength, faulty) for side in range(9, 17) for shards in range(3, 9)
    for strength in (1, -1, 2, -2, 3, -3) for faulty in range(shards + 1))


def _distributed(case):
    """Reconcile synthetic replica counts and reduce histograms across shards."""
    side, shards, strength, faulty = _DISTRIBUTED_PLANS[case * _ORDER % len(_DISTRIBUTED_PLANS)]
    jobs = [Counter() for _ in range(shards)]
    for index, (a, b) in enumerate(product(range(side), repeat=2)):
        jobs[index % shards][strength * (a - 1) + strength**2 * (b - 1)] += 1

    combined, within, repairs = Counter(), 0, 0
    for shard, histogram in enumerate(jobs):
        # The faulty shards alternate a repeated worker ID (0) and a perturbed bin (1).
        fault = shard % 2 if shard < faulty else 2
        second_report = histogram.copy()
        if fault == 1:
            second_report[min(histogram)] += 1
        reports = [("A", histogram), ("A" if fault == 0 else "B", second_report)]
        if reports[0][0] == reports[1][0] or reports[0][1] != reports[1][1]:
            repairs += 1
            reports.append(("C", histogram.copy()))
        votes = defaultdict(set)
        for worker, report in reports:
            votes[tuple(sorted(report.items()))].add(worker)
        accepted = next(dict(key) for key, voters in votes.items() if len(voters) >= 2)
        combined.update(accepted)
        within += sum(comb(n, 2) for n in accepted.values())
    all_pairs = sum(comb(n, 2) for n in combined.values())
    return {
        "strength": strength, "shards": shards, "extra_replicas": repairs, "models": sum(combined.values()),
        "within_shard_pairs": within, "cross_shard_pairs": all_pairs - within,
        "all_pairs": all_pairs,
    }


def _openri_plans():
    """List sign tests with 18..33 trials (2026-11-30.1: 4..17), at most half of them positive
    (the rest mirror these), 2..4 printed places, and a report on or one unit off the rounding."""
    plans = []
    for n in range(18, 34):
        denominator = 2**n
        for positive in range(n // 2 + 1):
            numerator = min(denominator, 2 * sum(comb(n, k) for k in range(positive + 1)))
            for places in (2, 3, 4):
                scale = 10**places
                rounded = (2 * scale * numerator + denominator) // (2 * denominator)
                plans.extend((n, positive, places, shift) for shift in (0, 1, -1) if 0 <= rounded + shift <= scale)
    return tuple(plans)


_OPENRI_PLANS = _openri_plans()


def _openri(case):
    """Recompute synthetic two-sided sign tests, preserving printed precision."""
    n, positive, places, shift = _OPENRI_PLANS[case * _ORDER % len(_OPENRI_PLANS)]
    denominator = 2**n
    numerator = min(denominator, 2 * sum(comb(n, k) for k in range(positive + 1)))
    scale = 10**places
    rounded = (2 * scale * numerator + denominator) // (2 * denominator)
    reported = rounded + shift
    divisor = gcd(numerator, denominator)

    def display(value):
        return f"{value // scale}.{value % scale:0{places}d}"

    return {
        "n": n, "positive": positive, "exact_numerator": numerator // divisor,
        "exact_denominator": denominator // divisor, "reported": display(reported),
        "recomputed": display(rounded), "needs_review": int(reported != rounded),
    }


def _recall_hits(seed, group):
    participants = 8 + seed % 9
    thresholds = (11 + seed // 8 % 4, 9 + seed % 5, 6 + seed // 5 % 4, 6 + seed // 17 % 8)
    count = 0
    for person in range(group * participants, (group + 1) * participants):
        for item in range(8):
            draw = (11 * person + 7 * item + 3 * seed + ((person + 1) * (item + 3) + seed) % 23) % 19
            count += int(draw < thresholds[group])
    return count


def _engram(seed):
    """Load the prediction checkpoint, then reveal independent delayed cohorts."""
    def winner(pair):
        return "tie" if pair[0] == pair[1] else "restudy" if pair[0] > pair[1] else "retrieval"

    early = [_recall_hits(seed, group) for group in (0, 1)]
    checkpoint = json.dumps({"seed": seed, "early_hits": early, "prediction": winner(early)})
    restored = json.loads(checkpoint)
    delayed = [_recall_hits(restored["seed"], group) for group in (2, 3)]
    return {
        "attempts_per_arm": (8 + restored["seed"] % 9) * 8, "early_hits": restored["early_hits"],
        "prediction": restored["prediction"], "delayed_hits": delayed, "delayed_winner": winner(delayed),
    }


TASKS = {
    "unsolved": _unsolved, "theory": _theory, "leanneuro": _leanneuro, "neurocore": _neurocore,
    "resources": _resources, "distributed": _distributed, "openri": _openri, "engram": _engram,
}
# How many distinct cases each generator defines. A version's block of cases must fit inside.
# engram is retired and keeps the 256 cases of 2026-11-30.1.
CASES = {
    "unsolved": _UNSOLVED_CASES, "theory": _THEORY_CASES, "leanneuro": _LEAN_CASES,
    "neurocore": _NEUROCORE_CASES, "resources": _RESOURCES_CASES, "distributed": len(_DISTRIBUTED_PLANS),
    "openri": len(_OPENRI_PLANS), "engram": 256,
}


def valid_seed(project, seed):
    """Whether the catalogue's range for this project contains the integer seed."""
    return type(seed) is int and 0 <= seed < SEEDS.get(project, 0)


def solve(project, seed):
    """Return this work unit's JSON-compatible result for a seed in the catalogue's range."""
    if not isinstance(project, str) or project not in TASKS:
        raise ValueError("unknown project")
    if not valid_seed(project, seed):
        raise ValueError("seed is outside this project's catalogue range")
    case = FIRST_SEEDS[project] + seed
    if case >= CASES[project]:
        raise ValueError("this catalogue version runs past the project's cases")
    return TASKS[project](case)
