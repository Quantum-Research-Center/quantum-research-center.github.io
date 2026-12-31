"""The sitemap lists exactly the site's public pages, however they are nested."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from components import COMPONENTS
from site_pages import public_pages

LOC = './/{http://www.sitemaps.org/schemas/sitemap/0.9}loc'


class SitePagesTests(unittest.TestCase):
    def test_only_public_pages_are_listed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'content').mkdir()
            (root / 'content/private.html').write_text('<html><title>Private</title></html>')
            outputs = {
                'index.html': '<html><title>Home</title></html>',
                'tools/index.html': '<html><title>Tools</title></html>',
                'hidden.html': '<html><meta name="robots" content="noindex"><title>Hidden</title></html>',
                'old.html': '<html><meta http-equiv="refresh" content="0;url=index.html"></html>',
                'fragment.html': '<section>Not a page</section>',
            }
            self.assertEqual(public_pages(root, outputs), ['index.html', 'tools/index.html'])

    def test_new_nested_pages_are_discovered_and_removed_managed_pages_excluded(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'new-section/deep').mkdir(parents=True)
            page = root / 'new-section/deep/index.html'
            page.write_text('<html><title>New public page</title></html>')
            (root / 'scripts').mkdir()
            (root / 'scripts/.generated-manifest.json').write_text(json.dumps({'withdrawn.html': 'old-hash'}))
            (root / 'withdrawn.html').write_text('<html><title>Withdrawn</title></html>')
            self.assertEqual(public_pages(root, {}), ['new-section/deep/index.html'])
            page.unlink()
            self.assertEqual(public_pages(root, {}), [])

    def test_the_sitemaps_list_this_sites_pages_and_index_the_parts(self):
        site = json.loads((ROOT / 'content/site.json').read_text())['url']
        listed = {node.text for node in ET.parse(ROOT / 'sitemap-site.xml').findall(LOC)}
        self.assertEqual(listed, {f'{site}/', f'{site}/companies/', f'{site}/conferences/'})
        index = {node.text for node in ET.parse(ROOT / 'sitemap.xml').findall(LOC)}
        self.assertEqual(index, {f'{site}/sitemap-site.xml'} | {f'{site}/{c["mount"]}/sitemap.xml' for c in COMPONENTS.values()})


if __name__ == '__main__':
    unittest.main()
