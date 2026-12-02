"""Keep the contribution guide, policies and issue forms consistent with the repository."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORMS = ROOT / '.github/ISSUE_TEMPLATE'
BILINGUAL = ('CONTRIBUTING.md', 'SECURITY.md', 'CODE_OF_CONDUCT.md')
DOCUMENTS = ('README.md', 'AGENTS.md', '.github/pull_request_template.md', *BILINGUAL)
FENCE = re.compile(r'```.*?```', re.S)
SPAN = re.compile(r'`([^`\n]+)`')
LINK = re.compile(r'\]\(([^)\s]+)\)')
PATHLIKE = re.compile(r'^[\w.*-]+(?:/[\w.*-]*)*$')
SUFFIXES = {'.bib', '.cff', '.js', '.json', '.md', '.mjs', '.py', '.pyz', '.sha256', '.toml', '.xml', '.yml'}
SKIPPED_DIRS = {'node_modules', 'vendor'}


def read(path):
    return (ROOT / path).read_text(encoding='utf-8')


def halves(text):
    """Split a bilingual document at its English and Japanese anchors."""
    en, ja = text.index('<a id="en"></a>'), text.index('<a id="ja"></a>')
    return text[en:ja], text[ja:]


def spans(text):
    return set(SPAN.findall(FENCE.sub('', text)))


def local_links(text):
    return {target.split('#')[0] for target in LINK.findall(text)
            if '://' not in target and not target.startswith(('#', 'mailto:'))}


def named_paths(text):
    """Return words in links, code spans and code blocks that name repository files."""
    words = set(local_links(text))
    for block in FENCE.findall(text):
        words.update(block.split())
    for span in spans(text):
        words.update(span.split())
    return {word for word in words
            if '://' not in word and not word.startswith(('-', '#', '['))
            and PATHLIKE.match(word) and ('/' in word or Path(word).suffix in SUFFIXES)}


def published_markdown():
    """Markdown files that the GitHub Pages Jekyll build reads from the repository root."""
    for path in ROOT.rglob('*.md'):
        parts = path.relative_to(ROOT).parts
        if not any(part.startswith(('.', '_')) or part in SKIPPED_DIRS for part in parts):
            yield path


def ci_commands():
    workflow = read('.github/workflows/ci.yml')
    return [line.strip() for line in re.findall(r'^\s*run:\s*(.+)$', workflow, re.M)]


class ContributionDocumentTests(unittest.TestCase):
    def test_named_files_exist(self):
        files = list(DOCUMENTS) + [str(form.relative_to(ROOT)) for form in FORMS.glob('*.yml')]
        for document in files:
            for name in named_paths(read(document)):
                with self.subTest(document=document, path=name):
                    if '/' in name:
                        self.assertTrue(list(ROOT.glob(name.rstrip('/'))), f'{name} does not exist')
                    else:
                        self.assertTrue(any(ROOT.rglob(name)), f'{name} does not exist')

    def test_english_and_japanese_versions_match(self):
        for document in BILINGUAL:
            text = read(document)
            with self.subTest(document=document):
                self.assertIn('[English](#en) · [日本語](#ja)', text)
                en, ja = halves(text)
                self.assertEqual(spans(en), spans(ja))
                self.assertEqual(local_links(en), local_links(ja))

    def test_guide_lists_the_ci_checks_in_both_languages(self):
        for half in halves(read('CONTRIBUTING.md')):
            commands = ' '.join(FENCE.findall(half)).replace('python3 ', 'python ')
            for command in ci_commands():
                with self.subTest(command=command):
                    self.assertIn(command, commands)

    def test_markdown_is_safe_for_the_jekyll_build(self):
        # GitHub Pages renders Markdown at the repository root with Liquid.
        for path in published_markdown():
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotIn('{%', path.read_text(encoding='utf-8'))
        for document in BILINGUAL:
            with self.subTest(document=document):
                self.assertNotIn('{{', read(document))


class IssueFormTests(unittest.TestCase):
    def forms(self):
        return sorted(path for path in FORMS.glob('*.yml') if path.name != 'config.yml')

    def test_forms_have_the_required_structure(self):
        self.assertTrue(self.forms())
        for form in self.forms():
            text = form.read_text(encoding='utf-8')
            with self.subTest(form=form.name):
                self.assertTrue(text.startswith('name: '))
                self.assertRegex(text, r'(?m)^description: ')
                self.assertRegex(text, r'(?m)^body:$')
                self.assertRegex(text, r'type: (?:input|textarea|dropdown|checkboxes)\b')
                ids = re.findall(r'(?m)^\s+id: (\S+)$', text)
                self.assertEqual(len(ids), len(set(ids)))
                self.assertTrue(all(re.fullmatch(r'[A-Za-z0-9_-]+', value) for value in ids))

    def test_forms_stay_out_of_the_participation_intake(self):
        # The intake workflow processes only issues titled "[mindupload] ...".
        for form in self.forms():
            title = re.search(r'(?m)^title: "(.*)"$', form.read_text(encoding='utf-8'))
            with self.subTest(form=form.name):
                self.assertIsNotNone(title)
                self.assertFalse(title.group(1).startswith('[mindupload]'))
        # The participation page opens issues/new with a prefilled title and body.
        self.assertRegex(read('.github/ISSUE_TEMPLATE/config.yml'), r'(?m)^blank_issues_enabled: true$')

    def test_guide_links_every_form(self):
        guide = read('CONTRIBUTING.md')
        linked = set(re.findall(r'issues/new\?template=([\w.-]+)', guide))
        self.assertEqual(linked, {form.name for form in self.forms()})


if __name__ == '__main__':
    unittest.main()
