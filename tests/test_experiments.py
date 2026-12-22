"""Offline checks for the public research notes. Source-data replay is separate."""
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content" / "experiments"
CODE = ROOT / "analysis"
RESULTS = ROOT / "data" / "experiments"
GUIDE = runpy.run_path(str(CONTENT / "guide.py"))
RUNNER = runpy.run_path(str(CODE / "replicate.py"))


def load(name):
    return json.loads((RESULTS / (name + ".json")).read_text(encoding="utf-8"))


class NoteLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.options = []
        self.cards = {}
        self.card = None

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == "option":
            self.options.append(fields["value"])
        if tag == "article":
            self.card = fields
        if tag == "a" and self.card is not None:
            self.cards[fields["href"]] = self.card
            self.card = None


class PublishedNotes(unittest.TestCase):
    def test_every_note_has_one_entry_and_reproduction_instructions(self):
        studies = GUIDE["STUDIES"]
        self.assertEqual(len(studies), len(set(studies)))
        self.assertEqual(set(studies), {f.stem for f in RESULTS.glob("*.json")})
        readme = (CODE / "README.md").read_text(encoding="utf-8")
        refs = json.loads((CONTENT.parent / "references.json").read_text(encoding="utf-8"))
        pages = {}

        def page(key, ja, en, lead_ja, lead_en, sections):
            self.assertTrue(all([ja, en, lead_ja, lead_en, sections]))
            pages[key] = dict(sections=sections)

        GUIDE["install"](page, lambda *args: args, pages)
        tasks = runpy.run_path(str(CONTENT / "routes.py"))["NOTES"]
        self.assertEqual(set(tasks), {f"R{i:02}" for i in range(1, 13)})
        for name, anchor, *labels in tasks.values():
            self.assertIn(anchor, [s[0] for s in pages["experiments/" + name]["sections"]])
            self.assertTrue(all(labels))
        linked = set()
        for name in studies:
            with self.subTest(note=name):
                self.assertTrue((CODE / (name + ".py")).is_file())
                self.assertEqual(1, readme.splitlines().count("## " + name))
                note = pages["experiments/" + name]
                in_note = set()
                for _, _, _, ja, en in note["sections"]:
                    ja_cites, en_cites = [Counter(re.findall(r"\[\[([A-Z0-9_]+)\]\]", body))
                                         for body in (ja, en)]
                    self.assertEqual(ja_cites, en_cites)
                    in_note.update(ja_cites)
                self.assertTrue(in_note)
                for key in in_note:
                    self.assertTrue(refs[key]["citation_eligible"])
                    self.assertEqual(refs[key]["reading_status"], "fulltext_reviewed")
                for body in note["sections"][-1][3:]:
                    self.assertIn("README.md#" + name + '"', body)
                    self.assertIn(f"/data/experiments/{name}.json", body)
                    self.assertIn(f"/analysis/{name}.py", body)
                    linked.update(re.findall(r"history\.html#(R[0-9]{2})", body))
        self.assertEqual(linked, set(tasks))

    def test_catalogue_metadata_matches_the_notes(self):
        pages = {}

        def page(key, ja, en, lead_ja, lead_en, sections):
            pages[key] = {"sections": sections}

        GUIDE["install"](page, lambda *args: args, pages)
        refs = json.loads((CONTENT.parent / "references.json").read_text(encoding="utf-8"))
        for lang in [3, 4]:
            index = NoteLinks()
            for section in pages["experiments/index"]["sections"]:
                index.feed(section[lang])
            self.assertEqual(index.options, [""] + [f"R{i:02}" for i in range(1, 13)])
            self.assertEqual(set(index.cards), {k + ".html" for k in GUIDE["STUDIES"]})
            for name in GUIDE["STUDIES"]:
                with self.subTest(name=name, column=lang):
                    fields = index.cards[name + ".html"]
                    body = "".join(row[lang] for row in pages["experiments/" + name]["sections"])
                    expected = set(re.findall(r"history\.html#(R[0-9]{2})", body))
                    self.assertEqual(expected, set(fields["data-tasks"].split()))
                    for key in set(re.findall(r"\[\[([A-Z0-9_]+)\]\]", body)):
                        for field in (refs[key]["doi"], refs[key]["title"], refs[key]["author_display"][0]):
                            self.assertIn(field, fields["data-sources"])

    def test_strength_bounds_have_feasible_extremes(self):
        d = load("targets")["strength"]
        n, top, share = d["pairs"], d["top"], d["share"]
        self.assertEqual((n, top, share), (45, 11, 0.78))
        self.assertEqual([r["hits"] for r in d["rows"]], list(range(12)))
        # Construct ordered weights achieving each bound without invoking the LP.
        for row in d["rows"]:
            h = row["hits"]
            missed = top - h
            tail = (1 - share) / (n - top - missed)
            for cap, target in zip(d["caps"], row["minimum"], strict=True):
                strong = (([target / h] * h if h else []) +
                          ([(share - target) / missed] * missed if missed else []))
                weak = [tail] * (n - top - missed) + [0] * missed
                self.assertAlmostEqual(sum(strong + weak), 1.0)
                self.assertTrue(0 <= min(weak) <= max(weak) <= min(strong) + 1e-12)
                self.assertLessEqual(max(strong), cap + 1e-12)
                self.assertAlmostEqual(sum(sorted(strong)[:h]) + sum(sorted(weak)[:missed]), target)
                self.assertLessEqual(target, row["mean"] + 1e-12)
        ten = d["rows"][10]
        self.assertAlmostEqual(ten["mean"], 10 * 0.78 / 11 + 0.22 / 34)
        self.assertAlmostEqual(ten["minimum"][0], 1 / 15)
        self.assertAlmostEqual(ten["minimum"][-1], 0.68)

    def test_replication_runner(self):
        result = subprocess.run([sys.executable, str(CODE / "replicate.py"), "power", "retention"],
                                text=True, check=True, capture_output=True)
        self.assertEqual(len(result.stdout.splitlines()), 2)
        compare = RUNNER["compare"]
        compare({"v": [1.0, 1]}, {"v": [1.0 + 1e-12, 1]})
        for x in (1, [True], [1, 1], [1.0], [2], [], ["1"]):
            with self.assertRaises(ValueError):
                compare([1], x)
        for v in (1.1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                compare(1.0, v)

    def test_worm_denominators(self):
        d = load("wiring")
        whole = d["audit"]["whole_figure"]
        n = d["audit"]["figure_labels"]
        self.assertEqual(whole["numeric"] + whole["blank"], n * (n - 1))
        self.assertEqual((whole["detected"], whole["alpha_above_095"]), (1124, 822))
        counts = sum((Counter(g) for g in d["paths"].values()), Counter())
        self.assertEqual(dict(counts), d["all"])
        self.assertEqual(d["paths"]["mixed_only"]["pairs"], 434)
        self.assertEqual(d["thresholds"][0]["either"], d["paths"]["direct"])

    def test_recording_and_preservation_units(self):
        m = load("recording")
        self.assertEqual(sum(m["datasets"].values()), m["series"])
        for z in m["grid"]:
            t = z["total"]
            self.assertLessEqual(t["tp"], t["active"])
            self.assertLessEqual(t["fp"], t["bins"] - t["active"])
        n = load("preservation")["mouse"]["iterations"]
        self.assertEqual(n["total"], n["recordable"] + n["non_recordable"] + n["other"])
        self.assertAlmostEqual(n["of_all"], 1 / 3)
        spines = load("spines")
        self.assertEqual(sum(a["spines"] for a in spines.values()), 266)
        for s in spines.values():
            estimates = s["mean_Mohm"]
            self.assertLessEqual(estimates["lower"], estimates["actual"])
            self.assertLessEqual(estimates["actual"], estimates["upper"])

    def test_projections_and_masking(self):
        pairs = load("targets")
        for row in pairs["by_projection"].values():
            self.assertAlmostEqual(row["total"], row["proximity"] + row["contact"], places=12)
        self.assertEqual(pairs["mapping"]["same_broad"], 148)
        d = load("partners")
        for field in ("senders", "contacts", "pairs", "same_id_rows"):
            self.assertEqual(d["all"][field], d["listed"][field] + d["others"][field])
        self.assertEqual(d["matched_distance_um"]["n"], d["all"]["pairs"])
        self.assertEqual(d["all"]["leaked"]["baseline_lower"], d["has_same_root"]["senders"])
        self.assertEqual(d["all"]["matched"]["baseline_higher"], 152)
        self.assertEqual(d["all"]["nearest"]["baseline_higher"], 94)
        curve = load("sampling")["8"]
        self.assertEqual(curve["senders"], d["min8"]["senders"])
        self.assertAlmostEqual(curve["recipients"]["median"]["all"], d["min8"]["selected"]["median"])
        scans = load("movies")
        for key, row in load("across").items():
            self.assertEqual(row["nuclei"], scans[key]["n"])
            self.assertLessEqual(row["complete"], row["senders"])
            for field in ("all_movies", "centered"):
                for group in ("within", "across"):
                    for score in row[field][group].values():
                        self.assertLessEqual(score["higher"] + score["lower"], row["complete"])

    def test_fly_inputs_are_never_counted_as_predictions(self):
        example = load("replay")
        self.assertEqual(example["cells"] - example["source_cells"], 127379)
        for case in example["sets"]:
            self.assertEqual(case["exact_trials"], example["trials"])
            self.assertEqual(case["spikes"] - case["forced"], case["computed"])
        self.assertEqual(sum(case["computed"] for case in example["sets"]), 1292871)
        for stop in load("restart")["splits"]:
            intact, = (x for x in stop["cases"] if x["omitted"] == 0)
            self.assertEqual(intact["changed_trials"], 0)
            self.assertEqual(intact["network_before"], intact["network_both"])
            self.assertEqual(intact["network_after"], intact["network_both"])

    def test_fish_and_choice_samples(self):
        d = load("future")
        self.assertEqual(d["n_fit"], 203)
        self.assertEqual(sum(g["n"] for g in d["test"].values()), 342)
        for g in d["test"].values():
            self.assertEqual(g["n"], sum(g["arms"]))
            self.assertEqual(len(g["mae_ms"]), len(d["prediction"]))
        bouts = load("bouts")
        self.assertEqual(sum(v[0] for v in bouts["counts"]), 141959)
        self.assertLess(bouts["trials"][0][-1], bouts["trials"][1][0])
        choice = load("choices")
        self.assertEqual(choice["third"]["testing"]["mice"], 96)
        self.assertEqual(choice["matched"]["testing"]["mice"], choice["later"]["testing"]["mice"])


if __name__ == "__main__":
    unittest.main()
