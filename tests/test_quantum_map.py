import copy
import importlib.util
import json
import os
import re
import select
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('quantum_map_build', ROOT / 'quantum-map/build.py')
qmap = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qmap)


class Browser:
    """One headless Chrome for every browser test: tests/js/quantum_map_browser.js --daemon, started on first use.

    run() takes the driver's command-line arguments and returns what that command would have exited with and
    printed; each run gets a fresh browser context, so no storage carries over between runs."""
    proc = None

    @classmethod
    def run(cls, *args, timeout=120):
        if cls.proc is None:
            cls.log = tempfile.TemporaryFile('w+')  # the driver's own errors, should it die
            cls.proc = subprocess.Popen(['node', 'tests/js/quantum_map_browser.js', '--daemon'], cwd=ROOT, text=True,
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=cls.log)
        cls.proc.stdin.write(json.dumps([str(a) for a in args]) + '\n')
        cls.proc.stdin.flush()
        ready, _, _ = select.select([cls.proc.stdout], [], [], timeout)
        line = cls.proc.stdout.readline() if ready else ''
        if not line:  # timed out or died: start afresh next time
            cls.close()
            cls.log.seek(0)
            raise AssertionError(f'browser driver gave no answer to {args}: {cls.log.read()}')
        r = json.loads(line)
        return subprocess.CompletedProcess(args, r['code'], r['stdout'], r['stderr'])

    @classmethod
    def close(cls):
        if cls.proc is not None:
            proc, cls.proc = cls.proc, None
            try:
                proc.stdin.close()
                proc.wait(timeout=10)
            except (OSError, subprocess.TimeoutExpired):
                proc.kill()
            proc.stdout.close()

    @classmethod
    def shutdown(cls):
        cls.close()
        if getattr(cls, 'log', None):
            cls.log.close()


def tearDownModule():
    Browser.shutdown()


