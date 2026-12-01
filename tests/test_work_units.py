"""Check all public seeds against the independently implemented intake verifier."""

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


class WorkUnitTests(unittest.TestCase):
    def test_catalogue_offers_a_checkable_task_per_project(self):
        catalogue = json.loads((ROOT / "participation/catalog.json").read_text(encoding="utf-8"))
        self.assertEqual(catalogue["version"], "2026-11-30.1")
        self.assertEqual([p["id"] for p in catalogue["projects"]], list(PROJECTS + RETIRED))
        self.assertEqual(set(tasks.TASKS), set(PROJECTS) | set(RETIRED))
        self.assertEqual(tuple(p["id"] for p in catalogue["projects"] if not p.get("retired")), PROJECTS)
        self.assertEqual(tuple(p["id"] for p in catalogue["projects"] if p.get("retired")), RETIRED)
        # Each project's seed range is part of the catalogue version, shared by the worker and the verifier.
        self.assertEqual(tasks.SEEDS, {p["id"]: p["seeds"] for p in catalogue["projects"]})
        self.assertTrue(all(type(p["seeds"]) is int and p["seeds"] > 0 for p in catalogue["projects"]))
        fields = {f"{base}_{lang}" for base in ("name", "work", "prompt", "acceptance") for lang in ("ja", "en")}
        for project in catalogue["projects"]:
            self.assertTrue(all(project[field].strip() for field in fields))
            self.assertTrue(project["locator"].strip())
            self.assertEqual(project["source"], f"https://mind-upload.com/projects/{project['id']}/#evidence-example")

    def test_zero_and_absent_measurements_are_separate(self):
        self.assertEqual(tasks.solve("unsolved", 0), {
            "ordered_pairs": 20, "observed_amplitude": 16, "zero_amplitude": 3,
            "jointly_observed": 15, "joint_significant": 8, "significant_without_amplitude": 1,
        })

    def test_second_input_and_quantization_change_identifiability(self):
        self.assertEqual(tasks.solve("theory", 0), {
            "models": 25, "first_pairs": 30, "joint_pairs": 0, "largest_joint_class": 1,
        })
        self.assertGreater(tasks.solve("theory", 196)["joint_pairs"], 0)

    def test_finite_state_collision_witness_and_exact_decoder(self):
        self.assertEqual(tasks.solve("leanneuro", 0)["first_counterexample"], [0, 1])
        self.assertEqual(tasks.solve("leanneuro", 145), {
            "states": 4, "first_pairs": 2, "joint_pairs": 0, "exact_decoder_exists": 1,
            "first_counterexample": [],
        })

    def test_eeg_decision_counts_preserve_abstentions_per_group(self):
        self.assertEqual(tasks.solve("neurocore", 0), {
            "train_overlap": [9, 174, 158, 120], "validation_only": [6, 123, 113, 100],
            "unseen": [9, 174, 160, 120],
        })

    def test_channel_units_are_normalized_and_bad_channels_excluded(self):
        result = tasks.solve("resources", 0)
        self.assertEqual(result["retained"], [
            ["Cz", "FCz", -1, -1], ["Pz", "FCz", 1, 0], ["Oz", "FCz", 3, 1]])
        self.assertEqual(result["excluded"], {"non_eeg": 1, "bad": 1, "unknown": 0})
        self.assertEqual(tasks.solve("resources", 1)["excluded"]["unknown"], 1)

    def test_reduction_includes_pairs_from_different_shards(self):
        self.assertEqual(tasks.solve("distributed", 0), {
            "shards": 3, "extra_replicas": 1, "models": 9, "within_shard_pairs": 0,
            "cross_shard_pairs": 5, "all_pairs": 5,
        })

    def test_exact_sign_test_uses_half_up_and_preserves_precision(self):
        result = tasks.solve("openri", 0)
        self.assertEqual((result["exact_numerator"], result["exact_denominator"]), (5, 8))
        self.assertEqual(result["recomputed"], "0.63")
        adjusted = tasks.solve("openri", 42)
        self.assertNotEqual(adjusted["reported"], adjusted["recomputed"])
        self.assertEqual(adjusted["needs_review"], 1)
        self.assertEqual(len(tasks.solve("openri", 28)["reported"].split(".")[1]), 4)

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


if __name__ == "__main__":
    unittest.main()
