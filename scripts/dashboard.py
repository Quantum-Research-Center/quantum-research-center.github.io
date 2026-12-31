#!/usr/bin/env python3
"""Local dashboard for the website and the organisation's repositories.

    python3 scripts/dashboard.py            # write .cache/dashboard/index.html and print its path
    python3 scripts/dashboard.py --fetch    # first run `git fetch` in every local clone
    python3 scripts/dashboard.py --offline  # use the cached GitHub listing, make no network call
    python3 scripts/dashboard.py --open     # open the page in the default browser afterwards

The page is written under .cache/, which git ignores and no builder reads, so it is never committed or
deployed. It reads only: git state of this repository and of the organisation's clones that sit beside it
(their origin must be the organisation), GitHub's public listing of the organisation's repositories (cached
for an hour), and the website's content files. It changes nothing except, with --fetch, remote-tracking refs.
"""
import argparse
import datetime as dt
import glob
import html
import json
import math
import re
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NEWS = ROOT.parent / 'news'  # the news repository's checkout, beside this one
RESEARCH = ROOT.parent / 'research'  # and the research repository's, which holds the papers
MAP = ROOT.parent / 'map'  # the map repository's checkout
OUT = ROOT / '.cache' / 'dashboard'
CACHE = OUT / 'github.json'
ORG = 'Quantum-Research-Center'
MAIN = 'quantum-research-center.github.io'
CACHE_SECONDS = 3600
TODAY = dt.date.today()


def git(path, *args):
    try:
        return subprocess.run(['git', '-C', str(path), *args], capture_output=True, text=True, timeout=60).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ''


def load(path, default=None):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return default


# ---------------------------------------------------------------- GitHub listing

def github_listing(offline):
    cached = load(CACHE)
    fresh = cached and time.time() - cached.get('at', 0) < CACHE_SECONDS
    if offline or fresh:
        return (cached or {}).get('repos', []), (cached or {}).get('at')
    sys.path.insert(0, str(ROOT / 'scripts'))
    try:
        from project_sites import repositories
        repos = [{k: r.get(k) for k in ('name', 'description', 'pushed_at', 'has_pages', 'archived', 'visibility',
                                        'open_issues_count', 'default_branch', 'html_url', 'fork')}
                 for r in repositories(ORG)]
    except Exception as error:  # network or rate limit: fall back to the cache
        print(f'GitHub listing unavailable ({error}); using the cache', file=sys.stderr)
        return (cached or {}).get('repos', []), (cached or {}).get('at')
    OUT.mkdir(parents=True, exist_ok=True)
    now = time.time()
    CACHE.write_text(json.dumps({'at': now, 'repos': repos}, indent=1))
    return repos, now


# ---------------------------------------------------------------- local clones

def org_clones():
    """Clones beside this repository whose origin is the organisation, by repository name."""
    found = {}
    for path in sorted(ROOT.parent.iterdir()):
        if not (path / '.git').exists():
            continue
        url = git(path, 'remote', 'get-url', 'origin')
        match = re.search(rf'github\.com[:/]{ORG}/([^/]+?)(?:\.git)?$', url)
        if match:
            found[match.group(1)] = path
    return found


def clone_state(path, fetch):
    if fetch:
        git(path, 'fetch', '--quiet', '--prune')
    dirty = [line for line in git(path, 'status', '--porcelain').splitlines() if line]
    counts = git(path, 'rev-list', '--left-right', '--count', '@{u}...HEAD').split()
    refs = []
    for line in git(path, 'for-each-ref', '--sort=-committerdate',
                    '--format=%(refname:short)\t%(committerdate:short)\t%(subject)',
                    'refs/heads', 'refs/remotes/origin').splitlines():
        name, date, subject = (line.split('\t') + ['', ''])[:3]
        if name in ('origin', 'origin/HEAD'):
            continue
        refs.append({'name': name, 'date': date, 'subject': subject})
    seen, branches = set(), []
    for ref in refs:  # a local branch and its origin copy count once
        key = ref['name'].removeprefix('origin/')
        if key not in seen:
            seen.add(key)
            branches.append(ref)
    return {
        'branch': git(path, 'branch', '--show-current') or '(detached)',
        'dirty': dirty,
        'behind': int(counts[0]) if len(counts) == 2 else None,
        'ahead': int(counts[1]) if len(counts) == 2 else None,
        'last': git(path, 'log', '-1', '--format=%cs\t%s').split('\t'),
        'branches': branches,
        'manifest': (path / 'qrc.json').exists(),
    }