def world():
    """One continent with two subfields of eight topics each, nothing placed."""
    continent = {'id': 'land', 'name': 'Land', 'kind': 'continent', 'parent': None, 'minzoom': 0,
                 'pos': [20000, 20000], 'coastline': qmap.coastline((20000, 20000), 9000, 1),
                 'status': 'stub'}
    places = []
    for field in ('alpha', 'beta'):
        places.append({'id': field, 'name': field.title(), 'kind': 'subfield', 'parent': 'land', 'minzoom': 2,
                       'status': 'stub'})
        places += [{'id': f'{field}-{i}', 'name': f'{field.title()} {i}', 'kind': 'topic', 'type': 'object', 'parent': field,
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
        m.files['land'] += [{'id': f'alpha-new-{i}', 'name': f'New {i}', 'kind': 'topic', 'type': 'object', 'parent': 'alpha',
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

    def test_every_result_has_a_standing_and_only_results_do(self):
        m = placed()
        for p in (m.places['alpha-0'], m.places['alpha-1']):   # two topics turned into results
            p['kind'] = 'result'
            del p['type']
        m.places['alpha-1']['standing'] = 'conditional'          # conditional without what it assumes
        m.places['alpha-2']['standing'] = 'proved'               # a topic with a standing
        errors = qmap.check(m)
        self.assertTrue(any(e.startswith('alpha-0: a result needs a standing') for e in errors), errors)
        self.assertTrue(any(e.startswith('alpha-1: a conditional result names what it assumes') for e in errors), errors)
        self.assertTrue(any(e.startswith('alpha-2: only results have a standing') for e in errors), errors)
        m.places['alpha-0']['standing'] = 'proved'
        m.places['alpha-1']['assumes'] = 'that factoring is classically hard'
        del m.places['alpha-2']['standing']
        self.assertFalse(any('standing' in e or 'assumes' in e for e in qmap.check(m)))
        real = qmap.load()
        self.assertTrue(all(p.get('standing') in qmap.STANDINGS for p in real.places.values() if p['kind'] == 'result'))

    def test_every_topic_has_a_type_and_only_topics_do(self):
        m = placed()
        del m.places['alpha-0']['type']
        m.places['alpha-1']['type'] = 'gadget'
        m.places['alpha']['type'] = 'area'
        errors = qmap.check(m)
        self.assertTrue(any(e.startswith('alpha-0: a topic needs a type') for e in errors), errors)
        self.assertTrue(any(e.startswith('alpha-1: a topic needs a type') for e in errors), errors)
        self.assertTrue(any(e.startswith('alpha: only topics have a type') for e in errors), errors)
        real = qmap.load()
        types = {p['type'] for p in real.places.values() if p['kind'] == 'topic'}
        self.assertEqual(types, set(qmap.TOPIC_TYPES))  # the real map uses every type
        self.assertEqual(real.places['quantum-signal-processing']['type'], 'area')
        self.assertEqual(real.places['t-gate']['type'], 'object')

    def test_area_must_name_an_area_topic_without_a_loop(self):
        m = placed()
        m.places['alpha-0']['type'] = 'area'
        m.places['alpha-1']['area'] = 'alpha-0'
        self.assertEqual([e for e in qmap.check(m) if 'area' in e], [])
        m.places['alpha-0']['area'] = 'alpha-1'   # alpha-1 is not an area
        m.places['alpha']['area'] = 'alpha-0'     # a subfield cannot belong to an area
        errors = qmap.check(m)
        self.assertTrue(any(e.startswith('alpha-0: area alpha-1 is not a topic of type area') for e in errors), errors)
        self.assertTrue(any(e.startswith('alpha: only topics belong to an area') for e in errors), errors)
        m.places['alpha-1']['type'] = 'area'
        self.assertTrue(any(e.startswith('alpha-0: is inside its own area') for e in qmap.check(m)))
        real = qmap.load()
        self.assertEqual(real.places['product-formulas']['area'], 'hamiltonian-simulation')
        self.assertEqual(real.places['topological-qubits']['area'], 'topological-quantum-computing')  # across fields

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

    def test_roads_join_separate_places_once(self):
        m = placed()
        m.places['alpha-0']['prereqs'] = ['alpha']  # the subfield it lies in
        m.places['alpha']['related'] = ['alpha-3']  # a place inside it
        errors = qmap.check(m)
        self.assertTrue(any('alpha-0: prereqs names alpha, which contains it' in e for e in errors), errors)
        self.assertTrue(any('alpha: related names alpha-3' in e for e in errors), errors)
        m = placed()
        m.places['alpha-0']['prereqs'] = ['beta-0', 'beta-0']
        m.places['alpha-1'].update(prereqs=['beta-1'], related=['beta-1'], effort=0)
        errors = qmap.check(m)
        self.assertTrue(any('names beta-0 twice' in e for e in errors), errors)
        self.assertTrue(any('both a prerequisite and related' in e for e in errors), errors)
        self.assertTrue(any('effort must be' in e for e in errors), errors)

    def test_prerequisites_implied_by_another_are_reported(self):
        m = placed()
        m.places['alpha-2']['prereqs'] = ['alpha-1', 'alpha-0']
        m.places['alpha-1']['prereqs'] = ['alpha-0']
        self.assertEqual(qmap.redundant_prereqs(m), [('alpha-2', 'alpha-0', 'alpha-1')])
        self.assertIn('alpha-2: alpha-0 (already needed for alpha-1)', qmap.report(m, root=ROOT))

    def test_dump_round_trips(self):
        m = placed()
        self.assertEqual(json.loads(qmap.dump(m.files['land'])), m.files['land'])


class TileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name)
        cls.m = placed()
        cls.m.places['alpha-1']['prereqs'] = ['alpha-0']
        cls.m.places['beta-0']['related'] = ['alpha-0']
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

    def test_roads_are_in_the_tiles_under_both_ends_once_both_ends_show(self):
        self.assertEqual(qmap.roads(self.m), [(0, 4, 'alpha-0', 'alpha-1'), (1, 4, 'alpha-0', 'beta-0')])
        for z in range(self.top + 1):
            for pid in ('alpha-0', 'alpha-1', 'beta-0'):
                size = qmap.WORLD / 2 ** z
                x, y = (int(v // size) for v in self.m.places[pid]['pos'])
                rows = self.tile(z, x, y)['r'] if f'{x}/{y}' in self.index[z] else []
                with self.subTest(place=pid, zoom=z):
                    ends = {(r[7], r[8]) for r in rows}
                    if z < 4:
                        self.assertEqual(ends, set())
                    elif pid != 'beta-0':
                        self.assertIn(('alpha-0', 'alpha-1'), ends)
                    if z >= 4 and pid != 'alpha-1':
                        self.assertIn(('alpha-0', 'beta-0'), ends)
        a, b = self.m.places['alpha-0']['pos'], self.m.places['alpha-1']['pos']
        c = qmap.road_control(a, b)  # bowed to the right of travel: with y down, the cross product is positive
        self.assertGreater((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]), 0)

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
        m.places['alpha-1']['effort'] = 2.5
        m.places['alpha-1']['resources'] = [{'href': '/education/index.html', 'label': 'Courses'}]
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            qmap.build_index(m, out)
            search = [r for f in sorted((out / 'search').glob('*.json')) for r in json.loads(f.read_text())]
            shards = {f.stem for f in (out / 'search').glob('*.json')}
            cards = json.loads((out / 'cards/land.json').read_text())
            routes = json.loads((out / 'routes.json').read_text())
        self.assertEqual(routes, {'pre': {'alpha-1': ['alpha-0']}, 'effort': {'alpha-1': 2.5}})
        self.assertEqual({r[0] for r in search}, set(m.places))
        self.assertEqual(shards, {m.continent(pid) for pid in m.places})   # one registry file per field
        self.assertFalse((out / 'search.json').exists())
        self.assertEqual(cards['alpha-0']['lead'], ['alpha-1'])  # the reverse of prerequisites
        self.assertEqual(cards['alpha-1']['res'][0]['href'], '../education/index.html')
        self.assertIn('t', cards['alpha'])  # subfields carry their territory for the selection outline
        self.assertNotIn('t', cards['alpha-0'])
        self.assertEqual(len(cards['alpha']['kids']), 8)

    def test_an_area_and_its_topics_share_one_district(self):
        m = placed()
        m.places['alpha-0']['type'] = m.places['alpha-1']['type'] = 'area'
        m.places['alpha-1']['area'] = 'alpha-0'   # a nested area
        m.places['alpha-2']['area'] = 'alpha-1'
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            qmap.build_index(m, out)
            cards = json.loads((out / 'cards/land.json').read_text())
            districts = json.loads((out / 'districts.json').read_text())
        self.assertEqual(cards['alpha-0']['dist'], 'alpha-0')   # an area shows its own district
        self.assertEqual(cards['alpha-2']['dist'], 'alpha-1')   # a member shows its own area's
        self.assertNotIn('dist', cards['alpha-3'])
        self.assertEqual(set(districts), {'alpha-0', 'alpha-1'})
        self.assertEqual(districts['alpha-0']['e'], [['alpha-1', 'alpha-0'], ['alpha-2', 'alpha-1']])
        self.assertEqual([x for x, _ in districts['alpha-0']['c']], ['alpha-0', 'alpha-1', 'alpha-2'])
        self.assertTrue(all(len(poly) >= 3 for _, poly in districts['alpha-0']['c']))

    def test_layers_count_site_pages_and_papers_from_resources_and_the_crosswalk(self):
        m = placed()
        m.places['alpha-1']['resources'] = [{'href': '/education/x/01.html', 'label': 'Chapter one'}]
        pages = {'education/x/01.html': {'label': 'Chapter one (X)', 'kind': 'chapter'},
                 'news/papers/1/index.html': {'label': 'Old paper', 'kind': 'paper', 'date': '2026-01-05'},
                 'news/papers/2/index.html': {'label': 'New paper', 'kind': 'paper', 'date': '2026-11-05'},
                 'news/articles/a/index.html': {'label': 'A story', 'kind': 'news', 'date': '2026-06-01'}}
        walk = {'news/papers/1/index.html': ['alpha-1'], 'news/papers/2/index.html': ['alpha-1', 'beta'],
                'news/articles/a/index.html': ['alpha-1'], 'education/x/01.html': ['alpha-1']}  # same page twice
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            qmap.build_index(m, out, pages, walk)
            layers = json.loads((out / 'layers.json').read_text())
            cards = json.loads((out / 'cards/land.json').read_text())
        self.assertEqual(layers['news'], {'alpha-1': ['2026-11-05', '2026-06-01', '2026-01-05'], 'beta': ['2026-11-05']})  # dates, newest first
        self.assertEqual((layers['research'], layers['tools'], layers['courses'], layers['projects']), ({}, {}, [], []))
        self.assertEqual([i['label'] for i in cards['alpha-1']['pap']], ['New paper', 'A story', 'Old paper'])  # newest first
        self.assertEqual(cards['alpha-1']['pap'][1], {'href': '../news/articles/a/index.html', 'label': 'A story',
                                                      'k': 'news', 'd': '2026-06-01'})
        self.assertEqual(cards['alpha-1']['res'], [{'href': '../education/x/01.html', 'label': 'Chapter one', 'k': 'chapter'}])

    def test_crosswalk_suggestions_and_checks(self):
        m = placed()
        m.places['alpha-0']['aliases'] = ['ABC']
        pages = {'p/1.html': {'label': 'New results on alpha 3 and ABC', 'kind': 'paper'},
                 'p/2.html': {'label': 'Nothing here', 'kind': 'paper'}}
        self.assertEqual(qmap.suggest_links(m, pages, {'p/1.html': ['alpha-3']}), [('p/1.html', 'alpha-0', 'ABC')])
        chapters = {'education/c/02.html': {'label': 'Second steps (ABC)', 'kind': 'chapter'},   # the course's name
                    'news/papers/2/index.html': {'label': 'Second steps (ABC)', 'kind': 'paper'}}
        self.assertEqual(qmap.suggest_links(m, chapters, {}), [('news/papers/2/index.html', 'alpha-0', 'ABC')])
        self.assertEqual(qmap.page_key('/news/papers/1/'), 'news/papers/1/index.html')
        self.assertEqual(qmap.page_key('education/x/01.html#s2'), 'education/x/01.html')

    def test_catalogue_lists_published_papers_stories_chapters_tools_and_games(self):
        pages = qmap.catalogue()
        kinds = {info['kind'] for info in pages.values()}
        self.assertEqual(kinds, {'paper', 'news', 'course', 'chapter', 'tool', 'game', 'page'})  # page: research questions
        self.assertEqual(pages['research/foundations-of-quantum-mechanics/classical-emergence/index.html']['kind'], 'page')
        self.assertIn('education/error-correction/07-surface-codes.html', pages)
        self.assertTrue(all(info.get('date') for info in pages.values() if info['kind'] in ('paper', 'news')))

    def test_directory_lists_every_continent_and_subfield(self):
        m = placed()
        text = qmap.directory(m)
        for pid in ('land', 'alpha', 'beta'):
            self.assertIn(f'href="#place={pid}"', text)
        self.assertNotIn('alpha-0', text)


class ThreadTests(unittest.TestCase):
    def errors(self, change):
        m = qmap.load()
        m.threads = json.loads(json.dumps(m.threads))
        change(m.threads[0], m)
        return qmap.thread_errors(m)

    def test_committed_threads_are_valid(self):
        m = qmap.load()
        self.assertGreaterEqual(len(m.threads), 3)
        self.assertEqual(qmap.thread_errors(m), [])

    def test_a_thread_names_real_places_once_each_and_says_how(self):
        def unknown(t, m): t['stations'].append(['no-such-place', 'It appears here.'])
        def twice(t, m): t['stations'].append(list(t['stations'][0]))
        def silent(t, m): t['stations'][0][1] = ' '
        def colour(t, m): t['colour'] = m.threads[1]['colour']
        def field(t, m): t['stations'].append(['quantum-computing', 'Everywhere.'])
        for change, message in [(unknown, 'unknown place no-such-place'), (twice, 'is a station twice'),
                                (silent, 'needs a sentence'), (colour, 'colour must be'), (field, 'not a field')]:
            with self.subTest(message):
                self.assertTrue(any(message in e for e in self.errors(change)), self.errors(change))

    def test_only_threads_that_meet_need_different_colours(self):
        m = qmap.load()
        first = {s for s, _ in m.threads[0]['stations']}
        taken = {t['colour'] for t in m.threads[1:] if first & {s for s, _ in t['stations']}}
        apart = next(t for t in m.threads[1:] if not first & {s for s, _ in t['stations']} and t['colour'] not in taken)
        def share(t, m): t['colour'] = apart['colour']
        self.assertFalse([e for e in self.errors(share) if 'colour' in e])
        met = next(t for t in m.threads[1:] if first & {s for s, _ in t['stations']})
        def clash(t, m): t['colour'] = met['colour']
        self.assertTrue(any(met['id'] in e for e in self.errors(clash) if 'colour' in e))

    def test_a_gap_that_the_map_now_has_must_become_a_station(self):
        errors = self.errors(lambda t, m: t['gaps'].append(['Surface code', 'Needed.']))
        self.assertTrue(any('gap Surface code is now on the map as surface-code' in e for e in errors))

    def test_course_is_a_tree_through_every_station(self):
        m = qmap.load()
        for t in m.threads:
            ids = [s for s, _ in t['stations']]
            course = qmap.thread_course(m, ids)
            with self.subTest(t['id']):
                self.assertEqual(len(course), len(ids) - 1)
                reached = {ids[0]}
                for a, b in course:  # each edge joins a reached station to a new one
                    self.assertIn(a, reached)
                    self.assertNotIn(b, reached)
                    reached.add(b)
                self.assertEqual(reached, set(ids))
                self.assertEqual(course, qmap.thread_course(m, ids))

    def test_threads_are_built_into_the_index_and_the_courses_panel(self):
        m = qmap.load()
        with tempfile.TemporaryDirectory() as tmp:
            qmap.build_index(m, Path(tmp))
            built = json.loads((Path(tmp) / 'threads.json').read_text())
        self.assertEqual([t['id'] for t in built], [t['id'] for t in m.threads])
        self.assertTrue(all(len(t['course']) == len(t['stations']) - 1 for t in built))
        menu = qmap.thread_toggles(m)
        for t in m.threads:
            self.assertIn(f'value="{t["id"]}"', menu)

    def test_strategies_and_moves_live_in_cards_not_in_a_menu(self):
        m = qmap.load()
        with tempfile.TemporaryDirectory() as tmp:
            qmap.build_index(m, Path(tmp))
            built = json.loads((Path(tmp) / 'strategies.json').read_text())
            self.assertEqual([a['id'] for a in json.loads((Path(tmp) / 'moves.json').read_text())], [a['id'] for a in m.arguments])
        self.assertEqual([x['id'] for x in built], [x['id'] for x in m.strategies])
        for x, b in zip(m.strategies, built):
            self.assertEqual([i[0] for i in b['instances']], [i[0] for i in x['instances']])
        template = (ROOT / 'quantum-map/template.html.in').read_text()
        self.assertNotIn('STRATEGIES', template)
        self.assertNotIn('MOVES', template)


class StrategyTests(unittest.TestCase):
    def errors(self, change):
        m = qmap.load()
        m.strategies = json.loads(json.dumps(m.strategies))
        change(m.strategies[0], m)
        return qmap.strategy_errors(m)

    def test_committed_strategies_are_valid(self):
        m = qmap.load()
        self.assertGreaterEqual(len(m.strategies), 3)
        self.assertEqual(qmap.strategy_errors(m), [])

    def test_every_instance_fills_every_step_once_at_a_real_place(self):
        def unknown(x, m): x['instances'].append(['no-such-place'] + ['A sentence.'] * len(x['steps']))
        def twice(x, m): x['instances'].append(list(x['instances'][0]))
        def short(x, m): x['instances'][0] = x['instances'][0][:-1]
        def silent(x, m): x['instances'][0][1] = ' '
        def field(x, m): x['instances'].append(['quantum-computing'] + ['A sentence.'] * len(x['steps']))
        def steps(x, m): x['steps'] = x['steps'][:1]
        def few(x, m): del x['instances'][2:]
        def question(x, m): x['question'] = ''
        def engine(x, m): x['engine'] = 'no-such-place'
        for change, message in [(unknown, 'unknown place no-such-place'), (twice, 'an instance twice'),
                                (short, 'one sentence per step'), (silent, 'a sentence for every step'),
                                (field, 'placed result or topic'), (steps, 'two to four steps'),
                                (few, 'at least three instances'), (question, 'needs a question'), (engine, 'engine')]:
            with self.subTest(message):
                self.assertTrue(any(message in e for e in self.errors(change)), self.errors(change))

    def test_a_strategy_must_cross_subfields(self):
        m = qmap.load()
        first = m.strategies[0]['instances'][0][0]
        same = [p for p, v in m.places.items() if m.subfield(p) == m.subfield(first) and v['kind'] == 'result'][:3]
        def narrow(x, m): x['instances'] = [[p] + ['A sentence.'] * len(x['steps']) for p in same]
        self.assertTrue(any('at least two subfields' in e for e in self.errors(narrow)))

    def test_strategies_reach_cards_and_pages(self):
        m = qmap.load()
        x = m.strategies[0]
        pid, says = x['instances'][0][0], x['instances'][0][1:]
        here = next(l for l in qmap.strategy_links(m)[pid] if l[0] == x['id'])
        self.assertEqual(here[1:4], [x['name'], x['steps'], [[pid, *says]]])
        self.assertEqual(here[4], [i[0] for i in x['instances'][1:]])
        topic = m.topic(pid)
        self.assertNotEqual(topic, pid)
        at_topic = next(l for l in qmap.strategy_links(m)[topic] if l[0] == x['id'])
        self.assertIn([pid, *says], at_topic[3])
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out / 'places').mkdir()
            qmap.build_index(m, out)
            cards = {}
            for f in (out / 'cards').glob('*.json'):
                cards.update(json.loads(f.read_text()))
        self.assertEqual(cards[pid]['str'][0], [x['id'], x['name'], [[pid, *says]]])
        self.assertIn(x['id'], [l[0] for l in cards[topic]['str']])


class ArgumentTests(unittest.TestCase):
    def errors(self, change):
        m = qmap.load()
        m.arguments = json.loads(json.dumps(m.arguments))
        change(m.arguments[0], m)
        return qmap.argument_errors(m)

    def test_committed_arguments_are_valid(self):
        m = qmap.load()
        self.assertGreaterEqual(len(m.arguments), 3)
        self.assertEqual(qmap.argument_errors(m), [])

    def test_a_move_names_real_places_once_each_with_conclusion_and_step(self):
        def unknown(a, m): a['uses'].append(['no-such-place', 'A result.', 'A step.'])
        def twice(a, m): a['uses'].append(list(a['uses'][0]))
        def silent(a, m): a['uses'][0][2] = ' '
        def field(a, m): a['uses'].append(['quantum-computing', 'A result.', 'A step.'])
        def kind(a, m): a['yields'] = 'insight'
        def few(a, m): del a['uses'][2:]; a['papers'] = []
        def alone(a, m): del a['uses'][1:]; a['papers'] = [list(u) for u in m.arguments[-1]['papers']]
        for change, message in [(unknown, 'unknown place no-such-place'), (twice, 'is used twice'),
                                (silent, 'needs the conclusion'), (field, 'not a field'), (kind, 'yields must be'),
                                (few, 'at least three results'), (alone, 'at least two places')]:
            with self.subTest(message):
                self.assertTrue(any(message in e for e in self.errors(change)), self.errors(change))

    def test_a_paper_use_cites_an_approved_paper_and_one_of_its_methods(self):
        m = qmap.load()
        paper = next(a for a in m.arguments if a.get('papers'))['papers'][0]
        def unknown(a, m): a['papers'] = [['0000.00000', 0, 'A result.', 'A step.']]
        def method(a, m): a['papers'] = [[paper[0], 99, 'A result.', 'A step.']]
        def twice(a, m): a['papers'] = [list(paper), list(paper)]
        def silent(a, m): a['papers'] = [[paper[0], paper[1], ' ', 'A step.']]
        def shape(a, m): a['papers'] = [[paper[0], '0', 'A result.', 'A step.']]
        for change, message in [(unknown, 'not an approved paper'), (method, 'has no method 99'), (twice, 'cited twice'),
                                (silent, f'{paper[0]} needs the conclusion'), (shape, 'method number')]:
            with self.subTest(message):
                self.assertTrue(any(message in e for e in self.errors(change)), self.errors(change))

    def test_papers_complete_a_move_with_two_places(self):
        m = qmap.load()
        a = next(a for a in m.arguments if len(a['uses']) == 2 and a.get('papers'))
        self.assertEqual([e for e in qmap.argument_errors(m) if a['id'] in e], [])
        def bare(b, m): b.update(json.loads(json.dumps(a))); b['papers'] = []
        self.assertTrue(any('at least three results' in e for e in self.errors(bare)))

    def test_a_move_must_cross_subfields(self):
        m = qmap.load()
        parent = m.places[m.arguments[0]['uses'][0][0]]['parent']
        same = [p for p, v in m.places.items() if v.get('parent') == parent and 'pos' in v][:3]
        def narrow(a, m): a['uses'] = [[p, 'A result.', 'A step.'] for p in same]; a['papers'] = []
        self.assertTrue(any('at least two subfields' in e for e in self.errors(narrow)))

    def test_moves_reach_cards_and_pages(self):
        m = qmap.load()
        a = m.arguments[0]
        (pid, conclusion, step), other = a['uses'][0], a['uses'][1][0]
        links = qmap.argument_links(m)[pid]
        here = next(l for l in links if l[0] == a['id'])
        self.assertEqual(here[1:4], [a['name'], conclusion, step])
        self.assertIn(other, [o for o, _ in here[4]])
        self.assertNotIn(pid, [o for o, _ in here[4]])
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out / 'places').mkdir()
            qmap.build_index(m, out)
            qmap.build_place_pages(m, out)
            cards = {}
            for f in (out / 'cards').glob('*.json'):
                cards.update(json.loads(f.read_text()))
            text = (out / 'places' / f'{pid}.html').read_text() if m.places[pid].get('page') else ''
        self.assertIn(a['id'], [l[0] for l in cards[pid]['arg']])
        if text:
            self.assertIn('<h2>Proved the same way</h2>', text)

    def test_cited_papers_reach_place_pages_and_paper_pages(self):
        import importlib.util as iu
        m = qmap.load()
        a = next(a for a in m.arguments if a.get('papers') and any(m.places[u[0]].get('page') for u in a['uses']))
        pid = next(u[0] for u in a['uses'] if m.places[u[0]].get('page'))
        paper, k, conclusion, step = a['papers'][0]
        here = next(l for l in qmap.argument_links(m)[pid] if l[0] == a['id'])
        self.assertIn([paper, m.papers[paper]['title'], conclusion], here[5])
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out / 'places').mkdir()
            qmap.build_place_pages(m, out)
            text = (out / 'places' / f'{pid}.html').read_text()
        self.assertIn(f'href="../../news/papers/{paper}/index.html"', text)
        spec = iu.spec_from_file_location('paper_news', ROOT / 'scripts/paper_news.py')
        news = iu.module_from_spec(spec)
        spec.loader.exec_module(news)
        data = news.load_papers(ROOT)
        moves = news.map_moves(ROOT, data['papers'])
        (mid, name, said, places, _), = [x for x in moves[(paper, k)] if x[1] == a['name']]
        self.assertEqual(mid, a['id'])
        self.assertEqual(said, step)
        self.assertIn(f'../../../quantum-map/places/{pid}.html', [h for h, _, _ in places])
        page = news.paper_page(next(p for p in data['papers'] if p['id'] == paper), None, None, moves)
        self.assertIn('Same move on the map', page)
        self.assertIn(f'/index.html#move={a["id"]}', page)


class PlacePageTests(unittest.TestCase):
    def render(self, text, root=None):
        problems = []
        out = qmap.markdown(text, qmap.PlaceHref(qmap.load()), qmap.page_site_href(root), problems)
        return out, problems

    def test_markdown_subset(self):
        out, problems = self.render('## Why \\(a_*b*\\)?\nSee [[bell-states]], [[bell-states|a pair]] and '
                                    '[a course](/education/index.html), **bold** and *it*.\n\n- one\n  two\n- `x`\n\n'
                                    '\\[\nx_*y*\n\\]\n\n1. a\n2. b')
        self.assertEqual(problems, [])
        self.assertIn('<h2 id="why">Why \\(a_*b*\\)?</h2>', out)  # TeX is never touched by emphasis
        self.assertIn('<a href="bell-states.html">Bell states</a>', out)  # every place on the map has a page
        self.assertIn('<a href="bell-states.html">a pair</a>', out)
        self.assertIn('<a href="../../education/index.html">a course</a>', out)
        self.assertIn('<strong>bold</strong> and <em>it</em>', out)
        self.assertIn('<ul><li>one two</li><li><code>x</code></li></ul>', out)
        self.assertIn('<p class="math-display">\\[\nx_*y*\n\\]</p>', out)
        self.assertIn('<ol><li>a</li><li>b</li></ol>', out)

    def test_markdown_reports_what_it_does_not_support(self):
        _, problems = self.render('# Title\n#### Deep\n[[no-such-place]] <b>raw</b> [x](education/index.html) '
                                  '[y](/no/such/page.html)\n\n\\[\nunclosed', root=ROOT)
        joined = '\n'.join(problems)
        for text in ('no # heading', 'only ## and ###', 'is not a place', 'raw HTML', 'start at the site root',
                     '/no/such/page.html is not a page', 'never closed'):
            self.assertIn(text, joined)

    def test_a_page_needs_a_summary_and_sources(self):
        m = qmap.load()
        m.places['quantum-teleportation'].pop('sources')
        self.assertTrue(any('quantum-teleportation: page: a place with a page needs' in e for e in qmap.page_errors(m)))

    def test_pages_are_built_linked_from_cards_and_the_directory_and_rebuilt_from_scratch(self):
        m = qmap.load()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out / 'places').mkdir()
            (out / 'places' / 'stale.html').write_text('old')
            written = qmap.build_place_pages(m, out)
            text = (out / 'places' / 'quantum-teleportation.html').read_text()
            qmap.build_index(m, out)
            card = json.loads((out / 'cards/quantum-information.json').read_text())['quantum-teleportation']
            self.assertFalse((out / 'places' / 'stale.html').exists())
        self.assertIn('quantum-teleportation', written)
        self.assertIn('<h1>Quantum teleportation</h1>', text)
        self.assertIn('<a href="../../index.html#place=quantum-teleportation">See it on the map</a>', text)
        self.assertIn('tex-svg.js', text)  # the page has math, so it loads MathJax
        self.assertIn('<h2>Before this</h2>', text)
        self.assertIn('<h2>Sources</h2>', text)
        self.assertEqual(card['pg'], 'places/quantum-teleportation.html')
        self.assertIn('<a href="places/index.html">Every place, as a list</a>', qmap.directory(m))

    def test_every_place_on_the_map_has_a_page_with_a_figure_and_is_listed(self):
        m = qmap.load()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            written = qmap.build_place_pages(m, out)
            index = (out / 'places' / 'index.html').read_text()
            roads = (out / 'places' / 'born-rule.html').read_text()      # has prerequisites and places after it
            alone = (out / 'places' / 'gisin-theorem.html').read_text()  # no roads: drawn among its region
            unwritten = (out / 'places' / 'gisin-theorem.html').read_text()
            fields = {pid: (out / 'places' / f'{pid}.html').read_text() for pid, p in m.places.items() if p['kind'] == 'continent'}
        placed = {pid for pid, p in m.places.items() if 'pos' in p}
        self.assertEqual(set(written), placed)
        for pid in placed:
            self.assertIn(f'<a href="{pid}.html">', index)
        self.assertIn('class="road"', roads)
        self.assertIn('<a href="probability-amplitudes.html">', roads)   # each station is a link to its page
        self.assertIn('class="ground"', alone)
        self.assertIn('class="ring"', alone)
        self.assertIn('<figcaption id="fig-gisin-theorem">', alone)
        self.assertNotIn('content/quantum-map/pages/gisin-theorem.md', unwritten)
        for pid, page in fields.items():                                  # a field is drawn with its subfields named
            self.assertIn('class="place-figure field-figure"', page)
            self.assertIn('class="shore"', page)
            for sub in m.children.get(pid, []):
                if 'pos' in m.places[sub]:
                    self.assertIn(f'<a href="{sub}.html"><text class="sub', page)


