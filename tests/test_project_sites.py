"""Which organization repositories the deploy publishes under /<repository>/, and how (no network needed)."""
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import project_sites


def repo(name, **flags):
    return {'name': name, 'private': False, 'archived': False, 'fork': False, 'has_pages': False, **flags}


class PlanTests(unittest.TestCase):
    def test_each_repository_is_copied_or_skipped_for_a_reason(self):
        with tempfile.TemporaryDirectory() as site:
            (Path(site) / 'research').mkdir()
            repos = [repo(project_sites.MAIN), repo('kets'), repo('impossibilities', has_pages=True),
                     repo('research'), repo('old', archived=True), repo('copy', fork=True), repo('Asteroid')]
            copy, skipped = project_sites.plan(repos, site)
        self.assertEqual([r['name'] for r in copy], ['Asteroid', 'kets'])
        self.assertEqual(dict(skipped).keys(), {'impossibilities', 'research', 'old', 'copy'})
        self.assertIn('own GitHub Pages', dict(skipped)['impossibilities'])
        self.assertIn('main site', dict(skipped)['research'])


class ReadmePageTests(unittest.TestCase):
    def test_readme_becomes_an_escaped_page_without_repeating_the_title(self):
        page = project_sites.readme_page('kets', '# kets\n\nStates <and> sums.\n\n## Usage\n\nRun it.',
                                         'https://github.com/Quantum-Research-Center/kets')
        self.assertEqual(page.count('kets</h'), 1)
        self.assertIn('<p>States &lt;and&gt; sums.</p>', page)
        self.assertIn('<h3>Usage</h3>', page)
        self.assertIn('href="https://github.com/Quantum-Research-Center/kets"', page)

    def test_empty_readme_still_gives_a_page(self):
        self.assertIn('no description yet', project_sites.readme_page('unitary', '', 'https://example.org'))


if __name__ == '__main__':
    unittest.main()
