"""Every generated reading surface uses the same primary navigation, even without JS."""
from html.parser import HTMLParser
from pathlib import Path
import posixpath
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
sys.path.insert(0, str(ROOT / 'scripts'))
from site_navigation import site_navigation
import components

SERVED = set(components.pages())  # pages of the component repositories, served beside the site


def resolves(path):
    """A link target is a file of the site or a page a component repository serves."""
    rel = posixpath.normpath(path)
    return (ROOT / rel).is_file() or rel.removeprefix('_site/') in SERVED  # the published copy in _site/ included


class PrimaryNavigation(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.navs = []
        self.current = None
        self.link = None
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'nav' and attrs.get('aria-label') == 'Site navigation':
            self.current = {'attrs': attrs, 'links': []}
            self.navs.append(self.current)
        elif self.current is not None and tag == 'a':
            self.link = {**attrs, 'text': ''}
            self.current['links'].append(self.link)

    def handle_endtag(self, tag):
        if tag == 'a': self.link = None
        if tag == 'nav': self.current = None

    def handle_data(self, text):
        if self.link is not None: self.link['text'] += text


class NavigationTests(unittest.TestCase):
    def test_nested_pages_highlight_the_section_and_resolve_links(self):
        for source, active in [('index.html', None), ('news/articles/example/index.html', 'News'),
                               ('education/computing/01-example.html', 'Courses'),
                               ('research/students/index.html', 'Research'),
                               ('software/tools/single-qubit.html', 'Tools'),
                               ('software/games/quantum-2028.html', 'Tools'),
                               ('map/places/quantum-teleportation.html', 'Map')]:
            with self.subTest(source=source):
                nav = PrimaryNavigation(site_navigation(source)).navs[0]
                self.assertEqual([a['text'] for a in nav['links']], ['Map', 'Courses', 'News', 'Research', 'Tools'])
                self.assertEqual([a['text'] for a in nav['links'] if 'aria-current' in a], [active] if active else [])  # the landing page is in no section
                for a in nav['links']:
                    self.assertTrue(resolves(posixpath.join(posixpath.dirname(source), a['href'].split('#')[0])), a['href'])

    def test_all_published_primary_menus_use_the_shared_component(self):
        checked = 0
        for path in ROOT.rglob('*.html'):
            if {'.git', '_video', 'content', 'source', 'vendor', 'templates', 'tests'} & set(path.relative_to(ROOT).parts) or any(p.startswith('.') for p in path.relative_to(ROOT).parts):
                continue
            for nav in PrimaryNavigation(path.read_text()).navs:
                checked += 1
                with self.subTest(page=str(path.relative_to(ROOT))):
                    self.assertIn('primary-nav', nav['attrs'].get('class', '').split())
                    self.assertEqual([a['text'] for a in nav['links'][:5]], ['Map', 'Courses', 'News', 'Research', 'Tools'])
                    for a in nav['links'][:5]:
                        self.assertNotIn('icon-nav', a.get('class', ''))
                        href = a['href'].split('#')[0]
                        # A link from the site's root (the not-found page, served at any address) starts there.
                        target = href.lstrip('/') if href.startswith('/') else posixpath.join(path.parent.relative_to(ROOT).as_posix(), href)
                        self.assertTrue(resolves(target), a['href'])
        self.assertGreaterEqual(checked, 4)  # the site's own pages; each component repository checks its own

    def test_every_page_opens_with_the_one_site_bar(self):
        # One bar, styled once (header.site-bar in styles.css), with the only logo on the page; slide decks
        # included. Redirects have no body.
        checked = 0
        for path in ROOT.rglob('*.html'):
            rel = path.relative_to(ROOT)
            if {'.git', '_site', '_video', 'content', 'source', 'vendor', 'templates', 'tests', 'node_modules'} & set(rel.parts) or any(p.startswith('.') for p in rel.parts):
                continue
            text = path.read_text(errors='ignore')
            if 'Site navigation' not in text:
                continue
            checked += 1
            with self.subTest(page=rel.as_posix()):
                self.assertRegex(text, r'<body[^>]*><a class="skip-link"[^>]*>[^<]*</a>\s*<header class="site-bar[ "]')
                self.assertEqual(text.count('class="site-logo'), 1)
        self.assertGreaterEqual(checked, 4)  # the site's own pages; each component repository checks its own


if __name__ == '__main__': unittest.main()
