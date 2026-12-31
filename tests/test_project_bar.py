"""The site's bar on the research projects' own pages (scripts/project_bar.py)."""
from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import project_bar


class Stylesheet(unittest.TestCase):
    css = project_bar.stylesheet(ROOT)

    def test_it_defines_nothing_on_the_projects_own_page(self):
        # A project has variables of the same names, so none may be set on the root element.
        for selector, body in project_bar.rules(self.css):
            if re.search(r'(^|;)\s*--(ink|paper|line|muted|blue)\s*:', body) and not selector.startswith('@'):
                self.assertIn(project_bar.SCOPE, selector)

    def test_every_colour_it_uses_is_defined(self):
        defined = set(re.findall(r'(--[\w-]+)\s*:', self.css))
        used = set(re.findall(r'var\((--[\w-]+)\)', self.css))
        self.assertEqual(used - defined, set())

    def test_every_rule_is_for_the_bar_or_what_comes_with_it(self):
        self.assertIn('header.site-bar nav.primary-nav', self.css)
        self.assertIn('[data-theme=dark] .icon-moon{display:none}', self.css)  # the appearance button shows one icon, not both
        for word in ('.landing', '.paper-card', '.course-card', '.sidebar{', '.chapter', 'input[type=search]'):
            self.assertNotIn(word, self.css)


class Script(unittest.TestCase):
    def test_the_bar_leads_to_every_section_and_marks_research(self):
        from site_navigation import FRONTS
        import site_shell, json
        outputs = {}
        site_shell.render_site(ROOT, outputs, json.loads((ROOT / 'content/site.json').read_text()),
                               __import__('site_logo').site_logo, lambda *a: '', lambda d: '')
        text = outputs['assets/project-bar.js'].replace('\\"', '"')
        for front in FRONTS.values():
            self.assertIn('{root}' + front, text)
        self.assertRegex(text, r'data-section="research" aria-current="location"')
        self.assertNotIn('"{{BAR}}"', text)
        self.assertNotIn('siteRoot', text)  # the site's root is one level above the file


class Pages(unittest.TestCase):
    def test_every_page_but_a_redirect_gets_the_bar_once(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            (folder / 'index.html').write_text('<html><head><style>@media(prefers-color-scheme:dark){}</style></head><body></body></html>')
            (folder / 'old.html').write_text('<html><head><meta http-equiv="refresh" content="0;url=index.html"></head></html>')
            self.assertEqual(project_bar.add_to(folder, 'A & B'), 1)
            self.assertEqual(project_bar.add_to(folder, 'A & B'), 0)
            page = (folder / 'index.html').read_text()
            self.assertIn('data-project="A &amp; B"', page)
            self.assertNotIn('data-light', page)

    def test_a_project_without_a_dark_appearance_stays_light(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / 'index.html').write_text('<html><head></head><body></body></html>')
            project_bar.add_to(folder, 'Agents')
            self.assertIn('data-light', (Path(folder) / 'index.html').read_text())


if __name__ == '__main__':
    unittest.main()
