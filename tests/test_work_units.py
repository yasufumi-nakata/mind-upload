"""Check all public seeds against the independently implemented intake verifier."""

from decimal import Decimal, ROUND_HALF_UP
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import unittest
from unittest.mock import patch

from participation import tasks


ROOT = Path(__file__).resolve().parents[1]
PROJECTS = ("unsolved", "theory", "leanneuro", "neurocore", "resources", "distributed", "openri")
# engram は新規の割当から外した。受け取り済みの提案を査読・公開できるよう、
# カタログの項目と解法は retired として残している。
RETIRED = ("engram",)
# Digests of every distinct result that 2026-11-30.1 accepted. Its generators were replaced, so the
# fixture keeps what they computed. It matches the results stored in the live ledger for that version.
PREVIOUS = json.loads((ROOT / "tests/fixtures/participation-2026-11-30.1-results.json").read_text(encoding="utf-8"))


def digest(result):
    """The fixture's digest: SHA-256 over the canonical JSON, first 16 hexadecimal digits."""
    canonical = json.dumps(result, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]


class WorkUnitTests(unittest.TestCase):
    def test_catalogue_offers_a_checkable_task_per_project(self):
        catalogue = json.loads((ROOT / "participation/catalog.json").read_text(encoding="utf-8"))
        self.assertEqual(catalogue["version"], "2026-12-02.1")
        self.assertEqual([p["id"] for p in catalogue["projects"]], list(PROJECTS + RETIRED))
        self.assertEqual(set(tasks.TASKS), set(PROJECTS) | set(RETIRED))
        self.assertEqual(tuple(p["id"] for p in catalogue["projects"] if not p.get("retired")), PROJECTS)
        self.assertEqual(tuple(p["id"] for p in catalogue["projects"] if p.get("retired")), RETIRED)
        # Each project's block of cases is part of the catalogue version, shared by the worker and the verifier.
        self.assertEqual(tasks.SEEDS, {p["id"]: p["seeds"] for p in catalogue["projects"]})
        self.assertEqual(tasks.FIRST_SEEDS, {p["id"]: p["first_seed"] for p in catalogue["projects"]})
        for project in catalogue["projects"]:
            with self.subTest(project=project["id"]):
                self.assertIs(type(project["seeds"]), int)
                self.assertIs(type(project["first_seed"]), int)
                self.assertGreater(project["seeds"], 0)
                self.assertGreaterEqual(project["first_seed"], 0)
                # Past the end of a generator's cases, the order would wrap around to cases already served.
                self.assertLessEqual(project["first_seed"] + project["seeds"], tasks.CASES[project["id"]])
        fields = {f"{base}_{lang}" for base in ("name", "work", "prompt", "acceptance") for lang in ("ja", "en")}
        for project in catalogue["projects"]:
            self.assertTrue(all(project[field].strip() for field in fields))
            self.assertTrue(project["locator"].strip())
            self.assertEqual(project["source"], f"https://mind-upload.com/projects/{project['id']}/#evidence-example")

    def test_no_seed_repeats_a_case_served_before_or_in_this_version(self):
        # A version serves cases first_seed to first_seed + seeds - 1. Earlier versions served lower
        # cases of the same generators, so every result up to the end of the block must differ.
        for project in PROJECTS:
            first_case = {}
            repeats = []
            for case in range(tasks.FIRST_SEEDS[project] + tasks.SEEDS[project]):
                key = digest(tasks.TASKS[project](case))
                if key in first_case:
                    repeats.append((first_case[key], case))
                first_case.setdefault(key, case)
            with self.subTest(project=project):
                self.assertEqual(repeats, [], "these pairs of cases give the same result")

    def test_no_seed_repeats_a_2026_11_30_1_result(self):
        self.assertEqual(PREVIOUS["version"], "2026-11-30.1")
        self.assertEqual(set(PREVIOUS["results"]), set(PROJECTS))
        for project in PROJECTS:
            accepted = set(PREVIOUS["results"][project])
            repeats = [seed for seed in range(tasks.SEEDS[project]) if digest(tasks.solve(project, seed)) in accepted]
            with self.subTest(project=project):
                self.assertEqual(repeats, [], "these seeds give a result 2026-11-30.1 already accepted")

    def test_zero_and_absent_measurements_are_separate(self):
        self.assertEqual(tasks.solve("unsolved", 0), {
            "matrix": {"sites": 9, "amplitude_offset": 0, "q_offset": 0, "missing_q_offset": 0},
            "ordered_pairs": 72, "observed_amplitude": 58, "zero_amplitude": 7,
            "jointly_observed": 53, "joint_significant": 28, "significant_without_amplitude": 6,
        })

    def test_second_input_and_quantization_change_identifiability(self):
        self.assertEqual(tasks.solve("theory", 0), {
            "inputs": [1, -6], "bin_width": 1, "models": 169, "first_pairs": 650, "joint_pairs": 0,
            "largest_joint_class": 1,
        })
        # Two cases of the theory space share inputs and grid. Bins two units wide leave pairs unresolved.
        fine, coarse = tasks.TASKS["theory"](1080), tasks.TASKS["theory"](1699)
        self.assertEqual([fine[k] for k in ("inputs", "models", "first_pairs")],
                         [coarse[k] for k in ("inputs", "models", "first_pairs")])
        self.assertEqual([fine["bin_width"], fine["joint_pairs"]], [1, 0])
        self.assertEqual([coarse["bin_width"], coarse["joint_pairs"]], [2, 153])

    def test_finite_state_collision_witness_and_exact_decoder(self):
        self.assertEqual(tasks.solve("leanneuro", 1), {
            "state_set": [0, 2, 3, 7], "masks": [2, 4], "states": 4, "first_pairs": 3, "joint_pairs": 1,
            "exact_decoder_exists": 0, "first_counterexample": [2, 3],
        })
        self.assertEqual(tasks.solve("leanneuro", 0), {
            "state_set": [0, 1, 2], "masks": [1, 2], "states": 3, "first_pairs": 1, "joint_pairs": 0,
            "exact_decoder_exists": 1, "first_counterexample": [],
        })

    def test_eeg_decision_counts_preserve_abstentions_per_group(self):
        self.assertEqual(tasks.solve("neurocore", 0), {
            "train_overlap": [9, 189, 171, 134], "validation_only": [6, 120, 105, 92],
            "unseen": [9, 177, 161, 118],
        })
        # This version continues the 2026-11-30.1 formula at case 256. The next cycle of cases
        # gives each of the 24 participants one more window.
        self.assertEqual(tasks.solve("neurocore", 0), tasks.TASKS["neurocore"](256))
        windows = [sum(group[1] for group in tasks.TASKS["neurocore"](case).values()) for case in (256, 256 + 1224)]
        self.assertEqual(windows[1] - windows[0], 24)

    def test_channel_units_are_normalized_and_bad_channels_excluded(self):
        result = tasks.solve("resources", 0)
        self.assertEqual(result["retained"], [
            ["Fz", "FCz", 1, 0], ["Cz", "M1", 3, -1], ["Pz", "FCz", 2, 2], ["C3", "FCz", 1, -1],
            ["C4", "FCz", -1, 1], ["P3", "FCz", 0, 2], ["P4", "FCz", -1, 2]])
        self.assertEqual(result["excluded"], {"non_eeg": 2, "bad": 0, "unknown": 1})
        self.assertEqual(tasks.solve("resources", 1)["excluded"], {"non_eeg": 2, "bad": 2, "unknown": 1})

    def test_reduction_includes_pairs_from_different_shards(self):
        self.assertEqual(tasks.solve("distributed", 0), {
            "strength": 1, "shards": 3, "extra_replicas": 0, "models": 81, "within_shard_pairs": 45,
            "cross_shard_pairs": 159, "all_pairs": 204,
        })
        self.assertEqual(tasks.solve("distributed", 1)["extra_replicas"], 3)

    def test_exact_sign_test_uses_half_up_and_preserves_precision(self):
        result = tasks.solve("openri", 0)
        self.assertEqual((result["n"], result["exact_numerator"], result["exact_denominator"]), (18, 1, 131072))
        self.assertEqual(result["recomputed"], "0.00")
        adjusted = tasks.solve("openri", 1)
        self.assertEqual((adjusted["reported"], adjusted["recomputed"], adjusted["needs_review"]), ("0.0783", "0.0784", 1))
        self.assertEqual(tasks.solve("openri", 7)["recomputed"], "1.00")
        for seed in range(tasks.SEEDS["openri"]):
            result = tasks.solve("openri", seed)
            places = len(result["recomputed"].split(".")[1])
            exact = Decimal(result["exact_numerator"]) / Decimal(result["exact_denominator"])
            with self.subTest(seed=seed):
                self.assertEqual(str(exact.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)),
                                 result["recomputed"])

    def test_delayed_scores_are_absent_from_the_prediction_checkpoint(self):
        with patch.object(tasks.json, "dumps", wraps=json.dumps) as write_checkpoint:
            result = tasks.solve("engram", 0)
        saved = write_checkpoint.call_args.args[0]
        self.assertEqual(saved, {"seed": 0, "early_hits": [36, 40], "prediction": "retrieval"})
        self.assertEqual(result["delayed_hits"], [22, 21])
        self.assertEqual(result["delayed_winner"], "restudy")

    def test_worker_rejects_invalid_ids_and_seeds(self):
        for project, seed in (("unknown", 1), ("theory", True), ("openri", -1), ("engram", tasks.SEEDS["engram"]),
                              ("neurocore", 1.5), ("resources", "0")):
            with self.subTest(project=project, seed=seed), self.assertRaises(ValueError):
                tasks.solve(project, seed)

    @unittest.skipUnless(shutil.which("node"), "Node.js is required for the independent verifier")
    def test_worker_and_verifier_agree_on_every_public_input(self):
        script = """
            import { expected } from "./participation/tasks.mjs";
            const seeds = JSON.parse(process.argv[1]);
            const records = Object.entries(seeds).map(([id, count]) => Array.from({length: count}, (_, seed) => expected(id, seed)));
            for (const [id, seed] of [["__proto__", 0], ["toString", 0], ["theory", true], ["openri", -1],
                                      ["engram", seeds.engram ?? 256], ["theory", seeds.theory], ["neurocore", 1.5], ["resources", "0"]]) {
              let rejected = false;
              try { expected(id, seed); } catch (error) { rejected = error instanceof RangeError; }
              if (!rejected) throw new Error("invalid work unit was accepted");
            }
            process.stdout.write(JSON.stringify(records));
        """
        proc = subprocess.run(
            ["node", "--input-type=module", "-e", script, json.dumps({p: tasks.SEEDS[p] for p in PROJECTS})],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True, timeout=30,
        )
        verified = json.loads(proc.stdout)
        for project, cases in zip(PROJECTS, verified, strict=True):
            self.assertEqual(len(cases), tasks.SEEDS[project])
            for seed, expected in enumerate(cases):
                with self.subTest(project=project, seed=seed):
                    self.assertEqual(tasks.solve(project, seed), expected)

    @unittest.skipUnless(shutil.which("node"), "Node.js is required for the independent verifier")
    def test_worker_and_verifier_agree_beyond_this_version(self):
        # Later versions serve later cases without a code change, so sample each project's whole space.
        script = """
            import { caseResult, cases } from "./participation/tasks.mjs";
            const picks = JSON.parse(process.argv[1]);
            const sizes = Object.fromEntries(cases);
            for (const [id, index] of [["theory", -1], ["theory", sizes.theory], ["openri", 1.5], ["toString", 0]]) {
              let rejected = false;
              try { caseResult(id, index); } catch (error) { rejected = error instanceof RangeError; }
              if (!rejected) throw new Error("a case outside the space was accepted");
            }
            const results = Object.fromEntries(Object.entries(picks).map(([id, list]) => [id, list.map(i => caseResult(id, i))]));
            process.stdout.write(JSON.stringify({sizes, results}));
        """
        picks = {p: sorted({tasks.CASES[p] * i // 64 for i in range(64)} | {tasks.CASES[p] - 1})
                 for p in PROJECTS + RETIRED}
        proc = subprocess.run(
            ["node", "--input-type=module", "-e", script, json.dumps(picks)],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True, timeout=60,
        )
        verified = json.loads(proc.stdout)
        self.assertEqual(verified["sizes"], tasks.CASES)
        for project, cases in picks.items():
            for case, expected in zip(cases, verified["results"][project], strict=True):
                with self.subTest(project=project, case=case):
                    self.assertEqual(tasks.TASKS[project](case), expected)


if __name__ == "__main__":
    unittest.main()