# ---------------------------------------------------------------- website content

def newest(values):
    values = [v for v in values if isinstance(v, str) and re.match(r'\d{4}-\d{2}-\d{2}', v)]
    return max(values)[:10] if values else None


def routines():
    papers = [load(f, {}) for f in glob.glob(str(RESEARCH / 'content/papers/*.json')) if not f.endswith('_collection.json')]
    approved = newest(p.get('approved_on') for p in papers)
    articles = [load(f, {}) for f in glob.glob(str(NEWS / 'content/news-articles/*.json'))]
    log = (MAP / 'content/LOG.md').read_text() if (MAP / 'content/LOG.md').exists() else ''
    inbox = load(RESEARCH / 'content/arxiv-inbox.json', {})
    return [
        ('Papers approved', approved, f"{sum(p.get('approved_on') == approved for p in papers)} that day", 1),
        ('AI claims reviewed', (load(NEWS / 'content/ai-claims.json', {}) or {}).get('reviewed_on'), '', 1),
        ('AI lab watch checked', (load(NEWS / 'content/ai-lab-watch.json', {}) or {}).get('checked_on'), '', 1),
        ('arXiv inbox fetched', newest([inbox.get('fetched_at')]), f"{len(inbox.get('papers', []))} papers", 1),
        ('News article published', newest(a.get('published') for a in articles), '', 7),
        ('Map growth logged', newest(re.findall(r'^## (\d{4}-\d{2}-\d{2})', log, re.M)), '', 2),
    ]


def content():
    places = []
    for f in glob.glob(str(MAP / 'content/places/*.json')):
        data = load(f, [])
        places += data if isinstance(data, list) else []
    status = {}
    for p in places:
        status[p.get('status', '?')] = status.get(p.get('status', '?'), 0) + 1
    # The courses live in the education repository; its checkout sits beside this one.
    courses = {Path(c).parent.name: len(glob.glob(c + '/*.html'))
               for c in sorted(glob.glob(str(ROOT.parent / 'education/*/content')))}
    catalog = {c.get('slug') or c.get('id') or c.get('title') for c in (load(ROOT.parent / 'education/courses.json', []) or [])}
    world = load(MAP / 'content/world.json', []) or []
    parent = {p['id']: p.get('parent') for p in world + places if isinstance(p, dict) and 'id' in p}

    def field(i):
        for _ in range(60):
            if not parent.get(i):
                return i
            i = parent[i]
        return i
    per_field = {}
    for p in places:
        per_field[field(p['id'])] = per_field.get(field(p['id']), 0) + 1
    return {
        'places': len(places), 'status': status, 'per_field': per_field, 'paged': sum(1 for p in places if p.get('page')),
        'papers': len(glob.glob(str(RESEARCH / 'content/papers/*.json'))) - 1,
        'articles': len(glob.glob(str(NEWS / 'content/news-articles/*.json'))),
        'research': len(list((ROOT / 'content/research').iterdir())) if (ROOT / 'content/research').exists() else 0,
        'courses': courses, 'catalog': catalog,
    }


def build_freshness():
    site = ROOT / '_site' / 'index.html'
    head = git(ROOT, 'log', '-1', '--format=%ct')
    if not site.exists() or not head:
        return 'no build in _site', False
    built = dt.datetime.fromtimestamp(site.stat().st_mtime)
    stale = site.stat().st_mtime < int(head)
    return f"{built:%d %b %H:%M}, {'older than the last commit' if stale else 'after the last commit'}", not stale


# ---------------------------------------------------------------- page

