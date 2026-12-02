import json
from pathlib import Path
import runpy
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
METRICS = runpy.run_path(str(ROOT / 'scripts/participation_metrics.py'))
EFFECT = runpy.run_path(str(ROOT / 'content/participation_effect.py'))
PLAN = runpy.run_path(str(ROOT / 'content/research_plan.py'))
CATALOG = json.loads((ROOT / 'participation/catalog.json').read_text(encoding='utf-8'))
OWNER, GUEST = 52214705, 51505222


def unit(project, seed, actor, origin=None):
    return {'version': 'v1', 'project': project, 'seed': seed, 'state': 'accepted', 'actor': actor,
            'origin': origin, 'backend': 'cpu', 'accepted_at': 1_800_000_000 + seed}


def note(project, actor, state='pending', origin=None):
    return {'project': project, 'actor': actor, 'state': state, 'origin': origin, 'created_at': 1_800_000_000}


def ledger(units, notes, open_units=0):
    state = {'units': {f'v1/{u["project"]}/{i}': u for i, u in enumerate(units)},
             'notes': {f'n{i}': n for i, n in enumerate(notes)}}
    status = {'version': 'v1', 'updated_at': 1_800_086_400, 'projects': [
        {'id': card['id'], 'retired': bool(card.get('retired')), 'total': 4, 'open': open_units} for card in CATALOG['projects']]}
    return state, status


class ParticipationMetricsTests(unittest.TestCase):
    def test_every_task_states_valid_research_plan_ids(self):
        valid = {f'R{i:02}' for i in range(1, 13)} | {item['id'] for item in PLAN['ITEMS'] if item['id'].startswith('M')}
        self.assertEqual(set(EFFECT['LINKS']), {card['id'] for card in CATALOG['projects']})
        for project, link in EFFECT['LINKS'].items():
            self.assertTrue(link['plan'], project)
            self.assertLessEqual(set(link['plan']), valid, project)
            self.assertTrue(all(text.strip() for text in link['practice']), project)

    def test_volume_is_separated_from_effect(self):
        state, status = ledger(
            [unit('theory', 0, None, 'migration'), unit('theory', 1, OWNER), unit('openri', 2, OWNER)],
            [note('theory', OWNER), note('theory', GUEST, 'adopted'), note('openri', GUEST, 'published')])
        summary = METRICS['summarize'](state, status)
        totals = summary['totals']
        self.assertEqual(totals['accepted'], 3)
        self.assertEqual(totals['new_information_units'], 0)  # the verifier recomputes every current unit
        self.assertEqual((totals['contributors'], totals['external_contributors']), (2, 1))
        self.assertEqual((totals['external_units'], totals['external_notes']), (0, 2))
        self.assertEqual(totals['decided_notes'], 2)
        self.assertAlmostEqual(totals['review_rate'], 0.667)
        self.assertEqual(totals['published_notes'], 1)
        self.assertEqual(totals['oldest_pending_days'], 1.0)
        theory = next(p for p in summary['projects'] if p['id'] == 'theory')
        self.assertEqual(theory['accepted_by'], {'migration': 1, 'maintainer': 1})
        self.assertEqual(theory['plan'], list(EFFECT['LINKS']['theory']['plan']))
        flags = {f['id'] for f in summary['flags']}
        self.assertIn('intake_exhausted', flags)
        self.assertIn('no_new_information', flags)
        self.assertNotIn('review_backlog', flags)
        self.assertNotIn('no_site_effect', flags)

    def test_flags_and_report_for_an_unreviewed_single_contributor_ledger(self):
        state, status = ledger([unit('unsolved', s, OWNER) for s in range(10)], [note('unsolved', OWNER)], open_units=2)
        summary = METRICS['summarize'](state, status)
        flags = [f['id'] for f in summary['flags']]
        self.assertEqual(flags, ['review_backlog', 'no_new_information', 'single_contributor', 'no_site_effect'])
        report = METRICS['render_markdown'](summary, 'test')
        self.assertIn('| 検算済みの計算 | 10 |', report)
        self.assertIn('`single_contributor`', report)
        for card in CATALOG['projects']:
            if card.get('retired'):
                self.assertIn(card['id'] + '（受付終了）', report)

    def test_accepted_challenge_steps_count_as_new_information(self):
        state, status = ledger([unit('theory', 0, OWNER)], [])
        state['challenges'] = {'leanneuro-parity-8': {'steps': [{'actor': GUEST}, {'actor': OWNER}], 'classes': {}}}
        totals = METRICS['summarize'](state, status)['totals']
        self.assertEqual((totals['challenge_steps'], totals['challenge_contributors'], totals['external_challenge_steps']), (2, 2, 1))
        self.assertEqual((totals['contributors'], totals['external_contributors']), (2, 1))
        self.assertNotIn('no_new_information', [f['id'] for f in METRICS['summarize'](state, status)['flags']])

    def test_ledger_folder_and_json_output(self):
        state, status = ledger([unit('theory', 0, GUEST)], [])
        with tempfile.TemporaryDirectory() as folder:
            for name, value in (('state.json', state), ('status.json', status)):
                Path(folder, name).write_text(json.dumps(value), encoding='utf-8')
            loaded_state, loaded_status, source = METRICS['load_ledger'](directory=folder)
        self.assertEqual((loaded_state, loaded_status, source), (state, status, folder))
        summary = METRICS['summarize'](loaded_state, loaded_status)
        self.assertEqual(summary['totals']['external_units'], 1)
        self.assertEqual(summary['contributors']['units'], {str(GUEST): 1})


if __name__ == '__main__':
    unittest.main()