class DatasetTests(unittest.TestCase):
    def test_the_map_is_published_as_versioned_data_with_stable_ids(self):
        m = qmap.load()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            version = qmap.build_dataset(m, out)
            places = json.loads((out / 'data/places.json').read_text())
            geography = json.loads((out / 'data/geography.json').read_text())
            former = json.loads((out / 'data/former-ids.json').read_text())
            doc = (out / 'data/index.html').read_text()
        ids = {p['id'] for p in places['places']}
        self.assertEqual(ids, {pid for pid, p in m.places.items() if 'pos' in p})
        self.assertEqual(places['version'], version)
        self.assertEqual(places['schema'], qmap.DATASET_SCHEMA)
        self.assertEqual(set(geography['places']), ids)                       # positions live apart from the graph
        self.assertFalse(any('pos' in p for p in places['places']))
        for a, rel, b in places['edges']:
            self.assertIn(a, ids)
            self.assertIn(b, m.places)
            self.assertIn(rel, {'part_of', 'in_area', 'also_in', 'requires', 'related'})
        for old, new in former['former_ids'].items():
            self.assertIn(new, ids)
            self.assertNotIn(old, ids)
        self.assertIn(version, doc)
        for data in (places, geography, former):                             # every file carries its licence
            self.assertEqual(data['license'], 'https://creativecommons.org/licenses/by/4.0/')
        self.assertIn('rel="license"', doc)
        self.assertIn('"@type": "Dataset"', doc)


