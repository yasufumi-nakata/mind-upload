"""Contributor-side reference computations for the public, synthetic work units.

All probabilities, counts and features are computed with integers. A project
and a seed fully determine one input instance within this catalogue version.
"""

from collections import Counter, defaultdict
from importlib.resources import files
from itertools import combinations, product
import json
from math import comb, gcd

# The catalogue fixes each project's seed range for its version; the verifier reads the same field.
SEEDS = {card["id"]: card["seeds"] for card in json.loads(
    files("participation").joinpath("catalog.json").read_text(encoding="utf-8"))["projects"]}


def _unsolved(seed):
    """Audit denominators in paired synthetic amplitude and q-value matrices."""
    size = 5 + seed % 4
    result = {
        "ordered_pairs": size * (size - 1), "observed_amplitude": 0, "zero_amplitude": 0,
        "jointly_observed": 0, "joint_significant": 0, "significant_without_amplitude": 0,
    }
    for source, target in product(range(size), repeat=2):
        if source == target:
            continue
        code = (29 * source + 17 * target + 11 * seed + 7 * source * target) % 101
        amplitude = None if code % 5 == 0 else code % 9 - 4
        q = (53 * source + 31 * target + 17 * seed + 11 * source * target) % 101
        if (source + 2 * target + seed) % 11 == 0:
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


def _theory(seed):
    """Count collisions among quantized predictions at two input strengths."""
    radius = 2 + seed % 4
    first = (1, 0, -1, 2, -2, 3, -3)[seed // 4 % 7]
    second = (-1, 1, 0, 2, -2, 3, -3)[seed // 28 % 7]
    width = 1 + seed // 196
    first_bins, joint_bins = Counter(), Counter()
    for a, b in product(range(-radius, radius + 1), repeat=2):
        y1 = (a * first + b * first**2) // width
        y2 = (a * second + b * second**2) // width
        first_bins[y1] += 1
        joint_bins[y1, y2] += 1
    return {
        "models": sum(first_bins.values()),
        "first_pairs": sum(comb(n, 2) for n in first_bins.values()),
        "joint_pairs": sum(comb(n, 2) for n in joint_bins.values()),
        "largest_joint_class": max(joint_bins.values()),
    }


def _leanneuro(seed):
    """Check finite noiseless observation maps by enumerating distinct pairs."""
    states = (
        tuple(range(8)), (0, 3, 5, 6), (0, 1, 2, 3), (1, 2, 3, 4, 5, 6)
    )[seed // 64]
    first_mask, second_mask = seed % 8, seed // 8 % 8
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
        "states": len(states), "first_pairs": first_pairs, "joint_pairs": joint_pairs,
        "exact_decoder_exists": int(joint_pairs == 0), "first_counterexample": witness,
    }


def _neurocore(seed):
    """Demodulate synthetic windows and count decisions by participant overlap."""
    groups = {"train_overlap": [0, 0, 0, 0], "validation_only": [0, 0, 0, 0],
              "unseen": [0, 0, 0, 0]}
    template = (1, 1, -1, -1) * 8
    for person in range(24):
        split = (5 * person + seed) % 24
        group = "train_overlap" if split < 9 else "validation_only" if split < 15 else "unseen"
        counts = groups[group]
        counts[0] += 1
        for window in range(16 + (person + seed) % 9):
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


def _resources(seed):
    """Match synthetic sidecar rows by name and compare calibrated templates."""
    names = ("Fz", "Cz", "Pz", "Oz", "VEOG")
    waves, rows = {}, []
    for index, name in enumerate(names):
        quality = (seed + 3 * index) % 7
        unit = "nV" if (index + seed) % 2 else "uV"
        reference = "M1" if index == seed // 5 % 4 else "FCz"
        rows.append((name, "EOG" if name == "VEOG" else "EEG", quality, unit, reference))
        ten = (seed + 2 * index) % 7 - 3
        five = (seed // 7 + index) % 5 - 2
        multiplier = 1000 if unit == "nV" else 1
        waves[name] = [multiplier * (ten * (1 if t % 8 < 4 else -1)
                                     + five * (1 if t % 16 < 8 else -1)) for t in range(32)]

    offset = seed % len(rows)
    sidecar = {row[0]: row[1:] for row in rows[offset:] + rows[:offset]}
    retained, excluded = [], {"non_eeg": 0, "bad": 0, "unknown": 0}
    for name in names:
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


def _distributed(seed):
    """Reconcile synthetic replica counts and reduce histograms across shards."""
    shards, side = 3 + seed % 4, 3 + seed // 4 % 6
    strength = (1, -1, 2, -2, 0)[seed // 24 % 5]
    jobs = [Counter() for _ in range(shards)]
    for index, (a, b) in enumerate(product(range(side), repeat=2)):
        jobs[index % shards][strength * (a - 1) + strength**2 * (b - 1)] += 1

    combined, within, repairs = Counter(), 0, 0
    for shard, histogram in enumerate(jobs):
        fault = (seed + 3 * shard) % 7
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
        "shards": shards, "extra_replicas": repairs, "models": sum(combined.values()),
        "within_shard_pairs": within, "cross_shard_pairs": all_pairs - within,
        "all_pairs": all_pairs,
    }


def _openri(seed):
    """Recompute synthetic two-sided sign tests, preserving printed precision."""
    n = 4 + seed % 14
    positive = (5 * seed + 1) % (n + 1)
    denominator = 2**n
    numerator = min(denominator, 2 * sum(comb(n, k) for k in range(min(positive, n - positive) + 1)))
    places = 2 + seed // 14 % 3
    scale = 10**places
    rounded = (2 * scale * numerator + denominator) // (2 * denominator)
    shift = (0, 1, -1)[seed // 42 % 3]
    reported = max(0, min(scale, rounded + shift))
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


def valid_seed(project, seed):
    """Whether the catalogue's range for this project contains the integer seed."""
    return type(seed) is int and 0 <= seed < SEEDS.get(project, 0)


def solve(project, seed):
    """Return this work unit's JSON-compatible result for a seed in the catalogue's range."""
    if not isinstance(project, str) or project not in TASKS:
        raise ValueError("unknown project")
    if not valid_seed(project, seed):
        raise ValueError("seed is outside this project's catalogue range")
    return TASKS[project](seed)
