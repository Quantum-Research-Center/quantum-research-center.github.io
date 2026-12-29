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
    # assets/site-index.json: the site's own pages for the bar's search; the parts publish their own (part.json).
    def test_index_lists_only_the_sites_own_pages(self):
        import site_index
        output=builder.render(json.loads((ROOT/'content/site.json').read_text()))
        for title,path,kind,context,places in site_index.build(ROOT)['pages']:
            self.assertTrue(title and kind,path)
            self.assertTrue(path in output or (ROOT/path).is_file(),path)
class Landing(unittest.TestCase):
    # The landing page holds only the map's shape; assets/landing.js adds the rest from the parts' part.json files.
    def test_landing_page_holds_only_the_maps_shape(self):
        landing=builder.render(json.loads((ROOT/'content/site.json').read_text()))['index.html']
        self.assertIn('assets/landing.js',landing)
        self.assertIn('data-sky',landing)
        for part in ('news','courses','research','tools'):self.assertIn(f'data-part="{part}"',landing)
        self.assertNotIn('software/tools/',landing)  # nothing of a part's files linked from the page
        # Only the map's shape is built in (scripts/sky.py): every place of the site's copy, each a link to it on the map.
        places=[p for p in builder.components.manifests()['map']['pages'] if p['kind']=='place']
        figure=landing[landing.index('<svg class="sky"'):landing.index('</svg>',landing.index('<svg class="sky"'))]
        self.assertEqual(figure.count('<a href="map/index.html#place='),len(places)+6)  # and the six field names
        self.assertEqual(landing.count('class="sky-field'),6)
        for part in ('news/','education/','research/','software/'):self.assertNotIn(part,figure)  # none of the other parts' content
class PartFiles(unittest.TestCase):
    # Each part's part.json, when a checkout beside this one has built it: the format navigation.js and landing.js read.
    def test_part_files_have_the_shared_format(self):
        found=0
        for name,spec in builder.components.COMPONENTS.items():
            path=ROOT.parent/name/'part.json'
            if not path.is_file():continue
            found+=1
            data=json.loads(path.read_text())
            self.assertEqual((data['contract'],data['part']),(1,name))
            for row in data['pages']:
                self.assertEqual(len(row),5,(name,row))
                self.assertTrue(row[1].startswith(spec['mount']+'/'),(name,row))
                self.assertIsInstance(row[4],list)
            self.assertTrue(data['menu'] and all(r[1].startswith(spec['mount']+'/') for r in data['menu']),name)
            if name=='map':
                self.assertEqual(len(data['fields']),6)
                self.assertTrue(all(len(p)==6 for p in data['places'].values()))
            if name=='education':self.assertTrue(data['courses'])
            if name=='software':self.assertTrue(data['figures'] and data['css'].startswith('software/'))
        if not found:self.skipTest('no part is checked out beside the site')
if __name__=='__main__':unittest.main()