def e(value):
    return html.escape('' if value is None else str(value))


def age(date):
    try:
        return (TODAY - dt.date.fromisoformat(date[:10])).days
    except (TypeError, ValueError):
        return None


def say_age(days):
    if days is None:
        return 'never'
    return 'today' if days == 0 else ('yesterday' if days == 1 else f'{days} days ago')


def sync(state):
    """(level, words) for a clone: ok, warn or none."""
    if not state:
        return 'none', 'no local clone'
    bits = []
    if state['dirty']:
        bits.append(f"{len(state['dirty'])} uncommitted")
    if state['ahead']:
        bits.append(f"{state['ahead']} to push")
    if state['behind']:
        bits.append(f"{state['behind']} to pull")
    if state['ahead'] is None:
        bits.append('no upstream')
    return ('warn', ', '.join(bits)) if bits else ('ok', 'clean, in step')


# The map's field colours as styles.css defines them (light, dark), keyed by the colour name world.json gives.
FIELD_COLOURS = {'--violet': ('#7654b5', '#be9aff'), '--blue': ('#246593', '#79dce9'),
                 '--topic-information': ('#2f7a5b', '#7fd6a8'), '--section-heading': ('#17665e', '#7ed3c4'),
                 '--warm': ('#934d36', '#f0a58a'), '--subsection-heading': ('#79416b', '#e3a8d6')}
# Clockwise from the top, so that fields one project often spans (mechanics, information) sit side by side.
FIELD_ORDER = ['quantum-mechanics', 'quantum-information', 'quantum-computing', 'quantum-communication',
               'quantum-matter-and-fields', 'quantum-technology']


def fields_of(name, clone):
    """'off' for a project outside the quantum map, else the map fields its places lie in: from its qrc.json when it
    has one, otherwise from projects.json in the research repository beside this one (scope and places), which the quantum map reads too."""
    manifest = load(clone / 'qrc.json', {}) if clone else {}
    entry = next((p for p in (load(ROOT.parent / 'research/projects.json', {}) or {}).get('projects', []) if p.get('repo') == name), {})
    if (manifest if isinstance(manifest, dict) else {}).get('scope', entry.get('scope')) == 'other':
        return 'off'
    if isinstance(manifest, dict) and manifest.get('fields'):
        return list(manifest['fields'])
    top, count = place_fields(), {}
    for pid in entry.get('places', []):
        if top.get(pid):
            count[top[pid]] = count.get(top[pid], 0) + 1
    return sorted(count, key=lambda f: -count[f]) or None  # the field with most of its places first


_PLACE_FIELDS = {}


def place_fields():
    """place id -> the field (continent) it lies in."""
    if not _PLACE_FIELDS:
        places = []
        for f in glob.glob(str(MAP / 'content/places/*.json')):
            data = load(f, [])
            places += data if isinstance(data, list) else []
        world = load(MAP / 'content/world.json', []) or []
        parent = {p['id']: p.get('parent') for p in world + places if isinstance(p, dict) and 'id' in p}
        for pid in parent:
            i = pid
            for _ in range(60):
                if not parent.get(i):
                    break
                i = parent[i]
            _PLACE_FIELDS[pid] = i
    return _PLACE_FIELDS


def continents():
    world = load(MAP / 'content/world.json', []) or []
    found = [c for c in world if isinstance(c, dict) and not c.get('parent')]
    found.sort(key=lambda c: FIELD_ORDER.index(c['id']) if c['id'] in FIELD_ORDER else len(FIELD_ORDER))
    for i, c in enumerate(found):
        c['angle'] = -90 + 360 / len(found) * i
        c['short'] = re.sub(r'^Quantum ', '', c['name']).capitalize().replace(' and ', ' & ')
        c['var'] = '--f' + str(i)
    return found


