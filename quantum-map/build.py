#!/usr/bin/env python3
"""Quantum map builder; see content/quantummap.md (design) and content/quantummap-daily.md (daily procedure).

    python3 quantum-map/build.py place [--relocate ID]   give new places a frozen position
    python3 quantum-map/build.py resurvey [--root ID --anchor ID --anchor-angle DEG]   redraw the onion (§B8)
    python3 quantum-map/build.py check                   every validation gate
    python3 quantum-map/build.py report                  coverage, frontier and problems
    python3 quantum-map/build.py find TERM               search ids, names and aliases
    python3 quantum-map/build.py suggest-links           site pages whose titles name a place they are not linked to
    python3 quantum-map/build.py preview OUT.svg [--zoom Z] [--center ID]
    python3 quantum-map/build.py add-continent ID NAME X Y RADIUS --colour TOKEN
    python3 quantum-map/build.py synthetic DIR [--places N]   a throwaway test world for performance work
    python3 quantum-map/build.py                         site build step (run by scripts/build_all.py)

The site build step never assigns positions; it fails if any place lacks one. It writes tiles/ and index.html.
"""
import argparse
import hashlib
import html
import itertools
import json
import math
import random
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'content/quantum-map'
WORLD = 65536
MAX_ZOOM = 14
SEA_CHANNEL = 1500  # least distance between a coastline and the world's edge
KINDS = {'continent': 0, 'subfield': 2, 'topic': 4, 'concept': 6, 'result': 8, 'algorithm': 8, 'protocol': 8,
         'code': 8, 'experiment': 8, 'platform': 8, 'detail': 10}
STATUSES = ['stub', 'described', 'connected', 'linked', 'paged']
# How settled a result is (§A4 Theorems, roadmap R1); every result has one, and only results do.
STANDINGS = {
    'proved': 'proved: a published proof, refereed or in a standard text',
    'conditional': 'proved assuming a named conjecture, recorded in assumes',
    'demonstrated': 'shown by experiment or by a published numerical study',
    'announced': 'a preprint or claim not yet refereed or independently checked',
    'conjectured': 'stated but neither proved nor confirmed: a conjecture, or a proposed model awaiting test',
    'refuted': 'claimed, then disproved or withdrawn',
}
TOPIC_TYPES = ['area', 'method', 'object', 'principle']   # what a topic is (§A2); drawn as the marker's colour and shape
KEYS = ['id', 'name', 'aliases', 'kind', 'type', 'area', 'parent', 'also_in', 'minzoom', 'pos', 'colour', 'coastline', 'summary',
        'standing', 'assumes', 'prereqs', 'related', 'effort', 'resources', 'page', 'sources', 'notes', 'children_complete', 'status',
        'former_ids', 'added', 'updated']
LISTS = ['aliases', 'also_in', 'prereqs', 'related', 'resources', 'sources', 'former_ids']
ID = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')
PLACEHOLDER = re.compile(r'is included under|is a topic in|\bthis (topic|concept)\b|\bvarious\b|\betc\.', re.I)
RELOCATED = re.compile(r'Relocated `([a-z0-9-]+)`')
PAGE_SKIP = {'.git', '_site', '_video', 'content', 'node_modules', 'quantum-map', 'website-map', 'templates',
             'tests', 'vendor', 'source', '.github'}


def spacing(zoom):
    """Least distance, in world units, between two places visible at this zoom: 48 px on screen."""
    return 48 * 256 / 2 ** zoom


# Geometry -------------------------------------------------------------------------------------------------------

def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def segment_distance(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = dx * dx + dy * dy
    t = 0 if not length else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / length))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def contains(poly, p):
    x, y, inside = p[0], p[1], False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i - 1], poly[i]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    return inside


def signed_distance(poly, p):
    """Distance from p to the polygon's border: positive inside, negative outside."""
    if len(poly) < 3:
        return -math.inf
    d = min(segment_distance(p, poly[i - 1], poly[i]) for i in range(len(poly)))
    return d if contains(poly, p) else -d


def clip(poly, keep, away):
    """Keep the part of poly nearer to point keep than to point away (Sutherland–Hodgman, one half-plane)."""
    nx, ny = away[0] - keep[0], away[1] - keep[1]
    mx, my = (keep[0] + away[0]) / 2, (keep[1] + away[1]) / 2
    side = lambda q: (q[0] - mx) * nx + (q[1] - my) * ny
    out = []
    for i in range(len(poly)):
        a, b = poly[i - 1], poly[i]
        sa, sb = side(a), side(b)
        if sb <= 0:
            if sa > 0:
                t = sa / (sa - sb)
                out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
            out.append(b)
        elif sa <= 0:
            t = sa / (sa - sb)
            out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    return out


def area(poly):
    return abs(sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(len(poly)))) / 2


def union_outline(polys):
    """The outline of a union of Voronoi cells that share whole edges: every edge two cells share cancels, the rest
    chain into loops. Returns the largest loop (a subfield split by another's topics keeps its main piece)."""
    key = lambda p: (round(p[0], 1), round(p[1], 1))
    edges = Counter()
    for poly in polys:
        for i in range(len(poly)):
            a, b = key(poly[i - 1]), key(poly[i])
            if a != b:
                edges[(a, b)] += 1
    rest = {}
    for (a, b), n in edges.items():
        if (b, a) not in edges:
            rest.setdefault(a, []).append(b)
    loops = []
    while rest:
        start = next(iter(rest))
        loop, at = [start], start
        while True:
            nxt = rest[at].pop()
            if not rest[at]:
                del rest[at]
            if nxt == start or nxt not in rest:
                break
            loop.append(nxt)
            at = nxt
        if len(loop) >= 3:
            loops.append(loop)
    return max(loops, key=area) if loops else []


def coastline(center, radius, seed, points=128):
    """An irregular, star-shaped closed coastline, reproducible from its seed."""
    rng = random.Random(seed)
    harmonics = [(2, .10), (3, .07), (4, .05), (6, .03), (9, .02), (13, .012)]
    phases = [rng.uniform(0, 2 * math.pi) for _ in harmonics]
    poly = []
    for i in range(points):
        t = 2 * math.pi * i / points
        r = radius * (1 + sum(a * math.sin(k * t + ph) for (k, a), ph in zip(harmonics, phases)))
        poly.append([round(center[0] + r * math.cos(t)), round(center[1] + r * math.sin(t))])
    return poly


def coast_gap(a, b):
    """Least distance between two coastlines; negative if they overlap."""
    if any(contains(b, p) for p in a) or any(contains(a, p) for p in b):
        return -1
    return min(min(segment_distance(p, b[i - 1], b[i]) for i in range(len(b))) for p in a)


def seed_of(text):
    return int(hashlib.sha256(text.encode()).hexdigest()[:16], 16)


