"""assets/site-index.json: what the site bar's search, section menus and field rule read, on every page of every part.

Built from the parts' manifests (scripts/components.py) and the site's own pages, so it follows what each part
publishes. navigation.js loads it when the bar first needs it; without JavaScript the bar is plain links.

    fields:   [[id, name, colour variable]] — the six fields of the quantum map, in the map's order
    pages:    [[title, site path, kind, context, field index or -1]] — every page a reader may look for, and every
              section and subsection of the courses
    menus:    {section: [[label, site path, note, colour variable?]]} — each section's main pages, its front page last
"""
import json
from collections import Counter

import components

KINDS = {'place': 'Map', 'map': 'Map', 'course': 'Course', 'chapter': 'Chapter', 'news': 'Article', 'paper': 'Paper',
         'question': 'Research question', 'category': 'Research', 'theorem': 'Theorem of the Day', 'tool': 'Tool', 'game': 'Game'}
PART = {'map': 'Map', 'education': 'Courses', 'news': 'News', 'research': 'Research', 'software': 'Tools'}
SITE_PAGES = [('Quantum Research Center', 'index.html', 'Home', ''), ('Quantum companies', 'companies/index.html', 'Directory', ''),
              ('Quantum conferences', 'conferences/index.html', 'Directory', ''),
              ('Entanglement frontier', 'frontiers/entanglement/index.html', 'Research', ''),
              ('Website map', 'website-map/index.html', 'Site', '')]
NEWS_ITEMS = 8


def build(root):
    manifests = components.manifests(root)
    fields = components.fields(root)
    order = {f['id']: i for i, f in enumerate(fields)}
    names = {f['id']: f['name'] for f in fields}
    place_field = {p['id']: p.get('field') for p in manifests.get('map', {}).get('pages', []) if p.get('kind') == 'place'}
    place_field.update({f['id']: f['id'] for f in fields})

    def field_of(page):
        if page.get('field'):
            return order.get(page['field'], -1)
        tally = Counter(place_field.get(pid) for pid in page.get('places', []))
        tally.pop(None, None)
        return order.get(tally.most_common(1)[0][0], -1) if tally else -1

    courses = {f'education/{c["id"]}/': c['title'] for c in manifests.get('education', {}).get('courses', [])}
    pages = []
    for name, m in manifests.items():
        for p in m['pages']:
            path = f'{m["mount"]}/{p["href"]}'
            kind = KINDS.get(p['kind'], PART.get(name, ''))
            if p['kind'] == 'list' or (p['kind'] == 'page' and name in ('map', 'news')):
                kind = PART.get(name, kind)
            context = (names.get(p.get('field'), '') if p['kind'] == 'place'
                       else next((t for folder, t in courses.items() if path.startswith(folder)), '') if name == 'education'
                       else (p.get('date') or '') if name == 'news' else '')
            pages.append([p['title'], path, kind, context, field_of(p)])
    # The courses' sections and subsections, from their outlines, each linking to its place in the chapter.
    for c in manifests.get('education', {}).get('courses', []):
        def walk(nodes, depth):
            for n, title, href, ids, kids in nodes:
                if depth and href:
                    pages.append([title.rstrip(' §'), f'education/{href}', 'Course section', f'{c["title"]} {n}', field_of({'places': ids})])
                walk(kids, depth + 1)
        walk(c.get('tree') or [], 0)
    pages += [[t, h, k, c, -1] for t, h, k, c in SITE_PAGES]

    news = sorted((p for p in manifests.get('news', {}).get('pages', []) if p['kind'] in ('news', 'paper') and p.get('date')),
                  key=lambda p: (p.get('lastmod') or p['date'], p['href']), reverse=True)
    research = manifests.get('research', {}).get('pages', [])
    menus = {
        'map': [[f['name'], f'map/index.html#place={f["id"]}', '', f['colour']] for f in fields]
               + [['Every place', 'map/places/index.html', 'the directory'], ['The map as data', 'map/data/index.html', 'open dataset'],
                  ['Open the map', 'map/index.html', '']],
        'courses': [[c['title'], f'education/{c["path"]}', 'entry course' if c.get('level') == 'basics' and i == 0 else '']
                    for i, c in enumerate(manifests.get('education', {}).get('courses', []))] + [['All courses', 'education/index.html', '']],
        'news': [[p['title'], f'news/{p["href"]}', ('Article' if p['kind'] == 'news' else 'Paper') + ' · ' + (p.get('lastmod') or p['date'])]
                 for p in news[:NEWS_ITEMS]] + [['All news', 'news/index.html', '']],
        'research': [[p['title'], f'research/{p["href"]}', ''] for p in research if p['kind'] == 'question'][:8]
                    + [['Theorem of the Day', 'research/theorem-of-the-day/index.html', ''], ['Projects', 'research/projects/index.html', ''],
                       ['All research', 'research/index.html', '']],
        'tools': [[p['title'], f'software/{p["href"]}', KINDS[p['kind']]] for p in manifests.get('software', {}).get('pages', [])
                  if p['kind'] in ('tool', 'game')] + [['All tools and games', 'software/index.html', '']],
    }
    return {'fields': [[f['id'], f['name'], f['colour']] for f in fields], 'pages': pages, 'menus': menus}


def write(root, outputs):
    outputs['assets/site-index.json'] = json.dumps(build(root), ensure_ascii=False, separators=(',', ':')) + '\n'
