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
        self.assertFalse([p for p in output if p.startswith(('quantum-map/','references/','tools/','games/','ai-problem-claims/'))])
        # Old addresses are forwarded by the one not-found page, which GitHub Pages serves for any missing address.
        self.assertIn('"references/", "research/references/"',output['404.html'])
        self.assertIn('"quantum-map/places/", "map/places/"',output['404.html'])
class SiteIndex(unittest.TestCase):
    # assets/site-index.json: what the bar's search, section menus and field rule read on every page.
    def test_index_lists_fields_menus_and_pages_that_exist(self):
        import site_index
        data=site_index.build(ROOT)
        self.assertEqual(len(data['fields']),6)
        self.assertEqual(set(data['menus']),{'map','courses','news','research','tools'})
        served=builder.components.served()|{'index.html','companies/index.html','conferences/index.html','frontiers/entanglement/index.html','website-map/index.html'}
        for title,path,kind,context,field in data['pages']:
            self.assertTrue(title and kind,path)
            self.assertIn(path.split('#')[0],served,path)
            self.assertIn(field,range(-1,6))
        for section,rows in data['menus'].items():
            for row in rows:self.assertIn(row[1].split('#')[0],served,(section,row))
            self.assertTrue(rows[-1][0].startswith(('All','Open the map')),section)  # each menu ends with its front page
        self.assertTrue(any(kind=='Course section' for _,_,kind,_,_ in data['pages']))
class Sky(unittest.TestCase):
    # The landing page's opening figure (scripts/sky.py): every place of the map, each a link to its page.
    def test_sky_draws_every_place_and_names_only_pages_that_exist(self):
        import sky
        drawn=sky.build(ROOT)
        self.assertIsNotNone(drawn,'the map manifest gives no positions')
        svg,data,counts=drawn
        places=[p for p in builder.components.manifests()['map']['pages'] if p['kind']=='place']
        self.assertEqual(svg.count('<a href="map/places/'),len(places))
        self.assertEqual(svg.count('class="sky-field'),6)
        served=builder.components.served()
        for pid,items in data['items'].items():
            self.assertIn(pid,data['places'])
            for part,title,path,note in items:
                self.assertIn(part,sky.PARTS)
                self.assertIn(path.split('#')[0],served,(pid,path))
        self.assertTrue(all(counts[k] for k in sky.PARTS),counts)
if __name__=='__main__':unittest.main()
