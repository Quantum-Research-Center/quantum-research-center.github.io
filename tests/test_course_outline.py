import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import course_outline  # noqa: E402


class CourseOutlineTests(unittest.TestCase):
    def test_parse_reads_chapters_sections_subsections_and_place_ids(self):
        course = course_outline.parse('# A course\n<!-- a note {ignored} -->\n## 1 First\n### 1.1 Opening {alpha}\n'
                                      '#### 1.1.1 A step\n#### 1.1.2 A topic {beta, gamma}\nsome plan text\n### 1.2 Story\n')
        self.assertEqual(course['title'], 'A course')
        (chapter,) = course['chapters']
        self.assertEqual([s['n'] for s in chapter['sections']], ['1.1', '1.2'])
        self.assertEqual(chapter['sections'][0]['ids'], ['alpha'])
        self.assertEqual(chapter['sections'][0]['subsections'][1]['ids'], ['beta', 'gamma'])
        self.assertEqual(chapter['sections'][1]['ids'], [])

    def test_stops_are_sections_that_name_places_with_links_to_the_section(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'education/c/content').mkdir(parents=True)
            (root / 'education/c/content/01-first.html').write_text(
                '<h2 id="section-1-1-heading">1.1 Opening</h2><h3>1.1.1 A step</h3><h3>1.1.2 A topic</h3><h2 id="s2">1.2 Story</h2>')
            (root / 'education/c/outline.md').write_text(
                '# C\n## 1 First\n### 1.1 Opening {alpha}\n#### 1.1.1 A step\n#### 1.1.2 A topic {beta, alpha}\n### 1.2 Story\n')
            self.assertEqual(course_outline.stops('c', root),
                             [['1.1 Opening', '../education/c/01-first.html#section-1-1-heading', ['alpha', 'beta']]])
            self.assertIsNone(course_outline.stops('other', root))

    def test_numbers_come_from_anchors_and_chapter_places_are_a_stop_until_sections_name_them(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'education/c/content').mkdir(parents=True)
            (root / 'education/c/content/02-second.html').write_text(
                '<h3>Before you begin</h3><h2 id="section-2-1-heading">Opening</h2><h3 id="topic-2-1-1">A step</h3>')
            self.assertEqual(course_outline.headings(root / 'education/c/content/02-second.html'),
                             [(2, 'section-2-1-heading', '2.1', 'Opening'), (3, 'topic-2-1-1', '2.1.1', 'A step')])
            (root / 'education/c/outline.md').write_text('# C\n## 2 Second {gamma, alpha}\n### 2.1 Opening {alpha}\n#### 2.1.1 A step\n')
            self.assertEqual(course_outline.stops('c', root),
                             [['2 Second', '../education/c/02-second.html', ['gamma']],
                              ['2.1 Opening', '../education/c/02-second.html#section-2-1-heading', ['alpha']]])
            self.assertEqual(course_outline.tree('c', root),
                             [['2', 'Second', '../education/c/02-second.html', ['gamma', 'alpha'],
                               [['2.1', 'Opening', '../education/c/02-second.html#section-2-1-heading', ['alpha'],
                                 [['2.1.1', 'A step', '../education/c/02-second.html#topic-2-1-1', [], []]]]]]])

    def test_every_course_has_an_outline(self):
        import json
        for course in json.loads((ROOT / 'content/courses.json').read_text()):
            with self.subTest(course=course['title']):
                self.assertTrue(course_outline.outline_path(course['path'].split('/')[1]).is_file())

    def test_every_outline_matches_its_chapters_and_the_map(self):
        self.assertEqual(course_outline.check(), [])


if __name__ == '__main__':
    unittest.main()
