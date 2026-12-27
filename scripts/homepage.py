"""The homepage opening: an authentic quantum mechanical Mach–Zehnder interferometer experiment."""


def opening():
    return '''<section class="home-opening" aria-labelledby="home-title">
<header class="home-intro">
<p class="eyebrow">Learn · Explore · Research</p>
<h1 id="home-title">Quantum science.<br><em>One idea at a time.</em></h1>
<p>Understand the principles, explore the mathematics, and see what changes when you try an idea for yourself.</p>
<p class="home-description">Courses, interactive experiments, and research explained with care.</p>
<a class="home-primary" href="education/index.html">Explore the courses <span aria-hidden="true">→</span></a>
<a class="home-secondary" href="#latest-news">Read the latest news ↓</a>
</header>
<figure class="home-interference" aria-labelledby="interference-title">
<div class="home-figure-heading"><p class="eyebrow">Experiment · Single-Photon Interference</p><span aria-hidden="true">01</span></div>
<h2 id="interference-title">Mach–Zehnder Interferometer</h2>
<p class="home-figure-intro">Single photons split into a superposition across two arms, acquire an optical phase shift \(\\phi\), and interfere at the second beam splitter. A photon interferes only with itself.</p>

<div class="mzi-stage">
<svg id="mzi-svg" viewBox="0 0 440 250" role="img" aria-labelledby="mzi-svg-title mzi-svg-desc">
<title id="mzi-svg-title">Single-photon Mach–Zehnder interferometer</title>
<desc id="mzi-svg-desc">A single-photon source emits wavepackets through a 50:50 beam splitter BS1, splitting into an upper path with an adjustable phase shifter and a lower path with mirrors. Both paths recombine at beam splitter BS2 and are recorded at detectors D0 and D1.</desc>

<g class="mzi-grid-guides" aria-hidden="true">
<path class="mzi-beam-guide" d="M35 180 H110 V70 H280 M110 180 H280 V70 M280 70 H365 M280 70 V15"/>
</g>

<!-- Optical components -->
<!-- Source -->
<g class="mzi-comp" id="mzi-source-group" transform="translate(14, 168)">
<rect x="0" y="0" width="44" height="24" rx="3" class="mzi-box-housing"/>
<circle cx="44" cy="12" r="3" class="mzi-aperture"/>
<text x="20" y="16" class="mzi-text-label">Source</text>
</g>

<!-- Beam Splitter 1 (BS1) -->
<g class="mzi-comp" id="mzi-bs1-group" transform="translate(110, 180)">
<rect x="-14" y="-14" width="28" height="28" class="mzi-bs-cube"/>
<line x1="-12" y1="-12" x2="12" y2="12" class="mzi-bs-diag"/>
<text x="0" y="27" class="mzi-comp-name">BS₁</text>
</g>

<!-- Mirror 2 (Upper left) -->
<g class="mzi-comp" id="mzi-m2-group" transform="translate(110, 70)">
<line x1="-14" y1="14" x2="14" y2="-14" class="mzi-mirror-line"/>
<text x="-16" y="-8" class="mzi-comp-name">M₂</text>
</g>

<!-- Mirror 1 (Lower right) -->
<g class="mzi-comp" id="mzi-m1-group" transform="translate(280, 180)">
<line x1="-14" y1="14" x2="14" y2="-14" class="mzi-mirror-line"/>
<text x="18" y="16" class="mzi-comp-name">M₁</text>
</g>

<!-- Phase Shifter -->
<g class="mzi-comp" id="mzi-phase-group" transform="translate(170, 57)">
<rect x="0" y="0" width="50" height="26" rx="4" class="mzi-phase-cell"/>
<text x="25" y="17" class="mzi-phase-text" id="mzi-phase-display">φ = 0°</text>
</g>

<!-- Lower path blocker / absorber (toggled) -->
<g class="mzi-comp mzi-blocker" id="mzi-blocker" transform="translate(190, 168)" style="display:none">
<rect x="0" y="0" width="10" height="24" rx="2" class="mzi-blocker-slab"/>
<text x="5" y="34" class="mzi-blocker-label">Blocked</text>
</g>

<!-- Beam Splitter 2 (BS2) -->
<g class="mzi-comp" id="mzi-bs2-group" transform="translate(280, 70)">
<rect x="-14" y="-14" width="28" height="28" class="mzi-bs-cube"/>
<line x1="-12" y1="-12" x2="12" y2="12" class="mzi-bs-diag"/>
<text x="18" y="27" class="mzi-comp-name">BS₂</text>
</g>

<!-- Detector 0 (Output port 0, horizontal) -->
<g class="mzi-comp" id="mzi-d0-group" transform="translate(365, 58)">
<rect x="0" y="0" width="42" height="24" rx="3" class="mzi-det-box" id="mzi-d0-box"/>
<circle cx="0" cy="12" r="3" class="mzi-aperture"/>
<text x="21" y="16" class="mzi-text-label">D₀</text>
<circle cx="0" cy="12" r="14" class="mzi-det-flash" id="mzi-d0-flash" opacity="0"/>
</g>

<!-- Detector 1 (Output port 1, vertical) -->
<g class="mzi-comp" id="mzi-d1-group" transform="translate(268, 0)">
<rect x="0" y="0" width="24" height="25" rx="3" class="mzi-det-box" id="mzi-d1-box"/>
<circle cx="12" cy="25" r="3" class="mzi-aperture"/>
<text x="12" y="16" class="mzi-text-label">D₁</text>
<circle cx="12" cy="25" r="14" class="mzi-det-flash" id="mzi-d1-flash" opacity="0"/>
</g>

<!-- Path annotations -->
<text x="195" y="47" class="mzi-path-annotation">Upper arm · |0⟩</text>
<text x="195" y="202" class="mzi-path-annotation">Lower arm · |1⟩</text>

<!-- Traveling quantum wavepackets / photons -->
<g id="mzi-photons" aria-hidden="true"></g>
</svg>

<div class="mzi-meters" aria-label="Detector probabilities">
<div class="mzi-meter-row">
<div class="mzi-meter-meta">
<span class="mzi-meter-name">Detector D₀ <em>(P = cos²(φ/2))</em></span>
<span class="mzi-meter-val" id="mzi-p0-val">100%</span>
</div>
<div class="mzi-meter-track" role="progressbar" id="mzi-p0-bar" aria-valuenow="100" aria-valuemin="0" aria-valuemax="100" aria-label="Probability of detection at D0">
<div class="mzi-meter-fill mzi-fill-d0" id="mzi-p0-fill" style="width:100%"></div>
</div>
<span class="mzi-count-tag" id="mzi-d0-count">0 clicks</span>
</div>

<div class="mzi-meter-row">
<div class="mzi-meter-meta">
<span class="mzi-meter-name">Detector D₁ <em>(P = sin²(φ/2))</em></span>
<span class="mzi-meter-val" id="mzi-p1-val">0%</span>
</div>
<div class="mzi-meter-track" role="progressbar" id="mzi-p1-bar" aria-valuenow="0" aria-valuemin="0" aria-valuemax="100" aria-label="Probability of detection at D1">
<div class="mzi-meter-fill mzi-fill-d1" id="mzi-p1-fill" style="width:0%"></div>
</div>
<span class="mzi-count-tag" id="mzi-d1-count">0 clicks</span>
</div>
</div>
</div>

<div class="mzi-controls">
<div class="mzi-control-row">
<label for="home-phase" class="mzi-slider-label">Phase shift φ: <output id="home-phase-value" for="home-phase">0°</output></label>
<input id="home-phase" type="range" min="0" max="360" step="1" value="0" aria-describedby="mzi-status-desc">
</div>

<div class="mzi-btn-row">
<div class="mzi-presets" aria-label="Phase presets">
<button type="button" class="mzi-chip-btn" data-phase="0">0° (100% D₀)</button>
<button type="button" class="mzi-chip-btn" data-phase="90">90° (Balanced)</button>
<button type="button" class="mzi-chip-btn" data-phase="180">180° (100% D₁)</button>
</div>
<div class="mzi-actions">
<button type="button" id="mzi-fire-btn" class="mzi-btn mzi-btn-subtle">Emit single photon</button>
<button type="button" id="mzi-pause-btn" class="mzi-btn mzi-btn-subtle" aria-pressed="false">Pause</button>
<label class="mzi-check-label"><input type="checkbox" id="mzi-block-toggle"> Block lower arm</label>
</div>
</div>
</div>

<figcaption>
<p id="mzi-status-desc">At <strong>φ = 0°</strong>, destructive interference completely extinguishes detection at D₁: every single photon emerges at D₀.</p>
<p>Each photon enters in superposition, travels both arms simultaneously, and interferes with itself at the second beam splitter. Blocking an arm destroys the superposition, yielding an equal 50 / 50 distribution at both detectors regardless of φ.</p>
<div class="mzi-fig-links">
<a href="software/tools/single-qubit.html">Single-qubit state visualizer →</a>
<a href="research/foundations-of-quantum-mechanics/composite-quantum-systems/index.html">Why composite systems use tensor products →</a>
</div>
</figcaption>
</figure></section>
<section class="home-learning" aria-labelledby="home-learning-title">
<div class="home-section-heading"><p class="eyebrow">Choose a direction</p><h2 id="home-learning-title">A place to begin.<br>A way to go deeper.</h2></div>
<div class="home-paths">
<a href="education/computing/index.html"><span class="home-path-number">01</span><div><h3>Learn the foundations</h3><p>A guided course from classical computation to quantum algorithms, with worked examples along the way.</p></div><span aria-hidden="true">↗</span></a>
<a href="software/index.html"><span class="home-path-number">02</span><div><h3>Put an idea to the test</h3><p>Change a quantum state, apply an operation, and connect the picture to the calculation.</p></div><span aria-hidden="true">↗</span></a>
<a href="research/index.html"><span class="home-path-number">03</span><div><h3>Follow an open question</h3><p>Explore research through its assumptions, mathematical models, and unanswered questions.</p></div><span aria-hidden="true">↗</span></a>
</div></section>
<div class="section-top home-current"><div><p class="eyebrow">From the field</p><h2>Discoveries &amp; perspectives</h2></div><a href="news/index.html">Visit the news desk ↗</a></div>'''


