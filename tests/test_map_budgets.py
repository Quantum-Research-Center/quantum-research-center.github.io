"""Budgets that keep the quantum map fast as it grows.

The map gains places every day, so its cost is checked against fixed limits rather than watched by eye:
what a reader downloads before the map appears, the size of each file fetched later, and the time to draw a
frame, both for the map as built and for a synthetic map of 20,000 places, many times today's size. The limits
sit well above the present figures (noted beside each); a failure means a file should be split or the drawing
made cheaper before the map grows further, not that the limit should be raised without a reason in LOG.md.
"""
import gzip
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Loaded under its own name: other tests import scripts/build.py as `build`.
_spec = importlib.util.spec_from_file_location('quantum_map_build', ROOT / 'quantum-map/build.py')
qmap = sys.modules.get('quantum_map_build') or importlib.util.module_from_spec(_spec)
if 'quantum_map_build' not in sys.modules:
    sys.modules['quantum_map_build'] = qmap
    _spec.loader.exec_module(qmap)

KB = 1024
START_GZ = 250 * KB         # everything the landing page loads before the map shows (2026-12-24: 133 KB)
DATA_FILE_GZ = 200 * KB     # any one data file fetched later, such as a field's cards (largest: 98 KB)
# search/<field>.json together hold every place's names and positions, so search can match accents, aliases and
# former ids at once; all are fetched when a reader first searches or selects. Each file is under DATA_FILE_GZ;
# together they are 40 KB today and about 280 KB at 20,000 places. Past this, search needs a different index
# (by the first letters of names, which gives up matching inside a word).
SEARCH_GZ = 320 * KB
SYNTHETIC_PLACES = 20000
SYNTHETIC_PAGE_GZ = 250 * KB  # the page of the 20,000-place map (104 KB)
FRAME_P95_MS = 12           # 95th percentile of the time to draw a frame while zooming (about 3 ms)
FRAME_MAX_MS = 50           # the slowest frame of a zoom (about 6 ms)
ZOOMS = ['32768,32768,2:33500,32000,6', '32768,32768,2:44002,13310,5']   # into the centre, and across to a field

# What the landing page loads at start, besides the page itself; tiles are small and few at the first view.
START_FILES = ['quantum-map/map.js', 'styles.css', 'quantum-map/map.css', 'navigation.js', 'assets/theme.js',
               'diagrams.js', 'fonts/cormorant-garamond-600.woff2']


def gz(path):
    return len(gzip.compress(Path(path).read_bytes(), 9))


def has_browser():
    return shutil.which('node') and shutil.which(os.environ.get('CHROME', 'google-chrome'))


def bench(root, zoom):
    run = subprocess.run(['node', 'tests/js/quantum_map_browser.js', '--root', str(root), '--size', '1400x900',
                          '--bench', zoom], cwd=ROOT, capture_output=True, text=True, timeout=300)
    if run.returncode:
        raise AssertionError(run.stdout + run.stderr)
    return json.loads(run.stdout.strip().splitlines()[-1])


class BuiltMapBudgets(unittest.TestCase):
    def setUp(self):
        if not (ROOT / 'index.html').is_file() or 'map-data' not in (ROOT / 'index.html').read_text():
            self.skipTest('run python3 scripts/build_all.py first')

    def test_what_the_landing_page_loads_first(self):
        sizes = {f: gz(ROOT / f) for f in ['index.html'] + START_FILES if (ROOT / f).is_file()}
        total = sum(sizes.values())
        self.assertLessEqual(total, START_GZ, f'the map loads {total // KB} KB (gzip) before it shows: '
                             + ', '.join(f'{f} {s // KB} KB' for f, s in sorted(sizes.items(), key=lambda x: -x[1])))

    def test_each_file_fetched_later(self):
        files = sorted(list((ROOT / 'quantum-map').glob('*.json')) + list((ROOT / 'quantum-map/cards').glob('*.json'))
                       + list((ROOT / 'quantum-map/search').glob('*.json')))
        self.assertTrue(files)
        for f in files:
            with self.subTest(file=f.relative_to(ROOT).as_posix()):
                self.assertLessEqual(gz(f), DATA_FILE_GZ, f'{f.name} is {gz(f) // KB} KB (gzip); split it')
        search = sum(gz(f) for f in (ROOT / 'quantum-map/search').glob('*.json'))
        self.assertLessEqual(search, SEARCH_GZ, f'the first search loads {search // KB} KB (gzip)')

    @unittest.skipUnless(has_browser(), 'needs Node and Chrome')
    def test_frames_while_zooming(self):
        for zoom in ZOOMS:
            with self.subTest(zoom=zoom):
                r = bench(ROOT, zoom)
                self.assertLessEqual(r['p95DrawMs'], FRAME_P95_MS, r)
                self.assertLessEqual(r['maxDrawMs'], FRAME_MAX_MS, r)


class SyntheticMapBudgets(unittest.TestCase):
    """A map of 20,000 places with a busy year of papers and pages on its layers (build.py synthetic)."""
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        qmap.build_synthetic(cls.root, SYNTHETIC_PLACES)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_page_size(self):
        page = self.root / 'quantum-map/index.html'
        data = re.search(r'<script id="map-data" type="application/json">(.*?)</script>', page.read_text(), re.S)
        self.assertTrue(data)
        self.assertLessEqual(gz(page), SYNTHETIC_PAGE_GZ, f'the page of a {SYNTHETIC_PLACES}-place map is {gz(page) // KB} KB (gzip)')

    def test_each_data_file(self):
        for f in sorted((self.root / 'quantum-map').glob('**/*.json')):
            if 'tiles' in f.parts:
                continue
            with self.subTest(file=f.relative_to(self.root).as_posix()):
                self.assertLessEqual(gz(f), DATA_FILE_GZ, f'{f.name} is {gz(f) // KB} KB (gzip) at {SYNTHETIC_PLACES} places')
        search = sum(gz(f) for f in (self.root / 'quantum-map/search').glob('*.json'))
        self.assertLessEqual(search, SEARCH_GZ, f'the first search loads {search // KB} KB (gzip) at {SYNTHETIC_PLACES} places')

    @unittest.skipUnless(has_browser(), 'needs Node and Chrome')
    def test_frames_while_zooming(self):
        for zoom in ZOOMS:
            with self.subTest(zoom=zoom):
                r = bench(self.root, zoom)
                self.assertLessEqual(r['p95DrawMs'], FRAME_P95_MS, r)
                self.assertLessEqual(r['maxDrawMs'], FRAME_MAX_MS, r)


if __name__ == '__main__':
    unittest.main()
