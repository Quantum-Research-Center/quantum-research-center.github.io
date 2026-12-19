"""The Research page as an atlas of open questions.

The six fields are drawn as on the homepage. Each research question is pinned at the first quantum-map
place the crosswalk gives for its page, and labelled with that place's name; selecting a pin shows the
question's panel. Below the atlas, the method every question follows is drawn as one chain."""

import html
import json

from homepage import _UNIT, _SUB_FONT, _centroid, _label_boxes, _name_spot

PIN_FONT = 16

RESEARCH_FIELDS = {'foundations-of-quantum-mechanics': 'Foundations of Quantum Mechanics', 'quantum-computation': 'Quantum Computation',
                   'quantum-information': 'Quantum Information', 'quantum-technology': 'Quantum Technology'}


def esc(s):
    return html.escape(str(s), quote=True)


def _places(root):
    qm = root / 'content/quantum-map'
    world = json.loads((qm / 'world.json').read_text())
    places = {w['id']: w for w in world}
    for f in sorted((qm / 'places').glob('*.json')):
        for p in json.loads(f.read_text()):
            places[p['id']] = p
    return world, places, json.loads((qm / 'crosswalk.json').read_text())


def _field(places, i):
    while i in places and places[i].get('parent'):
        i = places[i]['parent']
    return places.get(i)


def _atlas(world, pins, selected):
    def u(v):
        return v / _UNIT
    xs = [u(p[0]) for c in world for p in c['coastline']]
    ys = [u(p[1]) for c in world for p in c['coastline']]
    pad = 24
    box = (min(xs) - pad, min(ys) - pad, max(xs) - min(xs) + 2 * pad, max(ys) - min(ys) + 2 * pad)
    spots = _label_boxes([(x, y, label) for x, y, label, *_ in pins], PIN_FONT)
    taken = [b for b, *_ in spots] + [(x - 8, y - 8, x + 8, y + 8) for x, y, *_ in pins]
    regions = names = ''
    for c in world:
        pts = [(u(x), u(y)) for x, y in c['coastline'][::3]]
        regions += f'<path class="ra-region" style="--field:var({c["colour"]})" d="M' + 'L'.join(f'{x:.0f} {y:.0f}' for x, y in pts) + 'Z"/>'
        first, _, rest = c['name'].partition(' ')
        nx, ny = _name_spot(c['name'], pts, taken, 24)
        w = max(len(first), len(rest)) * 24 * 0.52
        taken.append((nx - w / 2, ny - 19, nx + w / 2, ny + 35))
        names += (f'<text class="ra-name" x="{nx:.0f}" y="{ny:.0f}" text-anchor="middle" style="--field:var({c["colour"]})">'
                  f'<tspan class="ra-kicker">{esc(first)}</tspan><tspan x="{nx:.0f}" dy="1.1em">{esc(rest)}</tspan></text>')
    marks = ''
    for (x, y, label, qid, colour), (_, anchor, tx, ty) in zip(pins, spots):
        on = ' is-selected' if qid == selected else ''
        marks += (f'<a class="ra-pin{on}" href="#question-{qid}" data-select="{qid}" style="--field:var({colour})">'
                  f'<circle class="ra-halo" cx="{x:.0f}" cy="{y:.0f}" r="11"/><circle cx="{x:.0f}" cy="{y:.0f}" r="5"/>'
                  f'<text x="{tx:.0f}" y="{ty:.0f}" text-anchor="{anchor}">{esc(label)}</text></a>')
    return (f'<svg class="research-atlas" viewBox="{box[0]:.0f} {box[1]:.0f} {box[2]:.0f} {box[3]:.0f}" role="img" '
            f'aria-labelledby="research-title research-atlas-desc">{regions}<g aria-hidden="true">{names}</g>{marks}</svg>')


METHOD = (('Problem', 'a physical or', 'computational question'), ('Model', 'its assumptions', 'made mathematical'),
          ('Established', 'what is proved', 'or measured'), ('Open', 'what is', 'not settled'), ('Extension', 'a first step', 'to take'))