# ---------------------------------------------------------------------------
# The homepage as a map of the fields of quantum science.
#
# The six fields are the continents of the quantum map (content/quantum-map/world.json), drawn with their
# coastlines and their subfields at the map's own positions, so the homepage is the map's overview. Each
# field has one panel: its description, the courses whose chapters the crosswalk places in it, its research
# questions, and the latest selected papers placed in it. Selecting a field on the map shows its panel.

import html as _html
import itertools as _itertools
import json as _json
import math as _math
from collections import Counter as _Counter

_RESEARCH = {'foundations-of-quantum-mechanics': 'quantum-mechanics', 'quantum-computation': 'quantum-computing',
             'quantum-information': 'quantum-information', 'quantum-technology': 'quantum-technology'}
_UNIT = 64          # map coordinates (0..65536) per SVG unit
_SUB_FONT = 13    # subfield label size, SVG units
_CHAR = 0.56        # average glyph width, in ems, used to keep labels apart


def _esc(s):
    return _html.escape(str(s), quote=True)


def _field_data(root, approved, paper_path):
    qm = root / 'content/quantum-map'
    world = _json.loads((qm / 'world.json').read_text())
    places = {w['id']: w for w in world}
    for f in sorted((qm / 'places').glob('*.json')):
        for p in _json.loads(f.read_text()):
            places[p['id']] = p

    def field(i):
        while i in places and places[i].get('parent'):
            i = places[i]['parent']
        return i if i in places and places[i].get('kind') == 'continent' else None

    crosswalk = _json.loads((qm / 'crosswalk.json').read_text())
    # The courses' pages, with their places, come from the education repository's manifest (scripts/components.py).
    edu = root / 'content/components/education.json'
    edu = _json.loads(edu.read_text()) if edu.is_file() else {'pages': [], 'courses': []}
    crosswalk.update({f'education/{p["href"]}': p['places'] for p in edu['pages'] if p.get('places')})
    votes = {}
    for page, ids in crosswalk.items():
        parts = page.split('/')
        if parts[0] == 'education' and len(parts) > 2:
            votes.setdefault('/'.join(parts[:2]), _Counter()).update(field(i) for i in ids)
    courses = {}
    for c in ({'title': c['title'], 'path': f'education/{c["path"]}'} for c in edu['courses']):
        tally = votes.get('/'.join(c['path'].split('/')[:2]))
        if tally:
            courses.setdefault(tally.most_common(1)[0][0], []).append(c)

    research = {}  # the research questions, from the research repository's manifest (scripts/components.py)
    res = root / 'content/components/research.json'
    for p in (_json.loads(res.read_text())['pages'] if res.is_file() else []):
        fid = _RESEARCH.get(p['href'].split('/')[0])
        if fid and p['kind'] == 'question':
            research.setdefault(fid, []).append((p['title'], f'research/{p["href"]}'))
        if p.get('places'):
            crosswalk[f'research/{p["href"]}'] = p['places']

    papers = {}
    for p in approved:
        for fid in dict.fromkeys(field(i) for i in crosswalk.get(paper_path(p), [])):
            if fid and len(papers.setdefault(fid, [])) < 2:
                papers[fid].append(p)

    subfields = {}
    for p in places.values():
        if p.get('kind') == 'subfield' and p.get('pos'):
            subfields.setdefault(p['parent'], []).append(p)
    # What the site has in each subfield: course chapters and research questions placed in it.
    def subfield(i):
        while i in places and places[i].get('kind') != 'subfield' and places[i].get('parent'):
            i = places[i]['parent']
        return i if places.get(i, {}).get('kind') == 'subfield' else None
    material = {}
    for page, ids in crosswalk.items():
        kind = 0 if page.startswith('education/') else 1 if page.startswith('research/') else None
        if kind is None or page.endswith('/index.html') and kind == 0:
            continue
        for sid in {subfield(i) for i in ids} - {None}:
            material.setdefault(sid, [0, 0])[kind] += 1
    # Threads of the map that pass through two fields join them.
    links = _Counter()
    for t in _json.loads((qm / 'threads.json').read_text()):
        for pair in _itertools.combinations(sorted({field(s[0]) for s in t['stations']} - {None}), 2):
            links[pair] += 1
    return world, courses, research, papers, subfields, material, links


