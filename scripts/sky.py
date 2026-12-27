"""The landing page's sky: every place of the quantum map, drawn where the map draws it, with what the site holds there.

The figure is computed from the manifests (scripts/components.py): the map's gives each place its position, field,
rank (the zoom from which the map shows it) and parent; the other parts' manifests name the places their courses,
articles, papers, research questions and tools concern. A place is drawn brighter the more of the site concerns it,
and the places of the newest articles and papers carry a ring. Each point is a link to its place page, so the figure
works without scripts; assets/sky.js reads assets/sky.json (written here) to show, beside the figure, what the site
holds at the place under the pointer, and to show one part of the site at a time.
"""
import json
from html import escape

import components

SCALE = 50            # map world units per unit of the figure
PAD = 30              # figure units round the outermost places
NEWEST = 8            # the newest articles and papers whose places carry a ring
PARTS = {'c': 'Courses', 'n': 'News', 'r': 'Research', 't': 'Tools'}


def esc(value):
    return escape(str(value), quote=True)


def radius(minzoom):
    """The map shows its broadest places from the first zooms: they are drawn largest."""
    return 4.6 if minzoom <= 2 else 3.2 if minzoom <= 4 else 2.4 if minzoom <= 6 else 1.8


def level(count):
    return 0 if not count else 1 if count <= 2 else 2 if count <= 7 else 3


def holdings(root, known):
    """place id -> [(part letter, title, site path, note)], from every part's manifest, newest news first."""
    manifests = components.manifests(root)
    out = {}

    def add(pid, item):
        if pid in known:
            out.setdefault(pid, []).append(item)

    for course in manifests.get('education', {}).get('courses', []):
        for label, href, places in course.get('stops', []):
            for pid in places:
                add(pid, ('c', course['title'], f'education/{href}', label))
    news = sorted((p for p in manifests.get('news', {}).get('pages', []) if p['kind'] in ('news', 'paper')),
                  key=lambda p: (p.get('lastmod') or p.get('date') or '', p['href']), reverse=True)
    for p in news:
        when = p.get('lastmod') or p.get('date') or ''
        for pid in p.get('places', []):
            add(pid, ('n', p['title'], f'news/{p["href"]}', f'{"Article" if p["kind"] == "news" else "Paper"} · {when}'))
    for p in manifests.get('research', {}).get('pages', []):
        if p['kind'] == 'question':
            for pid in p.get('places', []):
                add(pid, ('r', p['title'], f'research/{p["href"]}', 'Research question'))
    for p in manifests.get('software', {}).get('pages', []):
        if p['kind'] in ('tool', 'game'):
            for pid in p.get('places', []):
                add(pid, ('t', p['title'], f'software/{p["href"]}', 'Game' if p['kind'] == 'game' else 'Interactive model'))
    newest = {pid for p in news[:NEWEST] for pid in p.get('places', [])}
    return out, newest


def build(root):
    """(the figure's SVG, the data assets/sky.js reads), or None when the map's manifest gives no positions."""
    m = components.manifests(root).get('map', {})
    fields = [f for f in m.get('fields', []) if 'pos' in f]
    places = [p for p in m.get('pages', []) if p.get('kind') == 'place' and 'pos' in p]
    if not places or len(fields) != len(m.get('fields', [])):
        return None
    index = {f['id']: i for i, f in enumerate(fields)}
    at = {p['id']: p for p in places}
    held, newest = holdings(root, set(at) | set(index))
    xs = [p['pos'][0] / SCALE for p in places]
    ys = [p['pos'][1] / SCALE for p in places]
    x0, y0 = min(xs) - PAD, min(ys) - PAD
    w, h = max(xs) - x0 + PAD, max(ys) - y0 + PAD

    def xy(pos):
        return f'{pos[0] / SCALE - x0:.0f}', f'{pos[1] / SCALE - y0:.0f}'

    # The map's tree: each place joined to the place it belongs to, one path per field.
    lines = []
    for i, f in enumerate(fields):
        d = ''
        for p in places:
            parent = at.get(p.get('parent'))
            if p.get('field') == f['id'] and parent:
                (ax, ay), (bx, by) = xy(p['pos']), xy(parent['pos'])
                d += f'M{ax} {ay}L{bx} {by}'
        if d:
            lines.append(f'<path class="sky-tree f{i}" d="{d}"/>')
    # Broad places last, so they sit above the narrow ones.
    marks = []
    for p in sorted(places, key=lambda p: (-p.get('minzoom', 8), p['id'])):
        cx, cy = xy(p['pos'])
        items = held.get(p['id'], [])
        parts = ''.join(sorted({k for k, *_ in items}))
        ring = f'<circle class="sky-new" cx="{cx}" cy="{cy}" r="{radius(p.get("minzoom", 8)) + 3:.1f}"/>' if p['id'] in newest else ''
        marks.append(f'<a href="map/{esc(p["href"])}" data-k="{parts}" tabindex="-1" class="l{level(len(items))} '
                     f'f{index.get(p.get("field"), 0)}">{ring}<circle cx="{cx}" cy="{cy}" r="{radius(p.get("minzoom", 8))}"/>'
                     f'<title>{esc(p["title"])}</title></a>')
    labels = []
    for i, f in enumerate(fields):
        cx, cy = xy(f['pos'])
        # Kept inside the figure: half the name's width at the largest size the page sets it (22 units, capitals spaced).
        half = len(f['name']) * 22 * 0.8 / 2
        cx = f'{min(max(float(cx), half + 4), w - half - 4):.0f}'
        labels.append(f'<a href="map/index.html#place={esc(f["id"])}" data-id="{esc(f["id"])}" tabindex="-1" class="sky-field f{i}">'
                      f'<text x="{cx}" y="{cy}">{esc(f["name"])}</text></a>')
    svg = (f'<svg class="sky" viewBox="0 0 {w:.0f} {h:.0f}" role="img" aria-labelledby="sky-title sky-desc">'
           '<title id="sky-title">The quantum map, every place at once</title>'
           f'<desc id="sky-desc">{len(places)} places in six fields, drawn where the quantum map draws them and joined to the places '
           'they belong to. A place is brighter the more courses, articles, papers, research questions and tools concern it; '
           'the places of the newest articles and papers carry a ring.</desc>'
           f'<g class="sky-lines">{"".join(lines)}</g><g class="sky-places">{"".join(marks)}</g>'
           f'<g class="sky-labels">{"".join(labels)}</g></svg>')
    data = {'fields': [[f['name'], f['colour']] for f in fields],
            'places': {**{p['id']: [p['title'], index.get(p.get('field'), 0), p.get('parent') if p.get('parent') in at else None]
                          for p in places},
                       **{f['id']: [f['name'], i, None] for i, f in enumerate(fields)}},
            'items': held}
    counts = {k: sum(1 for p in places if any(i[0] == k for i in held.get(p['id'], []))) for k in PARTS}
    return svg, data, counts


def write(root, outputs, data):
    outputs['assets/sky.json'] = json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n'