class Grid:
    """Spatial hash of placed points for radius queries."""
    CELL = 1024

    def __init__(self):
        self.cells = defaultdict(list)

    def add(self, pid, pos):
        self.cells[(int(pos[0] // self.CELL), int(pos[1] // self.CELL))].append((pid, pos))

    def near(self, pos, radius):
        r = int(radius // self.CELL) + 1
        cx, cy = int(pos[0] // self.CELL), int(pos[1] // self.CELL)
        for ix in range(cx - r, cx + r + 1):
            for iy in range(cy - r, cy + r + 1):
                yield from self.cells.get((ix, iy), ())


# Data -----------------------------------------------------------------------------------------------------------

class Map:
    def __init__(self, world, files, layout=None, threads=None, arguments=None, strategies=None):
        """world: list of continents; files: {continent id: list of places}; layout: the onion survey's
        parameters (layout.json), or None for the plain placement score; threads: the deep ideas that run through
        many places (threads.json, §A4 Threads); arguments: the proof moves that decide results in several places
        (arguments.json, §A4 Arguments); strategies: the proof strategies shared by theorems in different fields
        (strategies.json, §A4 Strategies)."""
        self.world, self.files, self.layout, self.threads = world, files, layout, threads or []
        self.arguments = arguments or []
        self.strategies = strategies or []
        self.papers = {}  # approved papers that arguments may cite: id -> {title, methods}; load() fills it
        self.places, self.home, self.duplicates = {}, {}, []
        for home, entries in [('world', world)] + sorted(files.items()):
            for place in entries:
                pid = place.get('id')
                if pid in self.places:
                    self.duplicates.append(pid)
                self.places[pid] = place
                self.home[pid] = home
        self.refresh()

    def refresh(self):
        self.children = defaultdict(list)
        for pid, place in self.places.items():
            if place.get('parent') in self.places:
                self.children[place['parent']].append(pid)
        self._territory = {}

    def placed(self, pid):
        return 'pos' in self.places[pid]

    def ancestors(self, pid):
        seen, chain = {pid}, []
        while (parent := self.places[pid].get('parent')) in self.places and parent not in seen:
            chain.append(parent)
            seen.add(parent)
            pid = parent
        return chain

    def continent(self, pid):
        chain = [pid] + self.ancestors(pid)
        return chain[-1]

    def subfield(self, pid):
        """The subfield a place lies in (itself if it is one), or its continent above the subfield level."""
        for a in [pid] + self.ancestors(pid):
            if self.places[a]['kind'] in ('subfield', 'continent'):
                return a
        return pid

    def topic(self, pid):
        """The topic a theorem or finer place sits in (itself if it is a topic or coarser)."""
        for a in [pid] + self.ancestors(pid):
            if self.places[a]['kind'] in ('topic', 'subfield', 'continent'):
                return a
        return pid

    def depth(self, pid):
        return len(self.ancestors(pid))

    def descendants(self, pid):
        out, stack = [], list(self.children[pid])
        while stack:
            child = stack.pop()
            out.append(child)
            stack.extend(self.children[child])
        return out

    def trajectory(self):
        """True when any field is laid out as learning trajectories (§A3)."""
        return bool(self.layout) and bool(self.layout.get('trees'))

    def tree_field(self, field):
        """True when this field's topics are placed by its learning tree (§A3); the other fields keep the onion."""
        return bool(self.layout) and field in self.layout.get('trees', [])

    def territory(self, pid):
        """The polygon a place owns: its continent's coastline cut down by the Voronoi cells of each ancestry level.

        In a trajectory survey a topic's cell is taken among all the topics of its field, since subfields interleave
        along learning paths, and a subfield owns the union of its topics' cells (its largest piece)."""
        if pid not in self._territory:
            place = self.places[pid]
            kind = place.get('kind')
            if kind == 'continent':
                poly = [tuple(p) for p in place.get('coastline', [])]
            elif kind == 'topic' and self.placed(pid) and self.tree_field(self.continent(pid)):
                field = self.continent(pid)
                poly = [tuple(p) for p in self.places[field].get('coastline', [])]
                for other in self.field_topics(field):
                    if other != pid and self.places[other]['pos'] != place['pos']:
                        poly = clip(poly, place['pos'], self.places[other]['pos'])
            elif kind == 'subfield' and self.tree_field(self.continent(pid)) and any(self.placed(t) for t in self.children[pid]):
                poly = union_outline([self.territory(t) for t in self.children[pid]
                                      if self.places[t].get('kind') == 'topic' and self.placed(t)])
            else:
                poly = self.territory(place['parent'])
                for sib in self.children[place['parent']]:
                    if sib != pid and self.placed(sib) and self.places[sib]['pos'] != place['pos']:
                        poly = clip(poly, place['pos'], self.places[sib]['pos'])
            self._territory[pid] = poly
        return self._territory[pid]

    def field_topics(self, field):
        """The placed topics of a field, in any of its subfields."""
        if not hasattr(self, '_field_topics') or self._field_topics[0] is not self._territory:
            index = defaultdict(list)
            for x, p in self.places.items():
                if p.get('kind') == 'topic' and 'pos' in p:
                    index[self.continent(x)].append(x)
            self._field_topics = (self._territory, index)
        return self._field_topics[1][field]

    def breadcrumb(self, pid):
        return ' › '.join(self.places[a]['name'] for a in reversed(self.ancestors(pid)))

    def grid(self):
        grid = Grid()
        for pid, place in self.places.items():
            if 'pos' in place:
                grid.add(pid, place['pos'])
        return grid


def load(data=DATA):
    world = json.loads((data / 'world.json').read_text())
    files = {path.stem: json.loads(path.read_text()) for path in sorted((data / 'places').glob('*.json'))}
    layout, threads, arguments = data / 'layout.json', data / 'threads.json', data / 'arguments.json'
    strategies = data / 'strategies.json'
    m = Map(world, files, json.loads(layout.read_text()) if layout.is_file() else None,
            json.loads(threads.read_text()) if threads.is_file() else None,
            json.loads(arguments.read_text()) if arguments.is_file() else None,
            json.loads(strategies.read_text()) if strategies.is_file() else None)
    m.papers = paper_index()
    return m


def paper_index(root=ROOT):
    """Approved papers by id, with the title and technique names that an argument's paper use cites."""
    out = {}
    for path in sorted((root / 'content/papers').glob('*.json')):
        d = json.loads(path.read_text())
        if d.get('status') == 'approved' and d.get('id'):
            out[d['id']] = {'title': d.get('title', ''), 'methods': [x.get('technique', '') for x in d.get('methods') or []]}
    return out


def dump(entries):
    """One key per line with compact values, so a change to a place is a one-line diff."""
    def ordered(place):
        return [k for k in KEYS if k in place] + sorted(k for k in place if k not in KEYS)
    blocks = []
    for place in entries:
        lines = [f'    {json.dumps(k)}: {json.dumps(place[k], ensure_ascii=False)}' for k in ordered(place)]
        blocks.append('  {\n' + ',\n'.join(lines) + '\n  }')
    return '[\n' + ',\n'.join(blocks) + '\n]\n' if blocks else '[]\n'


def save(m, data=DATA):
    (data / 'world.json').write_text(dump(m.world))
    (data / 'places').mkdir(parents=True, exist_ok=True)
    for cid, entries in m.files.items():
        (data / 'places' / f'{cid}.json').write_text(dump(entries))
    if m.layout:
        (data / 'layout.json').write_text(json.dumps(m.layout, indent=2, ensure_ascii=False) + '\n')


# Placement ------------------------------------------------------------------------------------------------------

def candidates(m, pid, rng, wanted=240, draws=2500):
    poly = m.territory(home_of(m, pid))
    if len(poly) < 3:
        return []
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    found = []
    for _ in range(draws):
        p = (round(rng.uniform(min(xs), max(xs))), round(rng.uniform(min(ys), max(ys))))
        if contains(poly, p):
            found.append(p)
            if len(found) == wanted:
                break
    return found


def home_of(m, pid):
    """The place whose territory a place must lie in: its parent, or for a topic in a trajectory survey its field."""
    place = m.places[pid]
    if place.get('kind') == 'continent':
        return pid
    return m.continent(pid) if place.get('kind') == 'topic' and m.tree_field(m.continent(pid)) else place['parent']


def valid(m, grid, pid, c, zoom):
    place = m.places[pid]
    parent = place['parent']
    border = signed_distance(m.territory(home_of(m, pid)), c)
    if border < spacing(zoom) / 2:
        return None
    for other, pos in grid.near(c, spacing(zoom)):
        if other != pid and dist(c, pos) < spacing(max(zoom, m.places[other]['minzoom'])):
            return None
    # A new sibling must not take ground from under places already standing in its siblings' territories (for a
    # topic in a trajectory survey, every topic of its field is a sibling: their cells divide the field).
    rivals = m.field_topics(m.continent(pid)) if place.get('kind') == 'topic' and m.tree_field(m.continent(pid)) \
        else m.children[parent]
    for sib in rivals:
        if sib == pid or not m.placed(sib):
            continue
        s = m.places[sib]['pos']
        gap = dist(c, s)
        for d in [sib] + m.descendants(sib):
            if m.placed(d):
                q = m.places[d]['pos']
                if (dist(q, c) ** 2 - dist(q, s) ** 2) / (2 * gap) < spacing(m.places[d]['minzoom']) / 2:
                    return None
    return border


def score(m, pid, c, zoom, border):
    if m.places[pid]['kind'] == 'topic' and m.tree_field(m.continent(pid)):
        return tree_score(m, pid, c, zoom, border)
    if m.layout and m.places[pid]['kind'] == 'topic':
        return onion_score(m, pid, c, zoom, border)
    place = m.places[pid]
    parent = m.places[place['parent']]
    s = spacing(zoom)
    neighbours = [parent['pos']] + [m.places[x]['pos'] for x in m.children[place['parent']]
                                     if x != pid and m.placed(x)]
    clearance = min(min(dist(c, q) for q in neighbours), 1.6 * s, 2 * border)
    linked = [m.places[x]['pos'] for x in place.get('prereqs', []) + place.get('related', [])
              if x in m.places and m.placed(x) and m.continent(x) == m.continent(pid)]
    pull = sum(dist(c, q) for q in linked) / len(linked) if linked else 0
    return clearance - 0.15 * dist(c, parent['pos']) - 0.4 * pull


def tree_score(m, pid, c, zoom, border):
    """A new topic in a trajectory survey (§A5 Placement): one generation outward of its main prerequisite in its
    field (the latest in learning), in that prerequisite's direction, so it extends that branch; with none, on the
    field's first ring in the middle of its sector."""
    place, centre = m.places[pid], m.layout['centre']
    field = m.continent(pid)
    s = spacing(zoom)
    rivals = [m.places[x]['pos'] for x in m.field_topics(field) if x != pid]
    clearance = min([dist(c, q) for q in rivals] + [1.6 * s, 2 * border])
    mains = [q for q in place.get('prereqs', []) if q in m.places and m.placed(q) and m.continent(q) == field
             and m.places[q]['kind'] == 'topic']
    if mains:
        q = m.places[max(mains, key=lambda q: (m.steps.get(q, 0), -place['prereqs'].index(q)))]['pos']
        a = math.atan2(q[1] - centre[1], q[0] - centre[0])
        r = dist(q, centre) + m.layout['gaps'][field]
    else:
        lo, hi = (math.radians(v) for v in m.layout['sectors'][field])
        a, r = (lo + hi) / 2, m.layout['starts'][field]
    target = (centre[0] + r * math.cos(a), centre[1] + r * math.sin(a))
    return clearance - dist(c, target)


def onion_score(m, pid, c, zoom, border):
    """A topic's score in the onion (§A5 Placement): on the ring for its prerequisite steps, near the places it is
    linked to, and turned toward the fields of everything that builds on it."""
    place, centre = m.places[pid], m.layout['centre']
    s = spacing(zoom)
    siblings = [m.places[x]['pos'] for x in m.children[place['parent']] if x != pid and m.placed(x)]
    clearance = min([dist(c, q) for q in siblings] + [1.6 * s, 2 * border])
    linked = [m.places[x]['pos'] for x in place.get('prereqs', []) + place.get('related', [])
              if x in m.places and m.placed(x)]
    pull = sum(dist(c, q) for q in linked) / len(linked) if linked else 0
    r = ring_radius(m, pid)
    face = m.facing[pid]
    target = (centre[0] + r * math.cos(face), centre[1] + r * math.sin(face))
    return clearance - 2.0 * abs(dist(c, centre) - r) - 0.5 * pull - 1.0 * dist(c, target)


def steps(m):
    """Prerequisite steps from the map's root: 1 + the longest chain of topic prerequisites below each topic."""
    topics = {pid for pid, p in m.places.items() if p.get('kind') == 'topic'}
    memo, visiting = {}, set()

    def walk(pid):
        if pid not in memo:
            if pid in visiting:  # a cycle; check reports it
                return 1
            visiting.add(pid)
            memo[pid] = 1 + max([walk(q) for q in m.places[pid].get('prereqs', []) if q in topics] or [0])
            visiting.discard(pid)
        return memo[pid]
    return {pid: walk(pid) for pid in topics}


def ring_radius(m, pid):
    return m.layout['step'] * (m.steps.get(pid, 1) - .5)


def prepare_onion(m):
    """Cache each topic's steps, and the direction it faces: the mean direction of the field sectors of everything
    that builds on it (its own field's sector if nothing does yet)."""
    m.steps = steps(m)
    centre = m.layout['centre']
    mid = {c: math.radians(sum(a) / 2) for c, a in m.layout['sectors'].items()}
    for c in m.world:
        mid.setdefault(c['id'], math.atan2(c['pos'][1] - centre[1], c['pos'][0] - centre[0]))
    after = {pid: set() for pid in m.steps}
    for pid in sorted(m.steps, key=lambda x: -m.steps[x]):
        for q in m.places[pid].get('prereqs', []):
            if q in after:
                after[q] |= after[pid] | {pid}
    m.facing = {}
    for pid, later in after.items():
        if later:
            vx = sum(math.cos(mid[m.continent(y)]) for y in later)
            vy = sum(math.sin(mid[m.continent(y)]) for y in later)
            m.facing[pid] = math.atan2(vy, vx)
        else:
            m.facing[pid] = mid[m.continent(pid)]


def place_new(m, relocate=()):
    """Give every place without a position one inside its parent's territory. Returns (placed, raised, failed)."""
    for pid in relocate:
        if m.descendants(pid):
            raise SystemExit(f'{pid} has places inside its territory; relocate only places without children.')
        m.places[pid].pop('pos', None)
    m.refresh()
    if m.layout:
        prepare_onion(m)
    level = getattr(m, 'steps', {}) if m.layout else {}
    queue = sorted((pid for pid, p in m.places.items() if 'pos' not in p),
                   key=lambda pid: (m.places[pid].get('minzoom', 99), m.depth(pid), level.get(pid, 0), pid))
    placed, raised, failed = [], [], []
    grid = m.grid()
    for pid in queue:
        place = m.places[pid]
        if place.get('kind') == 'continent':
            failed.append((pid, 'continents are added with add-continent'))
            continue
        if not m.placed(place['parent']):
            failed.append((pid, f'parent {place["parent"]} has no position'))
            continue
        zoom, rng, best = place['minzoom'], random.Random(seed_of(pid)), None
        wide = m.layout and place.get('kind') == 'topic'   # onion cells are large and irregular: sample more
        while zoom <= MAX_ZOOM:
            options = []
            for c in (candidates(m, pid, rng, 400, 6000) if wide else candidates(m, pid, rng)):
                border = valid(m, grid, pid, c, zoom)
                if border is not None:
                    options.append((score(m, pid, c, zoom, border), c))
            if options:
                best = max(options, key=lambda o: (o[0], -o[1][0], -o[1][1]))[1]
                break
            zoom += 1
        if best is None:
            failed.append((pid, 'no room in the parent territory at any zoom'))
            continue
        if zoom != place['minzoom']:
            raised.append((pid, place['minzoom'], zoom))
            place['minzoom'] = zoom
        place['pos'] = list(best)
        grid.add(pid, place['pos'])
        if m.trajectory() and place.get('kind') != 'topic':   # a place below a topic changes no topic's cell
            m._territory = {k: v for k, v in m._territory.items()
                            if m.places[k]['kind'] in ('continent', 'subfield', 'topic')}
        else:
            m._territory = {}
        placed.append(pid)
    return placed, raised, failed


# Survey (the onion) ---------------------------------------------------------------------------------------------

BORDER_GAP = 14  # units between two coastlines that share a border


def linspace(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def wobble(seed, harmonics=((3, .012), (5, .008), (9, .004))):
    """A smooth periodic offset, reproducible from its seed: what makes borders look drawn rather than ruled."""
    rng = random.Random(seed_of(seed))
    phases = [rng.uniform(0, 2 * math.pi) for _ in harmonics]
    return lambda t: sum(a * math.sin(k * t + p) for (k, a), p in zip(harmonics, phases))


def links(place):
    return place.get('prereqs', []) + place.get('related', [])


def survey(m, root, anchor, anchor_angle, date, trees=()):
    """Redraw the world as an onion (§A3): ring k holds every topic k prerequisite steps from the root, whatever its
    field. The root field fills the core (the steps that hold nothing else) and continues outward as its own
    sector; every other field is a sector of the outer rings. Fields share borders. Subfields are re-sited among
    their topics, then every place below a subfield is placed again by the onion score. Moves every place but
    the root's capital; record it in LOG.md as `Re-surveyed the map on DATE` (§B8)."""
    cx = cy = WORLD // 2
    centre = (cx, cy)
    polar = lambda r, t: (cx + r * math.cos(t), cy + r * math.sin(t))
    for p in m.places.values():
        if p['kind'] not in ('continent', 'subfield'):
            p.pop('pos', None)
    level = steps(m)
    topics = list(level)
    field = {x: m.continent(x) for x in topics}
    core = max(1, min([level[x] for x in topics if field[x] != root] or [2]) - 1)
    top = max(level.values())
    step = (cx - 1500 - 1900) / (top + .5)
    r_core = step * (core + .5)

    # Sectors: the root's (its topics beyond the core) and one per other field, as wide as their share of the
    # topics outside the core (zoom absorbs crowding); ordered so neighbours share the most roads.
    fields = [c['id'] for c in m.world]
    outer = {c: [x for x in topics if field[x] == c and level[x] > core] for c in fields}
    total = sum(len(v) + 2 for v in outer.values())
    width = {c: (len(outer[c]) + 2) / total * 2 * math.pi for c in fields}
    traffic = Counter()
    for x in topics:
        for q in links(m.places[x]):
            if q in field and field[q] != field[x]:
                traffic[frozenset((field[q], field[x]))] += 1
    rest = [c for c in fields if c != root]
    order = max(([root, *p] for p in itertools.permutations(rest)),
                key=lambda o: sum(traffic[frozenset((o[i], o[(i + 1) % len(o)]))] for i in range(len(o))))
    start = math.radians(anchor_angle) - sum(width[c] for c in order[:order.index(anchor)]) - width[anchor] / 2
    sector = {}
    for c in order:
        sector[c] = (start, start + width[c])
        start += width[c]

    # Coastlines: a wavy core disk; the root's polygon is the disk plus its sector (a keyhole); every other
    # field is a ring sector. Shared borders are one wavy line, offset half the gap to each side.
    disk_wave = wobble(root + '/coast')
    r_disk = lambda t: r_core * (1 + disk_wave(t))
    sides = {c: (lambda r, b=sector[c][0], w=wobble(c + '/side'): b + w(r / 3000)) for c in order}

    def foot(c):  # where a side border leaves the disk
        r = r_core
        for _ in range(30):
            r = r_disk(sides[c](r)) + BORDER_GAP
        return r

    def side(c, r0, r1, offset):
        radii = [r0] + [k * 250 for k in range(int(r0 // 250) + 1, int(r1 // 250) + 1) if r0 < k * 250 < r1] + [r1]
        return [polar(r, sides[c](r) + offset / r) for r in radii]

    world, reach = {c['id']: c for c in m.world}, {}
    for i, c in enumerate(order):
        nxt = order[(i + 1) % len(order)]
        lift = 2 * math.pi if nxt == order[0] else 0
        r_out = min(max(step * (max([level[x] for x in outer[c]] or [core]) + .6) + 1400, r_core + 7500),
                    cx - 2400)
        reach[c] = r_out
        rim_wave = wobble(c + '/coast', ((2, .012), (3, .008), (5, .005), (8, .0025)))
        rim_r = lambda t: min(r_out * (1 + rim_wave(t)), cx - 1550)

        def edge(s):
            r = r_out
            for _ in range(30):
                r = rim_r(s(r))
            return r
        e0, e1, f0, f1 = edge(sides[c]), edge(sides[nxt]), foot(c), foot(nxt)
        left, right = side(c, f0, e0, BORDER_GAP / 2), side(nxt, f1, e1, -BORDER_GAP / 2)
        t0, t1 = sides[c](e0), sides[nxt](e1) + lift
        if t1 < t0:
            t1 += 2 * math.pi
        rim = []
        for t in linspace(t0, t1, 120)[1:-1]:
            r = rim_r(t)
            lo, hi = sides[c](r) + 3 * BORDER_GAP / r, sides[nxt](r) + lift - 3 * BORDER_GAP / r
            if hi < lo - math.pi:
                hi += 2 * math.pi
            rim.append(polar(r, min(max(t, lo), hi)))
        ti0, ti1 = sides[c](f0), sides[nxt](f1)
        if ti1 < ti0:
            ti1 += 2 * math.pi
        if c == root:  # back round the disk the long way, just inside its edge
            inner = [polar(r_disk(t) - BORDER_GAP / 2, t) for t in linspace(ti1, ti0 + 2 * math.pi, 400)[1:-1]]
            left = [polar(r_disk(ti0) - BORDER_GAP / 2, ti0 + BORDER_GAP / f0)] + left[1:]
            right = [polar(r_disk(ti1) - BORDER_GAP / 2, ti1 - BORDER_GAP / f1)] + right[1:]
        else:
            inner = [polar(r_disk(t) + BORDER_GAP / 2, t) for t in linspace(ti1, ti0, 120)[1:-1]]
        world[c]['coastline'] = [[round(x), round(y)] for x, y in left + rim + right[::-1] + inner]
    world[root]['pos'] = [cx, cy]
    m._territory = {}

    trees = [c for c in order if c in set(trees)]
    # Subfields: ordered across their field's sector by the roads between them and toward the fields they trade
    # with; each sited near the median ring of its topics, so a subfield is a compact cell among its topics.
    mid = {c: sum(sector[c]) / 2 for c in order}
    capitals = [centre]
    sites_all = [centre]
    for c in order:
        lo, hi = sector[c]
        subs = sorted(s for s in m.children[c] if m.places[s]['kind'] == 'subfield')
        if not subs or c in trees:   # a learning-tree field sites its subfields among its own topics, below
            continue
        aim = subfield_angles(m, c, subs, lo, hi, mid, field)
        coast = [tuple(p) for p in world[c]['coastline']]
        grid = [polar(r, t) for r in range(3300, int(reach[c]), 250) for t in linspace(lo, hi, 90)]
        grid = [p for p in grid if signed_distance(coast, p) > spacing(2) / 2 + 250]
        sites = [centre]
        for s in sorted(subs, key=lambda s: (-len(m.children[s]), s)):
            rings = sorted(step * (level[x] - .5) for x in m.children[s] if x in level) or [r_core + 3000]
            want = polar(rings[len(rings) // 2], aim[s])
            free = [p for p in grid if min(dist(p, q) for q in sites) >= spacing(2) + 230]
            best = min(free, key=lambda p: (dist(p, want), p))
            m.places[s]['pos'] = [round(best[0]), round(best[1])]
            sites.append(best)
            sites_all.append(best)
        if c != root:  # the field's name: clear of its subfields and the other fields' names, near the middle
            spots = []
            for r in linspace(r_core + 1600, reach[c] - 1200, 30):
                for t in linspace(lo, hi, 61):
                    p = polar(r, t)
                    clear = min(dist(p, q) for q in sites[1:])
                    if clear >= spacing(2) + 130 and signed_distance(coast, p) > 900 and \
                            min(dist(p, q) for q in capitals) >= spacing(0) + 100:
                        spots.append((abs(t - (lo + hi) / 2) * r - .3 * clear, p))
            best = min(spots)[1]
            world[c]['pos'] = [round(best[0]), round(best[1])]
            capitals.append(best)
    m.refresh()
    m.layout = {'surveyed': date, 'root': root, 'anchor': anchor, 'anchor_angle': anchor_angle,
                'centre': [cx, cy], 'step': round(step, 1), 'core': core, 'order': order,
                'sectors': {c: [round(math.degrees(a), 3), round(math.degrees(b), 3)] for c, (a, b) in sector.items()}}
    if trees:
        m.layout['trees'] = trees
        place_trees(m, trees, root, order, sector, reach, r_core, field, world, sites_all, capitals)
    result = place_new(m)
    landmarks(m)
    return result


def subfield_angles(m, c, subs, lo, hi, mid, field):
    """The order of a field's subfields across its sector that keeps the most roads short and turns each toward
    the other fields it trades with. Each gets a slice as wide as its share of topics; returns slice centres."""
    inside = {x: s for s in subs for x in m.children[s]}
    pairs = Counter()
    for x, s in inside.items():
        for q in links(m.places[x]):
            if q in inside and inside[q] != s:
                pairs[tuple(sorted((s, inside[q])))] += 1
    leads = defaultdict(list)
    for x, p in m.places.items():
        for q in p.get('prereqs', []):
            leads[q].append(x)
    want, trade = {}, {}
    for s in subs:
        vx = vy = n = 0
        for x in m.children[s]:
            for y in links(m.places[x]) + leads[x]:
                if y in field and field[y] != c:
                    vx, vy, n = vx + math.cos(mid[field[y]]), vy + math.sin(mid[field[y]]), n + 1
        want[s], trade[s] = (math.atan2(vy, vx) if n else None), n
    tp, tx = sum(pairs.values()) or 1, sum(trade.values()) or 1

    def slices(order):
        weights = [len(m.children[s]) + 2 for s in order]
        total, out, at = sum(weights), {}, lo
        for s, w in zip(order, weights):
            out[s] = at + (hi - lo) * w / total / 2
            at += (hi - lo) * w / total
        return out

    def cost(order):
        a = slices(order)
        return (sum(k * abs(a[s] - a[t]) for (s, t), k in pairs.items()) / tp
                + sum(trade[s] * abs(wrap(a[s] - want[s])) for s in order if want[s] is not None) / tx)
    if len(subs) <= 9:
        best = min(itertools.permutations(subs), key=lambda o: (cost(o), o))
    else:  # too many orders to try: sort by the direction each subfield faces
        best = sorted(subs, key=lambda s: (wrap((want[s] if want[s] is not None else (lo + hi) / 2) - lo), s))
    return slices(best)


# Survey (learning trajectories) --------------------------------------------------------------------------------

TREE_GAP = 1.08   # neighbours on one generation's ring, in spacings
TREE_EDGE = 700   # world units kept clear of a sector's nominal edge, where its side border waves
TREE_LANE = .27   # how far either side of its ring a topic on a crowded ring stands, in steps


def learning_tree(m, field):
    """A field's learning tree (§A3). Each topic hangs off its main prerequisite in the field: the one latest in
    learning (the deepest chain of the field's prerequisites), its own subfield's on a tie, then the one listed first.
    A topic whose route into the field runs through another field hangs off the nearest topic of the field on that
    route; a topic with no route at all starts the field. Returns (topics, parent, ring, kids, size), where ring is
    the generation: one more than its parent's."""
    topics = sorted(x for s in m.children[field] if m.places[s]['kind'] == 'subfield'
                    for x in m.children[s] if m.places[x]['kind'] == 'topic')
    inside = set(topics)
    needs = {x: [q for q in m.places[x].get('prereqs', []) if q in inside] for x in topics}
    depth = {}

    def deep(x):
        if x not in depth:
            depth[x] = 0
            depth[x] = 1 + max((deep(q) for q in needs[x]), default=-1)
        return depth[x]
    for x in topics:
        deep(x)

    def via(x):
        seen, todo, found = set(), list(m.places[x].get('prereqs', [])), []
        while todo:
            q = todo.pop(0)
            if q in seen or q not in m.places:
                continue
            seen.add(q)
            if q in inside:
                found.append(q)
            else:
                todo.extend(m.places[q].get('prereqs', []))
        return found
    parent = {}
    for x in topics:
        if needs[x]:
            parent[x] = max(needs[x], key=lambda q: (depth[q], m.places[q]['parent'] == m.places[x]['parent'],
                                                     -needs[x].index(q)))
        else:
            found = via(x)
            parent[x] = max(found, key=lambda q: (depth[q], q)) if found else None
    ring = {}

    def generation(x):
        chain = []
        while x is not None and x not in ring:
            chain.append(x)
            x = parent[x]
        base = -1 if x is None else ring[x]
        for y in reversed(chain):
            base += 1
            ring[y] = base
    for x in topics:
        generation(x)
    kids = defaultdict(list)
    for x in topics:
        kids[parent[x]].append(x)
    size = {}
    for x in sorted(topics, key=lambda x: -ring[x]):
        size[x] = 1 + sum(size[k] for k in kids[x])
    return topics, parent, ring, kids, size


def tree_positions(m, field, rank, lo, hi, radius, coast, centre, core=None, lane=None):
    """Positions for a field's topics on its learning tree. radius(x) gives a topic's distance from the centre (its
    generation's ring); direction comes from the tree: every branch gets an angular wedge as wide as the topics it
    carries, the branches of one subfield side by side, so a topic stands just outward of what it builds on and
    beside what builds on the same thing. A root field (core given) uses the whole circle inside the core and
    narrows into its sector beyond it. lane is the ring gap; a crowded ring splits into two lanes a quarter of it
    either side."""
    topics, parent, ring, kids, size = learning_tree(m, field)
    if not topics:
        return {}
    s4 = spacing(KINDS['topic'])
    lane = lane or m.layout['step']
    mid = (lo + hi) / 2
    span = lambda r: 2 * math.pi if core and r <= core else hi - lo
    sub = lambda x: m.places[x]['parent']

    def ordered(group, home):
        def key(x):
            r = rank.get(sub(x), 0)
            far = 0 if home is None else abs(r - rank.get(home, 0)) * (1 if r >= rank.get(home, 0) else -1)
            return (r if home is None else far, -size[x], x)
        return sorted(group, key=key)
    t = {}

    def lay(x, a0, a1):
        t[x] = (a0 + a1) / 2
        group = ordered(kids[x], sub(x))
        total, at = sum(size[k] for k in group) or 1, a0
        for k in group:
            w = (a1 - a0) * size[k] / total
            lay(k, at, at + w)
            at += w
    roots = ordered(kids[None], None)
    total, at = sum(size[x] for x in roots), 0.0
    for x in roots:
        w = size[x] / total
        lay(x, at, at + w)
        at += w
    pos = {}
    for r in sorted({radius(x) for x in topics}):
        row = sorted((x for x in topics if radius(x) == r), key=lambda x: (t[x], x))
        width = span(r) * r
        step_t, edge = TREE_GAP * s4 / width, (.5 * s4 + TREE_EDGE) / width   # the side borders wave
        if span(r) < 2 * math.pi and len(row) > 1:   # a crowded ring fits its sector; the spacing check raises zooms
            step_t = min(step_t, (1 - 2 * edge) / (len(row) - 1))
        want = [t[x] for x in row]
        for _ in range(400):
            moved = False
            for i in range(1, len(want)):
                short = step_t - (want[i] - want[i - 1])
                if short > 1e-12:
                    want[i - 1] -= short / 2
                    want[i] += short / 2
                    moved = True
            if span(r) < 2 * math.pi:   # a sector has edges; the full circle wraps
                if want and want[0] < edge:
                    want = [w + edge - want[0] for w in want]
                if want and want[-1] > 1 - edge:
                    want = [w - (want[-1] - 1 + edge) for w in want]
            if not moved:
                break
        # A crowded ring alternates its topics between two lanes, a quarter step either side, so neighbours stand
        # apart diagonally and still within half a step of their ring.
        crowded = len(row) > 1 and min(b - a for a, b in zip(want, want[1:])) * width < 1.7 * s4
        for i, x in enumerate(row):
            rr = r + ((TREE_LANE if i % 2 else -TREE_LANE) * lane if crowded else 0)
            a = mid + (want[i] - .5) * span(r)
            p = (centre[0] + rr * math.cos(a), centre[1] + rr * math.sin(a))
            while signed_distance(coast, p) < s4 / 2 + 40 and rr > r - .45 * lane:
                rr -= 100   # keep inside the field's coast
                p = (centre[0] + rr * math.cos(a), centre[1] + rr * math.sin(a))
            for _ in range(9):   # still outside (a wavy border): a little further out along its own direction
                if signed_distance(coast, p) >= s4 / 2 + 40:
                    break
                rr += 100
                p = (centre[0] + rr * math.cos(a), centre[1] + rr * math.sin(a))
            while signed_distance(coast, p) < s4 / 2 + 40 and abs(a - mid) > .002:   # then turn just enough toward the middle
                a += .002 if a < mid else -.002
                p = (centre[0] + rr * math.cos(a), centre[1] + rr * math.sin(a))
            if signed_distance(coast, p) < s4 / 2 + 40:   # last resort: the nearest point safely inside the field
                near = [(p[0] + d * math.cos(b), p[1] + d * math.sin(b)) for d in range(100, 4001, 100)
                        for b in linspace(0, 2 * math.pi, 25)[:-1]]
                inside = [q for q in near if signed_distance(coast, q) >= s4 / 2 + 50]
                p = min(inside, key=lambda q: (dist(q, p), q)) if inside else p
            pos[x] = p
    return pos


def separate(pos, coast, gap, avoid=(), rounds=300):
    """Push apart topics closer than the spacing, a little at a time, never out of the field's coast. Returns the
    new positions; whatever is still too close afterwards appears one zoom later."""
    pos = {x: list(p) for x, p in pos.items()}
    ids = sorted(pos)
    for _ in range(rounds):
        grid = Grid()
        for x in ids:
            grid.add(x, pos[x])
        moved = False
        for x in ids:
            for y, q in grid.near(pos[x], gap):
                if y <= x:
                    continue
                d = dist(pos[x], q)
                if d >= gap:
                    continue
                dx, dy = (q[0] - pos[x][0], q[1] - pos[x][1]) if d > 1 else (1.0, 0.0)
                n = math.hypot(dx, dy)
                push = (gap - d) * .55 / 2
                for z, sign in ((x, -1), (y, 1)):
                    trial = [pos[z][0] + sign * push * dx / n, pos[z][1] + sign * push * dy / n]
                    if signed_distance(coast, trial) >= gap / 2 + 40 and all(dist(trial, a) >= gap for a in avoid):
                        pos[z] = trial
                        moved = True
        if not moved:
            break
    return {x: tuple(p) for x, p in pos.items()}


def place_trees(m, trees, root, order, sector, reach, r_core, field, world, sites, capitals):
    """The learning-tree fields of a survey (§A3): every such field's topics placed by its learning tree, its
    subfields' labels among their own topics, its name clear of everything. The places below its topics are placed
    afterwards, inside their topic's cell, with the rest of the map. A topic with no room appears one zoom later."""
    cx = cy = WORLD // 2
    centre = (cx, cy)
    s4 = spacing(KINDS['topic'])
    mids = {c: sum(sector[c]) / 2 for c in order}
    m.layout['gaps'], m.layout['starts'] = {}, {}
    for c in trees:
        # Distance is learning distance in the field: generation g of its tree on the ring at start + g × gap, the
        # gap chosen so the last generation reaches near the field's rim. A field beyond the core starts a little
        # outside the core's edge; the root field starts by the centre.
        gens = 1 + max(learning_tree(m, c)[2].values(), default=0)
        coast_c = [tuple(p) for p in world[c]['coastline']]
        far = max(dist(centre, p) for p in coast_c)
        start = 1.2 * s4 if c == root else r_core + 1.3 * s4
        fill = (.86 * (far if c == root else min(far, reach[c])) - start) / max(gens - .5, 1)
        gap = max(1.05 * s4, fill)
        generation = learning_tree(m, c)[2]
        radius = lambda x, start=start, gap=gap, generation=generation: start + generation[x] * gap
        m.layout['gaps'][c], m.layout['starts'][c] = round(gap, 1), round(start, 1)
        lo, hi = sector[c]
        subs = sorted(s for s in m.children[c] if m.places[s]['kind'] == 'subfield')
        aims = subfield_angles(m, c, subs, lo, hi, mids, field) if subs else {}
        rank = {s: i for i, s in enumerate(sorted(subs, key=lambda s: aims[s]))}
        coast = [tuple(p) for p in world[c]['coastline']]
        pos = tree_positions(m, c, rank, lo, hi, radius, coast, centre, core=r_core if c == root else None, lane=gap)
        pos = separate(pos, coast, s4, avoid=[centre] + ([] if c == root else [tuple(world[c]['pos'])]))
        for x, p in pos.items():
            m.places[x]['pos'] = [round(p[0]), round(p[1])]
            m.places[x]['minzoom'] = KINDS['topic']
    # A topic too close to another for its zoom appears one zoom later, deepest generations first.
    rings = {x: r for c in trees for x, r in learning_tree(m, c)[2].items()}
    for x in sorted(rings, key=lambda x: (-rings[x], x)):
        p = m.places[x]
        while p['minzoom'] < MAX_ZOOM and any(
                y != x and dist(p['pos'], m.places[y]['pos']) < spacing(max(p['minzoom'], m.places[y]['minzoom']))
                and m.places[y]['minzoom'] <= p['minzoom'] for y in rings if y != x and 'pos' in m.places[y]):
            p['minzoom'] += 1
    m.refresh()
    # Subfield labels: as near the middle of their own topics as the spacing allows.
    for c in trees:
        topics = [x for x in rings if m.continent(x) == c]
        coast = [tuple(p) for p in world[c]['coastline']]
        for s in sorted((s for s in m.children[c] if m.places[s]['kind'] == 'subfield'),
                        key=lambda s: (-len(m.children[s]), s)):
            own = [m.places[x]['pos'] for x in m.children[s] if x in rings]
            if not own:
                continue
            home = (sum(p[0] for p in own) / len(own), sum(p[1] for p in own) / len(own))
            spots = [(q[0] + r * math.cos(a), q[1] + r * math.sin(a)) for q in own + [home]
                     for r in (0, .4 * s4, .7 * s4, 1.1 * s4, 1.6 * s4) for a in linspace(0, 2 * math.pi, 17)[:-1]]
            for zoom in range(KINDS['subfield'], KINDS['topic'] + 1):
                ok = [q for q in spots if signed_distance(coast, q) >= spacing(zoom) / 2 + 50
                      and all(dist(q, z) >= spacing(zoom) + 50 for z in sites)
                      and all(dist(q, m.places[x]['pos']) >= spacing(max(zoom, m.places[x]['minzoom'])) + 20
                              for x in topics)]
                if ok:
                    best = min(ok, key=lambda q: (dist(q, home), q))
                    m.places[s]['pos'] = [round(best[0]), round(best[1])]
                    m.places[s]['minzoom'] = zoom
                    sites.append(best)
                    break
        if c != root:  # the field's name: clear of its subfields, its topics and the other fields' names
            lo, hi = sector[c]
            spots = []
            for r in linspace(r_core + 1600, reach[c] - 1200, 30):
                for a in linspace(lo, hi, 61):
                    q = (cx + r * math.cos(a), cy + r * math.sin(a))
                    if signed_distance(coast, q) > 900 and min(dist(q, z) for z in sites[1:] or [centre]) >= \
                            spacing(2) + 130 and min(dist(q, m.places[x]['pos']) for x in topics) >= s4 + 130 and \
                            min(dist(q, z) for z in capitals) >= spacing(0) + 100:
                        spots.append((abs(a - (lo + hi) / 2) * r, q))
            if spots:
                best = min(spots)[1]
                world[c]['pos'] = [round(best[0]), round(best[1])]
                capitals.append(best)
    m.refresh()


LANDMARK_MIN = 3   # topics of a field that must build on a topic before it can be a landmark


def landmarks(m):
    """Choose the landmark topics (§A3): the topics most of their field builds on appear at zoom 3, between the
    subfields and the rest of the topics, as large towns show on a road map before villages. Ranked by how many
    topics of the same field need them, directly or not; taken greedily while they stand a zoom-3 spacing from every
    place visible at zoom 3, and a topic's usual margin inside their territory. Only topics at their kind's zoom are
    eligible; a topic that no longer qualifies returns to it. Positions never change. Returns the ids of the landmarks."""
    memo = {}

    def needs(x):
        if x not in memo:
            memo[x] = set()
            for q in m.places[x].get('prereqs', []):
                if q in m.places:
                    memo[x] |= {q} | needs(q)
        return memo[x]
    topics = sorted(x for x, p in m.places.items() if p.get('kind') == 'topic' and 'pos' in p)
    weight = Counter()
    for x in topics:
        for q in needs(x):
            if m.places[q].get('kind') == 'topic' and m.continent(q) == m.continent(x):
                weight[q] += 1
    zoom, base = KINDS['topic'] - 1, KINDS['topic']
    for x in topics:
        if m.places[x]['minzoom'] == zoom:
            m.places[x]['minzoom'] = base
    gap = spacing(zoom)
    standing = [m.places[x]['pos'] for x, p in m.places.items() if 'pos' in p and p['minzoom'] <= zoom]
    chosen = []
    for x in sorted(topics, key=lambda x: (-weight[x], x)):
        if weight[x] < LANDMARK_MIN:
            break
        p = m.places[x]
        if p['minzoom'] != base:
            continue   # raised for crowding: it keeps its later zoom
        if all(dist(p['pos'], q) >= gap for q in standing) and m.places[p['parent']]['minzoom'] < zoom \
                and signed_distance(m.territory(home_of(m, x)), p['pos']) >= spacing(base) / 2 + 20:
            p['minzoom'] = zoom
            standing.append(p['pos'])
            chosen.append(x)
    return chosen


def layout_stats(m):
    """How well distance reads as dependency: prerequisite roads pointing outward, the mean gap between a topic's
    distance from the centre and its ring (in steps), and crossings between roads within a field."""
    if not m.layout:
        return {}
    level, centre, step = steps(m), m.layout['centre'], m.layout['step']
    pos = lambda x: m.places[x]['pos']
    roads_ = [(q, x) for x in level for q in m.places[x].get('prereqs', []) if q in level]
    outward = sum(dist(pos(b), centre) > dist(pos(a), centre) for a, b in roads_)
    gap = sum(abs(dist(pos(x), centre) - step * (level[x] - .5)) for x in level) / len(level) / step
    same = [(a, b) for a, b in roads_ if m.continent(a) == m.continent(b)]
    turn = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    cross = sum(1 for (a, b), (c, d) in itertools.combinations(same, 2) if len({a, b, c, d}) == 4
                and turn(pos(a), pos(b), pos(c)) * turn(pos(a), pos(b), pos(d)) < 0
                and turn(pos(c), pos(d), pos(a)) * turn(pos(c), pos(d), pos(b)) < 0)
    out = {'outward': round(100 * outward / max(1, len(roads_))), 'ring_gap_steps': round(gap, 2), 'crossings': cross}
    if m.trajectory():
        out.pop('ring_gap_steps')
        out['learning'] = learning_neighbours(m)
    return out


def learning_neighbours(m):
    """The share of topics (in per cent) whose nearest topic in their field is a learning neighbour: something
    they need, something that needs them, or a topic that needs the same thing. The measure of a trajectory survey."""
    hits = n = 0
    for field in (c['id'] for c in m.world):
        topics = [x for x in m.field_topics(field)]
        needs = {x: set(q for q in m.places[x].get('prereqs', []) if q in topics) for x in topics}
        for x in topics:
            others = [y for y in topics if y != x]
            if not others:
                continue
            friends = needs[x] | {y for y in others if x in needs[y] or needs[y] & needs[x]}
            if friends:
                n += 1
                hits += min(others, key=lambda y: dist(m.places[x]['pos'], m.places[y]['pos'])) in friends
    return round(100 * hits / max(1, n))


# Checks ---------------------------------------------------------------------------------------------------------

def site_path(root, href):
    path = href.split('#')[0].split('?')[0].lstrip('/')
    target = root / path
    return target.is_file() or (target / 'index.html').is_file()


def check(m, baseline=None, relocated=(), root=None, require_pos=True):
    """Every gate in content/quantummap.md §A5. baseline maps id → committed pos; root enables site-link checks."""
    errors = [f'duplicate id {pid}' for pid in m.duplicates]
    former = Counter(f for p in m.places.values() for f in p.get('former_ids', []))
    errors += [f'former id {f} is used twice or is a live id' for f, n in former.items() if n > 1 or f in m.places]
    for pid, place in m.places.items():
        where = f'{pid}:'
        if not isinstance(pid, str) or not ID.match(pid):
            errors.append(f'{where} id must be kebab-case')
            continue
        errors += [f'{where} unknown field {k}' for k in place if k not in KEYS]
        errors += [f'{where} {k} must be a list' for k in LISTS if k in place and not isinstance(place[k], list)]
        kind, status = place.get('kind'), place.get('status')
        if kind not in KINDS:
            errors.append(f'{where} unknown kind {kind}')
            continue
        if status not in STATUSES:
            errors.append(f'{where} unknown status {status}')
        if kind == 'result' and place.get('standing') not in STANDINGS:
            errors.append(f'{where} a result needs a standing, one of {", ".join(STANDINGS)}')
        elif kind != 'result' and ('standing' in place or 'assumes' in place):
            errors.append(f'{where} only results have a standing')
        if (place.get('standing') == 'conditional') != bool(place.get('assumes')):
            errors.append(f'{where} a conditional result names what it assumes in assumes, and only a conditional one')
        if kind == 'topic' and place.get('type') not in TOPIC_TYPES:
            errors.append(f'{where} a topic needs a type, one of {", ".join(TOPIC_TYPES)}')
        elif kind != 'topic' and 'type' in place:
            errors.append(f'{where} only topics have a type')
        if 'area' in place:
            area = m.places.get(place['area'], {})
            if kind != 'topic':
                errors.append(f'{where} only topics belong to an area')
            elif area.get('kind') != 'topic' or area.get('type') != 'area':
                errors.append(f'{where} area {place["area"]} is not a topic of type area')
            else:
                seen, x = {pid}, place['area']
                while x in m.places and x not in seen:
                    seen.add(x)
                    x = m.places[x].get('area')
                if x == pid:
                    errors.append(f'{where} is inside its own area')
        if not place.get('name'):
            errors.append(f'{where} missing name')
        elif re.search(r'[\\$]', place['name']):
            errors.append(f'{where} names are plain text; put notation in the summary')
        if kind == 'continent':
            if place.get('parent') is not None or m.home[pid] != 'world':
                errors.append(f'{where} continents live in world.json and have no parent')
            if len(place.get('coastline', [])) < 3:
                errors.append(f'{where} continent needs a coastline')
        else:
            parent = place.get('parent')
            if parent not in m.places:
                errors.append(f'{where} parent {parent} does not exist')
                continue
            seen, cur = set(), pid
            while cur in m.places and cur not in seen and m.places[cur].get('kind') != 'continent':
                seen.add(cur)
                cur = m.places[cur].get('parent')
            if cur in seen:
                errors.append(f'{where} parent chain is a cycle')
                continue
            if cur not in m.places:
                continue  # the broken link is reported on the place that names it
            if m.home[pid] != m.continent(pid):
                errors.append(f'{where} belongs in places/{m.continent(pid)}.json, not {m.home[pid]}')
        for key in ('also_in', 'prereqs', 'related'):
            errors += [f'{where} {key} names unknown place {x}' for x in place.get(key, []) if x not in m.places]
            if pid in place.get(key, []):
                errors.append(f'{where} {key} names itself')
            errors += [f'{where} {key} names {x} twice' for x, n in Counter(place.get(key, [])).items() if n > 1]
        both = set(place.get('prereqs', [])) & set(place.get('related', []))
        errors += [f'{where} {x} is both a prerequisite and related; keep one' for x in sorted(both)]
        if 'effort' in place and (not isinstance(place['effort'], (int, float)) or isinstance(place['effort'], bool)
                                  or not 0 < place['effort'] <= 100):
            errors.append(f'{where} effort must be a number from 0 to 100 (default 1)')
        zoom = place.get('minzoom')
        lowest = KINDS[kind] - (1 if kind == 'topic' else 0)   # a landmark topic appears one zoom early (§A3)
        if not isinstance(zoom, int) or zoom < lowest or zoom > MAX_ZOOM:
            errors.append(f'{where} minzoom must be an integer from {lowest} to {MAX_ZOOM}')
        elif kind != 'continent' and isinstance(m.places[place['parent']].get('minzoom'), int) \
                and zoom <= m.places[place['parent']]['minzoom']:
            errors.append(f'{where} minzoom must exceed its parent\'s')
        summary = place.get('summary', '')
        if summary and PLACEHOLDER.search(summary):
            errors.append(f'{where} summary is placeholder text')
        level = STATUSES.index(status) if status in STATUSES else 0
        if level >= 1 and not (summary and place.get('sources')):
            errors.append(f'{where} status {status} needs a summary and sources')
        if level >= 2 and not (place.get('prereqs') or place.get('related') or place.get('notes')):
            errors.append(f'{where} status {status} needs roads, or notes saying why it has none')
        page = DATA / 'pages' / f'{pid}.md'
        if bool(place.get('page')) != page.is_file() and root is not None:
            errors.append(f'{where} page flag and content/quantum-map/pages/{pid}.md disagree')
        if level >= 4 and not place.get('page'):
            errors.append(f'{where} status paged needs a page')
        if 'pos' not in place:
            if require_pos:
                errors.append(f'{where} has no position; run quantum-map/build.py place')
        elif not (isinstance(place['pos'], list) and len(place['pos']) == 2 and
                  all(isinstance(v, int) and 0 <= v < WORLD for v in place['pos'])):
            errors.append(f'{where} pos must be two integers inside the world')
        if root is not None:
            for res in place.get('resources', []):
                if not isinstance(res, dict) or not res.get('href') or not res.get('label'):
                    errors.append(f'{where} resources need href and label')
                elif not site_path(root, res['href']):
                    errors.append(f'{where} resource {res["href"]} is not a page')
    if errors:
        return errors
    errors += graph_errors(m)
    errors += thread_errors(m)
    errors += argument_errors(m)
    errors += strategy_errors(m)
    errors += geometry_errors(m)
    errors += page_errors(m, root)
    if baseline:
        for pid, pos in baseline.items():
            if pid not in m.places:
                if pid not in former:
                    errors.append(f'{pid}: deleted without being kept in a former_ids list')
            elif m.places[pid].get('pos') not in (None, pos) and pid not in relocated:
                errors.append(f'{pid}: moved from {pos} to {m.places[pid]["pos"]}; places never move (§B8)')
    if root is not None:
        crosswalk = DATA / 'crosswalk.json'
        for href, ids in (json.loads(crosswalk.read_text()) if crosswalk.is_file() else {}).items():
            if not site_path(root, href):
                errors.append(f'crosswalk: {href} is not a page')
            errors += [f'crosswalk: {href} names unknown place {x}' for x in ids if x not in m.places]
            if len(set(ids)) != len(ids) or not ids:
                errors.append(f'crosswalk: {href} needs a list of distinct place ids')
        projects = root / 'content/projects.json'
        for p in (json.loads(projects.read_text()).get('projects', []) if projects.is_file() else []):
            errors += [f'projects.json: {p.get("repo")} names unknown place {x}' for x in p.get('places', []) if x not in m.places]
    return errors


def graph_errors(m):
    errors, state = [], {}

    def visit(pid, path):
        state[pid] = 1
        for nxt in m.places[pid].get('prereqs', []):
            if state.get(nxt) == 1:
                errors.append('prerequisite cycle: ' + ' → '.join(path[path.index(nxt):] + [nxt]))
            elif nxt not in state:
                visit(nxt, path + [nxt])
        state[pid] = 2

    for pid in sorted(m.places):
        if pid not in state:
            visit(pid, [pid])
    for pid, place in sorted(m.places.items()):
        family = set(m.ancestors(pid)) | set(m.descendants(pid))
        for key in ('prereqs', 'related'):
            errors += [f'{pid}: {key} names {x}, which contains it or lies inside it; roads join separate places'
                       for x in place.get(key, []) if x in family]
    return errors


def redundant_prereqs(m):
    """(place, prereq, via): prereq is already required through another listed prerequisite, so its road is clutter."""
    memo = {}

    def needs(pid):
        if pid not in memo:
            memo[pid] = set()
            for x in m.places[pid].get('prereqs', []):
                memo[pid] |= {x} | needs(x)
        return memo[pid]

    found = []
    for pid, place in sorted(m.places.items()):
        pre = place.get('prereqs', [])
        for x in pre:
            via = next((y for y in pre if y != x and x in needs(y)), None)
            if via:
                found.append((pid, x, via))
    return found


def geometry_errors(m):
    errors = []
    continents = [p for p in m.world if 'pos' in p]
    for i, a in enumerate(continents):
        coast = a['coastline']
        if any(not (SEA_CHANNEL <= v < WORLD - SEA_CHANNEL) for p in coast for v in p):
            errors.append(f'{a["id"]}: coastline comes within {SEA_CHANNEL} of the world edge')
        for b in continents[i + 1:]:
            if coast_gap(coast, b['coastline']) < 1:
                errors.append(f'{a["id"]} and {b["id"]}: coastlines overlap')
    grid = m.grid()
    for pid, place in m.places.items():
        if 'pos' not in place:
            continue
        pos, zoom = place['pos'], place['minzoom']
        home = home_of(m, pid)
        if place['kind'] != 'continent' and not m.placed(home):
            errors.append(f'{pid}: placed inside a parent that has no position')
            continue
        margin = spacing(max(zoom, KINDS[place['kind']])) / 2   # a landmark topic keeps a topic's margin (§A3)
        if signed_distance(m.territory(home), pos) < (0 if place['kind'] == 'continent' else margin):
            errors.append(f'{pid}: lies outside, or on the border of, {home}\'s territory')
        for other, q in grid.near(pos, spacing(zoom)):
            if other > pid and dist(pos, q) < spacing(max(zoom, m.places[other]['minzoom'])):
                errors.append(f'{pid} and {other}: closer than the spacing for their zoom')
    return errors


def committed_positions(root=ROOT):
    """id → pos at HEAD, or {} when git or the files are unavailable."""
    def show(path):
        out = subprocess.run(['git', 'show', f'HEAD:{path}'], cwd=root, capture_output=True, text=True)
        return json.loads(out.stdout) if out.returncode == 0 else []
    try:
        listed = subprocess.run(['git', 'ls-tree', '-r', '--name-only', 'HEAD', 'content/quantum-map'],
                                cwd=root, capture_output=True, text=True)
    except FileNotFoundError:
        return {}
    positions = {}
    for path in listed.stdout.split():
        if path.endswith('world.json') or path.startswith('content/quantum-map/places/'):
            positions.update({p['id']: p['pos'] for p in show(path) if 'pos' in p})
    return positions


def resurveyed(data=DATA, root=ROOT):
    """True while a re-survey is uncommitted: layout.json's survey date differs from the committed one, and LOG.md
    records it as `Re-surveyed the map on DATE`. Then every place may have moved (§B8)."""
    path = data / 'layout.json'
    if not path.is_file():
        return False
    date_ = json.loads(path.read_text()).get('surveyed')
    out = subprocess.run(['git', 'show', 'HEAD:content/quantum-map/layout.json'], cwd=root,
                         capture_output=True, text=True)
    committed = json.loads(out.stdout).get('surveyed') if out.returncode == 0 else None
    log = data / 'LOG.md'
    return date_ != committed and log.is_file() and f'Re-surveyed the map on {date_}' in log.read_text()


def relocations(data=DATA):
    log = data / 'LOG.md'
    return set(RELOCATED.findall(log.read_text())) if log.is_file() else set()


# Report ---------------------------------------------------------------------------------------------------------

LABEL = {'continent': (18, .62), 'subfield': (13, .72), 'topic': (13, .62)}


def label_layout(m, zoom):
    """Ids whose labels show at this zoom, laid out greedily by priority (a stand-in for the M1 renderer)."""
    def shows(pid):
        place = m.places[pid]
        last = place['minzoom'] + 4 if place['kind'] in ('continent', 'subfield') else MAX_ZOOM
        return 'pos' in place and place['minzoom'] <= zoom <= last
    order = sorted(filter(shows, m.places), key=lambda pid: (m.places[pid]['minzoom'], -len(m.children[pid]), pid))
    scale, boxes, shown = 2 ** zoom / 256, defaultdict(list), set()
    for pid in order:
        place = m.places[pid]
        size, ratio = LABEL.get(place['kind'], (11, .6))
        w, h = size * ratio * len(place['name']), size * 1.3
        x, y = place['pos'][0] * scale, place['pos'][1] * scale + size
        box = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
        cells = [(i, j) for i in range(int(box[0] // 128), int(box[2] // 128) + 1)
                 for j in range(int(box[1] // 128), int(box[3] // 128) + 1)]
        if any(b[0] < box[2] and box[0] < b[2] and b[1] < box[3] and box[1] < b[3] for c in cells for b in boxes[c]):
            continue
        for c in cells:
            boxes[c].append(box)
        shown.add(pid)
    return shown


def crowded(m):
    layouts = {z: label_layout(m, z) for z in range(MAX_ZOOM + 1)}
    return sorted(pid for pid, p in m.places.items() if 'pos' in p and
                  not any(pid in layouts[z] for z in range(p['minzoom'], min(p['minzoom'] + 2, MAX_ZOOM) + 1)))


def fullness(m, pid, samples=300):
    """Share of the territory where one more child could not stand, at the zoom its children appear."""
    kids = [k for k in m.children[pid] if m.placed(k)]
    if not kids:
        return 0.0
    zoom = min(m.places[k]['minzoom'] for k in kids)
    poly, rng, grid = m.territory(pid), random.Random(seed_of('full:' + pid)), m.grid()
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    blocked = tried = 0
    for _ in range(samples * 20):
        p = (rng.uniform(min(xs), max(xs)), rng.uniform(min(ys), max(ys)))
        if not contains(poly, p):
            continue
        tried += 1
        if signed_distance(poly, p) < spacing(zoom) / 2 or any(
                dist(p, q) < spacing(max(zoom, m.places[o]['minzoom'])) for o, q in grid.near(p, spacing(zoom))):
            blocked += 1
        if tried == samples:
            break
    return blocked / tried if tried else 1.0


def page_texts(root):
    for path in sorted(root.rglob('*.html')):
        rel = path.relative_to(root)
        if PAGE_SKIP.intersection(rel.parts):
            continue
        text = path.read_text(errors='ignore')
        if re.search(r'http-equiv=["\']refresh|name=["\']robots["\'][^>]*noindex', text, re.I):
            continue
        # A page is about a place when its title or headings name it; body text mentions everything.
        heads = re.findall(r'<(title|h1|h2)\b[^>]*>(.*?)</\1>', text, flags=re.S | re.I)
        yield rel.as_posix(), html.unescape(re.sub(r'<[^>]+>', ' ', ' | '.join(h for _, h in heads)))


# Place pages ----------------------------------------------------------------------------------------------------

PLACE_LINK = re.compile(r'\[\[([a-z0-9-]+)(?:\|([^\]]+))?\]\]')
MATH = re.compile(r'(\\\(.+?\\\)|\\\[.+?\\\])', re.S)


def slug(text):
    return re.sub(r'[^a-z0-9]+', '-', re.sub(r'\\\(.*?\\\)', '', text).lower()).strip('-') or 'section'


def markdown(text, place_href, site_href_, problems):
    """The small markdown of place pages (content/quantummap-daily.md §B7): ## and ### headings, paragraphs, - and 1. lists,
    display math on its own lines between \\[ and \\], **bold**, *italic*, `code`, [text](href) and [[place-id]] or
    [[place-id|text]]. TeX between \\( \\) or \\[ \\] is left alone. Anything outside the subset is reported in
    `problems` rather than guessed at."""
    def inline(line):
        out = []
        for i, part in enumerate(MATH.split(line)):
            if i % 2:
                out.append(html.escape(part, quote=False))
                continue
            t = html.escape(part, quote=False)
            if re.search(r'</?[a-z]', part):
                problems.append(f'raw HTML: {part.strip()[:40]}')
            t = re.sub(r'`([^`]+)`', r'<code>\1</code>', t)
            t = PLACE_LINK.sub(lambda g: f'<a href="{place_href(g[1], problems)}">{g[2] or place_href.name(g[1])}</a>', t)
            t = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', lambda g: f'<a href="{html.escape(site_href_(html.unescape(g[2]), problems))}">{g[1]}</a>', t)
            t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
            t = re.sub(r'(?<![*\w])\*(?![\s*])(.+?)(?<![\s*])\*(?![*\w])', r'<em>\1</em>', t)
            out.append(t)
        return ''.join(out)

    blocks, lines, i = [], text.strip('\n').split('\n'), 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif line.startswith('# '):
            problems.append('a page has no # heading: its title is the place name')
            i += 1
        elif m := re.match(r'(#{2,3}) (.+)', line):
            tag = 'h2' if len(m[1]) == 2 else 'h3'
            blocks.append(f'<{tag} id="{slug(m[2])}">{inline(m[2])}</{tag}>')
            i += 1
        elif line.startswith('#'):
            problems.append(f'only ## and ### headings: {line[:40]}')
            i += 1
        elif line.strip().startswith('\\['):
            math = []
            while i < len(lines):
                math.append(lines[i])
                i += 1
                if '\\]' in math[-1]:
                    break
            else:
                problems.append('display math opened with \\[ is never closed')
            blocks.append('<p class="math-display">' + html.escape('\n'.join(math), quote=False) + '</p>')
        elif re.match(r'(- |\d+\. )', line):
            ordered = not line.startswith('- ')
            items = []
            while i < len(lines) and (re.match(r'(- |\d+\. )', lines[i]) or (lines[i].startswith('  ') and items)):
                if lines[i].startswith('  ') and not re.match(r'(- |\d+\. )', lines[i]):
                    items[-1] += ' ' + lines[i].strip()
                else:
                    items.append(re.sub(r'^(- |\d+\. )', '', lines[i]))
                i += 1
            tag = 'ol' if ordered else 'ul'
            blocks.append(f'<{tag}>' + ''.join(f'<li>{inline(x)}</li>' for x in items) + f'</{tag}>')
        else:
            para = []
            while i < len(lines) and lines[i].strip() and not re.match(r'(#|- |\d+\. |\s*\\\[)', lines[i]):
                para.append(lines[i].strip())
                i += 1
            if not para:  # an indented continuation line with nothing to continue
                problems.append(f'stray line: {lines[i][:40]}')
                i += 1
                continue
            blocks.append(f'<p>{inline(" ".join(para))}</p>')
    return '\n'.join(blocks)


class PlaceHref:
    """Where a [[place-id]] in a place page links: its page (every place on the map has one), otherwise the map."""
    def __init__(self, m, prefix=''):
        self.m, self.prefix = m, prefix

    def __call__(self, pid, problems=None):
        if pid not in self.m.places:
            if problems is not None:
                problems.append(f'[[{pid}]] is not a place')
            return '#'
        return f'{self.prefix}{pid}.html' if 'pos' in self.m.places[pid] else f'{self.prefix}../../index.html#place={pid}'

    def name(self, pid):
        return html.escape(self.m.places[pid]['name']) if pid in self.m.places else pid


def page_site_href(root):
    """A [text](href) in a place page: external URLs as they are; site paths (from the site root) made relative to
    quantum-map/places/ and, when root is given, required to exist."""
    def href(target, problems):
        if re.match(r'^[a-z]+:', target) or target.startswith('#'):
            return target
        if not target.startswith('/'):
            problems.append(f'site links start at the site root, with /: {target}')
        elif root is not None and not site_path(root, target):
            problems.append(f'{target} is not a page')
        return '../../' + target.lstrip('/')
    return href


def page_errors(m, root=None):
    errors = []
    for pid, place in sorted(m.places.items()):
        path = DATA / 'pages' / f'{pid}.md'
        if not place.get('page') or not path.is_file():
            continue
        problems = []
        markdown(path.read_text(), PlaceHref(m), page_site_href(root), problems)
        if not (place.get('summary') and place.get('sources')):
            problems.append('a place with a page needs a summary (the page\'s standfirst) and sources')
        errors += [f'{pid}: page: {p}' for p in problems]
    return errors


# Layers --------------------------------------------------------------------------------------------------------

LAYER_OF = {'course': 'site', 'chapter': 'site', 'tool': 'site', 'game': 'site', 'page': 'site',
            'paper': 'news', 'news': 'news'}


def page_key(href):
    """One spelling per page: no leading slash, query or fragment, and index.html for a directory."""
    path = href.split('#')[0].split('?')[0].lstrip('/')
    return path + 'index.html' if path.endswith('/') or not path else path


def catalogue(root=ROOT):
    """Site pages a layer can show, read from the content that builds them (the map builds before some of those
    pages exist): page key → {label, kind, date}. Only published papers and articles are listed."""
    items = {}
    for path in sorted((root / 'content/papers').glob('*.json')):
        d = json.loads(path.read_text())
        if d.get('status') == 'approved' and d.get('id') and d.get('title'):
            items[f'news/papers/{d["id"]}/index.html'] = {'label': d['title'], 'kind': 'paper',
                                                          'date': d.get('submitted') or d.get('approved_on', '')}
    for path in sorted((root / 'content/news-articles').glob('*.json')):
        d = json.loads(path.read_text())
        if d.get('status') == 'published' and d.get('slug'):
            items[f'news/articles/{d["slug"]}/index.html'] = {'label': d['title'], 'kind': 'news',
                                                              'date': d.get('published', '')}
    titles = {f'{m["mount"]}/{c["id"]}/': c['title'] for m in component_manifests(root) for c in m.get('courses', [])}
    for key, p in component_pages(root).items():  # courses, tools and games, from the component repositories' manifests
        if p['kind'] == 'list' or (p['kind'] == 'page' and not p.get('places')):
            continue  # a course's other pages (slides, glossary) only when they are attached to a place
        course = next((title for folder, title in titles.items() if key.startswith(folder)), None)
        label = (p['title'] + ' (course)' if p['kind'] == 'course' else
                 f'{p["title"]} ({course})' if p['kind'] in ('chapter', 'page') and course else p['title'])
        items[key] = {'label': label, 'kind': p['kind']}
    return items


def component_manifests(root=ROOT):
    """The site's copies of the component repositories' manifests (scripts/components.py)."""
    return [json.loads(path.read_text()) for path in sorted((root / 'content/components').glob('*.json'))]


def component_pages(root=ROOT):
    """The pages of the component repositories (scripts/components.py), keyed by site path, from the site's copies
    of their manifests."""
    out = {}
    for m in component_manifests(root):
        out.update({f'{m["mount"]}/{p["href"]}': p for p in m['pages']})
    return out


def crosswalk(data=DATA):
    """page -> the places it is about: the crosswalk for the site's own pages, the manifests for the components' pages."""
    path = data / 'crosswalk.json'
    walk = {page_key(href): ids for href, ids in (json.loads(path.read_text()) if path.is_file() else {}).items()}
    if data == DATA:
        walk.update({key: p['places'] for key, p in component_pages().items() if p.get('places')})
    return walk


def page_title(key, root=ROOT):
    """A built page's title without the site name, for crosswalk pages the catalogue does not describe."""
    path = root / key
    text = path.read_text(errors='ignore') if path.is_file() else ''
    title = re.search(r'<title>(.*?)</title>', text, re.S)
    return html.unescape(title.group(1)).split(' | ')[0].strip() if title else key


def layer_items(m, pages, walk):
    """place id → [{href, label, kind, date?}]: its resources plus the crosswalk pages that name it."""
    out = defaultdict(dict)
    for pid, place in m.places.items():
        for res in place.get('resources', []):
            key = page_key(res['href'])
            out[pid][key] = {'href': key, 'label': res['label'], 'kind': pages.get(key, {}).get('kind', 'page'),
                             **({'date': pages[key]['date']} if pages.get(key, {}).get('date') else {})}
    for key, ids in walk.items():
        info = pages.get(key) or {'label': page_title(key), 'kind': 'page'}
        for pid in ids:
            if pid in m.places:
                out[pid].setdefault(key, {'href': key, **info})
    return {pid: sorted(v.values(), key=lambda i: (i.get('date', ''), i['label']), reverse=True)
            for pid, v in out.items() if v}


def suggest_links(m, pages, walk):
    """Catalogue pages whose title names a place that the crosswalk does not yet attach: (page, place, name)."""
    names = {}
    for pid, place in m.places.items():
        if place['kind'] == 'continent':
            continue
        for name in [place['name']] + place.get('aliases', []):
            if len(name) >= 5 or (name.isupper() and len(name) >= 3):
                names.setdefault(name if name.isupper() else name.lower(), pid)
    pattern = re.compile(r'\b(' + '|'.join(re.escape(n) for n in sorted(names, key=len, reverse=True)) + r')(?:s|es)?\b',
                         re.I)
    found = []
    for key, info in sorted(pages.items()):
        label = info['label']
        if key.startswith('education/'):              # a chapter's label ends with its course's name in brackets
            label = re.sub(r'\s*\([^()]*\)\s*$', '', label)
        for hit in dict.fromkeys(pattern.findall(label)):
            pid = names.get(hit) or names.get(hit.lower())
            if pid and pid not in walk.get(key, []):
                found.append((key, pid, hit))
    return found


def unattached_mentions(m, root):
    names = {}
    for pid, place in m.places.items():
        for name in [place['name']] + place.get('aliases', []):
            if len(name) >= 6 and place['kind'] != 'continent':
                names[name.lower()] = pid
    if not names:
        return {}
    pattern = re.compile(r'\b(' + '|'.join(re.escape(n) for n in sorted(names, key=len, reverse=True)) + r')\b', re.I)
    crosswalk = DATA / 'crosswalk.json'
    crosswalk = json.loads(crosswalk.read_text()) if crosswalk.is_file() else {}
    attached = defaultdict(set)
    for pid, place in m.places.items():
        for res in place.get('resources', []):
            attached[pid].add(res['href'].lstrip('/').split('#')[0])
    for href, ids in crosswalk.items():
        for pid in ids:
            attached[pid].add(href.lstrip('/'))
    found = defaultdict(set)
    for rel, text in page_texts(root):
        for hit in pattern.findall(text):
            pid = names[hit.lower()]
            if rel not in attached[pid]:
                found[pid].add(rel)
    return found


def report(m, root=ROOT, today=None):
    today = today or date.today()
    out = []
    by_continent = defaultdict(Counter)
    kinds = defaultdict(Counter)
    for pid, place in m.places.items():
        by_continent[m.places[m.continent(pid)]['name']][place['status']] += 1
        kinds[place['kind']][place['status']] += 1
    head = f'{"":28}' + ''.join(f'{s:>11}' for s in STATUSES) + f'{"total":>8}'
    out += [f'{len(m.places)} places', '', 'By continent', head]
    for name, counts in sorted(by_continent.items()):
        out.append(f'{name:28}' + ''.join(f'{counts[s]:>11}' for s in STATUSES) + f'{sum(counts.values()):>8}')
    out += ['', 'By kind', head]
    for kind in KINDS:
        if kinds[kind]:
            counts = kinds[kind]
            out.append(f'{kind:28}' + ''.join(f'{counts[s]:>11}' for s in STATUSES) + f'{sum(counts.values()):>8}')

    open_ = [pid for pid, p in m.places.items() if not p.get('children_complete')]
    if open_:
        level = min(m.depth(pid) for pid in open_)
        out += ['', f'Frontier (depth {level}: children not yet judged complete)']
        groups = defaultdict(list)
        for pid in sorted(open_, key=lambda x: m.places[x]['name']):
            if m.depth(pid) == level:
                groups[m.places[m.continent(pid)]['name']].append(f'{m.places[pid]["name"]} ({len(m.children[pid])})')
        out += [f'  {c}: ' + ', '.join(v) for c, v in sorted(groups.items())]

    if m.layout and all('pos' in m.places[x] for x in steps(m)):
        st = layout_stats(m)
        if m.trajectory():
            out += ['', f'Learning trajectories (surveyed {m.layout["surveyed"]}): for {st["learning"]} % of topics the '
                        f'nearest topic in their field is a learning neighbour; {st["outward"]} % of prerequisite roads '
                        f'point outward; {st["crossings"]} road crossings within fields. Re-survey once a year, or sooner '
                        'if the learning share falls by 10 points (§B8).']
        else:
            out += ['', f'Onion (surveyed {m.layout["surveyed"]}): {st["outward"]} % of prerequisite roads point outward; '
                        f'topics sit {st["ring_gap_steps"]} steps from their ring on average; {st["crossings"]} road crossings '
                        'within fields. Re-survey once a year, or sooner if the gap passes 1 step (§B8).']

    stale = [pid for pid, p in m.places.items() if p['status'] == 'stub' and
             date.fromisoformat(p.get('added', today.isoformat())) < today - timedelta(days=14)]
    out += ['', f'Stubs older than 14 days: {len(stale)}'] + [f'  {pid}' for pid in sorted(stale)[:20]]

    tight = crowded(m)
    out += ['', f'Crowded labels (hidden at minzoom to minzoom+2): {len(tight)}'] + \
           [f'  {pid} (z{m.places[pid]["minzoom"]}, {m.breadcrumb(pid)})' for pid in tight[:30]]

    full = [(fullness(m, pid), pid) for pid in m.places if m.children[pid]]
    full = sorted((f, pid) for f, pid in full if f > .9)
    out += ['', f'Territories over 90% full at their children\'s zoom (new children will appear a zoom later): '
                f'{len(full)}'] + \
           [f'  {pid} {f:.0%}' for f, pid in reversed(full)]

    roadless = Counter(p['kind'] for pid, p in m.places.items() if p['kind'] != 'continent' and
                       not (p.get('prereqs') or p.get('related') or any(pid in q.get('prereqs', []) + q.get('related', [])
                                                                        for q in m.places.values())))
    out += ['', 'Places with no roads: ' + (', '.join(f'{k} {n}' for k, n in roadless.items()) or 'none')]
    extra = redundant_prereqs(m)
    out += ['', f'Prerequisites already implied by another one (remove them): {len(extra)}'] + \
           [f'  {pid}: {x} (already needed for {via})' for pid, x, via in extra[:30]]

    pages, walk = catalogue(root), crosswalk()
    attached = set(walk) | {page_key(r['href']) for p in m.places.values() for r in p.get('resources', [])}
    loose = Counter(info['kind'] for key, info in pages.items() if key not in attached)
    out += ['', 'Site pages on no place (papers and news newer than the last track L run land here): ' +
            (', '.join(f'{k} {n}' for k, n in sorted(loose.items())) or 'none'),
            f'  {len(suggest_links(m, pages, walk))} title matches waiting for review: quantum-map/build.py suggest-links']

    # Track P: pages are most useful for places many routes pass through and that the site already teaches.
    needed_by = defaultdict(set)
    for pid in m.places:
        stack = list(m.places[pid].get('prereqs', []))
        while stack:
            x = stack.pop()
            if pid not in needed_by[x]:
                needed_by[x].add(pid)
                stack.extend(m.places[x].get('prereqs', []))
    items = layer_items(m, pages, walk)
    paged = [pid for pid, q in m.places.items() if q.get('page')]
    ranked_pages = sorted(((len(needed_by[pid]) + 2 * sum(LAYER_OF[i['kind']] == 'site' for i in items.get(pid, [])), pid)
                           for pid, q in m.places.items() if not q.get('page') and q['kind'] != 'continent'), reverse=True)
    out += ['', f'Place pages: {len(paged)}. Candidates for track P (places needing it on routes + 2 × site pages; '
                f'a stub needs a summary and sources first):']
    out += [f'  {pid} ({score}; {m.places[pid]["status"]})' for score, pid in ranked_pages[:10] if score]

    mentions = unattached_mentions(m, root)
    ranked = sorted(mentions.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    out += ['', f'Site pages whose title or headings name a place that does not list them: {sum(len(v) for v in mentions.values())} '
                f'mentions of {len(mentions)} places']
    out += [f'  {pid}: {len(pages)} pages, e.g. {sorted(pages)[0]}' for pid, pages in ranked[:20]]
    return '\n'.join(out)


def find(m, term):
    term = term.lower()
    hits = [pid for pid, p in m.places.items() if term in pid or term in p['name'].lower()
            or any(term in a.lower() for a in p.get('aliases', []) + p.get('former_ids', []))]
    return [f'{pid:40} {m.places[pid]["name"]} [{m.places[pid]["kind"]}, {m.places[pid]["status"]}]  '
            f'{m.breadcrumb(pid)}' for pid in sorted(hits)]


# Preview --------------------------------------------------------------------------------------------------------

COLOURS = {'--violet': '#d9d2ee', '--blue': '#cfe0f3', '--topic-information': '#d3ead9', '--warm': '#f3dfc8',
           '--subsection-heading': '#e9d4dc', '--section-heading': '#dcdcd0', '--topic-foundations': '#e6e1c6'}


def preview(m, zoom=None, center=None, width=1600, height=1000):
    """An SVG snapshot for eyeballing placement before the M1 renderer exists."""
    if center:
        zoom = m.places[center]['minzoom'] + 1 if zoom is None else zoom
        scale = 2 ** zoom / 256
        cx, cy = m.places[center]['pos']
        ox, oy = cx - width / 2 / scale, cy - height / 2 / scale
    else:
        zoom = 3 if zoom is None else zoom
        scale, ox, oy, height = width / WORLD, 0, 0, width
    tx = lambda p: f'{(p[0] - ox) * scale:.1f},{(p[1] - oy) * scale:.1f}'
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
             f'font-family="sans-serif"><rect width="100%" height="100%" fill="#e4ecf1"/>']
    for c in m.world:
        parts.append(f'<polygon points="{" ".join(tx(p) for p in c["coastline"])}" '
                     f'fill="{COLOURS.get(c.get("colour"), "#ddd")}" stroke="#8a9aa5" stroke-width="1.2"/>')
    visible = [pid for pid, p in m.places.items() if 'pos' in p and p['minzoom'] <= zoom]
    for pid in sorted(visible, key=m.depth):
        if m.places[pid]['kind'] != 'continent' and m.children[pid] or m.places[pid]['kind'] == 'subfield':
            w = max(.4, 2.2 - .6 * m.depth(pid))
            parts.append(f'<polygon points="{" ".join(tx(p) for p in m.territory(pid))}" fill="none" '
                         f'stroke="#6f7f8a" stroke-width="{w}" stroke-opacity=".7"/>')
    labels = label_layout(m, zoom)
    for pid in visible:
        p = m.places[pid]
        x, y = tx(p['pos']).split(',')
        r = {0: 4, 1: 3.5, 2: 3}.get(m.depth(pid), 2.2)
        parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#33424c"/>')
        if pid in labels:
            size, _ = LABEL.get(p['kind'], (11, .6))
            text = p['name'].upper() if p['kind'] == 'subfield' else p['name']
            weight = 'bold' if p['kind'] in ('continent', 'topic') else 'normal'
            parts.append(f'<text x="{x}" y="{float(y) + size:.1f}" font-size="{size}" font-weight="{weight}" '
                         f'text-anchor="middle" fill="#1f2a30">{html.escape(text)}</text>')
    return '\n'.join(parts + ['</svg>'])


# Site output ----------------------------------------------------------------------------------------------------

OUT = ROOT / 'quantum-map'
SITE_URL = json.loads((ROOT / 'content/research.json').read_text()).get('url', '').rstrip('/')
KIND_ORDER = list(KINDS)
# Child depth → zoom, relative to the children's minzoom, at which the borders between their territories appear.
# Only subfields have drawn borders: a border around every topic turns the map into a Voronoi diagram.
BORDER_LEVELS = {1: -1}
ROAD_BOW = 0.12  # how far a road bows sideways, as a fraction of its length


def ranks(m):
    """Label priority: lower minzoom first, then more children, then id."""
    order = sorted((pid for pid in m.places if 'pos' in m.places[pid]),
                   key=lambda pid: (m.places[pid]['minzoom'], -len(m.children[pid]), pid))
    return {pid: i for i, pid in enumerate(order)}


def border_segments(m):
    """Borders between sibling territories, each shared edge once: (level, from zoom, x1, y1, x2, y2)."""
    if m.trajectory():
        return []   # subfields interleave along learning paths: they are named, not walled off (§A6)
    segments = {}
    for parent in m.places:
        kids = [k for k in m.children[parent] if m.placed(k)]
        if len(kids) < 2 or m.depth(kids[0]) not in BORDER_LEVELS:
            continue
        level = m.depth(kids[0])
        start = max(0, min(m.places[k]['minzoom'] for k in kids) + BORDER_LEVELS[level])
        outer = m.territory(parent)
        for kid in kids:
            poly = m.territory(kid)
            for i in range(len(poly)):
                a, b = poly[i - 1], poly[i]
                if dist(a, b) < 1:
                    continue
                if abs(signed_distance(outer, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))) < 2:
                    continue  # on the parent's own border, which is drawn at its level
                key = tuple(sorted([(round(a[0]), round(a[1])), (round(b[0]), round(b[1]))]))
                segments.setdefault(key, (level, start))
    return [(level, start, *a, *b) for (a, b), (level, start) in sorted(segments.items())]


def road_control(a, b):
    """Control point of the quadratic curve from a to b, bowed to the right of the direction of travel
    (the y axis points down).
    map.js computes the same curve, so a road drawn from a tile and a route drawn from the index coincide."""
    k = ROAD_BOW
    return ((a[0] + b[0]) / 2 - (b[1] - a[1]) * k, (a[1] + b[1]) / 2 + (b[0] - a[0]) * k)


def roads(m):
    """(kind, from zoom, a, b): a prerequisite road runs from the prerequisite to the place that needs it (kind 0);
    a related road joins two places in id order (kind 1). A road appears once both of its ends are on the map."""
    out = {}
    for pid in sorted(m.places):
        place = m.places[pid]
        if not m.placed(pid) or place['kind'] == 'continent':
            continue
        for kind, key in ((0, 'prereqs'), (1, 'related')):
            for x in place.get(key, []):
                if x not in m.places or not m.placed(x) or m.places[x]['kind'] == 'continent':
                    continue
                a, b = (x, pid) if kind == 0 else tuple(sorted((x, pid)))
                start = max(m.places[a]['minzoom'], m.places[b]['minzoom'])
                if (a, b) not in out and (b, a) not in out:
                    out[(a, b)] = (kind, start)
    return [(kind, start, a, b) for (a, b), (kind, start) in sorted(out.items())]


def curve_tiles(a, c, b, z):
    """Tiles a quadratic curve passes through at zoom z."""
    size, n = WORLD / 2 ** z, 2 ** z
    steps = max(1, math.ceil((dist(a, c) + dist(c, b)) / (size / 4)))
    out = set()
    for i in range(steps + 1):
        t = i / steps
        x = (1 - t) ** 2 * a[0] + 2 * t * (1 - t) * c[0] + t * t * b[0]
        y = (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * c[1] + t * t * b[1]
        out.add((min(n - 1, max(0, int(x // size))), min(n - 1, max(0, int(y // size)))))
    return out


def segment_tiles(x1, y1, x2, y2, z):
    """Tiles a segment passes through at zoom z."""
    size, n = WORLD / 2 ** z, 2 ** z
    steps = max(1, math.ceil(dist((x1, y1), (x2, y2)) / (size / 4)))
    return {(min(n - 1, int((x1 + (x2 - x1) * t / steps) // size)), min(n - 1, int((y1 + (y2 - y1) * t / steps) // size)))
            for t in range(steps + 1)}


def build_tiles(m, out):
    """Write tiles/{z}/{x}/{y}.json for every non-empty tile; return (index per zoom, deepest data zoom, version)."""
    import shutil
    target = out / 'tiles'
    if target.exists():
        shutil.rmtree(target)
    rank = ranks(m)
    continent = {c['id']: i for i, c in enumerate(m.world)}
    placed = [pid for pid, p in m.places.items() if 'pos' in p and p['kind'] != 'continent']
    top = max([m.places[pid]['minzoom'] for pid in placed] + [2])
    tiles = defaultdict(lambda: {'p': [], 'b': [], 'r': []})
    for pid in sorted(placed, key=rank.get):
        p = m.places[pid]
        x, y = p['pos']
        row = [pid, p['name'], KIND_ORDER.index(p['kind']), x, y, p['minzoom'], rank[pid],
               continent[m.continent(pid)], m.depth(pid), TOPIC_TYPES.index(p['type']) if 'type' in p else -1]
        for z in range(p['minzoom'], top + 1):
            size = WORLD / 2 ** z
            tiles[(z, int(x // size), int(y // size))]['p'].append(row)
    for sid, (level, start, x1, y1, x2, y2) in enumerate(border_segments(m)):
        for z in range(start, top + 1):
            for tx, ty in segment_tiles(x1, y1, x2, y2, z):
                tiles[(z, tx, ty)]['b'].append([sid, level, start, x1, y1, x2, y2])
    for rid, (kind, start, a, b) in enumerate(roads(m)):
        pa, pb = m.places[a]['pos'], m.places[b]['pos']
        control = road_control(pa, pb)
        for z in range(start, top + 1):
            for tx, ty in curve_tiles(pa, control, pb, z):
                tiles[(z, tx, ty)]['r'].append([rid, kind, start, *pa, *pb, a, b, int(m.continent(a) != m.continent(b))])
    digest = hashlib.sha256()
    index = [[] for _ in range(top + 1)]
    for (z, x, y), tile in sorted(tiles.items()):
        text = json.dumps(tile, ensure_ascii=False, separators=(',', ':'))
        path = target / str(z) / str(x) / f'{y}.json'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        digest.update(f'{z}/{x}/{y}'.encode() + text.encode())
        index[z].append(f'{x}/{y}')
    digest.update(json.dumps([c['coastline'] for c in m.world]).encode())
    return index, top, digest.hexdigest()[:10]


# Threads --------------------------------------------------------------------------------------------------------

THREAD_COLOURS = 13  # --qmap-thread-1 … --qmap-thread-13 in map.css


def thread_errors(m):
    """A thread names real places, says how its idea appears at each, and lists as gaps only what the map lacks."""
    errors, names = [], {}
    for pid, p in m.places.items():
        for n in [p.get('name', '')] + p.get('aliases', []):
            names[n.lower()] = pid
    ids = Counter(t.get('id') for t in m.threads)
    through = {}  # place id -> threads with a station there
    for t in m.threads:
        for st in t.get('stations', []):
            if isinstance(st, list) and st:
                through.setdefault(st[0], []).append(t)
    for t in m.threads:
        tid = t.get('id')
        where = f'thread {tid}:'
        if not isinstance(tid, str) or not ID.match(tid):
            errors.append(f'{where} id must be kebab-case')
        if ids[tid] > 1:
            errors.append(f'{where} id is used twice')
        if not t.get('name') or not t.get('idea'):
            errors.append(f'{where} needs a name and an idea')
        met = {o.get('id') for st in t.get('stations', []) if isinstance(st, list) and st
               for o in through.get(st[0], []) if o is not t and o.get('colour') == t.get('colour')}
        if t.get('colour') not in range(1, THREAD_COLOURS + 1) or met:
            errors.append(f'{where} colour must be a number from 1 to {THREAD_COLOURS} that no thread it meets uses'
                          + (f' ({", ".join(sorted(met))})' if met else ''))
        stations = t.get('stations', [])
        if len(stations) < 3:
            errors.append(f'{where} a thread runs through at least three places')
        seen = set()
        for st in stations:
            if not (isinstance(st, list) and len(st) == 2 and all(isinstance(x, str) for x in st)):
                errors.append(f'{where} each station is [place id, how the idea appears there]')
                continue
            pid, how = st
            if pid not in m.places:
                errors.append(f'{where} unknown place {pid}')
            elif m.places[pid]['kind'] == 'continent' or 'pos' not in m.places[pid]:
                errors.append(f'{where} {pid} must be a placed place, not a field')
            if pid in seen:
                errors.append(f'{where} {pid} is a station twice')
            seen.add(pid)
            if not how.strip() or PLACEHOLDER.search(how):
                errors.append(f'{where} {pid} needs a sentence saying how the idea appears there')
        for gap in t.get('gaps', []):
            if not (isinstance(gap, list) and len(gap) == 2 and all(isinstance(x, str) and x for x in gap)):
                errors.append(f'{where} each gap is [name, why the thread needs it]')
            elif gap[0].lower() in names:
                errors.append(f'{where} gap {gap[0]} is now on the map as {names[gap[0].lower()]}; make it a station')
    return errors


ARGUMENT_YIELDS = ('impossibility', 'uniqueness', 'bound', 'existence', 'construction', 'equivalence')


def argument_errors(m):
    """An argument is one proof move that decides results in at least two places and three results in all, places
    and papers together, across at least two subfields. Each use names the place, or the paper and the number of its
    method, then the conclusion reached there and the step where the move does the work."""
    errors = []
    ids = Counter(a.get('id') for a in m.arguments)
    walk = crosswalk()
    for a in m.arguments:
        aid = a.get('id')
        where = f'argument {aid}:'
        if not isinstance(aid, str) or not ID.match(aid):
            errors.append(f'{where} id must be kebab-case')
        if ids[aid] > 1:
            errors.append(f'{where} id is used twice')
        for key in ('name', 'move', 'instance'):
            if not isinstance(a.get(key), str) or not a[key].strip():
                errors.append(f'{where} needs a {key}')
        if a.get('yields') not in ARGUMENT_YIELDS:
            errors.append(f'{where} yields must be one of {", ".join(ARGUMENT_YIELDS)}')

        def said(who, conclusion, step):
            if not conclusion.strip() or not step.strip() or PLACEHOLDER.search(conclusion + ' ' + step):
                errors.append(f'{where} {who} needs the conclusion reached there and the step where the move works')

        seen, cited, parents = set(), set(), set()
        for use in a.get('uses', []):
            if not (isinstance(use, list) and len(use) == 3 and all(isinstance(x, str) for x in use)):
                errors.append(f'{where} each use is [place id, conclusion, step]')
                continue
            pid, conclusion, step = use
            if pid not in m.places:
                errors.append(f'{where} unknown place {pid}')
            elif m.places[pid]['kind'] == 'continent' or 'pos' not in m.places[pid]:
                errors.append(f'{where} {pid} must be a placed place, not a field')
            else:
                parents.add(m.places[pid].get('parent'))
            if pid in seen:
                errors.append(f'{where} {pid} is used twice')
            seen.add(pid)
            said(pid, conclusion, step)
        for use in a.get('papers', []):
            if not (isinstance(use, list) and len(use) == 4 and isinstance(use[1], int)
                    and all(isinstance(use[i], str) for i in (0, 2, 3))):
                errors.append(f'{where} each paper use is [paper id, method number, conclusion, step]')
                continue
            paper, k, conclusion, step = use
            if paper not in m.papers:
                errors.append(f'{where} {paper} is not an approved paper')
            elif not 0 <= k < len(m.papers[paper]['methods']):
                errors.append(f'{where} paper {paper} has no method {k}')
            if paper in cited:
                errors.append(f'{where} paper {paper} is cited twice')
            cited.add(paper)
            parents |= {m.places[x].get('parent') for x in walk.get(f'news/papers/{paper}/index.html', [])
                        if x in m.places}
            said(paper, conclusion, step)
        if len(seen) < 2:
            errors.append(f'{where} a move must decide results in at least two places')
        if len(seen) + len(cited) < 3:
            errors.append(f'{where} a move must decide at least three results, places and papers together')
        elif len(parents) < 2:
            errors.append(f'{where} its results must span at least two subfields')
    return errors


def argument_links(m):
    """place id -> [[argument id, name, conclusion here, step here, [[other place, its conclusion], …],
    [[paper id, paper title, its conclusion], …]], …]."""
    out = defaultdict(list)
    for a in m.arguments:
        uses = [u for u in a.get('uses', []) if isinstance(u, list) and len(u) == 3 and u[0] in m.places]
        cites = [[p, m.papers[p]['title'], c] for p, _, c, _ in a.get('papers', []) if p in m.papers]
        for pid, conclusion, step in uses:
            out[pid].append([a['id'], a['name'], conclusion, step, [[o, c] for o, c, _ in uses if o != pid], cites])
    return out


def move_index(m):
    """moves.json: every proof move with its schema, its smallest instance, and each result it decides, places first
    ([place id, conclusion, step]) then papers ([paper id, title, conclusion, step])."""
    return [{'id': a['id'], 'name': a['name'], 'move': a['move'], 'instance': a['instance'], 'yields': a['yields'],
             'uses': [u for u in a.get('uses', []) if u[0] in m.places and 'pos' in m.places[u[0]]],
             'papers': [[q, m.papers[q]['title'], c, st] for q, _, c, st in a.get('papers', []) if q in m.papers]}
            for a in m.arguments]


def strategy_errors(m):
    """A strategy is a proof strategy shared by theorems in different subfields: a question, an idea, two to four
    steps, at least three instances, each a placed place with one sentence per step, and where the analogy breaks."""
    errors = []
    ids = Counter(x.get('id') for x in m.strategies)
    for x in m.strategies:
        sid = x.get('id')
        where = f'strategy {sid}:'
        if not isinstance(sid, str) or not ID.match(sid):
            errors.append(f'{where} id must be kebab-case')
        if ids[sid] > 1:
            errors.append(f'{where} id is used twice')
        for key in ('name', 'question', 'idea', 'breaks'):
            if not isinstance(x.get(key), str) or not x[key].strip() or PLACEHOLDER.search(x[key]):
                errors.append(f'{where} needs a {key}')
        steps = x.get('steps')
        if not (isinstance(steps, list) and 2 <= len(steps) <= 4 and all(isinstance(t, str) and t.strip() for t in steps)):
            errors.append(f'{where} needs two to four steps')
            continue
        engine = x.get('engine')
        if engine is not None and (engine not in m.places or 'pos' not in m.places[engine]):
            errors.append(f'{where} engine {engine} must be a placed place')
        seen, parents = set(), set()
        for inst in x.get('instances', []):
            if not (isinstance(inst, list) and len(inst) == 1 + len(steps) and all(isinstance(t, str) for t in inst)):
                errors.append(f'{where} each instance is [place id, one sentence per step]')
                continue
            pid = inst[0]
            if pid not in m.places:
                errors.append(f'{where} unknown place {pid}')
            elif m.places[pid]['kind'] in ('continent', 'subfield') or 'pos' not in m.places[pid]:
                errors.append(f'{where} {pid} must be a placed result or topic')
            else:
                parents.add(m.subfield(pid))
            if pid in seen:
                errors.append(f'{where} {pid} is an instance twice')
            seen.add(pid)
            if any(not t.strip() or PLACEHOLDER.search(t) for t in inst[1:]):
                errors.append(f'{where} {pid} needs a sentence for every step')
        if len(seen) < 3:
            errors.append(f'{where} a strategy needs at least three instances')
        elif len(parents) < 2:
            errors.append(f'{where} its instances must span at least two subfields')
    return errors


def strategy_links(m):
    """place id -> [[strategy id, name, steps, [[theorem here, its sentence for each step], …], [other theorems]], …].
    A theorem's strategies are listed at the theorem and at the topic it sits in, so a topic card shows them."""
    out = defaultdict(list)
    for x in m.strategies:
        inst = [i for i in x.get('instances', []) if i[0] in m.places]
        here = defaultdict(list)
        for i in inst:
            for target in dict.fromkeys([i[0], m.topic(i[0])]):
                here[target].append([i[0], *i[1:]])
        for target, rows in here.items():
            mine = {r[0] for r in rows}
            out[target].append([x['id'], x['name'], x['steps'], rows, [i[0] for i in inst if i[0] not in mine]])
    return out


def strategy_index(m):
    """strategies.json: every strategy with its question, idea, steps, instances and where the analogy breaks."""
    return [{'id': x['id'], 'name': x['name'], 'question': x['question'], 'idea': x['idea'], 'steps': x['steps'],
             'engine': x.get('engine'), 'instances': [i for i in x['instances'] if i[0] in m.places and 'pos' in m.places[i[0]]],
             'breaks': x['breaks']} for x in m.strategies]


def thread_course(m, ids):
    """The river's course: the shortest tree through a thread's stations (Prim's, from the first station), so it
    branches where the idea does instead of zigzagging in list order."""
    pos = {i: m.places[i]['pos'] for i in ids}
    inside, edges = [ids[0]], []
    best = {i: (dist(pos[ids[0]], pos[i]), ids[0]) for i in ids[1:]}
    while best:
        b = min(best, key=lambda i: (best[i][0], ids.index(i)))
        edges.append([best.pop(b)[1], b])
        inside.append(b)
        for i in best:
            d = dist(pos[b], pos[i])
            if d < best[i][0]:
                best[i] = (d, b)
    return edges


def thread_index(m):
    """threads.json: every thread with its course."""
    return [{'id': t['id'], 'name': t['name'], 'colour': t['colour'], 'idea': t['idea'], 'stations': t['stations'],
             'course': thread_course(m, [s for s, _ in t['stations']]), 'gaps': t.get('gaps', [])} for t in m.threads]


def thread_toggles(m):
    """The Threads in the Courses panel: a gallery in which each thread is drawn as its own route.

    Each tile is a thumbnail of the whole map with the thread's course drawn through its stations at their map
    positions, so a thread is chosen by the shape of the idea. The tile's checkbox is the toggle; it stays a real,
    focusable input, so keyboards, screen readers and map.js use it exactly as before."""
    if not m.threads:
        return ''
    unit = 256   # map coordinates per thumbnail unit
    xs = [x for c in m.world for x, _ in c['coastline']]
    ys = [y for c in m.world for _, y in c['coastline']]
    pad = 8
    box = (min(xs) / unit - pad, min(ys) / unit - pad, (max(xs) - min(xs)) / unit + 2 * pad, (max(ys) - min(ys)) / unit + 2 * pad)
    view = ' '.join(f'{v:.0f}' for v in box)
    outlines = ''.join('<path d="M' + 'L'.join(f'{x / unit:.0f} {y / unit:.0f}' for x, y in c['coastline'][::12]) + 'Z"/>'
                       for c in m.world)
    base = (f'<svg class="qmap-thread-defs" width="0" height="0" aria-hidden="true"><defs>'
            f'<symbol id="qmap-thread-base" viewBox="{view}">{outlines}</symbol></defs></svg>')
    tiles = ''
    for t in m.threads:
        ids = [sid for sid, _ in t['stations'] if 'pos' in m.places.get(sid, {})]
        pos = {sid: m.places[sid]['pos'] for sid in ids}
        course = ''.join(f'<line x1="{pos[a][0] / unit:.0f}" y1="{pos[a][1] / unit:.0f}" x2="{pos[b][0] / unit:.0f}" y2="{pos[b][1] / unit:.0f}"/>'
                         for a, b in (thread_course(m, ids) if len(ids) > 1 else []))
        stops = ''.join(f'<circle cx="{pos[sid][0] / unit:.0f}" cy="{pos[sid][1] / unit:.0f}" r="5"/>' for sid in ids)
        tiles += (f'<label class="qmap-thread-tile"><input type="checkbox" name="thread" value="{t["id"]}">'
                  f'<svg viewBox="{view}" aria-hidden="true" style="--thread:var(--qmap-thread-{t["colour"]})">'
                  f'<use href="#qmap-thread-base" class="qmap-thread-land"/><g class="qmap-thread-route">{course}{stops}</g></svg>'
                  f'<span>{html.escape(t["name"])}</span></label>')
    return (f'{base}<div class="qmap-thread-gallery">{tiles}</div>'
            '<p>A thread is one deep idea, drawn through every place it shapes. A place card says how each thread appears there.</p>')


def site_href(href):
    """A site-root path as linked from /quantum-map/."""
    return href if re.match(r'^[a-z]+:', href) else '../' + href.lstrip('/')


def course_paths(m, pages, walk, root=ROOT):
    """The courses layer: each course in catalogue order with its stops in reading order, [label, href, place ids,
    number]. The courses live in the education repository; its manifest gives each course's stops: a stop per section
    of its outline that names a place, or, for a course without an outline, a stop per chapter with its places."""
    on_map = lambda ids: [pid for pid in ids if pid in m.places and 'pos' in m.places[pid]]
    out = []
    for manifest in component_manifests(root):
        mount = manifest['mount']
        for course in manifest.get('courses', []):
            rows = [[label, site_href(f'{mount}/{href}') if href else '', on_map(ids), label.split(' ')[0]]
                    for label, href, ids in course['stops']]
            rows = [r for r in rows if r[2]]
            if rows:
                out.append({'id': course['id'], 't': course['title'], 'h': site_href(f'{mount}/{course["path"]}'), 'ch': rows})
    return out


def course_tree(course, root=ROOT):
    """A course's outline as nested [number, title, href, place ids, children], for the Courses panel's tree, with
    links from /quantum-map/; None for a course without an outline."""
    for manifest in component_manifests(root):
        for c in manifest.get('courses', []):
            if c['id'] == course and c.get('tree') is not None:
                fix = lambda nodes: [[n, title, site_href(f'{manifest["mount"]}/{href}') if href else '', ids, fix(kids)]
                                     for n, title, href, ids, kids in nodes]
                return fix(c['tree'])
    return None


def projects_on_map(m, root=ROOT):
    """repository → {id, t: title, h: site address, g: repository address, q: question, d: description, s: place ids}
    for the projects on the quantum map. Each project names its places in
    content/projects.json until its own qrc.json does; projects with scope "other" are outside the map."""
    data = json.loads((root / 'content/projects.json').read_text())
    site = json.loads((root / 'content/research.json').read_text()).get('url', '').rstrip('/')
    out = {}
    for p in data.get('projects', []):
        ids = [pid for pid in p.get('places', []) if pid in m.places and 'pos' in m.places[pid]]
        if p.get('scope') != 'other' and ids:
            out[p['repo']] = {'id': p['repo'], 't': p['title'], 'h': f"{site}/{p['repo']}/",
                              'g': f"{data.get('org', 'https://github.com/Quantum-Research-Center').rstrip('/')}/{p['repo']}",
                              'q': p.get('question') or '', 'd': p.get('description') or '', 's': ids}
    return out


def build_index(m, out, pages=None, walk=None):
    """Write search/<continent>.json (every place of a field, compact), cards/<continent>.json (what a place card shows), routes.json
    (the prerequisite graph that directions search), layers.json (per place, how many site pages and how many
    papers and news stories are about it), threads.json (the threads and their courses), moves.json (the proof
    moves and the results they decide) and strategies.json (the proof strategies and their theorems); return a hash."""
    pages = catalogue() if pages is None else pages
    walk = crosswalk() if walk is None else walk
    items = layer_items(m, pages, walk)
    layers = {'courses': course_paths(m, pages, walk), 'news': {}, 'research': {}, 'tools': {},
              'projects': list(projects_on_map(m).values())}
    for key, ids in walk.items():  # research questions and tools, counted at the places they are about
        layer = 'research' if key.startswith('research/') else 'tools' if pages.get(key, {}).get('kind') in ('tool', 'game') else None
        for pid in ids if layer else []:
            if pid in m.places:
                layers[layer][pid] = layers[layer].get(pid, 0) + 1
    working = defaultdict(list)
    for p in projects_on_map(m).values():
        for pid in p['s']:
            working[pid].append({'href': p['h'], 'label': p['t'], 'k': 'project'})
    import shutil
    if (out / 'courses').exists():
        shutil.rmtree(out / 'courses')
    (out / 'courses').mkdir(parents=True)
    target = out / 'cards'
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    continent = {c['id']: i for i, c in enumerate(m.world)}
    leads = defaultdict(list)
    for pid, place in m.places.items():
        for prereq in place.get('prereqs', []):
            leads[prereq].append(pid)
    by_name = lambda ids: sorted(ids, key=lambda x: m.places[x]['name'].lower())
    members = defaultdict(list)
    for pid, place in m.places.items():
        if place.get('area') and 'pos' in place:
            members[place['area']].append(pid)

    districts = {}

    def district(pid):
        """The area a topic's card shows on the map (§A6): the topic itself if it is an area, else its own area. Its
        district, every topic inside it with nested areas, their cells and the link from each to its area, is written
        once to districts.json."""
        p = m.places[pid]
        root = pid if p.get('type') == 'area' else p.get('area')
        if not root or 'pos' not in m.places[root]:
            return None
        inside, todo = [], [root]
        while todo:
            for x in members[todo.pop()]:
                inside.append(x)
                todo.append(x)
        if not inside:
            return None
        if root not in districts:
            districts[root] = {'e': [[x, m.places[x]['area']] for x in sorted(inside)],
                               'c': [[x, [[round(a), round(b)] for a, b in m.territory(x)]] for x in [root] + sorted(inside)]}
        return root
    args = argument_links(m)
    strats = strategy_links(m)
    search, cards = defaultdict(list), defaultdict(dict)
    for pid, p in sorted(m.places.items()):
        if 'pos' not in p:
            continue
        search[m.continent(pid)].append([pid, p['name'], p.get('aliases', []), KIND_ORDER.index(p['kind']), continent[m.continent(pid)],
                       p['minzoom'], *p['pos'], p.get('parent'), p.get('former_ids', []),
                       TOPIC_TYPES.index(p['type']) if 'type' in p else -1])
        card = {'s': p.get('summary', ''), 'st': p['status'], 'sd': p.get('standing'), 'as': p.get('assumes'), 'pre': p.get('prereqs', []), 'lead': by_name(leads[pid]),
                'rel': p.get('related', []), 'also': p.get('also_in', []), 'kids': by_name(m.children[pid]),
                'ar': p.get('area', ''), 'mem': by_name(members[pid]),
                'dist': district(pid) if p['kind'] == 'topic' else None,   # the area whose district is drawn
                'res': [{'href': site_href(i['href']), 'label': i['label'], 'k': i['kind']}
                        for i in items.get(pid, []) if LAYER_OF[i['kind']] == 'site'],
                'pap': [{'href': site_href(i['href']), 'label': i['label'], 'k': i['kind'], 'd': i.get('date', '')}
                        for i in items.get(pid, []) if LAYER_OF[i['kind']] == 'news'],
                'src': p.get('sources', []), 'arg': args.get(pid, []),
                'str': [[sid, name, rows] for sid, name, _, rows, _ in strats.get(pid, [])]}
        if working.get(pid):
            card['prj'] = working[pid]
        if card['pap']:  # the news layer filters by date, so it gets each item's date, newest first
            layers['news'][pid] = sorted((i['d'] for i in card['pap']), reverse=True)
        card['pg'] = f'places/{pid}.html'   # every place on the map has a page
        if p['kind'] in ('continent', 'subfield') or m.children[pid]:
            card['t'] = [[round(x), round(y)] for x, y in m.territory(pid)]
        cards[m.continent(pid)][pid] = {k: v for k, v in card.items() if v}
    routes = {'pre': {pid: p['prereqs'] for pid, p in sorted(m.places.items()) if p.get('prereqs')},
              'effort': {pid: p['effort'] for pid, p in sorted(m.places.items()) if p.get('effort', 1) != 1}}
    # The place registry is split by field, so no one file grows with the whole map and a field that did not change
    # stays cached (build_page gives each its own hash). The map fetches all of them together on first use.
    import shutil
    for old in (out / 'search.json', out / 'search'):
        if old.is_dir():
            shutil.rmtree(old)
        elif old.exists():
            old.unlink()
    (out / 'search').mkdir(parents=True)
    digest = hashlib.sha256()
    for name, data in [(f'search/{c}.json', rows) for c, rows in sorted(search.items())] + [('routes.json', routes), ('layers.json', layers),
                       ('threads.json', thread_index(m)), ('moves.json', move_index(m)),
                       ('strategies.json', strategy_index(m)), ('districts.json', districts)] + [(f'cards/{c}.json', v) for c, v in sorted(cards.items())] \
            + [(f'courses/{c["id"]}.json', t) for c in layers['courses'] for t in [course_tree(c['id'])] if t is not None]:
        text = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
        (out / name).write_text(text)
        digest.update(name.encode() + text.encode())
    return digest.hexdigest()[:10]


def directory(m):
    """The continents and subfields as plain links: the map without JavaScript, and its outline for search engines."""
    items = []
    for c in m.world:
        subs = sorted(m.children[c['id']], key=lambda x: m.places[x]['name'].lower())
        links = ''.join(f'<li><a href="#place={s}">{html.escape(m.places[s]["name"])}</a></li>' for s in subs)
        items.append(f'<li><a href="#place={c["id"]}">{html.escape(c["name"])}</a><ul>{links}</ul></li>')
    return '<ul>' + ''.join(items) + '</ul><p class="qmap-directory-head"><a href="places/index.html">Every place, as a list</a></p>'


ROW = 30   # the height of one name in a place page's figure

# Advance widths, in em, of the figures' system-ui sans as measured in Chrome on Linux (one of the wider system
# faces), regular and semibold; other characters count as an average lowercase letter. Used to keep names in frame.
_EM = {False: dict(zip('abcdefghijklmnopqrstuvwxyz', [.56, .62, .48, .62, .56, .34, .62, .62, .26, .26, .53, .26, .94,
                                                      .62, .61, .62, .62, .41, .48, .36, .62, .51, .79, .53, .51, .47])),
       True: dict(zip('abcdefghijklmnopqrstuvwxyz', [.6, .63, .51, .63, .59, .39, .63, .66, .31, .31, .62, .31, .98,
                                                     .66, .62, .63, .63, .45, .5, .43, .66, .57, .86, .58, .57, .49]))}
for _b, _caps in ((False, [.64, .65, .61, .73, .56, .52, .73, .74, .34, .27, .62, .52, .91, .76, .78, .61, .78, .62, .55,
                           .57, .73, .6, .93, .59, .57, .57]),
                  (True, [.69, .67, .62, .74, .56, .55, .72, .77, .39, .33, .66, .57, .94, .81, .8, .63, .8, .66, .55,
                          .6, .76, .65, .97, .67, .62, .58])):
    _EM[_b].update(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', _caps))
    _EM[_b].update({c: .57 for c in '0123456789+'}, **{' ': .26, '.': .28, ',': .28, ':': .28, ';': .28, "'": .25,
                    '’': .2, '(': .32, ')': .32, '-': .32, '–': .5, '—': 1, '/': .39, '&': .74, '…': .8})


def text_width(s, size, bold=False):
    """The width of s set at size px in a place page's figure, with 4 % to spare for wider system faces."""
    em = _EM[bold]
    return 1.04 * size * sum(em.get(c, em.get(c.lower(), .58)) for c in s)


def svg_text(text):
    return html.escape(text, quote=False)


def projects_figure(m, ref, anchor=lambda repo: '#' + repo):
    """The projects page's figure: one small map per project on the quantum map, the six fields faint and the
    project drawn as on the map's research layer, a dashed area round each group of nearby places it works on, the
    groups joined by a dotted line. The name under each map leads to the project's entry on the page (anchor); each
    dot links to its place's page (ref). Returns '' when no project is on the map."""
    projects = list(projects_on_map(m).values())
    fields = [c['id'] for c in m.world if len(m.places[c['id']].get('coastline') or []) >= 3]
    if not projects or not fields:
        return ''
    pts = [q for f in fields for q in m.places[f]['coastline']]
    x0, x1 = min(a for a, _ in pts), max(a for a, _ in pts)
    y0, y1 = min(b for _, b in pts), max(b for _, b in pts)
    W, pad = 220, 6
    k = (W - 2 * pad) / max(x1 - x0, 1)
    H = round((y1 - y0) * k + 2 * pad)
    at = lambda q: ((q[0] - x0) * k + pad, (q[1] - y0) * k + pad)
    ground = []
    for f in fields:
        colour = field_colour(m, f)
        d = 'M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in map(at, m.places[f]['coastline'])) + 'Z'
        ground.append(f'<path class="shore" d="{d}" style="fill:{colour};stroke:{colour}"><title>{svg_text(m.places[f]["name"])}</title></path>')
    tiles = []
    for p in projects:
        xy = {x: at(m.places[x]['pos']) for x in p['s']}
        groups = []   # places closer than 24 px on the tile form one group, as on the map
        for x, q in xy.items():
            near = [g for g in groups if any(math.dist(q, xy[y]) < 24 for y in g)]
            merged = [y for g in near for y in g] + [x]
            groups = [g for g in groups if g not in near] + [merged]
        marks, centres = [], []
        for g in groups:
            cx = sum(xy[y][0] for y in g) / len(g); cy = sum(xy[y][1] for y in g) / len(g)
            r = max([math.dist((cx, cy), xy[y]) for y in g] + [0]) + 7
            centres.append((cx, cy))
            marks.append(f'<circle class="area" cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}"/>')
        if len(centres) > 1:
            marks.insert(0, '<path class="join" d="M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in centres) + '"/>')
        for x, (a, b) in xy.items():
            marks.append(f'<a href="{ref(x)}"><title>{svg_text(m.places[x]["name"])}</title>'
                         f'<circle class="place" cx="{a:.1f}" cy="{b:.1f}" r="2.6"/></a>')
        fields_of = sorted({m.places[m.continent(x)]['name'] for x in p['s']})
        tiles.append(f'<figure class="project-tile"><svg viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(p["t"])}: '
                     f'{len(p["s"])} places in {html.escape(", ".join(fields_of))}">' + ''.join(ground + marks) + '</svg>'
                     f'<figcaption><a href="{anchor(p["id"])}">{svg_text(p["t"])}</a>'
                     f'<span>{len(p["s"])} place{"s" if len(p["s"]) != 1 else ""} · {svg_text(", ".join(fields_of))}</span></figcaption></figure>')
    caption = ('Each project on the quantum map, drawn as the map draws it: a dashed area round the places it works on. '
               'A name leads to the project below; a dot to the place it marks.')
    return (f'<figure class="projects-figure"><div class="projects-grid">' + ''.join(tiles)
            + f'</div><figcaption>{caption}</figcaption></figure>')


def field_colour(m, pid):
    return f"var({m.places[m.continent(pid)].get('colour', '--ink')})"


def roads_figure(m, pid, before, after, ref):
    """A place page's figure when the place has roads: one line read downwards, with what the place needs as
    stations above it, the place, and where it leads below. Each station is a link to that place's page; the dots
    take the colour of the station's field on the map."""
    cap = 6
    rows = []                                   # (kind, place id or count)
    for x in before[:cap]:
        rows.append(('before', x))
    if len(before) > cap:
        rows.append(('more', len(before) - cap))
    rows.append(('here', pid))
    for x in after[:cap]:
        rows.append(('after', x))
    if len(after) > cap:
        rows.append(('more', len(after) - cap))
    X, T, W = 20, 40, 360
    H = len(rows) * ROW + 16
    y = lambda i: 20 + i * ROW
    marks = [f'<path class="road" d="M{X} {y(0)}V{y(len(rows) - 1)}"/>']
    here = rows.index(('here', pid))
    if here:                                     # arrows show the reading direction into and out of the place
        marks.append(f'<path class="arrow" d="M{X - 5} {y(here) - 16}l5 7l5 -7"/>')
    if here < len(rows) - 1:
        marks.append(f'<path class="arrow" d="M{X - 5} {y(here) + 12}l5 7l5 -7"/>')
    for i, (kind, x) in enumerate(rows):
        if kind == 'more':
            marks.append(f'<text class="more" x="{T}" y="{y(i) + 5}">and {x} more, listed below</text>')
            continue
        name = m.places[x]['name']
        fit = int((W - T - 8) / (14 * (.62 if kind == 'here' else .56)))   # characters that fit, bold for the place
        short = name if len(name) <= fit else name[:fit - 1].rstrip() + '…'
        if kind == 'here':
            marks.append(f'<circle class="here" cx="{X}" cy="{y(i)}" r="8" style="fill:{field_colour(m, x)}"/>'
                         f'<text class="here" x="{T}" y="{y(i) + 5}">{svg_text(short)}</text>')
        else:
            marks.append(f'<a href="{ref(x)}"><title>{svg_text(name)}</title>'
                         f'<circle cx="{X}" cy="{y(i)}" r="5" style="fill:{field_colour(m, x)}"/>'
                         f'<text x="{T}" y="{y(i) + 5}">{svg_text(short)}</text></a>')
    name = html.escape(m.places[pid]['name'])
    parts = []
    if before:
        parts.append(f'above it, the {len(before)} place{"s" if len(before) != 1 else ""} it needs first')
    if after:
        parts.append(f'below it, the {len(after)} that need{"s" if len(after) == 1 else ""} it')
    caption = f'{name} on the map\'s roads: ' + '; '.join(parts) + '.'
    return (f'<figure class="place-figure"><svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="group" aria-labelledby="fig-{pid}">'
            f'{"".join(marks)}</svg><figcaption id="fig-{pid}">{caption}</figcaption></figure>')


def locator_figure(m, pid, ref):
    """A place page's figure when the place has no roads: the places of its region at their positions on the map,
    the place itself marked and named. Every other dot is a link to that place's page."""
    def inside(region):                        # every placed place within a region, at any depth
        out, todo = [], list(m.children.get(region, []))
        while todo:
            x = todo.pop()
            todo.extend(m.children.get(x, []))
            if 'pos' in m.places[x]:
                out.append(x)
        return out
    parent, group = None, []
    for region in m.ancestors(pid):            # the nearest region that holds the place and at least two others
        group = inside(region)
        if len(group) >= 3:
            parent = region
            break
    if parent is None or m.places[parent]['kind'] == 'continent' and len(group) > 400:
        return ''
    xs = [m.places[x]['pos'][0] for x in group]
    ys = [m.places[x]['pos'][1] for x in group]
    W, H, pad = 360, 220, 30
    span = max(max(xs) - min(xs), max(ys) - min(ys), 1)
    k = min((W - 2 * pad) / max(max(xs) - min(xs), span * .2), (H - 2 * pad) / max(max(ys) - min(ys), span * .2))
    ox = (W - (max(xs) - min(xs)) * k) / 2 - min(xs) * k
    oy = (H - (max(ys) - min(ys)) * k) / 2 - min(ys) * k
    at = lambda x: (m.places[x]['pos'][0] * k + ox, m.places[x]['pos'][1] * k + oy)
    # Labels: the place first, then its nearest neighbours, each set beside its dot where it collides with no label
    # or dot already placed and stays in the frame. Unlabelled dots keep their names as tooltips and links.
    boxes = [(a - 5, b - 5, a + 5, b + 5) for a, b in map(at, group)]
    labels = []
    def place_label(x, size):
        a, b = at(x)
        name = m.places[x]['name']
        short = name if len(name) <= 28 else name[:26] + '…'
        here = x == pid
        w = text_width(short, size, bold=here)   # the place's own name is semibold
        spots = [('start', a + 12, b), ('end', a - 12, b)] + ([('middle', a, b - 16), ('middle', a, b + 22)] if here else [])
        for anchor, tx, ty in spots:
            x0 = tx if anchor == 'start' else tx - w if anchor == 'end' else tx - w / 2
            box = (x0, ty - size * .8, x0 + w, ty + size * .35)
            if box[0] < 2 or box[2] > W - 2 or box[1] < 2 or box[3] > H - 2:
                continue
            if any(not (box[2] < c[0] or box[0] > c[2] or box[3] < c[1] or box[1] > c[3]) for c in labels):
                continue
            if any(not (box[2] < c[0] or box[0] > c[2] or box[3] < c[1] or box[1] > c[3]) for c in boxes if c != (a - 5, b - 5, a + 5, b + 5)):
                continue
            labels.append(box)
            return f'<text{' class="here"' if here else ''} x="{tx:.0f}" y="{ty + size * .35:.0f}" text-anchor="{anchor}">{svg_text(short)}</text>'
        if here:                               # the place is always named, on a backing that keeps it legible
            x0 = a + 12 if a < W / 2 else a - 12 - w
            x0 = max(4, min(x0, W - 4 - w))   # kept inside the frame
            labels.append((x0, b - size * .8, x0 + w, b + size * .35))
            return f'<text class="here halo" x="{x0:.0f}" y="{b + size * .35:.0f}" text-anchor="start">{svg_text(short)}</text>'
        return ''
    ax, ay = at(pid)
    near = sorted((x for x in group if x != pid), key=lambda x: (at(x)[0] - ax) ** 2 + (at(x)[1] - ay) ** 2)
    texts = {pid: place_label(pid, 14)}
    for x in near[:8]:
        texts[x] = place_label(x, 12)
    marks = []
    for x in group:
        if x == pid:
            continue
        a, b = at(x)
        marks.append(f'<a href="{ref(x)}"><title>{svg_text(m.places[x]["name"])}</title>'
                     f'<circle cx="{a:.0f}" cy="{b:.0f}" r="4" style="fill:{field_colour(m, x)}"/>{texts.get(x, "")}</a>')
    marks.append(f'<circle class="ring" cx="{ax:.0f}" cy="{ay:.0f}" r="11"/>'
                 f'<circle class="here" cx="{ax:.0f}" cy="{ay:.0f}" r="7" style="fill:{field_colour(m, pid)}"/>{texts[pid]}')
    name = m.places[pid]['name']
    region = html.escape(m.places[parent]['name'])
    caption = (f'{html.escape(name)} among the {len(group) - 1} other places of {region}, at their positions on the map.'
               ' Each dot is a link to its place.')
    return (f'<figure class="place-figure"><svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="group" aria-labelledby="fig-{pid}">'
            f'<rect class="ground" x="1" y="1" width="{W - 2}" height="{H - 2}" rx="6"/>{"".join(marks)}</svg>'
            f'<figcaption id="fig-{pid}">{caption}</figcaption></figure>')


def field_figure(m, pid, ref):
    """A field page's figure: the field's coastline as the map draws it, every place in the field as a dot at its
    position, and the subfields named at theirs. Each subfield name is a link to its page; each dot to its place."""
    coast = m.places[pid].get('coastline') or []
    subs = [x for x in m.children.get(pid, []) if 'pos' in m.places[x]]
    if len(coast) < 3 or not subs:
        return ''
    inside, todo = [], list(m.children.get(pid, []))
    while todo:
        x = todo.pop()
        todo.extend(m.children.get(x, []))
        if 'pos' in m.places[x] and x not in subs:
            inside.append(x)
    pts = coast + [m.places[x]['pos'] for x in subs + inside]
    x0, x1 = min(a for a, _ in pts), max(a for a, _ in pts)
    y0, y1 = min(b for _, b in pts), max(b for _, b in pts)
    W, pad = 420, 14
    k = (W - 2 * pad) / max(x1 - x0, 1)
    H = round(min((y1 - y0) * k + 2 * pad, 1.1 * W))
    k = min(k, (H - 2 * pad) / max(y1 - y0, 1))
    ox, oy = (W - (x1 - x0) * k) / 2 - x0 * k, (H - (y1 - y0) * k) / 2 - y0 * k
    at = lambda q: (q[0] * k + ox, q[1] * k + oy)
    colour = field_colour(m, pid)
    shore = 'M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in map(at, coast)) + 'Z'
    marks = [f'<path class="shore" d="{shore}" style="fill:{colour};stroke:{colour}"/>']
    for x in sorted(inside):
        a, b = at(m.places[x]['pos'])
        marks.append(f'<a href="{ref(x)}"><title>{svg_text(m.places[x]["name"])}</title>'
                     f'<circle class="spot" cx="{a:.1f}" cy="{b:.1f}" r="2.2" style="fill:{colour}"/></a>')
    # Subfield names, each on a backing so the dots beneath do not cut it: centred above their dot where they meet
    # no name already set and stay in the frame; else below or beside it, then a row or more away; at last kept in the frame.
    size, names, dots = 13, [], []
    labels = [(a - 6, b - 6, a + 6, b + 6) for a, b in (at(m.places[x]['pos']) for x in subs)]   # names avoid these
    overlap = lambda p, q: not (p[2] < q[0] or p[0] > q[2] or p[3] < q[1] or p[1] > q[3])
    for x in sorted(subs, key=lambda x: m.places[x]['pos'][1]):
        a, b = at(m.places[x]['pos'])
        name = m.places[x]['name']
        w = text_width(name, size, bold=True)
        spots = [(a - w / 2, b - 10), (a - w / 2, b + 6 + size), (a + 10, b + size * .35), (a - 10 - w, b + size * .35)]
        spots += [(tx, b + d * (size + 3)) for d in (-2, 2, -3, 3, -4, 4) for tx in (a - w / 2, a + 10, a - 10 - w)]
        chosen = None
        for tx, ty in spots:
            box = (tx, ty - size * .8, tx + w, ty + size * .3)
            if box[0] >= 2 and box[2] <= W - 2 and box[1] >= 2 and box[3] <= H - 2 and not any(overlap(box, c) for c in labels):
                chosen = (tx, ty, box)
                break
        if chosen is None:
            tx = max(4, min(a - w / 2, W - 4 - w))
            ty = max(size + 2, min(b - 10, H - 4))
            chosen = (tx, ty, (tx, ty - size * .8, tx + w, ty + size * .3))
        labels.append(chosen[2])
        dots.append(f'<a href="{ref(x)}"><title>{svg_text(name)}</title>'
                    f'<circle class="sub" cx="{a:.1f}" cy="{b:.1f}" r="5" style="fill:{colour}"/></a>')
        names.append(f'<a href="{ref(x)}"><text class="sub halo" x="{chosen[0]:.0f}" y="{chosen[1]:.0f}">{svg_text(name)}</text></a>')
    field = html.escape(m.places[pid]['name'])
    caption = (f'{field} as the map draws it: its {len(subs)} subfields, named, and the {len(inside)} places within them'
               ' as dots at their positions. Each name and dot is a link to its place.')
    return (f'<figure class="place-figure field-figure"><svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="group" aria-labelledby="fig-{pid}">'
            f'{"".join(marks + dots + names)}</svg><figcaption id="fig-{pid}">{caption}</figcaption></figure>')


def build_place_pages(m, out, items=None):
    """Write places/<id>.html for every place on the map, and places/index.html listing them all, removing pages
    of places that are gone. Returns the ids written. Each page leads with a figure drawn from the map (a field
    with its subfields, a place with its roads or its region); a place with page: true adds its written body from
    content/quantum-map/pages/<id>.md. The
    builder adds the breadcrumb, the summary as the standfirst, links back to the map, and the lists of what the
    place needs, leads to, contains and links to on the site."""
    import shutil
    sys.path.insert(0, str(ROOT / 'scripts'))
    from asset_versions import version_assets
    from site_logo import site_logo
    from site_navigation import site_navigation, site_crumbs
    target = out / 'places'
    if target.exists():
        shutil.rmtree(target)
    ids = [pid for pid, p in sorted(m.places.items()) if 'pos' in p]
    if not ids:
        return []
    target.mkdir(parents=True)
    items = layer_items(m, catalogue(), crosswalk()) if items is None else items
    site = json.loads((ROOT / 'content/research.json').read_text())
    base = site.get('url', '').rstrip('/') + '/'
    leads = defaultdict(list)
    for pid, place in m.places.items():
        for x in place.get('prereqs', []):
            leads[x].append(pid)
    ref = PlaceHref(m)
    args = argument_links(m)
    strats = strategy_links(m)
    up = '../../'
    by_name = lambda xs: sorted((x for x in xs if x in m.places), key=lambda x: m.places[x]['name'].lower())
    working = defaultdict(list)
    for prj in projects_on_map(m).values():
        for x in prj['s']:
            working[x].append(prj)
    for pid in ids:
        p = m.places[pid]
        problems = []
        written = p.get('page') and (DATA / 'pages' / f'{pid}.md').is_file()
        body = markdown((DATA / 'pages' / f'{pid}.md').read_text(), ref, page_site_href(None), problems) if written else ''
        crumbs = site_crumbs(f'quantum-map/places/{pid}.html', p['name'],  # Map › field › subfield › … › the place
                             [(f'quantum-map/places/{a}.html' if 'pos' in m.places[a] else f'index.html#place={a}', m.places[a]['name'])
                              for a in reversed(m.ancestors(pid))])
        before, after = by_name(p.get('prereqs', [])), by_name(leads[pid])
        if p['kind'] == 'continent':
            figure = field_figure(m, pid, ref)
        else:
            figure = roads_figure(m, pid, before, after, ref) if before or after else locator_figure(m, pid, ref)

        def places(title, xs):
            if not xs:
                return ''
            return (f'<h2>{title}</h2><ul class="place-list">' +
                    ''.join(f'<li><a href="{ref(x)}">{html.escape(m.places[x]["name"])}</a></li>' for x in xs) + '</ul>')

        def pages(title, xs):
            if not xs:
                return ''
            return (f'<h2>{title}</h2><ul class="place-list">' +
                    ''.join(f'<li><a href="{up}{html.escape(i["href"])}">{html.escape(i["label"])}</a>'
                            f'<span>{" · ".join(filter(None, [i.get("date", ""), i["kind"].capitalize()]))}</span></li>'
                            for i in xs) + '</ul>')

        def proved(uses):
            if not uses:
                return ''
            blocks = ''.join(
                f'<h3><a href="../../index.html#place={pid}&amp;move={aid}">{html.escape(name)}</a></h3><p>{html.escape(step, quote=False)}</p>'
                '<ul class="place-list">' +
                ''.join(f'<li><a href="{ref(o)}">{html.escape(m.places[o]["name"])}</a> '
                        f'<span>{html.escape(c, quote=False)}</span></li>' for o, c in others) +
                ''.join(f'<li><a href="{up}news/papers/{html.escape(q)}/index.html">{html.escape(title)}</a> '
                        f'<span>Paper · {html.escape(c, quote=False)}</span></li>' for q, title, c in cites) + '</ul>'
                for aid, name, _, step, others, cites in uses)
            return '<h2>Proved the same way</h2>' + blocks

        def strategies(uses):
            if not uses:
                return ''
            return '<h2>Proof strategies</h2>' + ''.join(
                f'<h3><a href="../../index.html#place={pid}&amp;strategy={sid}">{html.escape(name)}</a></h3>' +
                ''.join((f'<p>{html.escape(m.places[thm]["name"])}</p>' if thm != pid else '') + '<dl class="place-steps">' +
                        ''.join(f'<dt>{html.escape(t)}</dt><dd>{html.escape(v, quote=False)}</dd>' for t, v in zip(steps, vals)) +
                        '</dl>' for thm, *vals in rows) +
                '<ul class="place-list">' +
                ''.join(f'<li><a href="{ref(o)}">{html.escape(m.places[o]["name"])}</a>'
                        '</li>' for o in others) + '</ul>'
                for sid, name, steps, rows, others in uses)

        own = items.get(pid, [])
        extra = (strategies(strats.get(pid, [])) + proved(args.get(pid, [])) +
                 places('Before this', before) + places('Where it leads', after) +
                 places('Inside this', by_name(m.children.get(pid, []))) +
                 places('Related', by_name(p.get('related', []))) +
                 pages('On this site', [i for i in own if LAYER_OF[i['kind']] == 'site']) +
                 (('<h2>Research projects</h2><ul class="place-list">' +
                   ''.join(f'<li><a href="{html.escape(prj["h"])}">{html.escape(prj["t"])}</a></li>' for prj in working[pid]) + '</ul>')
                  if working[pid] else '') +
                 pages('Papers and news', [i for i in own if LAYER_OF[i['kind']] == 'news'][:10]) +
                 ('<h2>Sources</h2><ol class="place-sources">' + ''.join(f'<li>{html.escape(x)}</li>' for x in p['sources']) + '</ol>'
                  if p.get('sources') else ''))
        kind = 'Field' if p['kind'] == 'continent' else p['kind'].capitalize()
        if p.get('standing'):
            kind += f' · {p["standing"]}'
        summary = html.escape(p['summary'], quote=False)
        if p.get('assumes'):   # what a conditional result rests on, said where its claim is
            summary += f'</p><p class="place-assumes">Assumes {html.escape(p["assumes"], quote=False)}.'
        text = body + summary + extra
        mathjax = (f'<script defer src="{up}assets/mathjax-config.js"></script>'
                   f'<script defer src="{up}assets/vendor/mathjax/tex-svg.js"></script>'
                   if '\\(' in text or '\\[' in text else '')
        title = html.escape(p['name'])
        description = html.escape(re.sub(r'\\[()\[\]]', '', p['summary']))
        ld = {'@context': 'https://schema.org', '@type': 'DefinedTerm', '@id': f'{base}quantum-map/places/{pid}.html',
              'identifier': pid, 'name': p['name'], 'description': re.sub(r'\\[()\[\]]', '', p['summary']),
              'url': f'{base}quantum-map/places/{pid}.html',
              'inDefinedTermSet': {'@type': 'DefinedTermSet', 'name': 'Quantum map', 'url': f'{base}quantum-map/data/'}}
        if p.get('aliases'):
            ld['alternateName'] = p['aliases']
        structured = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('</', '<\\/') + '</script>'
        page = f"""<!doctype html><!-- Generated by quantum-map/build.py from the map data{' and content/quantum-map/pages/' + pid + '.md' if written else ''}. -->
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title} | Quantum map | Quantum Research Center</title><meta name="description" content="{description}"><link rel="canonical" href="{base}quantum-map/places/{pid}.html"><link rel="icon" href="{up}icons/icon.svg"><script src="{up}assets/theme.js"></script><script src="{up}navigation.js"></script><link rel="stylesheet" href="{up}styles.css"><link rel="stylesheet" href="{up}news/editorial.css"><link rel="stylesheet" href="../place.css">{mathjax}{structured}</head>
<body class="editorial"><a class="skip-link" href="#main">Skip to content</a><header class="site-bar toolbar editorial-header">{site_logo('editorial-brand', up + 'index.html')}{site_navigation(f'quantum-map/places/{pid}.html', 'editorial-nav')}</header><main id="main" tabindex="-1" class="editorial-main"><article class="general-article place-page">
{crumbs}
<header><p class="story-label">{kind}</p><h1>{title}</h1><p class="article-deck">{summary}</p>
<p class="place-actions"><a href="../../index.html#place={pid}">See it on the map</a><a href="../../index.html#dir=..{pid}">Directions to here</a></p></header>
{figure}
<div class="article-prose">
{body}
<section class="place-links">{extra}</section>
</div></article></main><footer class="editorial-footer"><div><strong>Quantum Research Center</strong><p>News, learning, and inquiry into quantum science.</p></div><nav aria-label="Footer"><a href="{up}conferences/index.html">Conferences</a><a href="{up}companies/index.html">Companies</a><a href="{up}references/index.html">Bibliography</a><a href="mailto:{html.escape(site.get('email', ''))}">Contact</a></nav></footer></body></html>
"""
        (target / f'{pid}.html').write_text(version_assets(page, target))
    build_place_index(m, target, base, site)
    return ids


def build_place_index(m, target, base, site):
    """places/index.html: every place on the map as a tree, field › subfield › … , each a link to its page. It is
    the map's text alternative, and how a reader or a crawler reaches every place page without the map's script."""
    sys.path.insert(0, str(ROOT / 'scripts'))
    from asset_versions import version_assets
    from site_logo import site_logo
    from site_navigation import site_navigation, site_crumbs
    up = '../../'
    def tree(pid):
        kids = sorted((x for x in m.children.get(pid, []) if 'pos' in m.places[x]), key=lambda x: m.places[x]['name'].lower())
        inner = '<ul>' + ''.join(tree(x) for x in kids) + '</ul>' if kids else ''
        return f'<li><a href="{pid}.html">{html.escape(m.places[pid]["name"])}</a>{inner}</li>'
    fields = [c['id'] for c in m.world if 'pos' in m.places.get(c['id'], {})]
    count = sum(1 for p in m.places.values() if 'pos' in p)
    body = ''.join(f'<section class="place-tree-field" style="--field:var({m.places[f].get("colour", "--ink")})"><h2><a href="{f}.html">'
                   f'{html.escape(m.places[f]["name"])}</a></h2><ul class="place-tree">' +
                   ''.join(tree(x) for x in sorted(m.children.get(f, []), key=lambda x: m.places[x]['name'].lower()) if 'pos' in m.places[x]) +
                   '</ul></section>' for f in fields)
    page = f"""<!doctype html><!-- Generated by quantum-map/build.py from the map data. -->
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Every place on the quantum map | Quantum Research Center</title><meta name="description" content="The {count} places of the quantum map, by field and subfield, each with its own page."><link rel="canonical" href="{base}quantum-map/places/"><link rel="icon" href="{up}icons/icon.svg"><script src="{up}assets/theme.js"></script><script src="{up}navigation.js"></script><link rel="stylesheet" href="{up}styles.css"><link rel="stylesheet" href="{up}news/editorial.css"><link rel="stylesheet" href="../place.css"></head>
<body class="editorial"><a class="skip-link" href="#main">Skip to content</a><header class="site-bar toolbar editorial-header">{site_logo('editorial-brand', up + 'index.html')}{site_navigation('quantum-map/places/index.html', 'editorial-nav')}</header><main id="main" tabindex="-1" class="editorial-main"><article class="general-article place-page">
{site_crumbs('quantum-map/places/index.html', 'Every place')}
<header><p class="story-label">Quantum map</p><h1>Every place on the map</h1><p class="article-deck">The map's {count} places as a list, by field and subfield. Each name leads to its page; the map shows where it lies. The same places and their relations are published <a href="../data/index.html">as data</a>.</p></header>
<div class="article-prose place-index">{body}</div></article></main></body></html>
"""
    (target / 'index.html').write_text(version_assets(page, target))


DATASET_SCHEMA = 1   # raise when a field changes meaning or is removed; adding a field keeps the number
DATASET_LICENSE = 'https://creativecommons.org/licenses/by/4.0/'   # the data; the code stays under Apache 2.0
DATASET_CREDIT = 'The quantum map, Quantum Research Center'


def build_dataset(m, out, root=ROOT):
    """Write the map as open data in data/: places.json (the knowledge graph: what each place is and how places
    relate, with no positions), geography.json (where the map draws each place), former-ids.json (the old ids that
    still resolve) and index.html (what the files hold). Every place keeps its id for good; a renamed place keeps
    its old id in former_ids. The version is the date of the newest change and a digest of the contents."""
    sys.path.insert(0, str(ROOT / 'scripts'))
    from asset_versions import version_assets
    from site_logo import site_logo
    from site_navigation import site_navigation, site_crumbs
    site = json.loads((root / 'content/research.json').read_text())
    base = site.get('url', '').rstrip('/') + '/'
    placed = [pid for pid, p in sorted(m.places.items()) if 'pos' in p]
    fields = [c['id'] for c in m.world]
    places, edges, geography, former = [], [], {}, {}
    for pid in placed:
        p = m.places[pid]
        entry = {'id': pid, 'name': p['name'], 'kind': 'field' if p['kind'] == 'continent' else p['kind']}
        for key in ('type', 'aliases'):
            if p.get(key):
                entry[key] = p[key]
        entry['field'] = m.continent(pid)
        for key, rel in (('parent', 'part_of'), ('area', 'in_area')):
            if p.get(key) in m.places:
                entry[key] = p[key]
                edges.append([pid, rel, p[key]])
        for key, rel in (('also_in', 'also_in'), ('prereqs', 'requires'), ('related', 'related')):
            xs = [x for x in p.get(key, []) if x in m.places]
            if xs:
                entry[key] = xs
                edges.extend([pid, rel, x] for x in xs)
        entry['summary'] = p.get('summary', '')
        for key in ('standing', 'assumes'):
            if p.get(key):
                entry[key] = p[key]
        entry['sources'] = p.get('sources', [])
        entry['status'] = p.get('status', 'stub')
        entry['written_page'] = bool(p.get('page'))
        entry['page'] = f'{base}quantum-map/places/{pid}.html'
        entry['map'] = f'{base}#place={pid}'
        for key in ('added', 'updated'):
            if p.get(key):
                entry[key] = p[key]
        places.append(entry)
        geography[pid] = {k: p[k] for k in ('pos', 'minzoom', 'coastline', 'colour') if k in p}
        for old in p.get('former_ids', []):
            former[old] = pid
    newest = max((p.get('updated') or p.get('added') or '' for p in m.places.values()), default='')
    body = json.dumps({'places': places, 'edges': edges}, ensure_ascii=False, sort_keys=True)
    version = f"{newest}+{hashlib.sha256((body + json.dumps(geography, sort_keys=True)).encode()).hexdigest()[:8]}"
    head = {'schema': DATASET_SCHEMA, 'version': version, 'documentation': f'{base}quantum-map/data/',
            'license': DATASET_LICENSE, 'attribution': f'{DATASET_CREDIT}, {base}quantum-map/data/'}
    meta = json.dumps({'@context': 'https://schema.org', '@type': 'Dataset', 'name': 'The quantum map',
                       'description': 'The places of the quantum map and their relations, with stable ids.',
                       'url': f'{base}quantum-map/data/', 'version': version, 'license': DATASET_LICENSE,
                       'creator': {'@type': 'Organization', 'name': 'Quantum Research Center', 'url': base},
                       'distribution': [{'@type': 'DataDownload', 'encodingFormat': 'application/json',
                                         'contentUrl': f'{base}quantum-map/data/{n}'}
                                        for n in ('places.json', 'geography.json', 'former-ids.json')]},
                      ensure_ascii=False).replace('</', '<\\/')
    target = out / 'data'
    target.mkdir(exist_ok=True)
    write = lambda name, data: (target / name).write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n')
    write('places.json', {**head, 'fields': fields, 'places': places, 'edges': edges})
    write('geography.json', {**head, 'world': WORLD, 'places': geography})
    write('former-ids.json', {**head, 'former_ids': dict(sorted(former.items()))})
    counts = defaultdict(int)
    for e in edges:
        counts[e[1]] += 1
    rows = ''.join(f'<tr><th scope="row"><code>{k}</code></th><td>{v}</td></tr>' for k, v in [
        ('id', 'Permanent identifier, lower case with hyphens. It never changes; a renamed place keeps its old ids in <code>former-ids.json</code>.'),
        ('name', 'The name shown on the map; <code>aliases</code> are other names it is known by.'),
        ('kind', 'field, subfield, topic, concept, result, algorithm, protocol, code, experiment or platform.'),
        ('type', 'For a topic: area, method, object or principle.'),
        ('field', 'The field the place lies in.'),
        ('parent', 'The place it lies inside on the map (relation <code>part_of</code>).'),
        ('area', 'For a place inside a topic that groups others, that topic (relation <code>in_area</code>).'),
        ('also_in', 'Other places it belongs to as well (relation <code>also_in</code>).'),
        ('prereqs', 'Places to understand first (relation <code>requires</code>); the roads of the map.'),
        ('related', 'Places closely connected without one coming first (relation <code>related</code>).'),
        ('summary', 'One paragraph stating what the place is, with its key result and attribution. Mathematics is TeX between <code>\\(</code> <code>\\)</code> or <code>\\[</code> <code>\\]</code>; the macros <code>\\ket</code>, <code>\\bra</code>, <code>\\braket</code>, <code>\\ketbra</code> and <code>\\tr</code> are those of the site.'),
        ('sources', 'The references the summary rests on.'),
        ('standing', 'For a result, how settled it is: <code>proved</code> (a published proof, refereed or in a standard text), <code>conditional</code> (proved assuming a named conjecture, given in <code>assumes</code>), <code>demonstrated</code> (shown by experiment or a published numerical study), <code>announced</code> (a preprint or claim not yet refereed or checked), <code>conjectured</code> (stated but neither proved nor confirmed) or <code>refuted</code> (claimed, then disproved or withdrawn).'),
        ('status', 'How far the map has surveyed the place: <code>described</code> (summary and sources) or <code>paged</code> (with a written page). It says nothing about whether the claim is established.'),
        ('written_page', 'Whether the place page carries a written explanation beyond the generated one.'),
        ('page, map', 'The place page, and the map opened at the place.'),
        ('added, updated', 'Dates of the place\'s first entry and last change.')])
    rels = ''.join(f'<li><code>{k}</code>: {v}</li>' for k, v in sorted(counts.items()))
    up = '../../'
    page = f"""<!doctype html><!-- Generated by quantum-map/build.py from the map data. -->
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>The quantum map as data | Quantum Research Center</title><meta name="description" content="The places of the quantum map and their relations as versioned JSON, with stable ids."><link rel="canonical" href="{base}quantum-map/data/"><link rel="icon" href="{up}icons/icon.svg"><script src="{up}assets/theme.js"></script><script src="{up}navigation.js"></script><link rel="stylesheet" href="{up}styles.css"><link rel="stylesheet" href="{up}news/editorial.css"><link rel="stylesheet" href="../place.css"><script type="application/ld+json">{meta}</script></head>
<body class="editorial"><a class="skip-link" href="#main">Skip to content</a><header class="site-bar toolbar editorial-header">{site_logo('editorial-brand', up + 'index.html')}{site_navigation('quantum-map/data/index.html', 'editorial-nav')}</header><main id="main" tabindex="-1" class="editorial-main"><article class="general-article place-page">
{site_crumbs('quantum-map/data/index.html', 'The map as data', [('quantum-map/places/index.html', 'Every place')])}
<header><p class="story-label">Quantum map</p><h1>The map as data</h1><p class="article-deck">The places of the map and their relations, as JSON files rebuilt with the map. Ids are permanent, so a reference to a place keeps working as the map grows.</p></header>
<div class="article-prose">
<h2>Files</h2>
<ul class="place-list">
<li><a href="places.json">places.json</a><span>{len(places)} places and {len(edges)} relations: what each place is and how places connect</span></li>
<li><a href="geography.json">geography.json</a><span>where the map draws each place: position, the zoom it appears at, and the coastlines of the fields</span></li>
<li><a href="former-ids.json">former-ids.json</a><span>{len(former)} old ids and the place each now names</span></li>
</ul>
<p>This release is version <code>{version}</code>, schema {DATASET_SCHEMA}. The version is the date of the newest change and a digest of the contents; the schema number rises only when a field changes meaning or is removed. The knowledge and its drawing are kept apart: <code>places.json</code> holds no positions, and the positions in <code>geography.json</code> are editorial, kept fixed so that readers can return to a place, and moved only in a logged re-survey.</p>
<h2>A place</h2>
<table class="data-fields"><tbody>{rows}</tbody></table>
<h2>Relations</h2>
<p><code>edges</code> lists every relation once as <code>[from, relation, to]</code>, the same information as the place fields in one list:</p>
<ul>{rels}</ul>
<p>Each place also has a page with its relations drawn and listed, and the <a href="../places/index.html">list of every place</a> gives them by field and subfield.</p>
<h2>Licence</h2>
<p>The data are released under the <a href="{DATASET_LICENSE}" rel="license">Creative Commons Attribution 4.0 International licence</a> (CC BY 4.0): they may be copied, changed and republished for any purpose, provided the source is credited, for example as <q>{DATASET_CREDIT}, {base}quantum-map/data/, version {version}</q>, and changes are indicated. Each file names the licence in its <code>license</code> field. The code that builds the map is under the Apache License 2.0.</p>
</div></article></main></body></html>
"""
    (target / 'index.html').write_text(version_assets(page, target))
    return version


def build_redirect(root=ROOT):
    """The old mind-map at /map/ was retired at M6: map/index.html now forwards to the quantum map, turning its topic
    links (/map/#topic-id) into place links. Its renamed topic ids are kept in former_ids, which the map resolves."""
    site = json.loads((root / 'content/research.json').read_text())
    canonical = site.get('url', '').rstrip('/') + '/quantum-map/'
    page = ('<!doctype html><!-- Generated by quantum-map/build.py: the old /map/ forwards to the quantum map. -->\n'
            '<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>The topic map has moved | Quantum Research Center</title><meta name="robots" content="noindex">'
            f'<link rel="canonical" href="{canonical}">'
            '<script>(() => { const id = location.hash.slice(1);'
            " location.replace('../index.html' + (id && id !== 'quantum-world' ? '#place=' + encodeURIComponent(id) : ''));"
            ' })();</script>'
            '<meta http-equiv="refresh" content="0;url=../index.html"></head>'
            '<body><main><h1>The topic map has moved</h1><p>It is now the quantum map, where every topic has a place.'
            ' <a href="../index.html">Open the quantum map →</a></p></main></body></html>\n')
    (root / 'map').mkdir(exist_ok=True)
    (root / 'map/index.html').write_text(page)


def build_page(m, out, index, top, version, nav=True):
    sys.path.insert(0, str(ROOT / 'scripts'))
    from asset_versions import version_assets
    meta = {'version': version, 'world': WORLD, 'dataZoom': top, 'maxZoom': MAX_ZOOM, 'kinds': KIND_ORDER, 'types': TOPIC_TYPES,
            'tiles': index, 'continents': [{'id': c['id'], 'name': c['name'], 'colour': c.get('colour', '--ink'),
                                            'pos': c['pos'], 'coast': c['coastline']} for c in m.world],
            'search': {f.stem: hashlib.sha256(f.read_bytes()).hexdigest()[:8] for f in sorted((out / 'search').glob('*.json'))}}
    data = json.dumps(meta, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    # No site header: the map is the landing page, and its section buttons (template.html.in) are the navigation.
    from site_logo import site_logo
    page = ((ROOT / 'quantum-map/template.html.in').read_text().replace('<!-- LOGO -->', site_logo('news-brand', '../index.html'))
            .replace('<!-- DIRECTORY -->', directory(m)).replace('<!-- THREADS -->', thread_toggles(m))
            
            .replace('<!-- DATA -->', f'<script id="map-data" type="application/json">{data}</script>'))
    if nav and out == OUT:  # the site's map lives at its root only; /quantum-map/ forwards there
        landing(page, m)
        forward_to_landing(out)
        return
    (out / 'index.html').write_text('<!-- Generated by quantum-map/build.py; edit template.html.in, map.css and map.js. -->\n'
                                    + version_assets(page.replace('</title>', f'</title><link rel="canonical" href="{SITE_URL}/">', 1), out))


def forward_to_landing(out):
    """quantum-map/index.html forwards to the map at the site's root, keeping the view and selection in the address."""
    (out / 'index.html').write_text(
        '<!doctype html><!-- Generated by quantum-map/build.py: the map is the landing page; this address forwards there. -->\n'
        '<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<title>Quantum map | Quantum Research Center</title><meta name="robots" content="noindex"><link rel="canonical" href="{SITE_URL}/">'
        "<script>location.replace('../index.html' + location.hash);</script>"
        '<meta http-equiv="refresh" content="0;url=../index.html"></head>'
        '<body><main><h1>Quantum map</h1><p>The map is the site\'s home page. <a href="../index.html">Open the map →</a></p></main></body></html>\n')


def landing(page, m):
    """The site's landing page is the map itself: the same page as quantum-map/index.html, written at the root with
    its paths one folder up and data-base telling map.js where its data files are."""
    from asset_versions import version_assets
    root = (page.replace('href="../', 'href="').replace('src="../', 'src="')
            .replace('href="map.css"', 'href="quantum-map/map.css"').replace('src="map.js"', 'src="quantum-map/map.js"')
            .replace('href="places/', 'href="quantum-map/places/')
            .replace('<div id="quantum-map" class="qmap">', '<div id="quantum-map" class="qmap" data-base="quantum-map/">')
            .replace('<title>Quantum map | Quantum Research Center</title>',
                     f'<title>Quantum Research Center: a map of quantum science</title><link rel="canonical" href="{SITE_URL}/">')
            .replace('<h1 class="visually-hidden">Quantum map</h1>', '<h1 class="visually-hidden">Quantum Research Center: the quantum map</h1>'))
    assert 'data-base=' in root and 'quantum-map/map.js' in root, 'the map template changed; update landing()'
    (ROOT / 'index.html').write_text('<!-- Generated by quantum-map/build.py: the landing page is the quantum map. -->\n'
                                     + version_assets(root, ROOT))


def synthetic(count, seed=1):
    """A test world of about `count` places on the real coastlines, for performance work only (never committed)."""
    rng = random.Random(seed)
    keep = ('id', 'name', 'kind', 'parent', 'minzoom', 'pos', 'colour', 'coastline', 'status')
    world = [{k: c[k] for k in keep if k in c} for c in json.loads((DATA / 'world.json').read_text())]
    files = {c['id']: [] for c in world}
    for c in world:
        for i in range(10):
            sid = f'{c["id"]}-s{i}'
            files[c['id']].append({'id': sid, 'name': f'Subfield {c["name"][8:]} {i}', 'kind': 'subfield',
                                   'parent': c['id'], 'minzoom': 2, 'status': 'stub'})
            files[c['id']] += [{'id': f'{sid}-t{j}', 'name': f'Topic {i}.{j}', 'kind': 'topic', 'type': 'object', 'parent': sid,
                                'minzoom': 4, 'status': 'stub'} for j in range(14)]
    m = Map(world, files)
    place_new(m)
    topics = [pid for pid, p in m.places.items() if p['kind'] == 'topic' and 'pos' in p]
    per_concept = max(0, math.ceil((count - len(m.places)) / (8 * len(topics))) - 1)

    def around(parent, zoom, n, kind, label):
        px, py = m.places[parent]['pos']
        radius, gap, spots = .9 * spacing(m.places[parent]['minzoom']), spacing(zoom), []
        for _ in range(n * 30):
            if len(spots) == n:
                break
            a, r = rng.uniform(0, 2 * math.pi), radius * math.sqrt(rng.random())
            q = (round(px + r * math.cos(a)), round(py + r * math.sin(a)))
            if r > gap and all(dist(q, s) >= gap for s in spots):
                spots.append(q)
        home = files[m.continent(parent)]
        for k, q in enumerate(spots):
            pid = f'{parent}-{kind[0]}{k}'
            home.append({'id': pid, 'name': f'{label} {pid.split("-", 2)[-1]}', 'kind': kind, 'parent': parent,
                         'minzoom': zoom, 'pos': list(q), 'status': 'stub'})
        return [f'{parent}-{kind[0]}{k}' for k in range(len(spots))]

    concepts = [c for t in topics for c in around(t, 6, 8, 'concept', 'Concept')]
    m = Map(world, files)
    for c in concepts:
        around(c, 8, per_concept, 'result', 'Result')
    # Roads as dense as a well-connected map: each place needs the sibling before it, and every fifth is related
    # to a place in a neighbouring subfield (or, rarely, field).
    m = Map(world, files)
    for parent, kids in m.children.items():
        kids = sorted(kids)
        for a, b in zip(kids, kids[1:]):
            if m.places[b]['kind'] != 'subfield':
                m.places[b]['prereqs'] = [a]
    pool = [pid for pid, p in m.places.items() if p['kind'] in ('topic', 'concept')]
    for pid in pool[::5]:
        other = rng.choice(pool)
        if other != pid and m.places[pid]['minzoom'] == m.places[other]['minzoom']:
            m.places[pid]['related'] = [other]
    return Map(world, files)


def build_synthetic(out, count):
    """Build a synthetic world into out/quantum-map/, with copies of the site files the page loads."""
    import shutil
    m = synthetic(count)
    for rel in ('styles.css', 'navigation.js', 'icons/icon.svg', 'assets/theme.js',
                'quantum-map/map.js', 'quantum-map/map.css'):
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, out / rel)
    index, top, version = build_tiles(m, out / 'quantum-map')
    # Layer data as dense as a busy year: 8,000 papers and 3,000 site pages, each on one or two places.
    rng, ids = random.Random(2), sorted(pid for pid, p in m.places.items() if p['kind'] != 'continent')
    pages, walk = {}, {}
    for i in range(11000):
        key = f'news/papers/{i}/index.html' if i < 8000 else f'education/synthetic/{i}.html'
        pages[key] = {'label': f'Synthetic page {i}', 'kind': 'paper' if i < 8000 else 'chapter',
                      **({'date': f'2026-{1 + i % 12:02}-{1 + i % 28:02}'} if i < 8000 else {})}
        walk[key] = rng.sample(ids, rng.choice((1, 1, 2)))
    version = hashlib.sha256((version + build_index(m, out / 'quantum-map', pages, walk)).encode()).hexdigest()[:10]
    build_page(m, out / 'quantum-map', index, top, version, nav=False)
    return m, index


# Commands -------------------------------------------------------------------------------------------------------

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command')
    p = sub.add_parser('place')
    p.add_argument('--relocate', action='append', default=[], metavar='ID')
    p = sub.add_parser('resurvey')
    p.add_argument('--root', help='the field at the centre (default: as last surveyed)')
    p.add_argument('--anchor', help='a field to keep at a fixed direction (default: as last surveyed)')
    p.add_argument('--anchor-angle', type=float, help='its direction in degrees, clockwise from east')
    p.add_argument('--trees', help='comma-separated fields laid out as learning trees, the rest as the onion '
                                   '(default: as last surveyed; "none" for the onion everywhere)')
    sub.add_parser('landmarks', help='choose the landmark topics shown at zoom 3 (positions never change)')
    sub.add_parser('check')
    sub.add_parser('report')
    p = sub.add_parser('find')
    p.add_argument('term')
    sub.add_parser('suggest-links')
    p = sub.add_parser('preview')
    p.add_argument('out', type=Path)
    p.add_argument('--zoom', type=int)
    p.add_argument('--center')
    p = sub.add_parser('add-continent')
    for name in ('id', 'name'):
        p.add_argument(name)
    for name in ('x', 'y', 'radius'):
        p.add_argument(name, type=int)
    p.add_argument('--colour', required=True)
    p = sub.add_parser('synthetic')
    p.add_argument('out', type=Path)
    p.add_argument('--places', type=int, default=50000)
    args = parser.parse_args(argv)
    if args.command == 'synthetic':
        m, index = build_synthetic(args.out, args.places)
        print(f'Built a synthetic world of {len(m.places)} places in {sum(map(len, index))} tiles at {args.out}.')
        return 0
    m = load()

    if args.command == 'place':
        placed, raised, failed = place_new(m, args.relocate)
        save(m)
        print(f'Placed {len(placed)} places.')
        for pid, old, new in raised:
            print(f'  {pid}: no room at z{old}; appears from z{new}')
        for pid, why in failed:
            print(f'  not placed: {pid} ({why})')
        if args.relocate:
            print('Record each relocation in content/quantum-map/LOG.md as: Relocated `ID` from [x, y]: reason.')
        errors = check(m, require_pos=False)
        print('\n'.join(errors) if errors else 'Checks pass.')
        return 1 if failed or errors else 0
    if args.command == 'resurvey':
        last = m.layout or {}
        root, anchor = args.root or last.get('root'), args.anchor or last.get('anchor')
        angle = args.anchor_angle if args.anchor_angle is not None else last.get('anchor_angle', 0)
        if root not in m.places or anchor not in m.places:
            raise SystemExit('name the central field with --root and a field to orient by with --anchor')
        before = layout_stats(m)
        trees = last.get('trees', []) if args.trees is None else [] if args.trees == 'none' else args.trees.split(',')
        unknown = [t for t in trees if t not in m.places or m.places[t]['kind'] != 'continent']
        if unknown:
            raise SystemExit(f'not fields: {", ".join(unknown)}')
        placed, raised, failed = survey(m, root, anchor, angle, date.today().isoformat(), trees)
        save(m)
        print(f'Re-surveyed {len(placed)} places; fields {" → ".join(m.layout["order"])}; learning trees: '
              f'{", ".join(m.layout.get("trees", [])) or "none (the onion everywhere)"}.')
        print(f'  before: {before or "no onion yet"}\n  after:  {layout_stats(m)}')
        for pid, old, new in raised:
            print(f'  {pid}: no room at z{old}; appears from z{new}')
        for pid, why in failed:
            print(f'  not placed: {pid} ({why})')
        print(f'Record it in content/quantum-map/LOG.md as: Re-surveyed the map on {m.layout["surveyed"]}: reason.')
        errors = check(m)
        print('\n'.join(errors) if errors else 'Checks pass.')
        return 1 if failed or errors else 0
    if args.command == 'landmarks':
        chosen = landmarks(m)
        save(m)
        print(f'{len(chosen)} landmark topics appear at zoom {KINDS["topic"] - 1}: ' +
              ', '.join(m.places[x]['name'] for x in chosen[:12]) + (' …' if len(chosen) > 12 else ''))
        errors = check(m)
        print('\n'.join(errors) if errors else 'Checks pass.')
        return 1 if errors else 0
    if args.command == 'check':
        baseline = {} if resurveyed() else committed_positions()
        errors = check(m, baseline, relocations(), root=ROOT)
        print('\n'.join(errors) if errors else f'All checks pass for {len(m.places)} places.')
        return 1 if errors else 0
    if args.command == 'report':
        print(report(m))
        return 0
    if args.command == 'suggest-links':
        pages = catalogue()
        for key, pid, hit in suggest_links(m, pages, crosswalk()):
            print(f'{key}  →  {pid}   ("{hit}" in: {pages[key]["label"][:80]})')
        return 0
    if args.command == 'find':
        print('\n'.join(find(m, args.term)) or 'No match.')
        return 0
    if args.command == 'preview':
        args.out.write_text(preview(m, args.zoom, args.center))
        print(f'Wrote {args.out}')
        return 0
    if args.command == 'add-continent':
        if args.id in m.places:
            raise SystemExit(f'{args.id} already exists')
        entry = {'id': args.id, 'name': args.name, 'kind': 'continent', 'parent': None, 'minzoom': 0,
                 'pos': [args.x, args.y], 'colour': args.colour,
                 'coastline': coastline((args.x, args.y), args.radius, seed_of(args.id)),
                 'children_complete': False, 'status': 'stub', 'added': date.today().isoformat()}
        m.world.append(entry)
        m.files.setdefault(args.id, [])
        m = Map(m.world, m.files)
        errors = geometry_errors(m)
        if errors:
            raise SystemExit('\n'.join(errors))
        save(m)
        print(f'Added continent {args.id}; record the decision in content/quantum-map/LOG.md.')
        return 0

    # Site build step: validate, then write the tiles and the page.
    errors = check(m)
    if errors:
        print('Quantum map data is invalid:\n' + '\n'.join(errors))
        return 1
    index, top, version = build_tiles(m, OUT)
    version = hashlib.sha256((version + build_index(m, OUT)).encode()).hexdigest()[:10]
    build_page(m, OUT, index, top, version)
    written = build_place_pages(m, OUT)
    build_dataset(m, OUT)
    build_redirect()
    print(f'Built the quantum map: {len(m.places)} places in {sum(map(len, index))} tiles, zoom 0–{top}; '
          f'{len(written)} place pages.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
