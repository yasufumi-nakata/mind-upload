"""Reproduce the seven December challenges from the accepted public cases."""

from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256
from itertools import permutations
import json
from math import isqrt
from pathlib import Path
import unittest

from participation import challenge


def measurement_patterns(result):
    matrix = result["matrix"]
    codes = set()
    for i, j in permutations(range(matrix["sites"]), 2):
        tag = (29 * i + 17 * j + 7 * i * j + matrix["amplitude_offset"]) % 101
        amplitude = tag % 9 - 4 if tag % 5 else None
        has_q = (i + 2 * j + matrix["missing_q_offset"]) % 11 != 0
        q = (53 * i + 31 * j + 11 * i * j + matrix["q_offset"]) % 101
        codes.add((amplitude is not None) + 2 * has_q + 4 * (has_q and q < 50) + 8 * (amplitude == 0))
    return codes, [1]


def model_responses(result):
    first, second = result["inputs"]
    codes = set()
    for b in range(-2, 3):
        a = -b
        assert (a * first + b * first**2) // result["bin_width"] == 0
        y = (a * second + b * second**2) // result["bin_width"]
        codes.add((y < 0) + 2 * (abs(y) >= 42) + 4 * (abs(y) >= 84))
    return codes, []


def decision_groups(result):
    codes = set()
    for group, base in [("unseen", 0), ("train_overlap", 1), ("validation_only", 2)]:
        _, windows, decisions, correct = result[group]
        for outcome, count in [(0, windows - decisions), (4, decisions - correct), (12, correct)]:
            if count > 0:
                codes.add(base + outcome)
    return codes, [4]


def channel_features(result):
    codes = {(ref == "M1") + 2 * (ten > 0) + 4 * (five < 0) + 8 * (five >= 2) + 16 * (ten >= 0)
             for _, ref, ten, five in result["retained"]}
    assert len(codes) == len(result["retained"])
    return codes, [1]


def shard_models(result):
    side, shards, u = isqrt(result["models"]), result["shards"], result["strength"]
    codes = set()
    for a in range(side):
        for b in range(side):
            if (a - 1) * u + (b - 1) * u**2 == 6:
                shard = (side * a + b) % shards
                codes.add(4 * shard + a // shards)
    return codes, [1, 2]


def rounded_reports(result):
    value = Decimal(result["exact_numerator"]) / Decimal(result["exact_denominator"])
    assert value == Decimal(5135) / Decimal(65536)
    codes = set()
    reports = []
    for places in [3, 4]:
        unit = Decimal(1).scaleb(-places)
        rounded = value.quantize(unit, rounding=ROUND_HALF_UP)
        for report in [rounded - unit, rounded, rounded + unit]:
            codes.add((places == 4) + 2 * (report > rounded) + 4 * (report < rounded))
            reports.append(str(report))
    assert result["reported"] in reports and result["recomputed"] in reports
    return codes, [1]


class ChallengeSources(unittest.TestCase):
    def test_receipts_and_starting_classes(self):
        fixture = json.loads(Path(__file__).with_name("fixtures").joinpath("challenge-cases-2026-12-02.json").read_text())
        derive = {"unsolved": measurement_patterns, "theory": model_responses, "neurocore": decision_groups,
                  "resources": channel_features, "distributed": shard_models, "openri": rounded_reports,
                  "leanneuro": lambda case: (case["state_set"], case["masks"])}
        batch = [d for d in challenge.definitions() if d["source"].get("revision") == fixture["revision"]]
        self.assertCountEqual([d["project"] for d in batch], derive)
        for definition in batch:
            project, source = definition["project"], definition["source"]
            with self.subTest(project=project):
                record = fixture["cases"][project]
                version, case_project, seed = record["work_unit_id"].split("/")
                self.assertEqual((source["version"], project, source["work_unit_id"], source["receipt_id"]),
                                 (version, case_project, record["work_unit_id"], record["receipt_id"]))
                body = {"version": version, "project": project, "seed": int(seed), "result": record["result"]}
                digest = sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
                self.assertEqual(source["digest"], digest)
                codes, masks = derive[project](record["result"])
                self.assertEqual(definition["states"], sorted(codes))
                self.assertEqual(definition["existing_masks"], masks)
                classes = challenge.initial_classes(definition)
                remaining = sum(challenge.pairs(len(n["states"])) for n in classes.values() if n["status"] == "open")
                self.assertGreater(remaining, 0)
                if project == "leanneuro":
                    self.assertEqual(remaining, record["result"]["joint_pairs"])
