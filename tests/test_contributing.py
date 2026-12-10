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
# GitHub Pages runs Jekyll without a _config.yml. Its optional-front-matter plugin renders every
# other Markdown file through Liquid (SECURITY.md becomes SECURITY.html) but skips these names,
# which are served only as raw files. The readme-index plugin still renders a README as the
# index of a folder that has no index page (participation/README.md becomes participation/).
UNRENDERED_STEMS = {'README', 'LICENSE', 'LICENCE', 'COPYING', 'CODE_OF_CONDUCT', 'CONTRIBUTING',
                    'ISSUE_TEMPLATE', 'PULL_REQUEST_TEMPLATE'}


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
    """Markdown files that the GitHub Pages Jekyll build reads from the repository."""
    for path in ROOT.rglob('*.md'):
        parts = path.relative_to(ROOT).parts
        if not any(part.startswith(('.', '_')) or part in SKIPPED_DIRS for part in parts):
            yield path


def liquid_markdown():
    """Published Markdown files that Jekyll renders through Liquid."""
    for path in published_markdown():
        stem = path.stem.upper()
        folder_index = stem == 'README' and not any(
            (path.parent / name).exists() for name in ('index.html', 'index.md'))
        if stem not in UNRENDERED_STEMS or folder_index:
            yield path


def ci_commands():
    """Return every command in ci.yml, including those in multi-line `run: |` blocks."""
    commands, block_indent = [], None
    for line in read('.github/workflows/ci.yml').splitlines():
        indent = len(line) - len(line.lstrip())
        if block_indent is not None:
            if not line.strip():
                continue
            if indent > block_indent:
                commands.append(line.strip())
                continue
            block_indent = None
        match = re.match(r'^\s*(?:-\s+)?run:\s*(.*)$', line)
        if match:
            value = match.group(1).strip()
            if value in ('|', '>', '|-', '>-', '|+', '>+'):
                block_indent = indent
            elif value:
                commands.append(value)
    return [command for command in commands if not command.startswith('#')]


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
        # Keep Liquid tags out of every published Markdown file, rendered or not.
        for path in published_markdown():
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotIn('{%', path.read_text(encoding='utf-8'))
        # Liquid would replace output tags in the rendered files. The root README.md documents
        # {{FIGURE_ID}} placeholders, but Jekyll does not render it because index.html exists.
        rendered = list(liquid_markdown())
        self.assertIn(ROOT / 'SECURITY.md', rendered)
        self.assertIn(ROOT / 'participation/README.md', rendered)
        self.assertNotIn(ROOT / 'README.md', rendered)
        for path in rendered:
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotIn('{{', path.read_text(encoding='utf-8'))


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
                self.assertFalse(title.group(1).strip().lower().startswith('[mindupload]'))
        # The participation page opens issues/new with a prefilled title and body.
        self.assertRegex(read('.github/ISSUE_TEMPLATE/config.yml'), r'(?m)^blank_issues_enabled: true$')

    def test_guide_links_every_form_in_both_languages(self):
        expected = {form.name for form in self.forms()}
        for language, half in zip(('en', 'ja'), halves(read('CONTRIBUTING.md'))):
            with self.subTest(language=language):
                linked = set(re.findall(r'issues/new\?template=([\w.-]+)', half))
                self.assertEqual(linked, expected)


if __name__ == '__main__':
    unittest.main()