def _centroid(points):
    a = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
        cross = x0 * y1 - x1 * y0
        a += cross
        cx += (x0 + x1) * cross
        cy += (y0 + y1) * cross
    return (cx / (3 * a), cy / (3 * a)) if a else points[0]


def _inside(pt, poly):
    x, y = pt
    hit = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


def _overlaps(a, b, m=0):
    return a[0] < b[2] + m and b[0] < a[2] + m and a[1] < b[3] + m and b[1] < a[3] + m


def _label_boxes(subs, size=None):
    """Place each subfield's label beside its dot, right if it fits, else left, else nudged up or down.

    subs: (x, y, name) or (x, y, name, dot radius) in SVG units. Returns (box, anchor, x, y) per label,
    box = (x0, y0, x1, y1)."""
    size = size or _SUB_FONT
    h = size
    radius = [t[3] if len(t) > 3 else 4 for t in subs]
    dots = [(t[0] - r, t[1] - r, t[0] + r, t[1] + r) for t, r in zip(subs, radius)]
    placed, out = [], {}
    for k, (x, y, name, *_) in sorted(enumerate(subs), key=lambda e: (e[1][1], e[1][0])):
        gap = radius[k] + 3
        w = len(name) * size * _CHAR
        best = None
        for dy in (0, -6, 6, -12, 12, -18, 18, -24, 24):
            for side in (1, -1):
                x0 = x + gap if side == 1 else x - gap - w
                box = (x0, y - h / 2 + dy, x0 + w, y + h / 2 + dy)
                if not any(_overlaps(box, b, 1) for b in placed + [d for j, d in enumerate(dots) if j != k]):
                    best = (box, 'start' if side == 1 else 'end', x + gap * side, y + h * 0.35 + dy)
                    break
            if best:
                break
        best = best or ((x + gap, y - h / 2, x + gap + w, y + h / 2), 'start', x + gap, y + h * 0.35)
        placed.append(best[0])
        out[k] = best
    return [out[k] for k in range(len(subs))]