def org_map(names, by_name, states, projects, data, clones):
    cx, cy, R, ring = 500, 330, 150, 248
    fields = continents()
    angle = {c['id']: c['angle'] for c in fields}
    colour = {c['id']: c['var'] for c in fields}
    point = lambda a, r: (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
    out = ['<svg viewBox="0 0 1000 680" role="img" aria-labelledby="om-t om-d"><title id="om-t">The organisation on the '
           'quantum map</title><desc id="om-d">The website is the map at the centre, divided into its fields with the number '
           'of places in each. Project repositories sit around it next to the fields they work in, outlined by the state of '
           'their local clone. Projects outside the quantum map and projects without a field are listed in two boxes.</desc>']
    for c in fields:
        (x1, y1), (x2, y2), (lx, ly) = point(c['angle'] - 30, R), point(c['angle'] + 30, R), point(c['angle'], 100)
        n = data['per_field'].get(c['id'], 0)
        out.append(f'<path d="M{cx} {cy}L{x1:.1f} {y1:.1f}A{R} {R} 0 0 1 {x2:.1f} {y2:.1f}Z" class="wedge" '
                   f'style="fill:var({c["var"]});stroke:var({c["var"]})"><title>{e(c["name"])}: {n} places</title></path>')
        out.append(f'<text x="{lx:.1f}" y="{ly - 2:.1f}" text-anchor="middle" class="field" style="fill:var({c["var"]})">{e(c["short"])}</text>'
                   f'<text x="{lx:.1f}" y="{ly + 14:.1f}" text-anchor="middle" class="axis">{n} places</text>')
    level, words = sync(states.get(MAIN))
    out.append(f'<a href="https://github.com/{ORG}/{MAIN}"><circle cx="{cx}" cy="{cy}" r="56" class="hub st-{level}"/>'
               f'<text x="{cx}" y="{cy - 4}" text-anchor="middle" class="hubname">Website</text>'
               f'<text x="{cx}" y="{cy + 13}" text-anchor="middle" class="axis">{e(words)}</text></a>')

    placed, off, unset = [], [], []
    for name in names:
        if name == MAIN:
            continue
        where = fields_of(name, clones.get(name))
        if where == 'off':
            off.append(name)
        elif not where or not any(f in angle for f in where):
            unset.append(name)
        else:
            known = [f for f in where if f in angle]
            placed.append([angle[known[0]], name, known])  # beside the field holding most of its places
    placed.sort()
    for _ in range(60):  # push neighbours apart until no two sit closer than 36 degrees
        moved = False
        for i in range(1, len(placed)):
            gap = placed[i][0] - placed[i - 1][0]
            if gap < 36:
                placed[i - 1][0] -= (36 - gap) / 2
                placed[i][0] += (36 - gap) / 2
                moved = True
        if not moved:
            break

    def node(name, x, y):
        repo, state = by_name.get(name, {}), states.get(name)
        level, words = sync(state)
        pushed = say_age(age(repo.get('pushed_at')))
        width = max(124, 22 + 7.6 * len(name))
        url = repo.get('html_url') or f'https://github.com/{ORG}/{name}'
        lacks = [CHECKS[j][1] for j, ok in enumerate(readiness(name, repo, state, projects.get(name))) if not ok]
        tip = f'{name}: {words}; last push {pushed}' + (f'; lacks {", ".join(lacks)}' if lacks else '')
        return (f'<a href="{e(url)}"><g><title>{e(tip)}</title>'
                f'<rect x="{x - width / 2:.1f}" y="{y - 25:.1f}" width="{width:.1f}" height="50" rx="5" class="node st-{level}"/>'
                f'<text x="{x:.1f}" y="{y - 5:.1f}" text-anchor="middle" class="nodename">{e(name)}</text>'
                f'<text x="{x:.1f}" y="{y + 13:.1f}" text-anchor="middle" class="axis">{e(words)}</text></g></a>')

    for a, name, known in placed:
        x, y = point(a, ring)
        pinned = bool(clones.get(name) and (clones[name] / 'qrc.json').exists())
        ex, ey = point(angle[known[0]], R + 3)
        sx, sy = point(a, ring - 30)
        out.append(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" class="pin{"" if pinned else " unpinned"}" '
                   f'style="stroke:var({colour[known[0]]})"/>')
        out.append(node(name, x, y))
        for k, f in enumerate(known[1:]):  # the other fields it works in, as dots in their colours under the box
            out.append(f'<circle cx="{x - 6 * (len(known) - 2) + 12 * k:.1f}" cy="{y + 33:.1f}" r="4" style="fill:var({colour[f]})">'
                       f'<title>{e(name)} also works in {e(next(c["name"] for c in fields if c["id"] == f))}</title></circle>')

    for title, group, bx in (('Off the map', off, 790), ('Field not set', unset, 10)):
        if not group:
            continue
        h = 44 + 30 * len(group)
        out.append(f'<rect x="{bx}" y="{676 - h}" width="200" height="{h - 4}" rx="5" class="box"/>'
                   f'<text x="{bx + 14}" y="{676 - h + 24}" class="nodename">{title}</text>')
        for i, name in enumerate(group):
            level, words = sync(states.get(name))
            y = 676 - h + 52 + 30 * i
            url = by_name.get(name, {}).get('html_url') or f'https://github.com/{ORG}/{name}'
            out.append(f'<a href="{e(url)}"><g><title>{e(name)}: {e(words)}</title><circle cx="{bx + 20}" cy="{y - 4}" r="5" class="dot-{level}"/>'
                       f'<text x="{bx + 32}" y="{y}">{e(name)}</text>'
                       f'<text x="{bx + 186}" y="{y}" text-anchor="end" class="axis">{e(words.split(",")[0])}</text></g></a>')
    out.append('</svg>')
    return ''.join(out)


def routine_figure(items):
    """One bar per routine: its length the days since it last ran, the tick its expected interval."""
    label, scale, row = 190, 26, 32
    longest = max([age(d) or 0 for _, d, _, _ in items] + [lim for *_, lim in items] + [7])
    width = label + scale * longest + 120
    out = [f'<svg viewBox="0 0 {width} {16 + row * len(items)}" role="img" aria-labelledby="rt-t">'
           '<title id="rt-t">Days since each routine last ran, against its expected interval</title>']
    for i, (name, date, extra, limit) in enumerate(items):
        y, days = 12 + row * i, age(date)
        level = 'bad' if days is None or days > 3 * limit else ('warn' if days > limit else 'ok')
        length = scale * (days if days is not None else longest)
        out.append(f'<text x="0" y="{y + 14}" class="name">{e(name)}</text>')
        out.append(f'<rect x="{label}" y="{y + 3}" width="{max(length, 3)}" height="16" rx="2" class="bar-{level}"/>')
        out.append(f'<line x1="{label + scale * limit}" y1="{y}" x2="{label + scale * limit}" y2="{y + 22}" class="tick"/>')
        out.append(f'<text x="{label + max(length, 3) + 8}" y="{y + 15}" class="state">{e(say_age(days))}'
                   f'{e(" · " + extra) if extra else ""}</text>')
    out.append('</svg>')
    return ''.join(out)


CHECKS = [('Clone', 'a local clone beside the website'), ('Clean', 'nothing uncommitted, unpushed or unpulled'),
          ('About', 'a GitHub description'), ('Listed', 'an entry on the projects page'),
          ('Site', 'a published site'), ('Manifest', 'qrc.json, to pin results to the map')]


def readiness(name, repo, state, project):
    return [state is not None, state is not None and sync(state)[0] == 'ok', bool(repo.get('description')),
            project is not None, bool(repo.get('has_pages') or (project or {}).get('website')),
            bool(state and state['manifest'])]


def readiness_figure(names, by_name, states, projects):
    """Repositories against the things each needs: filled when present, an open square when missing."""
    label, col, row = 170, 64, 30
    names = [n for n in names if n != MAIN]
    width, height = label + col * len(CHECKS), 34 + row * len(names)
    out = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-labelledby="rd-t"><title id="rd-t">What each project '
           'repository has and lacks</title>']
    for j, (head, meaning) in enumerate(CHECKS):
        out.append(f'<text x="{label + col * j + col / 2}" y="16" text-anchor="middle" class="axis"><title>{e(meaning)}</title>{e(head)}</text>')
    for i, name in enumerate(names):
        y = 34 + row * i
        out.append(f'<text x="0" y="{y + 15}" class="name">{e(name)}</text>')
        for j, ok in enumerate(readiness(name, by_name.get(name, {}), states.get(name), projects.get(name))):
            x = label + col * j + col / 2 - 8
            out.append(f'<rect x="{x}" y="{y + 3}" width="16" height="16" rx="2" class="{"has" if ok else "lacks"}">'
                       f'<title>{e(name)}: {"has" if ok else "lacks"} {e(CHECKS[j][1])}</title></rect>')
    out.append('</svg>')
    return ''.join(out)


