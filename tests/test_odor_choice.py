"""Network-free checks for the public calculation and its bilingual presentation."""
import json
import runpy
import unittest
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = runpy.run_path(str(ROOT / 'assets/examples/odor_choice.py'))
FIGURE = runpy.run_path(str(ROOT / 'content/choice_figure.py'))


class ChoiceAnalysisTests(unittest.TestCase):
    def test_pooled_choices_and_equal_animals_answer_different_questions(self):
        result = EXAMPLE['summarize'](['C', 'AAA'])
        self.assertEqual(result, dict(co2=1, choices=4, pooled=.25, per_larva=.5, fewest=1, most=3))
        for bad in ([], ['C', ''], ['CA', 'B']):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                EXAMPLE['summarize'](bad)

    def test_unknown_workbooks_rejected_before_parsing(self):
        with self.assertRaisesRegex(ValueError, 'original PMC'):
            EXAMPLE['analyze'](b'a different workbook')

    def test_peers_exclude_target_and_each_target_gets_equal_weight(self):
        now = [0, 0.25, 1]
        day = [0.5, 0.75, 0]
        mse = EXAMPLE['forecasts'](now, day)
        # Hand enumerated off-diagonal predictions and their row means.
        peers = [(0.25, 1), (0, 1), (0, 0.25)]
        self.assertAlmostEqual(mse['other'], mean((x-y)**2 for row,y in zip(peers, day) for x in row))
        self.assertAlmostEqual(mse['other'] - mse['peer_mean'], mean((a-b)**2/4 for a,b in peers))
        for percent in range(0, 101, 5):
            w = percent / 100
            direct = mean((w*x + (1-w)*mean(row) - y)**2 for x,row,y in zip(now, peers, day))
            interpolated = ((1-w)*mse['peer_mean'] + w*mse['own']
                            - 2*w*(1-w)*(mse['peer_mean'] + mse['own'] - 2*mse['half']))
            self.assertAlmostEqual(direct, interpolated)
        for invalid in [([0], [0]), ([0, 1], [0])]:
            with self.assertRaises(ValueError):
                EXAMPLE['forecasts'](*invalid)

    def test_single_deletion_rebuilds_peer_means_and_preserves_pairing(self):
        result = EXAMPLE['sensitivity']([0, 1, 0], [0, 1, 0])
        self.assertEqual(result, dict(half_minus_mean_min=-0.75, half_minus_mean_max=0))

    def test_full_mean_baseline_and_common_shift(self):
        now, day = [0.3, 0.7, 0.2, 0.4], [0.3, 0.5, 0.1, 0.3]
        stats = EXAMPLE['forecasts'](now, day)
        same_prediction = FIGURE['common_error'](dict(larvae=len(now), mse=stats))
        self.assertAlmostEqual(same_prediction, mean((mean(now)-y)**2 for y in day))
        blended = [(x+mean(now[:i]+now[i+1:]))/2 for i,x in enumerate(now)]
        for shift in (-0.1, 0, 0.2):
            self.assertAlmostEqual(mean((p+shift-y)**2 - (mean(now)+shift-y)**2
                                        for p,y in zip(blended, day)),
                                   stats['half'] - same_prediction)
        for group, expected in [(FIGURE['TWICE'], 0.03080907217192281),
                                (FIGURE['FIVE'], 0.012930943357676397)]:
            self.assertAlmostEqual(FIGURE['common_error'](group), expected)

    def test_table_2_counts_and_forecast_sensitivity(self):
        groups = json.loads((ROOT/'content/odor_choice.json').read_text())
        for name, n, k, total in [('Paired x2', 42, 201, 749),
                                  ('Paired x2, only test next day', 22, 213, 496),
                                  ('Paired x5', 29, 404, 865)]:
            group = groups[name]
            self.assertEqual(n, group['larvae'])
            self.assertEqual((k, total), (group['next_day']['co2'], group['next_day']['choices']))
            self.assertAlmostEqual(group['next_day']['pooled'], k/total)
            if n == 22:
                self.assertNotIn('mse', group)
                continue
            self.assertLess(group['mse']['own'], group['mse']['other'])
            self.assertLess(group['mse']['peer_mean'], group['mse']['own'])
            lower_bound = (group['immediate']['per_larva'] - group['next_day']['per_larva'])**2
            self.assertAlmostEqual(group['squared_mean_shift'], lower_bound)
            self.assertLessEqual(lower_bound, min(group['mse'].values()))
        self.assertGreater(groups['Paired x2']['omit_one']['half_minus_mean_min'], 0)
        self.assertLess(groups['Paired x5']['omit_one']['half_minus_mean_max'], 0)

    def test_static_comparison_available_in_both_languages(self):
        for lang in ['ja', 'en']:
            table = FIGURE['choice_counts'](lang)
            for value in ['201/749', '213/496', '26.8%', '42.9%', '25.7%', '36.0%']:
                self.assertIn(value, table)
            errors = FIGURE['choice_errors'](lang)
            plot = FIGURE['choice_plot'](lang)
            for group in (FIGURE['TWICE'], FIGURE['FIVE']):
                self.assertIn(f"{FIGURE['common_error'](group):.5f}", errors)
                for value in group['mse'].values():
                    self.assertIn(f'{value:.5f}', errors)
                self.assertIn(f'{group["mse"]["half"]:.5f}', plot)
            self.assertIn('id="choice-controls" hidden', plot)
            self.assertIn('for="choice-slider"', plot)
