"""The working tools: the changed-files check plan. (The arXiv listing parser and the TeX-trap check are tested in
the news repository, with the news.)"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
import check_changed  # noqa: E402

class CheckChangedTests(unittest.TestCase):
    def names(self, paths):
        return [name for name, _ in check_changed.plan(paths)]

    def test_a_component_manifest_runs_the_tests_that_read_it(self):
        names = self.names(['content/components/education.json'])
        self.assertFalse([n for n in names if n.startswith('Course checks')])  # the courses check themselves, in their repository
        self.assertIn('Tests accessibility navigation quantum_map site_graph theme', names)

    def test_a_company_runs_its_own_tests(self):
        steps = dict(check_changed.plan(['content/companies.json']))
        tests = next(cmd for name, cmd in steps.items() if name.startswith('Tests'))
        self.assertIn('tests.test_companies', tests)
        self.assertNotIn('tests.test_quantum_map', tests)

    def test_shared_build_code_runs_every_test(self):
        self.assertIn('Tests (all: shared build code changed)', self.names(['scripts/build.py']))

    def test_a_procedure_document_needs_only_the_build(self):
        self.assertEqual(len(self.names(['content/quantummap-daily.md'])), 3)  # the build, the links, the map's tests


if __name__ == '__main__':
    unittest.main()