def _name_spot(name, poly, taken, size, bounds=None):
    """A point inside the region where the field's name, centred there, crosses no subfield label.

    bounds (x0, y0, x1, y1), when given, is the figure's frame: the name never leaves it."""
    first, _, rest = name.partition(' ')
    w = max(len(first), len(rest)) * size * 0.52
    cx, cy = _centroid(poly)
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    best = None
    for gx in range(int(min(xs)), int(max(xs)), 8):
        for gy in range(int(min(ys)), int(max(ys)), 8):
            box = (gx - w / 2, gy - size * 0.8, gx + w / 2, gy + size * 1.45)
            corners = [(box[0], box[1]), (box[2], box[1]), (box[0], box[3]), (box[2], box[3])]
            if not _inside((gx, gy), poly):
                continue
            # Crossing a label costs most, leaving the region next, distance from the centre least.
            clash = sum(max(0, min(box[2], t[2] + 6) - max(box[0], t[0] - 6)) * max(0, min(box[3], t[3] + 6) - max(box[1], t[1] - 6))
                        for t in taken)
            outside = sum(not _inside(c, poly) for c in corners)
            framed = not bounds or (box[0] >= bounds[0] and box[2] <= bounds[2] and box[1] >= bounds[1] and box[3] <= bounds[3])
            d = clash * 100 + outside * 1e5 + (0 if framed else 1e15) + (gx - cx) ** 2 + (gy - cy) ** 2
            if best is None or d < best[0]:
                best = (d, gx, gy)
    return (best[1], best[2]) if best else (cx, cy)


