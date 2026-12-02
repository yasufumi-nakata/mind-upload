from pathlib import Path
import runpy
import unittest

ROOT = Path(__file__).resolve().parents[1]
FORMAL = runpy.run_path(str(ROOT / 'content/formal_program.py'))
PAGES = runpy.run_path(str(ROOT / 'content/site_content.py'))['PAGES']


class FormalProgramTests(unittest.TestCase):
    def test_items_are_numbered_once_and_belong_to_a_pillar(self):
        ids = [item[0] for item in FORMAL['ITEMS']]
        names = [item[2] for item in FORMAL['ITEMS']]
        self.assertEqual(ids, [f'T{i}' for i in range(1, 18)])
        self.assertEqual(len(set(names)), 17)
        self.assertTrue(all(item[1] in FORMAL['PILLARS'] for item in FORMAL['ITEMS']))
        self.assertTrue(all(item[3].strip() and item[4].strip() for item in FORMAL['ITEMS']))
        self.assertLessEqual(set(FORMAL['THEOREM_IDS']), set(names))

    def test_theory_page_publishes_the_program_in_both_languages(self):
        sections = {s['id']: s for s in PAGES['projects/theory/index']['sections']}
        program = sections['formal-program']
        for lang in ('ja', 'en'):
            self.assertIn(FORMAL['PROGRAM'], program['body'][lang])
            self.assertIn(FORMAL['PROGRAM_V2'], program['body'][lang])
            for item_id, *_ in FORMAL['ITEMS']:
                self.assertIn(f'id="formal-{item_id.lower()}"', program['body'][lang])


if __name__ == '__main__':
    unittest.main()
