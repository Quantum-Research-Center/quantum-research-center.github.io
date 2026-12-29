"""The landing page's still sky: every place of the quantum map, drawn where the map draws it, built into the page so it
shows at once, without JavaScript, and when the page is opened as a file.

It is drawn from the site's copy of the map's manifest (content/components/map.json: each place's position, field, zoom
and parent), which changes only when the copy is refreshed (python3 scripts/components.py fetch map); the map's shape
changes rarely. In the reader's browser assets/landing.js reads the live map (map/part.json) and the other parts and
adds what changes often: brightness, rings, the reading beside the figure and the part buttons. It always redraws the
sky from the live map, so this copy is shown only until the live map is in, or when it cannot be read.

Each mark leads to its place on the map; landing.js points it instead at the course section that teaches the place, or
the research question on it, where the site has one.

The drawing matches drawSky in assets/landing.js mark for mark; change both together.
"""
from html import escape

SCALE = 50            # map world units per unit of the figure
PAD = 30              # figure units round the outermost places


def esc(value):
    return escape(str(value), quote=True)


def radius(minzoom):
    """The map shows its broadest places from the first zooms: they are drawn largest."""
    return 4.6 if minzoom <= 2 else 3.2 if minzoom <= 4 else 2.4 if minzoom <= 6 else 1.8


def js_round(v):
    """Math.round, as landing.js rounds: halves up."""
    import math
    return math.floor(v + 0.5)


def build(manifest):
    """(the sky's SVG, the six fields) from the map's manifest, or None when it gives no positions."""
    fields = [f for f in manifest.get('fields', []) if 'pos' in f]
    places = {p['id']: p for p in manifest.get('pages', []) if p.get('kind') == 'place' and 'pos' in p}
    if not places or len(fields) != len(manifest.get('fields', [])):
        return None
    index = {f['id']: i for i, f in enumerate(fields)}
    field = {pid: index.get(p.get('field'), 0) for pid, p in places.items()}
    xs = [p['pos'][0] / SCALE for p in places.values()]
    ys = [p['pos'][1] / SCALE for p in places.values()]
    x0, y0 = min(xs) - PAD, min(ys) - PAD
    w, h = js_round(max(xs) - x0 + PAD), js_round(max(ys) - y0 + PAD)

    def xy(pos):
        return js_round(pos[0] / SCALE - x0), js_round(pos[1] / SCALE - y0)

    # The map's tree: each place joined to the place it belongs to, one path per field.
    lines = ''
    for i in range(len(fields)):
        d = ''
        for pid, p in places.items():
            parent = places.get(p.get('parent'))
            if field[pid] != i or not parent:
                continue
            (ax, ay), (bx, by) = xy(p['pos']), xy(parent['pos'])
            d += f'M{ax} {ay}L{bx} {by}'
        if d:
            lines += f'<path class="sky-tree f{i}" d="{d}"/>'
    # Broad places last, so they sit above the narrow ones.
    marks = ''
    for pid in sorted(places, key=lambda q: (-places[q].get('minzoom', 8), q)):
        p = places[pid]
        cx, cy = xy(p['pos'])
        marks += (f'<a href="map/index.html#place={esc(pid)}" tabindex="-1" class="l1 f{field[pid]}"><circle cx="{cx}" cy="{cy}" '
                  f'r="{radius(p.get("minzoom", 8))}"/><title>{esc(p["title"])}</title></a>')
    labels = ''
    for i, f in enumerate(fields):
        cx, cy = xy(f['pos'])
        half = len(f['name']) * 22 * 0.8 / 2   # half the name at the largest size the page sets it, kept inside
        cx = js_round(min(max(cx, half + 4), w - half - 4))
        labels += (f'<a href="map/index.html#place={esc(f["id"])}" data-id="{esc(f["id"])}" tabindex="-1" class="sky-field f{i}">'
                   f'<text x="{cx}" y="{cy}">{esc(f["name"])}</text></a>')
    svg = (f'<svg class="sky" viewBox="0 0 {w} {h}" role="img" aria-labelledby="sky-title sky-desc">'
           '<title id="sky-title">The quantum map, every place at once</title>'
           f'<desc id="sky-desc">{len(places)} places in {len(fields)} fields, drawn where the quantum map draws them and joined to the places '
           'they belong to. A place is brighter the more courses, articles, papers, research questions and tools concern it; '
           'the places of the newest articles and papers carry a ring.</desc>'
           f'<g class="sky-lines">{lines}</g><g class="sky-places">{marks}</g><g class="sky-labels">{labels}</g></svg>')
    return svg, fields