def _plural(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


def _map_svg(world, subfields, selected, material, links, news_markers=False):
    def u(v):
        return v / _UNIT
    xs = [u(p[0]) for c in world for p in c['coastline']]
    ys = [u(p[1]) for c in world for p in c['coastline']]
    pad = 24
    box = (min(xs) - pad, min(ys) - pad, max(xs) - min(xs) + 2 * pad, max(ys) - min(ys) + 2 * pad)
    subs = []
    for c in world:
        for s in subfields.get(c['id'], []):
            n = sum(material.get(s['id'], (0, 0)))
            subs.append((u(s['pos'][0]), u(s['pos'][1]), s, c, n, 3 + 1.3 * _math.sqrt(min(n, 30)) if n else 3.2))
    spots = _label_boxes([(x, y, s['name'], r) for x, y, s, _, _, r in subs], 10 if news_markers else None)
    dot_boxes = [(x - r - 2, y - r - 2, x + r + 2, y + r + 2) for x, y, *_, r in subs]
    taken = [b for b, *_ in spots] + dot_boxes
    regions, names, dots, anchor = '', '', '', {}
    for c in world:
        pts = [(u(x), u(y)) for x, y in c['coastline'][::3]]
        d = 'M' + 'L'.join(f'{x:.0f} {y:.0f}' for x, y in pts) + 'Z'
        on = ' is-selected' if c['id'] == selected else ''
        regions += (f'<a class="fm-region{on}" href="#field-{c["id"]}" data-select="{c["id"]}" style="--field:var({c["colour"]})">'
                    f'<title>{_esc(c["name"])}</title><path d="{d}"/></a>')
        first, _, rest = c['name'].partition(' ')
        for cls, size, avoid in (('fm-wide', 26, taken), ('fm-narrow', 44, dot_boxes)):
            nx, ny = _name_spot(c['name'], pts, avoid, size, (box[0], box[1], box[0] + box[2], box[1] + box[3]))
            if cls == 'fm-wide':
                w = max(len(first), len(rest)) * size * 0.52
                taken.append((nx - w / 2, ny - size * 0.8, nx + w / 2, ny + size * 1.45))
                anchor[c['id']] = (nx, ny + size * 0.35)
            names += (f'<text class="fm-name {cls}" x="{nx:.0f}" y="{ny:.0f}" text-anchor="middle" style="--field:var({c["colour"]})">'
                      f'<tspan class="fm-kicker">{_esc(first)}</tspan><tspan x="{nx:.0f}" dy="1.1em">{_esc(rest)}</tspan></text>')
    # Threads between fields, drawn only for the selected field: a bowed line, thicker for more threads.
    arcs, top = '', max(links.values(), default=1)
    for (a, b), n in sorted(links.items()):
        if a not in anchor or b not in anchor:
            continue
        (x0, y0), (x1, y1) = anchor[a], anchor[b]
        length = _math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / length, (y1 - y0) / length
        x0, y0, x1, y1 = x0 + ux * 46, y0 + uy * 46, x1 - ux * 46, y1 - uy * 46   # stop short of the names
        cx, cy = (x0 + x1) / 2 - uy * length * 0.14, (y0 + y1) / 2 + ux * length * 0.14
        arcs += (f'<path class="fm-link" data-touches="{a} {b}" d="M{x0:.0f} {y0:.0f}Q{cx:.0f} {cy:.0f} {x1:.0f} {y1:.0f}" '
                 f'stroke-width="{0.8 + 2.4 * n / top:.1f}"><title>{_plural(n, "thread")} of the map run through both fields</title></path>')
    for (x, y, s, c, n, r), (_, side, tx, ty) in zip(subs, spots):
        if news_markers:
            dots += (f'<a class="fm-sub" href="#article-{_esc(s["id"])}" data-select="{_esc(s["id"])}" '
                     f'aria-label="{_esc(s["title"])} — {_esc(s["place"])}">'
                     f'<title>{_esc(s["title"])} — {_esc(s["place"])}</title>'
                     f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" style="--field:var({c["colour"]})"/>'
                     f'<text x="{tx:.0f}" y="{ty:.0f}" text-anchor="{side}">{_esc(s["name"])}</text></a>')
        else:
            ch, qs = material.get(s['id'], (0, 0))
            held = ', '.join(t for t in (ch and _plural(ch, 'course chapter'), qs and _plural(qs, 'research question')) if t) or 'nothing on this site yet'
            dots += (f'<a class="fm-sub{"" if n else " is-empty"}" href="quantum-map/index.html#place={_esc(s["id"])}">'
                     f'<title>{_esc(s["name"])}: {held}</title><circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" '
                     f'style="--field:var({c["colour"]})"/><text x="{tx:.0f}" y="{ty:.0f}" text-anchor="{side}">{_esc(s["name"])}</text></a>')
    return (f'<svg class="fields-map" viewBox="{box[0]:.0f} {box[1]:.0f} {box[2]:.0f} {box[3]:.0f}" role="img" '
            f'aria-labelledby="home-title">{regions}<g class="fm-links">{arcs}</g>'
            f'<g class="fm-names" aria-hidden="true">{names}</g><g class="fm-dots">{dots}</g></svg>')


def fields_home(root, approved, paper_path, relative):
    """The homepage body: the map of the six fields beside the panel of the selected field."""
    if not (root / 'content/quantum-map/world.json').exists():   # a site without the map: plain section links
        return ('<section class="home-fields" aria-labelledby="home-title"><h1 id="home-title">Fields of quantum science</h1><p>'
                + ' · '.join(f'<a href="{p}">{t}</a>' for t, p in (('Courses', 'education/index.html'), ('Research', 'research/index.html'),
                                                                   ('Map', 'quantum-map/index.html'), ('News', 'news/index.html')))
                + '</p></section>')
    world, courses, research, papers, subfields, material, links = _field_data(root, approved, paper_path)
    names = {w['id']: w['name'] for w in world}
    centre = next((w for w in world if w['pos'] == [32768, 32768]), world[0])
    panels = ''
    for f in [centre, *(w for w in world if w is not centre)]:
        fid = f['id']
        rows = []
        if courses.get(fid):
            rows.append(('Courses', ''.join(f'<li><a href="{_esc(c["path"])}">{_esc(c["title"])}</a></li>' for c in courses[fid])))
        if research.get(fid):
            rows.append(('Research', ''.join(f'<li><a href="{_esc(p)}">{_esc(t)}</a></li>' for t, p in research[fid])))
        partners = sorted(((n, b if a == fid else a) for (a, b), n in links.items() if fid in (a, b)), reverse=True)
        if partners:
            rows.append(('Linked fields', ''.join(
                f'<li><a href="#field-{o}" data-select="{o}">{_esc(names[o])}</a> <span class="field-count" title="Threads of the map that run through both fields">{_plural(n, "thread")} in common</span></li>'
                for n, o in partners)))
        if papers.get(fid):
            rows.append(('Recent papers', ''.join(
                f'<li><a href="{_esc(relative(paper_path(p), "index.html"))}">{_esc(p["title"])}</a></li>' for p in papers[fid])))
        panels += (f'<section class="field-panel" id="field-{fid}" data-panel="{fid}" style="--field:var({f["colour"]})" aria-labelledby="h-{fid}">'
                   f'<h2 id="h-{fid}">{_esc(f["name"])}</h2><p>{_esc(f["summary"])}</p>'
                   + ''.join(f'<h3>{k}</h3><ul>{v}</ul>' for k, v in rows)
                   + f'<p class="field-open"><a href="quantum-map/index.html#place={fid}">{_esc(f["name"])} on the map →</a></p></section>')
    return ('<section class="home-fields" data-panels="field-" data-stack="860" aria-labelledby="home-title"><h1 id="home-title" class="visually-hidden">Fields of quantum science</h1>'
            '<div class="fields-layout"><div class="fields-figure">' + _map_svg(world, subfields, centre['id'], material, links)
            + '</div><div class="field-panels">' + panels + '</div></div></section>')