def content_figure(data):
    """Chapters per course as bars (hollow when the course is not in the catalogue), map places by status."""
    label, scale, row = 170, 14, 24
    courses = sorted(data['courses'].items(), key=lambda kv: -kv[1])
    width = label + scale * max(v for _, v in courses) + 70
    out = [f'<svg viewBox="0 0 {width} {8 + row * len(courses)}" role="img" aria-labelledby="ct-t">'
           '<title id="ct-t">Chapters in each course</title>']
    catalogued = {re.sub(r'[^a-z]', '', str(c).lower()) for c in data['catalog']}
    for i, (course, n) in enumerate(courses):
        y = 4 + row * i
        listed = any(re.sub(r'[^a-z]', '', course) in c or c.endswith(re.sub(r'[^a-z]', '', course)) for c in catalogued)
        out.append(f'<text x="0" y="{y + 14}" class="name">{e(course.replace("-", " "))}</text>')
        out.append(f'<rect x="{label}" y="{y + 3}" width="{scale * n}" height="14" rx="2" class="{"course" if listed else "course-off"}">'
                   f'<title>{e(course)}: {n} chapter files{"" if listed else ", not in the course catalogue"}</title></rect>')
        out.append(f'<text x="{label + scale * n + 6}" y="{y + 14}" class="state">{n}{"" if listed else " · not in catalogue"}</text>')
    out.append('</svg>')
    return ''.join(out)