class PageTests(unittest.TestCase):
    def test_built_page_carries_map_data_and_the_homepage_links_to_it(self):
        page = ROOT / 'index.html'  # the map is the landing page; quantum-map/index.html forwards to it
        if not page.is_file():
            self.skipTest('run python3 scripts/build_all.py first')
        text = page.read_text()
        self.assertNotIn('noindex', text)
        landing = (ROOT / 'index.html').read_text()  # the landing page is the map itself, reading its files from quantum-map/
        self.assertIn('data-base="quantum-map/"', landing)
        self.assertIn('src="quantum-map/map.js', landing)
        self.assertIn('<link rel="canonical"', landing)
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
            run = Browser.run('--view', '50500,21500,4.6', '--shot', str(shot))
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
            run = Browser.run('--interact', *flags)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            results[mode] = json.loads(run.stdout.strip().splitlines()[-1])
        r = results['normal']
        self.assertAlmostEqual(r['drag']['x'], 30500 - 200 / (2 ** 4 / 256), delta=20)  # 200 px at zoom 4
        self.assertAlmostEqual(r['wheel']['z'], 5, places=3)
        self.assertAlmostEqual(r['wheel']['x'], 30500 + 300 * 16 - 300 * 8, delta=20)  # point under cursor stays
        self.assertLess(r['keyPlusAtOnce']['z'], 4.9)  # animated (a frame may already have run)...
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
        run = Browser.run(*args)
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
        # Typing without the accent finds the accented names; other places may match through aliases.
        self.assertLessEqual({'Schrödinger picture', 'Schrödinger equation'}, set(r['accents']))
        self.assertEqual(r['alias'][0], 'Quantum key distribution')
        self.assertEqual(r['selected'], qmap.load().places[r['selected']]['id'])
        self.assertEqual(r['card'], qmap.load().places[r['selected']]['name'])
        self.assertGreaterEqual(r['z'], 5)
        self.assertEqual(r['hash'], '#place=' + r['selected'])  # the address names the place, no coordinates

    @unittest.skipUnless(shutil.which('node') and shutil.which(os.environ.get('CHROME', 'google-chrome')),
                         'needs Node and Chrome')
    def test_address_bar_restores_place_and_view_and_directory_links_select(self):
        wait = "await new Promise(r => setTimeout(r, 800)); await quantumMap.idle();"
        (place,) = self.browser('--hash', '#place=surface-code', '--eval', wait + 'return [quantumMap.selected(), quantumMap.view()]')
        self.assertEqual(place[0], 'surface-code')
        self.assertGreaterEqual(place[1]['z'], 5)
        # An old address with numbers still opens its view, then names only the place.
        (both,) = self.browser('--hash', '#@40000,20000,3.5z&place=entanglement', '--eval', wait + 'return [quantumMap.selected(), quantumMap.view(), location.hash]')
        self.assertEqual(both, ['entanglement', {'x': 40000, 'y': 20000, 'z': 3.5}, '#place=entanglement'])
        # The view is kept in the history entry, not the address; with nothing chosen the address is bare.
        (kept,) = self.browser('--eval', wait + '''quantumMap.setView(41000, 21000, 2.5); await new Promise(r => setTimeout(r, 500));
          return [location.hash, history.state && history.state.view];''')
        self.assertEqual(kept, ['', {'x': 41000, 'y': 21000, 'z': 2.5}])
        (link,) = self.browser('--eval', wait + '''
          document.querySelector('.qmap-directory a[href="#place=quantum-optics"]').click();
          await new Promise(r => setTimeout(r, 800)); await quantumMap.idle();
          return [quantumMap.selected(), document.getElementById('qmap-card').hidden];''')
        self.assertEqual(link, ['quantum-optics', False])

    @unittest.skipUnless(shutil.which('node') and shutil.which(os.environ.get('CHROME', 'google-chrome')),
                         'needs Node and Chrome')
    def test_directions_list_every_missing_prerequisite_in_order(self):
        wait = "await new Promise(r => setTimeout(r, 800)); await quantumMap.idle();"
        state = '''return {dir: quantumMap.directions(), hash: location.hash,
                    summary: document.getElementById('qmap-dir-summary').textContent,
                    listed: [...document.querySelectorAll('#qmap-dir-steps .qmap-link')].map(b => b.textContent)};'''
        (scratch,) = self.browser('--hash', '#dir=..surface-code', '--eval', wait + state)
        (known,) = self.browser('--hash', '#dir=born-rule,tensor-product..shors-algorithm', '--eval', wait + state)
        (clicked,) = self.browser('--hash', '#place=qubits', '--eval', wait + '''
          [...document.querySelectorAll('.qmap-actions button')].find(b => b.textContent === 'Directions to here').click();
          await new Promise(r => setTimeout(r, 600));
          const open = quantumMap.directions();
          document.querySelector('#qmap-dir .qmap-close').click();
          return {open, closed: quantumMap.directions().open, hash: location.hash, card: !document.getElementById('qmap-card').hidden};''')
        m = qmap.load()

        def needs(pid):
            out = set()
            for x in m.places[pid].get('prereqs', []):
                out |= {x} | needs(x)
            return out

        for r, start, goal in ((scratch, [], 'surface-code'), (known, ['born-rule', 'tensor-product'], 'shors-algorithm')):
            steps = r['dir']['steps']
            done = set(start).union(*(needs(x) for x in start))
            with self.subTest(goal=goal):
                self.assertEqual(set(steps), (needs(goal) | {goal}) - done)  # everything needed, nothing known
                self.assertEqual(steps[-1], goal)
                for i, pid in enumerate(steps):  # each step after everything it needs
                    self.assertTrue(set(m.places[pid].get('prereqs', [])) <= set(steps[:i]) | done, pid)
                self.assertEqual(r['listed'], [m.places[x]['name'] for x in steps])
                self.assertTrue(r['summary'].startswith(f'{len(steps)} steps'), r['summary'])
                self.assertIn('dir=' + ','.join(start) + '..' + goal, r['hash'])
        self.assertEqual(clicked['open']['to'], 'qubits')
        self.assertEqual(clicked['open']['steps'][-1], 'qubits')
        self.assertFalse(clicked['closed'])
        self.assertNotIn('dir=', clicked['hash'])
        self.assertTrue(clicked['card'])  # closing directions brings the selected place's card back


    @unittest.skipUnless(shutil.which('node') and shutil.which(os.environ.get('CHROME', 'google-chrome')),
                         'needs Node and Chrome')
    def test_a_project_area_opens_its_card(self):
        wait = "await new Promise(r => setTimeout(r, 1200)); await quantumMap.idle();"
        (r,) = self.browser('--hash', '#@50000,23000,3z&layers=research', '--eval', wait + '''
          const canvas = document.querySelector('#quantum-map canvas'), box = canvas.getBoundingClientRect();
          const [x, y] = quantumMap.screenOf('superconductivity');
          for (const type of ['pointerdown', 'pointerup']) canvas.dispatchEvent(new PointerEvent(type,
            {clientX: box.left + x + 14, clientY: box.top + y + 14, bubbles: true, pointerId: 1, isPrimary: true, button: 0}));
          await new Promise(r => setTimeout(r, 900));
          const card = document.getElementById('qmap-card');
          const opened = {project: quantumMap.projectView(), kind: card.querySelector('.kind').textContent, hash: location.hash,
            links: [...card.querySelectorAll('.qmap-more a')].map(a => a.getAttribute('href'))};
          card.querySelector('li .qmap-link').click(); await new Promise(r => setTimeout(r, 800));
          return {...opened, after: quantumMap.projectView(), place: quantumMap.selected()};''')
        self.assertEqual(r['project'], 'superconducting')  # a click inside a project's dashed area opens its card
        self.assertEqual(r['kind'], 'Research project')
        self.assertIn('project=superconducting', r['hash'])
        self.assertTrue(r['links'][1].endswith('/superconducting'))  # its site, then its repository
        self.assertIsNone(r['after'])  # choosing one of its places shows that place instead
        self.assertTrue(r['place'])

    @unittest.skipUnless(shutil.which('node') and shutil.which(os.environ.get('CHROME', 'google-chrome')),
                         'needs Node and Chrome')
    def test_section_buttons_open_one_layer_at_a_time(self):
        wait = "await new Promise(r => setTimeout(r, 800)); await quantumMap.idle();"
        (r,) = self.browser('--eval', wait + '''
          const sec = name => document.querySelector(`.qmap-sec[data-layer=${name}]`), pause = () => new Promise(r => setTimeout(r, 200));
          const header = !!document.querySelector('header.site-bar > nav.primary-nav.qmap-top'), links = [...document.querySelectorAll('.qmap-seclinks a')].map(a => a.textContent);
          sec('news').querySelector('summary').click(); await pause();
          const news = location.hash;
          sec('research').querySelector('summary').click(); await pause();
          const research = {hash: location.hash, newsOpen: sec('news').open};
          sec('research').querySelector('summary').click(); await pause();
          return {header, links, news, research, closed: location.hash};''')
        self.assertTrue(r['header'])  # the map has the site bar of every page; its sections open panels
        self.assertEqual(r['links'], ['All courses', 'All news', 'Articles', 'Papers', 'AI claims', 'AI claims register', 'Research questions',
                                      'Projects', 'Theorem of the day', 'Students', 'Bibliography', 'Conferences', 'Companies',
                                      'Entanglement frontier', 'All tools', 'Games'])  # every page of each section
        self.assertIn('layers=news', r['news'])
        self.assertIn('layers=research', r['research']['hash'])
        self.assertNotIn('news', r['research']['hash'].split('layers=')[1])  # opening a section closes the others
        self.assertFalse(r['research']['newsOpen'])
        self.assertNotIn('layers=', r['closed'])

    @unittest.skipUnless(shutil.which('node') and shutil.which(os.environ.get('CHROME', 'google-chrome')),
                         'needs Node and Chrome')
    def test_a_chosen_course_is_a_path_and_projects_show_on_cards(self):
        wait = "await new Promise(r => setTimeout(r, 800)); await quantumMap.idle();"
        (r,) = self.browser('--hash', '#layers=courses', '--eval', wait + '''
          const all = Object.keys(quantumMap.badges().courses || {}).length, box = document.getElementById('qmap-course');
          const options = [...box.options].map(o => o.value);
          box.value = 'qubit-mechanics'; box.dispatchEvent(new Event('change')); await quantumMap.idle();
          const chosen = Object.keys(quantumMap.badges().courses || {}).length;
          const info = document.getElementById('qmap-course-info'), open = info.querySelector('a').getAttribute('href');
          await new Promise(r => setTimeout(r, 400));
          const chapters = info.querySelectorAll(':scope > .qmap-tree > li').length;
          info.querySelectorAll('.qmap-tree details')[1].open = true;
          info.querySelectorAll('.qmap-tree details')[1].querySelector('.qmap-tree-pin').click(); await new Promise(r => setTimeout(r, 1200));
          const flown = location.hash;
          quantumMap.select('gram-schmidt-process'); await new Promise(r => setTimeout(r, 600));
          const taught = [...document.querySelectorAll('#qmap-card h3')].map(h => h.textContent);
          quantumMap.select('quantum-teleportation'); await new Promise(r => setTimeout(r, 600));
          const heads = [...document.querySelectorAll('#qmap-card h3')].map(h => h.textContent);
          return {all, options, chosen, hash: location.hash, heads, taught, open, hidden: info.hidden, chapters, flown};''')
        self.assertGreater(r['all'], 10)  # all courses: chapters counted at their places
        self.assertIn('qubit-mechanics', r['options'])
        self.assertEqual(r['chosen'], 0)  # one course: drawn as a path instead of counts
        self.assertIn('course=qubit-mechanics', r['hash'])
        self.assertIn('Research projects', r['heads'])
        self.assertFalse(r['hidden'])  # the chosen course's page and sections are linked from the layer
        self.assertTrue(r['open'].endswith('education/qubit-mechanics/index.html'))
        self.assertIn('In Qubit Mechanics', r['taught'])  # a stop's card lists the sections that teach it
        self.assertEqual(r['chapters'], 10)  # the outline as a tree in the Courses panel
        self.assertIn('place=inner-product', r['flown'])  # a heading's dot shows its topic on the map

    @unittest.skipUnless(shutil.which('node') and shutil.which(os.environ.get('CHROME', 'google-chrome')),
                         'needs Node and Chrome')
    def test_layers_roll_counts_up_and_learned_places_persist(self):
        wait = "await new Promise(r => setTimeout(r, 800)); await quantumMap.idle();"
        (world,) = self.browser('--hash', '#layers=site,papers&news=0', '--eval', wait + '''
          const zoomed = quantumMap.badges(); quantumMap.setView(50500, 21500, 9); await quantumMap.idle();
          return {zoomed, deep: quantumMap.badges(), hash: location.hash, boxes: [...document.querySelectorAll('.qmap-progress input')].map(b => b.checked),
                  sections: [...document.querySelectorAll('.qmap-sec')].map(d => d.open),
                  data: await (await fetch('quantum-map/layers.json')).json()};''')
        chapters = {}
        for c in world['data']['courses']:
            for _, _, ids, _ in c['ch']:
                for pid in ids:
                    chapters[pid] = chapters.get(pid, 0) + 1
        total = {'courses': chapters, 'research': world['data']['research'], 'tools': world['data']['tools'],
                 'news': {k: len(v) for k, v in world['data']['news'].items()}}
        for layer in total:  # the old names site and papers open the courses, research, tools and news layers
            with self.subTest(layer=layer):  # rolling up moves counts to ancestors but never loses or adds any
                self.assertEqual(sum(world['zoomed'][layer].values()), sum(total[layer].values()))
                self.assertEqual(sum(world['deep'][layer].values()), sum(total[layer].values()))
        m = qmap.load()
        self.assertTrue(all(m.places[pid]['kind'] in ('continent', 'subfield') for pid in world['zoomed']['news']))
        self.assertEqual(world['deep']['news'], total['news'])  # at zoom 9 every place shows
        self.assertIn('layers=courses,news,research,tools&news=0', world['hash'])
        self.assertEqual(world['boxes'], [False])  # What I have learned, in the Courses panel, is off
        self.assertEqual(world['sections'], [True, True, True, True])  # the section buttons show the layers that are on
        (card,) = self.browser('--hash', '#place=quantum-error-correction', '--eval', wait + '''
          const heads = [...document.querySelectorAll('#qmap-card h3')].map(h => h.textContent);
          const inside = [...document.querySelectorAll('#qmap-card .qmap-item .meta .qmap-link')].map(b => b.textContent);
          return {heads, inside};''')
        self.assertIn('Papers and news', card['heads'])
        self.assertIn('On this site', card['heads'])
        self.assertIn('Surface code', card['inside'])  # papers about places inside it, marked with where
        (learn,) = self.browser('--hash', '#place=qubits&layers=progress', '--eval', wait + '''
          document.querySelector('.qmap-learned').click();
          const pressed = document.querySelector('.qmap-learned').getAttribute('aria-pressed');
          const stored = JSON.parse(localStorage.getItem('quantum-map-learned'));
          const badges = quantumMap.badges();
          [...document.querySelectorAll('.qmap-actions button')].find(b => b.textContent === 'Directions from here').click();
          await new Promise(r => setTimeout(r, 300));
          quantumMap.select('surface-code'); await new Promise(r => setTimeout(r, 300));
          const offer = document.getElementById('qmap-dir-learned');
          return {pressed, stored, badges, offerHidden: offer.hidden, from: quantumMap.directions().from};''')
        self.assertEqual(learn['pressed'], 'true')
        self.assertEqual(learn['stored'], ['qubits'])
        self.assertEqual(sum(learn['badges']['progress'].values()), 1)
        self.assertEqual(learn['from'], ['qubits'])
        self.assertTrue(learn['offerHidden'])  # everything learned is already in the list


    @unittest.skipUnless(shutil.which('node') and shutil.which(os.environ.get('CHROME', 'google-chrome')),
                         'needs Node and Chrome')
    def test_the_courses_panel_holds_progress_and_threads_and_there_is_no_layers_menu(self):
        wait = "await new Promise(r => setTimeout(r, 800)); await quantumMap.idle();"
        (r,) = self.browser('--eval', wait + '''
          const menu = !!document.querySelector('.qmap-layers');
          const sec = document.querySelector('.qmap-sec[data-layer=courses]');
          sec.querySelector('summary').click(); await new Promise(r => setTimeout(r, 200));
          const progress = sec.querySelector('.qmap-progress input');
          progress.click(); await new Promise(r => setTimeout(r, 200));
          const both = quantumMap.layers();
          progress.click(); await new Promise(r => setTimeout(r, 200));
          const after = quantumMap.layers();
          const thread = sec.querySelector('.qmap-threads input[name=thread]');
          thread.click(); await new Promise(r => setTimeout(r, 200));
          return {menu, both, after, open: sec.open, threads: quantumMap.threads(), first: thread.value,
                  types: !!document.querySelector('.qmap-directory .qmap-types')};''')
        self.assertFalse(r['menu'])
        self.assertEqual(sorted(r['both']), ['courses', 'progress'])  # learned places join the course layer
        self.assertEqual(r['after'], ['courses'])                     # and leave it open when turned off
        self.assertTrue(r['open'])
        self.assertEqual(r['threads'], [r['first']])
        self.assertTrue(r['types'])                                   # the key to topic types is in the browse panel

    @unittest.skipUnless(shutil.which('node') and shutil.which(os.environ.get('CHROME', 'google-chrome')),
                         'needs Node and Chrome')
    def test_threads_draw_as_rivers_and_appear_on_cards_and_their_own_panel(self):
        wait = "await new Promise(r => setTimeout(r, 800)); await quantumMap.idle();"
        m = qmap.load()
        ids = [t['id'] for t in m.threads]
        (drawn,) = self.browser('--hash', '#threads=' + ','.join(ids), '--eval', wait + '''
          return {on: quantumMap.threads(), stations: quantumMap.stations(), hash: location.hash,
                  boxes: [...document.querySelectorAll('.qmap-threads input[name=thread]')].map(b => b.checked)};''')
        self.assertEqual(drawn['on'], ids)
        self.assertEqual(drawn['boxes'], [True] * len(ids))
        self.assertIn('threads=' + ','.join(ids), drawn['hash'])
        through = lambda place: [t['id'] for t in m.threads if place in [s for s, _ in t['stations']]]
        self.assertGreater(len(through('topological-order')), 2)
        self.assertEqual(sorted(drawn['stations']['topological-order']), sorted(through('topological-order')))  # a confluence
        (card,) = self.browser('--hash', '#place=toric-code', '--eval', wait + '''
          const names = [...document.querySelectorAll('#qmap-card .qmap-thread-name')].map(b => b.textContent);
          [...document.querySelectorAll('#qmap-card .qmap-thread-name')].find(b => b.textContent === 'Local Hamiltonians').click();
          await new Promise(r => setTimeout(r, 300));
          return {names, view: quantumMap.threadView(), selected: quantumMap.selected(), on: quantumMap.threads(), hash: location.hash,
                  title: document.getElementById('qmap-card-title').textContent,
                  heads: [...document.querySelectorAll('#qmap-card h3')].map(h => h.textContent)};''')
        self.assertEqual(card['names'], [t['name'] for t in m.threads if t['id'] in through('toric-code')])  # the card says which threads pass
        self.assertIn('Local Hamiltonians', card['names'])
        self.assertEqual([card['view'], card['selected'], card['title']], ['local-hamiltonians', None, 'Local Hamiltonians'])
        self.assertEqual(card['on'], ['local-hamiltonians'])  # opening a thread draws it
        self.assertIn('thread=local-hamiltonians', card['hash'])
        self.assertIn('Where it meets other threads', card['heads'])
        gaps = next(t for t in m.threads if t['id'] == 'local-hamiltonians')['gaps']
        self.assertEqual('Not yet on the map' in card['heads'], bool(gaps))  # listed only while the thread has gaps
        (back,) = self.browser('--hash', '#thread=stabilizer', '--eval', wait + '''
          const opened = quantumMap.threadView();
          document.querySelector('#qmap-card .qmap-station .qmap-link').click();
          await new Promise(r => setTimeout(r, 300));
          return {opened, view: quantumMap.threadView(), selected: quantumMap.selected(), hash: location.hash};''')
        self.assertEqual(back['opened'], 'stabilizer')
        self.assertIsNone(back['view'])  # choosing a station shows its card in place of the thread
        self.assertTrue(back['selected'])
        self.assertNotIn('thread=', back['hash'])
        self.assertIn('threads=stabilizer', back['hash'])

    @unittest.skipUnless(shutil.which('node') and shutil.which(os.environ.get('CHROME', 'google-chrome')),
                         'needs Node and Chrome')
    def test_place_page_renders_its_math_and_the_card_links_to_it(self):
        if not (ROOT / 'quantum-map/places/quantum-teleportation.html').is_file():
            self.skipTest('run python3 scripts/build_all.py first')
        run = Browser.run('--url', 'quantum-map/places/quantum-teleportation.html',
                              '--eval', 'return document.querySelectorAll("mjx-container").length')
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertGreater(json.loads(run.stdout.split('eval: ', 1)[1]), 10)
        (more,) = self.browser('--hash', '#place=quantum-teleportation', '--eval',
                               "await new Promise(r => setTimeout(r, 800)); return document.querySelector('.qmap-more a')?.getAttribute('href')")
        self.assertEqual(more, 'quantum-map/places/quantum-teleportation.html')  # from the landing map at the root


    @unittest.skipUnless(shutil.which('node') and shutil.which(os.environ.get('CHROME', 'google-chrome')),
                         'needs Node and Chrome')
    def test_old_map_links_forward_to_the_same_topic(self):
        if not (ROOT / 'map/index.html').is_file():
            self.skipTest('run python3 scripts/build_all.py first')
        self.assertFalse((ROOT / 'map/build.py').exists())  # the old sources are gone
        text = (ROOT / 'map/index.html').read_text()
        self.assertIn('noindex', text)
        self.assertIn('http-equiv="refresh"', text)
        for old, place in (('shor-s-algorithm', 'shors-algorithm'), ('qubits', 'qubits'), ('quantum-world', None)):
            run = Browser.run('--url', f'map/index.html#{old}', '--eval',
                                  "await new Promise(r => setTimeout(r, 1500)); return [location.pathname, window.quantumMap ? quantumMap.selected() : 'no map']")
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            with self.subTest(old=old):
                self.assertEqual(json.loads(run.stdout.split('eval: ', 1)[1]), ['/index.html', place])  # the old map address reaches the landing map


