import importlib.util
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('quantum_map_build', ROOT / 'quantum-map/build.py')
qmap = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qmap)


def world():
    """One continent with two subfields of eight topics each, nothing placed."""
    continent = {'id': 'land', 'name': 'Land', 'kind': 'continent', 'parent': None, 'minzoom': 0,
                 'pos': [20000, 20000], 'coastline': qmap.coastline((20000, 20000), 9000, 1),
                 'status': 'stub'}
    places = []
    for field in ('alpha', 'beta'):
        places.append({'id': field, 'name': field.title(), 'kind': 'subfield', 'parent': 'land', 'minzoom': 2,
                       'status': 'stub'})
        places += [{'id': f'{field}-{i}', 'name': f'{field.title()} {i}', 'kind': 'topic', 'parent': field,
                    'minzoom': 4, 'status': 'stub'} for i in range(8)]
    return [continent], {'land': places}


def placed():
    m = qmap.Map(*world())
    _, _, failed = qmap.place_new(m)
    assert not failed, failed
    return m


class PlacementTests(unittest.TestCase):
    def test_placement_is_deterministic(self):
        a, b = placed(), placed()
        self.assertEqual({k: p['pos'] for k, p in a.places.items()}, {k: p['pos'] for k, p in b.places.items()})

    def test_placed_world_passes_every_check_and_respects_spacing(self):
        m = placed()
        self.assertEqual(qmap.check(m), [])
        pts = [(pid, p['pos'], p['minzoom']) for pid, p in m.places.items()]
        for i, (a, pa, za) in enumerate(pts):
            for b, pb, zb in pts[i + 1:]:
                self.assertGreaterEqual(qmap.dist(pa, pb), qmap.spacing(max(za, zb)), (a, b))

    def test_adding_places_never_moves_existing_ones_or_strands_them(self):
        m = placed()
        before = {k: list(p['pos']) for k, p in m.places.items()}
        m.files['land'].append({'id': 'gamma', 'name': 'Gamma', 'kind': 'subfield', 'parent': 'land',
                                'minzoom': 2, 'status': 'stub'})
        m.files['land'] += [{'id': f'alpha-new-{i}', 'name': f'New {i}', 'kind': 'topic', 'parent': 'alpha',
                             'minzoom': 4, 'status': 'stub'} for i in range(4)]
        m = qmap.Map(m.world, m.files)
        qmap.place_new(m)
        self.assertEqual({k: m.places[k]['pos'] for k in before}, before)
        self.assertEqual(qmap.check(m, baseline=before), [])

    def test_a_moved_place_fails_unless_its_relocation_is_logged(self):
        m = placed()
        baseline = {k: list(p['pos']) for k, p in m.places.items()}
        m.places['alpha-0']['pos'] = [baseline['alpha-0'][0] + 1, baseline['alpha-0'][1]]
        errors = qmap.check(m, baseline=baseline)
        self.assertTrue(any('alpha-0: moved' in e for e in errors), errors)
        self.assertFalse(any('moved' in e for e in qmap.check(m, baseline=baseline, relocated={'alpha-0'})))

    def test_deleting_a_place_needs_a_former_id(self):
        m = placed()
        baseline = {k: list(p['pos']) for k, p in m.places.items()}
        m.files['land'] = [p for p in m.files['land'] if p['id'] != 'beta-7']
        m = qmap.Map(m.world, m.files)
        self.assertTrue(any('beta-7: deleted' in e for e in qmap.check(m, baseline=baseline)))
        m.places['beta-6']['former_ids'] = ['beta-7']
        self.assertEqual(qmap.check(m, baseline=baseline), [])