def places_bar(data):
    total, paged = data['places'], data['paged']
    return (f'<div class="pbar" role="img" aria-label="{paged} of {total} map places have their own page">'
            f'<span style="width:{100 * paged / total:.2f}%"></span></div>'
            f'<p class="muted">{paged} of {total} places have their own page; the rest are described on the map only.</p>')


def render(repos, listed_at, clones, states, fetch):
    projects = {p.get('repo'): p for p in (load(ROOT.parent / 'research/projects.json', {}) or {}).get('projects', [])}
    names = sorted({r['name'] for r in repos} | set(clones), key=lambda n: (n != MAIN, n.lower()))
    by_name = {r['name']: r for r in repos}
    data = content()
    build, built_ok = build_freshness()
    main_state = states.get(MAIN) or clone_state(ROOT, False)
    level, words = sync(main_state)
    listed = dt.datetime.fromtimestamp(listed_at).strftime('%d %b %H:%M') if listed_at else 'never'
    field_vars = ';'.join(f"{c['var']}:light-dark({FIELD_COLOURS.get(c.get('colour'), ('#666', '#aaa'))[0]},"
                          f"{FIELD_COLOURS.get(c.get('colour'), ('#666', '#aaa'))[1]})" for c in continents())

    rows = []
    for name in names:
        r, s = by_name.get(name, {}), states.get(name)
        branches = '; '.join(f"{b['name']} {b['date']}" for b in (s or {}).get('branches', [])[:3])
        lacks = [CHECKS[j][1] for j, ok in enumerate(readiness(name, r, s, projects.get(name))) if not ok] if name != MAIN else []
        rows.append(f'<tr><td><a href="{e(r.get("html_url") or "")}">{e(name)}</a></td><td>{e(say_age(age(r.get("pushed_at"))))}</td>'
                    f'<td>{e(sync(s)[1])}</td><td>{e(branches)}</td><td>{e("; ".join(lacks))}</td></tr>')
    dirty = ''.join(f'<li><code>{e(line)}</code></li>' for line in main_state['dirty'][:20])
    commits = ''.join(f'<li><code>{e(c.split(" ", 1)[0])}</code> {e(c.split(" ", 1)[-1])}</li>'
                      for c in git(ROOT, 'log', '-5', '--format=%h %cs %s').splitlines())
    tiles = [('Map places', data['places']), ('Papers', data['papers']), ('News articles', data['articles']),
             ('Research pages', data['research']), ('Courses', len(data['courses']))]

    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Organisation dashboard</title>
