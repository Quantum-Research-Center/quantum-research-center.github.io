"""The working tools: the arXiv listing parser, the TeX-trap check and the changed-files check plan."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
import arxiv_papers  # noqa: E402
import check_changed  # noqa: E402
from paper_news import tex_traps  # noqa: E402

ENTRY = '''<dt><a name='item{n}'>[{n}]</a> <a href ="/abs/{id}" title="Abstract" id="{id}">arXiv:{id}</a>
 [<a href="/pdf/{id}">pdf</a>, <a href="https://arxiv.org/html/{id}v2" title="View HTML">html</a>]</dt>
<dd><div class='meta'>
 <div class='list-title mathjax'><span class='descriptor'>Title:</span> {title} </div>
 <div class='list-authors'><a href="/a">Ada Lovelace</a>, <a href="/b">Alan Turing</a></div>
 <div class='list-subjects'><span class='descriptor'>Subjects:</span> <span class="primary-subject">{subject}</span></div>
 <p class='mathjax'> An abstract about {title}. </p>
</div></dd>'''


class ListingTests(unittest.TestCase):
    def page(self):
        return ('<h3>Showing new listings for Tuesday, 22 December 2026</h3>'
                '<h3>New submissions (showing 1 of 1 entries)</h3>'
                + ENTRY.format(n=1, id='2612.00001', title='Bell inequalities &amp; more', subject='Quantum Physics (quant-ph)')
                + '<h3>Cross submissions (showing 1 of 1 entries)</h3>'
                + ENTRY.format(n=2, id='2612.00002', title='Lattice codes', subject='Information Theory (cs.IT)')
                + '<h3>Replacement submissions (showing 1 of 1 entries)</h3>'
                + ENTRY.format(n=3, id='2601.00003', title='Old paper', subject='Quantum Physics (quant-ph)'))

    def test_new_and_cross_listed_papers_are_kept_and_replacements_dropped(self):
        papers = arxiv_papers.parse_listing(self.page())
        self.assertEqual([p['id'] for p in papers], ['2612.00001', '2612.00002'])
        first = papers[0]
        self.assertEqual(first['title'], 'Bell inequalities & more')
        self.assertEqual(first['authors'], 'Ada Lovelace; Alan Turing')
        self.assertEqual(first['version'], 'v2')
        self.assertEqual(first['announced'], '2026-12-22')
        self.assertEqual(first['categories'], ['quant-ph'])
        self.assertIn('An abstract', first['abstract'])
        self.assertEqual(papers[1]['categories'], ['cs.IT'])

    def test_recent_listing_dates_each_day(self):
        page = ('<h3>Tue, 22 Dec 2026 (showing 1 of 1 entries )</h3>' + ENTRY.format(n=1, id='2612.00001', title='A', subject='Quantum Physics (quant-ph)')
                + '<h3>Mon, 21 Dec 2026 (showing 1 of 1 entries )</h3>' + ENTRY.format(n=2, id='2612.00002', title='B', subject='Quantum Physics (quant-ph)'))
        self.assertEqual([p['announced'] for p in arxiv_papers.parse_listing(page)], ['2026-12-22', '2026-12-21'])

    def test_html_text_keeps_formulas_and_drops_scripts(self):
        text = arxiv_papers.html_text(b'<html><script>x()</script><p>Let <math alttext="\\rho"><mi>r</mi></math> be a state.</p></html>')
        self.assertEqual(' '.join(text.split()), 'Let $\\rho$ be a state.')


class TexTrapTests(unittest.TestCase):
    def test_swallowed_escapes_and_unloaded_macros_are_found(self):
        self.assertTrue(tex_traps({'math': ['\\(\theta\\)']}))  # a tab where \t of \theta was
        self.assertTrue(tex_traps('\\(\\boldsymbol{v}\\)'))
        self.assertTrue(tex_traps(['\\(\\lambdabar\\)']))

    def test_ordinary_tex_and_paragraph_breaks_pass(self):
        self.assertEqual(tex_traps({'a': '\\(\\theta\\times\\mathbf v\\)', 'b': ['line\nnext']}), [])


class CheckChangedTests(unittest.TestCase):
    def names(self, paths):
        return [name for name, _ in check_changed.plan(paths)]

    def test_a_component_manifest_runs_the_tests_that_read_it(self):
        names = self.names(['content/components/education.json'])
        self.assertFalse([n for n in names if n.startswith('Course checks')])  # the courses check themselves, in their repository
        self.assertIn('Tests accessibility navigation quantum_map site_graph theme', names)

    def test_a_paper_runs_the_news_tests(self):
        steps = dict(check_changed.plan(['content/papers/2612.00001.json']))
        tests = next(cmd for name, cmd in steps.items() if name.startswith('Tests'))
        self.assertIn('tests.test_news_articles', tests)
        self.assertNotIn('tests.test_quantum_map', tests)

    def test_shared_build_code_runs_every_test(self):
        self.assertIn('Tests (all: shared build code changed)', self.names(['scripts/build.py']))

    def test_a_procedure_document_needs_only_the_build(self):
        self.assertEqual(len(self.names(['content/DAILY-UPDATE.md'])), 2)


if __name__ == '__main__':
    unittest.main()