def onion_world():
    """Three fields: 'core' holds the first steps; 'left' and 'right' build on it. Nothing placed."""
    def field(cid, x, y):
        return {'id': cid, 'name': cid.title(), 'kind': 'continent', 'parent': None, 'minzoom': 0, 'pos': [x, y],
                'coastline': qmap.coastline((x, y), 6000, 1), 'status': 'stub'}
    world, files = [field('core', 20000, 20000), field('left', 10000, 45000), field('right', 45000, 45000)], {}
    for cid in ('core', 'left', 'right'):
        files[cid] = []
        for sub in ('a', 'b'):
            sid = f'{cid}-{sub}'
            files[cid].append({'id': sid, 'name': sid, 'kind': 'subfield', 'parent': cid, 'minzoom': 2,
                               'status': 'stub'})
            for i in range(5):
                files[cid].append({'id': f'{sid}-{i}', 'name': f'{sid} {i}', 'kind': 'topic', 'type': 'object', 'parent': sid,
                                   'minzoom': 4, 'status': 'stub'})
    chain = lambda cid, sub, i: f'{cid}-{sub}-{i}'
    for p in files['core']:
        if p['kind'] == 'topic' and p['id'] != 'core-a-0':
            _, sub, i = p['id'].split('-')
            p['prereqs'] = [chain('core', sub, int(i) - 1) if int(i) else 'core-a-0']
    for cid in ('left', 'right'):
        for p in files[cid]:
            if p['kind'] == 'topic':
                _, sub, i = p['id'].split('-')
                p['prereqs'] = [chain(cid, sub, int(i) - 1) if int(i) else 'core-b-2']
    return world, files