class ValidationTests(unittest.TestCase):
    def test_parent_cycle_is_rejected(self):
        m = placed()
        m.places['alpha']['parent'] = 'alpha-0'
        m.refresh()
        self.assertTrue(any('cycle' in e for e in qmap.check(m)))

    def test_prerequisite_cycle_is_rejected(self):
        m = placed()
        m.places['alpha-0']['prereqs'] = ['alpha-1']
        m.places['alpha-1']['prereqs'] = ['alpha-2']
        m.places['alpha-2']['prereqs'] = ['alpha-0']
        self.assertTrue(any('prerequisite cycle' in e for e in qmap.check(m)))

    def test_placeholder_summaries_and_notation_in_names_are_rejected(self):
        m = placed()
        m.places['alpha-0']['summary'] = 'Alpha 0 is included under Alpha in this topic hierarchy.'
        m.places['alpha-1']['name'] = r'\(\ket{0}\)'
        errors = qmap.check(m)
        self.assertTrue(any('placeholder' in e for e in errors))
        self.assertTrue(any('plain text' in e for e in errors))

    def test_status_requires_its_fields(self):
        m = placed()
        m.places['alpha-0']['status'] = 'described'
        self.assertTrue(any('needs a summary and sources' in e for e in qmap.check(m)))

    def test_unplaced_place_fails_the_site_build_check(self):
        continents, files = world()
        m = qmap.Map(continents, files)
        self.assertTrue(any('no position' in e for e in qmap.check(m)))
        self.assertFalse(any('no position' in e for e in qmap.check(m, require_pos=False)))

    def test_dump_round_trips(self):
        m = placed()
        self.assertEqual(json.loads(qmap.dump(m.files['land'])), m.files['land'])


class TileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name)
        cls.m = placed()
        cls.index, cls.top, cls.version = qmap.build_tiles(cls.m, cls.out)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def tile(self, z, x, y):
        return json.loads((self.out / 'tiles' / str(z) / str(x) / f'{y}.json').read_text())

    def test_every_place_is_in_the_tile_under_it_at_every_zoom_from_its_minzoom(self):
        for pid, p in self.m.places.items():
            if p['kind'] == 'continent':
                continue
            for z in range(self.top + 1):
                size = qmap.WORLD / 2 ** z
                x, y = int(p['pos'][0] // size), int(p['pos'][1] // size)
                ids = [r[0] for r in self.tile(z, x, y)['p']] if f'{x}/{y}' in self.index[z] else []
                with self.subTest(place=pid, zoom=z):
                    self.assertEqual(pid in ids, z >= p['minzoom'])

    def test_index_lists_exactly_the_tiles_written(self):
        written = {p.relative_to(self.out / 'tiles').with_suffix('').as_posix()
                   for p in (self.out / 'tiles').rglob('*.json')}
        self.assertEqual(written, {f'{z}/{key}' for z, keys in enumerate(self.index) for key in keys})

    def test_borders_separate_subfields_only_and_appear_once(self):
        segments = qmap.border_segments(self.m)
        self.assertTrue(segments)
        self.assertEqual({s[0] for s in segments}, {1})
        self.assertEqual(len(segments), len({s[2:] for s in segments}))

    def test_tiles_are_rebuilt_from_scratch(self):
        stale = self.out / 'tiles' / '9' / '0' / '0.json'
        stale.parent.mkdir(parents=True, exist_ok=True)
        stale.write_text('{}')
        qmap.build_tiles(self.m, self.out)
        self.assertFalse(stale.exists())


class IndexTests(unittest.TestCase):
    def test_search_index_and_cards_cover_every_place(self):
        m = placed()
        m.places['alpha-1']['prereqs'] = ['alpha-0']
        m.places['alpha-1']['resources'] = [{'href': '/education/index.html', 'label': 'Courses'}]
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            qmap.build_index(m, out)
            search = json.loads((out / 'search.json').read_text())
            cards = json.loads((out / 'cards/land.json').read_text())
        self.assertEqual({r[0] for r in search}, set(m.places))
        self.assertEqual(cards['alpha-0']['lead'], ['alpha-1'])  # the reverse of prerequisites
        self.assertEqual(cards['alpha-1']['res'][0]['href'], '../education/index.html')
        self.assertIn('t', cards['alpha'])  # subfields carry their territory for the selection outline
        self.assertNotIn('t', cards['alpha-0'])
        self.assertEqual(len(cards['alpha']['kids']), 8)

    def test_directory_lists_every_continent_and_subfield(self):
        m = placed()
        text = qmap.directory(m)
        for pid in ('land', 'alpha', 'beta'):
            self.assertIn(f'href="#place={pid}"', text)
        self.assertNotIn('alpha-0', text)


class PageTests(unittest.TestCase):
    def test_built_page_carries_map_data_and_the_homepage_links_to_it(self):
        page = ROOT / 'quantum-map/index.html'
        if not page.is_file():
            self.skipTest('run python3 scripts/build_all.py first')
        text = page.read_text()
        self.assertNotIn('noindex', text)
        self.assertIn('href="quantum-map/index.html"', (ROOT / 'index.html').read_text())
        self.assertIn('noindex', (ROOT / 'map/index.html').read_text())  # the old mind-map is retired (M6 removes it)
        data = json.loads(re.search(r'<script id="map-data" type="application/json">(.*?)</script>', text).group(1))
        self.assertEqual(len(data['continents']), len(qmap.load().world))
        for z, keys in enumerate(data['tiles']):
            for key in keys[:5]:
                self.assertTrue((ROOT / 'quantum-map/tiles' / str(z) / f'{key}.json').is_file())

    @unittest.skipUnless(shutil.which('node') and shutil.which(os.environ.get('CHROME', 'google-chrome')),
                         'needs Node and Chrome')
    def test_map_renders_in_a_browser_without_errors(self):
        if not (ROOT / 'quantum-map/index.html').is_file():
            self.skipTest('run python3 scripts/build_all.py first')
        with tempfile.TemporaryDirectory() as tmp:
            shot = Path(tmp) / 'map.png'
            run = subprocess.run(['node', 'tests/js/quantum_map_browser.js', '--view', '50500,21500,4.6', '--shot',
                                  str(shot)], cwd=ROOT, capture_output=True, text=True, timeout=120)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            stats = json.loads(run.stdout.split(': ', 1)[1])
            self.assertGreater(stats['places'], 20)
            self.assertGreater(stats['labels'], 10)
            self.assertGreater(shot.stat().st_size, 10000)


    @unittest.skipUnless(shutil.which('node') and shutil.which(os.environ.get('CHROME', 'google-chrome')),
                         'needs Node and Chrome')
    def test_input_moves_and_zooms_the_map(self):
        if not (ROOT / 'quantum-map/index.html').is_file():
            self.skipTest('run python3 scripts/build_all.py first')
        results = {}
        for mode in ('normal', 'reduced'):
            flags = ['--reduced'] if mode == 'reduced' else []
            run = subprocess.run(['node', 'tests/js/quantum_map_browser.js', '--interact', *flags], cwd=ROOT,
                                 capture_output=True, text=True, timeout=120)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            results[mode] = json.loads(run.stdout.strip().splitlines()[-1])
        r = results['normal']
        self.assertAlmostEqual(r['drag']['x'], 30500 - 200 / (2 ** 4 / 256), delta=20)  # 200 px at zoom 4
        self.assertAlmostEqual(r['wheel']['z'], 5, places=3)
        self.assertAlmostEqual(r['wheel']['x'], 30500 + 300 * 16 - 300 * 8, delta=20)  # point under cursor stays
        self.assertEqual(r['keyPlusAtOnce']['z'], 4)  # animated...
        self.assertAlmostEqual(r['keyPlus']['z'], 5, places=3)  # ...to one step in
        self.assertAlmostEqual(r['arrow']['x'] - r['keyPlus']['x'], 120 * 8, delta=2)
        self.assertLess(r['home']['z'], 3)
        self.assertAlmostEqual(r['dblclick']['z'], 5, places=3)
        self.assertGreater(r['pinch']['z'], 5)
        self.assertAlmostEqual(results['reduced']['keyPlusAtOnce']['z'], 5, places=3)  # no motion: immediate
        self.assertEqual(r['clicked'], 'surface-code')
        self.assertEqual(r['cardTitle'], 'Surface code')
        self.assertIsNone(r['afterEscape'])
        self.assertTrue(r['cardHidden'])

    def browser(self, *args):
        if not (ROOT / 'quantum-map/index.html').is_file():
            self.skipTest('run python3 scripts/build_all.py first')
        run = subprocess.run(['node', 'tests/js/quantum_map_browser.js', *args], cwd=ROOT, capture_output=True,
                             text=True, timeout=120)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        return [json.loads(line[6:]) for line in run.stdout.splitlines() if line.startswith('eval: ')]

    @unittest.skipUnless(shutil.which('node') and shutil.which(os.environ.get('CHROME', 'google-chrome')),
                         'needs Node and Chrome')
    def test_search_finds_names_and_aliases_and_flies_to_the_choice(self):
        script = '''
          const q = document.getElementById('qmap-q'), wait = ms => new Promise(r => setTimeout(r, ms));
          const names = () => [...document.querySelectorAll('#qmap-results li .name')].map(n => n.textContent);
          q.focus(); q.value = 'schrodinger'; q.dispatchEvent(new Event('input')); await wait(300);
          const accents = names();
          q.value = 'qkd'; q.dispatchEvent(new Event('input')); await wait(50);
          const alias = names();
          q.dispatchEvent(new KeyboardEvent('keydown', {key: 'ArrowDown'}));
          q.dispatchEvent(new KeyboardEvent('keydown', {key: 'Enter'}));
          await wait(700); await quantumMap.idle();
          return {accents, alias, selected: quantumMap.selected(), z: quantumMap.view().z, hash: location.hash,
                  card: document.getElementById('qmap-card-title').textContent};'''
        (r,) = self.browser('--eval', script)
        self.assertEqual(set(r['accents']), {'Schrödinger picture', 'Schrödinger equation'})
        self.assertEqual(r['alias'][0], 'Quantum key distribution')
        self.assertEqual(r['selected'], qmap.load().places[r['selected']]['id'])
        self.assertEqual(r['card'], qmap.load().places[r['selected']]['name'])
        self.assertGreaterEqual(r['z'], 5)
        self.assertTrue(r['hash'].endswith('&place=' + r['selected']), r['hash'])

    @unittest.skipUnless(shutil.which('node') and shutil.which(os.environ.get('CHROME', 'google-chrome')),
                         'needs Node and Chrome')
    def test_address_bar_restores_place_and_view_and_directory_links_select(self):
        wait = "await new Promise(r => setTimeout(r, 800)); await quantumMap.idle();"
        (place,) = self.browser('--hash', '#place=surface-code', '--eval', wait + 'return [quantumMap.selected(), quantumMap.view()]')
        self.assertEqual(place[0], 'surface-code')
        self.assertGreaterEqual(place[1]['z'], 5)
        (both,) = self.browser('--hash', '#@40000,20000,3.5z&place=entanglement', '--eval', wait + 'return [quantumMap.selected(), quantumMap.view()]')
        self.assertEqual(both, ['entanglement', {'x': 40000, 'y': 20000, 'z': 3.5}])
        (link,) = self.browser('--eval', wait + '''
          document.querySelector('.qmap-directory a[href="#place=quantum-optics"]').click();
          await new Promise(r => setTimeout(r, 800)); await quantumMap.idle();
          return [quantumMap.selected(), document.getElementById('qmap-card').hidden];''')
        self.assertEqual(link, ['quantum-optics', False])


class CommittedDataTests(unittest.TestCase):
    def test_committed_map_data_is_valid(self):
        m = qmap.load()
        self.assertEqual(qmap.check(m, root=ROOT), [])

    def test_every_continent_has_a_places_file(self):
        m = qmap.load()
        self.assertEqual({c['id'] for c in m.world}, set(m.files))


if __name__ == '__main__':
    unittest.main()