<style>
:root{{color-scheme:light dark;--bg:light-dark(#fcfcfb,#0d1017);--ink:light-dark(#2a2f36,#dce1eb);--muted:light-dark(#646a71,#97a2b3);
--line:light-dark(#e6e9ec,#232b3a);--accent:light-dark(#246593,#79dce9);--ok:light-dark(#2f7a5b,#7fd6a8);--warn:light-dark(#b07000,#ffcf70);
--bad:light-dark(#b3261e,#ff8a80);{field_vars}}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;padding:24px max(4vw,16px) 48px;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,sans-serif}}
h1{{font-size:30px;font-weight:600;margin:0 0 2px}}h2{{font-size:17px;font-weight:600;margin:0 0 4px}}
.muted{{color:var(--muted)}}a{{color:inherit}}code{{font-size:13px}}
section{{margin-top:34px}}.lead{{margin:0 0 12px;color:var(--muted);font-size:14px}}
.cols{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(460px,100%),1fr));gap:34px 48px}}
.scroll{{overflow-x:auto}}svg{{display:block;width:100%;height:auto;font:13px system-ui,sans-serif}}
.wide svg{{min-width:900px}}.mid svg{{min-width:520px}}
svg text{{fill:var(--ink)}}svg .axis{{fill:var(--muted);font-size:12px}}svg .state{{fill:var(--muted)}}
svg .grid{{stroke:var(--line)}}svg .today{{stroke:var(--accent);stroke-dasharray:3 3}}svg .rule{{stroke:var(--line)}}
svg .main{{fill:var(--ink)}}svg .side{{fill:none;stroke:var(--accent);stroke-width:2}}svg .pushed{{fill:var(--muted)}}
svg .dot-ok,.bar-ok{{fill:var(--ok)}}svg .dot-warn,.bar-warn{{fill:var(--warn)}}svg .dot-none{{fill:none;stroke:var(--muted)}}.bar-bad{{fill:var(--bad)}}
svg .wedge{{fill-opacity:.15;stroke-width:1.5}}svg .field{{font-weight:600}}svg .hub{{fill:var(--bg);stroke-width:3}}
svg .hubname{{font-size:16px;font-weight:600}}svg .node{{fill:var(--bg);stroke-width:2.2}}svg .nodename{{font-weight:600}}
svg .st-ok{{stroke:var(--ok)}}svg .st-warn{{stroke:var(--warn)}}svg .st-none{{stroke:var(--muted);stroke-dasharray:4 3}}
svg .pin{{stroke-width:1.8}}svg .unpinned{{stroke-dasharray:5 4}}svg .box{{fill:none;stroke:var(--line);stroke-width:1.5}}
svg a:hover .node,svg a:focus .node{{stroke-width:3.5}}
svg .tick{{stroke:var(--ink);stroke-width:2}}
svg .has{{fill:var(--ok)}}svg .lacks{{fill:none;stroke:var(--bad);stroke-width:1.5}}
svg .course{{fill:var(--accent)}}svg .course-off{{fill:none;stroke:var(--accent);stroke-width:1.5;stroke-dasharray:3 2}}
.tiles{{display:flex;flex-wrap:wrap;gap:12px 40px;margin:10px 0 18px}}.tiles b{{display:block;font-size:30px;font-weight:600;line-height:1.1}}
.tiles span{{color:var(--muted);font-size:13px}}
.pbar{{height:14px;background:var(--line);border-radius:2px;overflow:hidden;margin-top:6px}}.pbar span{{display:block;height:100%;background:var(--accent)}}
.status{{display:flex;flex-wrap:wrap;gap:8px 28px;margin:14px 0 0}}.status div{{display:flex;gap:8px;align-items:baseline}}
.status i{{width:10px;height:10px;border-radius:50%;display:inline-block;background:var(--ok)}}.status i.warn{{background:var(--warn)}}
ul{{margin:4px 0 0;padding-left:18px}}details{{margin-top:34px}}summary{{cursor:pointer;font-weight:600}}
table{{border-collapse:collapse;width:100%;margin-top:10px;font-size:14px}}td,th{{text-align:left;vertical-align:top;padding:6px 10px 6px 0;border-bottom:1px solid var(--line)}}
</style></head><body>
<h1>Organisation dashboard</h1>
<p class="muted">Written {dt.datetime.now():%d %b %Y %H:%M} by <code>python3 scripts/dashboard.py</code>{' after a fetch' if fetch else ''}; GitHub listing of {listed}. Local only.</p>
<div class="status">
<div><i class="{'' if level == 'ok' else 'warn'}"></i><span>Website: {e(main_state['branch'])}, {e(words)}</span></div>
<div><i class="{'' if built_ok else 'warn'}"></i><span>Build: {e(build)}</span></div>
</div>

<section>
<h2>The organisation on the quantum map</h2>
<p class="lead">The website is the map at the centre: its fields and the number of places in each. Each project sits beside the field holding most of its places, with a dot under it for each other field it works in, outlined green when its clone is clean and in step, amber when work is waiting, grey when there is no clone. A dashed line means the project has no qrc.json yet, so it is not pinned to the map. Hover for details; select to open the repository.</p>
<div class="scroll wide">{org_map(names, by_name, states, projects, data, clones)}</div>
</section>

<div class="cols">
<section>
<h2>Daily routines</h2>
<p class="lead">Bar: days since the routine last ran. Tick: how often it should run.</p>
<div class="scroll mid">{routine_figure(routines())}</div>
</section>
<section>
<h2>What each project has</h2>
<p class="lead">Filled: present. Open square: missing. Hover a column for its meaning.</p>
<div class="scroll mid">{readiness_figure(names, by_name, states, projects)}</div>
</section>
</div>

<section>
<h2>Content</h2>
<div class="tiles">{''.join(f'<div><b>{n:,}</b><span>{e(t)}</span></div>' for t, n in tiles)}</div>
<div class="cols">
<div><p class="lead">Chapters in each course. Dashed: not in the course catalogue.</p><div class="scroll mid">{content_figure(data)}</div></div>
<div><p class="lead">Map places with a page of their own.</p>{places_bar(data)}
<p class="lead" style="margin-top:20px">Recent commits to the website</p><ul>{commits}</ul>
{f'<p class="lead" style="margin-top:20px">Uncommitted in the website</p><ul>{dirty}</ul>' if dirty else ''}</div>
</div>
</section>

<details><summary>The same as text</summary>
<table><thead><tr><th>Repository</th><th>Last push</th><th>Local state</th><th>Recent branches</th><th>Lacks</th></tr></thead>
<tbody>{"".join(rows)}</tbody></table></details>
</body></html>
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--fetch', action='store_true', help='git fetch every local clone first')
    parser.add_argument('--offline', action='store_true', help='make no network call to GitHub')
    parser.add_argument('--open', action='store_true', help='open the page in a browser')
    args = parser.parse_args()
    repos, listed_at = github_listing(args.offline)
    clones = org_clones()
    states = {name: clone_state(path, args.fetch) for name, path in clones.items()}
    OUT.mkdir(parents=True, exist_ok=True)
    page = OUT / 'index.html'
    page.write_text(render(repos, listed_at, clones, states, args.fetch))
    print(page)
    if args.open:
        webbrowser.open(page.as_uri())


if __name__ == '__main__':
    main()
