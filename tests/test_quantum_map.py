import copy
import importlib.util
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
        import json
        self.assertEqual(json.loads(qmap.dump(m.files['land'])), m.files['land'])


class CommittedDataTests(unittest.TestCase):
    def test_committed_map_data_is_valid(self):
        m = qmap.load()
        self.assertEqual(qmap.check(m, root=ROOT), [])

    def test_every_continent_has_a_places_file(self):
        m = qmap.load()
        self.assertEqual({c['id'] for c in m.world}, set(m.files))


if __name__ == '__main__':
    unittest.main()
