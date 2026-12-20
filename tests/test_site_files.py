"""Only the public checkout should contribute to page and citation coverage."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from check_site import site_html_files


class SiteFileTests(unittest.TestCase):
    def test_nested_pages_included_and_other_worktrees_excluded(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            public = {'404.html', 'ja/projects/example/index.html', 'ja/science.html', 'legacy.html'}
            private = {'.claude/worktrees/another/index.html', '.mindupload/local.html', '.git/data.html'}
            for name in public | private | {'assets/research.js'}:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.touch()
            self.assertEqual({p.relative_to(root).as_posix() for p in site_html_files(root)}, public)