def _method():
    w, gap, y = 152, 22, 36
    parts = ''
    for i, (name, *gloss) in enumerate(METHOD):
        x = i * (w + gap)
        parts += (f'<g class="rm-step"><line x1="{x}" y1="{y - 22}" x2="{x + w}" y2="{y - 22}"/>'
                  f'<text x="{x}" y="{y}" class="rm-name">{name}</text>'
                  + ''.join(f'<text x="{x}" y="{y + 21 + 17 * k}" class="rm-gloss">{esc(g)}</text>' for k, g in enumerate(gloss)) + '</g>')
        if i < len(METHOD) - 1:
            parts += f'<path class="rm-arrow" d="M{x + w + 4} {y - 22}l{gap - 8} 0m-5 -4l5 4l-5 4"/>'
    total = len(METHOD) * (w + gap) - gap
    return (f'<svg class="research-method" viewBox="0 0 {total} 78" role="img" aria-label="Each question moves from a problem to a model, '
            f'separates what is established from what is open, and ends with a proposed extension.">{parts}</svg>')


def research_index(root, categories, theorem):
    world, places, crosswalk = _places(root)
    questions = []
    for cat in categories:
        for q in cat.get('children', []):
            page = f"research/{cat['id']}/{q['id']}/index.html"
            ids = [i for i in crosswalk.get(page, []) if i in places and places[i].get('pos')]
            questions.append((cat, q, places[ids[0]] if ids else None))
    seen = [q['id'] for _, q, _ in questions]

    def key(cat, q):   # a question's anchor; qualified by its field when another field uses the same name
        return q['id'] if seen.count(q['id']) == 1 else f"{cat['id']}-{q['id']}"
    pinned = [(c, q, p) for c, q, p in questions if p]
    selected = key(*pinned[0][:2]) if pinned else None
    pins = [(p['pos'][0] / _UNIT, p['pos'][1] / _UNIT, p['name'], key(c, q), _field(places, p['id'])['colour']) for c, q, p in pinned]

    panels = ''
    for cat, q, p in questions:
        field = _field(places, p['id']) if p else None
        k = key(cat, q)
        on_map = f'<a href="../quantum-map/index.html#place={esc(p["id"])}">{esc(p["name"])} on the map</a>' if p else ''
        panels += (f'<section class="question-panel" id="question-{k}" data-panel="{k}" '
                   f'style="--field:var({field["colour"] if field else "--muted"})" aria-labelledby="qh-{k}">'
                   f'<p class="question-field">{esc(field["name"]) if field else ""}{" · " if field else ""}{esc(RESEARCH_FIELDS.get(cat["id"], cat["title"]))}</p>'
                   f'<h2 id="qh-{k}">{esc(q["title"])}</h2><p>{esc(q["summary"])}</p>'
                   f'<p class="question-links"><a class="question-open" href="{cat["id"]}/{q["id"]}/index.html">Read the question →</a>{on_map}</p></section>')
    more = (f'<section id="more" class="research-more" aria-label="Also in research"><ul>'
            f'<li><span>Theorem of the Day</span><a href="{esc(theorem[1])}">{esc(theorem[0])}</a></li>'
            '<li><span>Sources</span><a href="../references/index.html">Bibliography</a></li>'
            '<li><span>People</span><a href="students/index.html">Students and contributions</a></li>'
            '<li><span>Projects</span><a href="projects/index.html">Maps and guides</a></li></ul></section>')
    return ('<link rel="stylesheet" href="research.css"><script defer src="../figure-panels.js"></script>'
            '<div class="research-index"><header class="title-page"><p class="kicker">Research</p>'
            '<h1 id="research-title">Research questions in quantum science</h1></header>'
            '<p id="research-atlas-desc" class="visually-hidden">Each research question is pinned at the place on the map of quantum science it concerns. Select a pin to read the question.</p>'
            '<div id="research-map" data-panels="question-">' + _atlas(world, pins, selected)
            + '<div class="question-panels">' + panels + '</div></div>'
            '<section id="method" class="research-method-wrap" aria-labelledby="method-title"><h2 id="method-title" class="kicker">How each question is developed</h2>'
            + _method() + '</section>' + more + '</div>')