_surveys = {}


def surveyed(trees=None, fresh=False):
    """The onion world surveyed (its fields laid out as learning trees when trees names them).

    A survey takes seconds, so it runs once per test run and each test gets its own copy to change;
    fresh=True surveys again, for the test that compares two surveys."""
    key = tuple(trees or ())
    if fresh or key not in _surveys:
        m = qmap.Map(*onion_world())
        if trees:
            _, _, failed = qmap.survey(m, 'core', 'right', -30, '2026-12-19', list(trees))
        else:
            _, _, failed = qmap.survey(m, 'core', 'right', -30, '2026-12-10')
        assert not failed, failed
        if fresh:
            return m
        _surveys[key] = m
    return copy.deepcopy(_surveys[key])


class OnionTests(unittest.TestCase):
    def test_survey_passes_every_check_and_distance_counts_prerequisite_steps(self):
        m = surveyed()
        self.assertEqual(qmap.check(m), [])
        stats = qmap.layout_stats(m)
        self.assertGreaterEqual(stats['outward'], 90, stats)
        self.assertLess(stats['ring_gap_steps'], 1, stats)
        self.assertEqual(m.places['core']['pos'], m.layout['centre'])
        self.assertEqual(m.layout['core'], 4)  # core-b-2 is step 4, so left and right start at step 5

    def test_survey_is_deterministic(self):
        a, b = surveyed(), surveyed(fresh=True)
        self.assertEqual({k: p['pos'] for k, p in a.places.items()}, {k: p['pos'] for k, p in b.places.items()})
        self.assertEqual([c['coastline'] for c in a.world], [c['coastline'] for c in b.world])

    def test_fields_share_borders_without_overlapping(self):
        m = surveyed()
        coasts = [c['coastline'] for c in m.world]
        for i, a in enumerate(coasts):
            for b in coasts[i + 1:]:
                self.assertTrue(0 <= qmap.coast_gap(a, b) < 60)

    def test_a_new_topic_lands_on_its_ring_and_nothing_moves(self):
        m = surveyed()
        before = {k: list(p['pos']) for k, p in m.places.items()}
        m.files['right'].append({'id': 'right-a-5', 'name': 'right-a 5', 'kind': 'topic', 'type': 'object', 'parent': 'right-a',
                                 'minzoom': 4, 'status': 'stub', 'prereqs': ['right-a-4']})
        m = qmap.Map(m.world, m.files, m.layout)
        _, _, failed = qmap.place_new(m)
        self.assertFalse(failed)
        self.assertEqual({k: m.places[k]['pos'] for k in before}, before)
        ring = m.layout['step'] * (qmap.steps(m)['right-a-5'] - .5)
        self.assertLess(abs(qmap.dist(m.places['right-a-5']['pos'], m.layout['centre']) - ring), m.layout['step'])
        self.assertEqual(qmap.check(m, baseline=before), [])

    def test_learning_tree_fields_pass_every_check_and_stand_by_their_learning_neighbours(self):
        m = surveyed(['left', 'right'])
        self.assertEqual(qmap.check(m), [])
        self.assertEqual(m.layout['trees'], ['left', 'right'])
        self.assertTrue(m.tree_field('left') and not m.tree_field('core'))
        self.assertGreaterEqual(qmap.layout_stats(m)['learning'], 80)
        for x in ('left-a-1', 'right-b-3'):  # one ring outward of the topic it builds on, nearer than any cousin
            parent = m.places[x]['prereqs'][0]
            nearest = min((y for y in m.field_topics(m.continent(x)) if y != x),
                          key=lambda y: qmap.dist(m.places[x]['pos'], m.places[y]['pos']))
            self.assertIn(nearest, {parent, *[y for y in m.field_topics(m.continent(x)) if x in m.places[y].get('prereqs', [])]})
        self.assertEqual(qmap.border_segments(m), [])  # subfields interleave: named, not walled off

    def test_a_new_topic_in_a_learning_tree_field_extends_its_branch_and_nothing_moves(self):
        m = surveyed(['left', 'right'])
        before = {k: list(p['pos']) for k, p in m.places.items()}
        m.files['right'].append({'id': 'right-a-5', 'name': 'right-a 5', 'kind': 'topic', 'type': 'object', 'parent': 'right-a',
                                 'minzoom': 4, 'status': 'stub', 'prereqs': ['right-a-4']})
        m = qmap.Map(m.world, m.files, m.layout)
        _, _, failed = qmap.place_new(m)
        self.assertFalse(failed)
        self.assertEqual({k: m.places[k]['pos'] for k in before}, before)
        centre, gap = m.layout['centre'], m.layout['gaps']['right']
        out = qmap.dist(m.places['right-a-5']['pos'], centre) - qmap.dist(m.places['right-a-4']['pos'], centre)
        self.assertLess(abs(out - gap), gap)
        self.assertEqual(qmap.check(m, baseline=before), [])

    def test_landmark_topics_appear_a_zoom_early_without_moving_anything(self):
        m = surveyed()
        before = {k: list(p['pos']) for k, p in m.places.items()}
        chosen = qmap.landmarks(m)
        self.assertTrue(chosen)
        self.assertEqual(chosen, qmap.landmarks(m))  # deterministic, and rerunning changes nothing
        self.assertEqual({k: p['pos'] for k, p in m.places.items()}, before)
        self.assertIn('core-a-0', chosen)  # the topic most of its field builds on
        for x in chosen:
            self.assertEqual(m.places[x]['minzoom'], qmap.KINDS['topic'] - 1)
        for i, a in enumerate(chosen):
            for b in chosen[i + 1:]:
                self.assertGreaterEqual(qmap.dist(m.places[a]['pos'], m.places[b]['pos']), qmap.spacing(3))
        self.assertEqual(qmap.check(m, baseline=before), [])

    def test_a_resurvey_may_move_places_only_while_it_is_logged_and_uncommitted(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp)
            (data / 'layout.json').write_text(json.dumps({'surveyed': '2026-12-10'}))
            (data / 'LOG.md').write_text('## 2026-12-10\n')
            self.assertFalse(qmap.resurveyed(data, data))
            (data / 'LOG.md').write_text('## 2026-12-10\n- Re-surveyed the map on 2026-12-10: the onion.\n')
            self.assertTrue(qmap.resurveyed(data, data))


class CommittedDataTests(unittest.TestCase):
    def test_committed_map_data_is_valid(self):
        m = qmap.load()
        self.assertEqual(qmap.check(m, root=ROOT), [])

    def test_every_continent_has_a_places_file(self):
        m = qmap.load()
        self.assertEqual({c['id'] for c in m.world}, set(m.files))


if __name__ == '__main__':
    unittest.main()
