import importlib.util
import json
import unittest
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
spec=importlib.util.spec_from_file_location('builder',ROOT/'scripts/build.py')
builder=importlib.util.module_from_spec(spec);spec.loader.exec_module(builder)
class SitePages(unittest.TestCase):
    def setUp(self):self.book=json.loads((ROOT/'content/site.json').read_text())
    def test_all_pages_have_valid_links_and_are_reachable(self):builder.check_output(builder.render(self.book))
    def test_the_site_builds_only_its_own_pages(self):
        output=builder.render(self.book)
        landing=output['index.html']  # the landing page: the five parts of the site (scripts/landing.py)
        for front in ('map/index.html','news/index.html','education/index.html','research/index.html','software/index.html'):
            self.assertIn(f'href="{front}"',landing)
        # The courses, research, tools and games are built by their own repositories (scripts/components.py).
        self.assertFalse([p for p in output if p.startswith(('education/','research/','software/','news/','map/'))])
        self.assertIn('url=../research/references/index.html',output['references/index.html'])  # the bibliography moved
if __name__=='__main__':unittest.main()
