"""The News page as a chronicle: twelve weeks of news, explainers, selected papers and AI claims.

Time runs left to right. Each lane is a field of the quantum map, placed through the crosswalk (an AI
claim through its paper when it has one, else through its stated field), plus a lane for claims outside
quantum science and one for industry and policy news. The mark's shape gives the kind of item; selecting
a mark shows its panel. Marks are links to the item's own page, so the figure works without script."""

import html
import json
import os
from datetime import date, timedelta
from pathlib import Path

from research_index import _places, _field

WEEKS = 12
LABEL_W = 200          # lane names, SVG units
PLOT_W = 940
STEP = 9               # vertical spacing of stacked marks
KINDS = (('news', 'News'), ('explainer', 'Explainers'), ('paper', 'Selected papers'), ('claim', 'AI claims'))
ORDER = ('quantum-mechanics', 'quantum-information', 'quantum-computing', 'quantum-communication',
         'quantum-technology', 'quantum-matter-and-fields', 'beyond', 'industry')
EXTRA = {'beyond': ('Beyond quantum science', '--muted'), 'industry': ('Industry and policy', '--ink-soft')}
CLAIM_FIELDS = (('Quantum computing', 'quantum-computing'), ('Quantum complexity', 'quantum-computing'),
                ('Quantum algorithms', 'quantum-computing'), ('Quantum information', 'quantum-information'),
                ('Quantum foundations', 'quantum-mechanics'), ('Quantum cryptography', 'quantum-communication'),
                ('Quantum optics', 'quantum-technology'), ('Quantum many-body', 'quantum-matter-and-fields'),
                ('Physics', 'quantum-matter-and-fields'), ('Mathematical physics', 'quantum-matter-and-fields'))


def esc(s):
    return html.escape(str(s), quote=True)


def rel(target, source='news/index.html'):
    path, _, frag = target.partition('#')
    out = os.path.relpath(path, Path(source).parent).replace(os.sep, '/')
    return out + ('#' + frag if frag else '')


def short_date(d):
    return f'{date.fromisoformat(d):%-d %b %Y}'


def _mark(kind, x, y, colour):
    if kind == 'paper':
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" style="fill:var({colour})"/>'
    if kind == 'news':
        return f'<rect x="{x - 3.8:.1f}" y="{y - 3.8:.1f}" width="7.6" height="7.6" style="fill:var({colour})"/>'
    if kind == 'explainer':
        return f'<rect x="{x - 3.4:.1f}" y="{y - 3.4:.1f}" width="6.8" height="6.8" class="nc-hollow" style="stroke:var({colour})"/>'
    return f'<path d="M{x:.1f} {y - 5:.1f}l5 5l-5 5l-5 -5z" style="fill:var({colour})"/>'


def _icon(kind):
    return f'<svg viewBox="-6 -6 12 12" aria-hidden="true">{_mark(kind, 0, 0, "--ink")}</svg>'


def chronicle(root, articles, papers, featured, article_path, paper_path, first_figure, topics):
    world, places, crosswalk = _places(root)
    fields = {w['id']: w for w in world}

    def lane_of(page):
        ids = [i for i in crosswalk.get(page, []) if i in places]
        return _field(places, ids[0])['id'] if ids else None

    items = []
    for a in articles:
        # An article not placed on the map is industry or policy news, unless it reports a discovery.
        lane = lane_of(article_path(a)) or ('beyond' if a['topic'] == 'discoveries' else 'industry')
        items.append(dict(id='a-' + a['slug'], kind='explainer' if a['format'] == 'Explainer' else 'news', date=a['published'],
                          lane=lane, title=a['title'], text=a['summary'], url=rel(article_path(a)),
                          label=topics.get(a['topic'], ''), figure=1, article=a))
    paper_lane = {}
    for p in papers:
        lane = lane_of(paper_path(p))
        paper_lane[p['id']] = lane
        if lane:
            items.append(dict(id='p-' + p['id'].replace('/', '-'), kind='paper', date=p['approved_on'], lane=lane,
                              title=p['title'], text=p['problem'], url=rel(paper_path(p)), label='arXiv:' + p['id']))
    from ai_claims import VERIFICATION
    for c in json.loads((root / 'content/ai-claims.json').read_text())['claims']:
        lane = paper_lane.get(c.get('paper')) or next((f for prefix, f in CLAIM_FIELDS if c['field'].startswith(prefix)), 'beyond')
        items.append(dict(id='c-' + c['id'], kind='claim', date=c['date'], lane=lane, title=c['problem'], text=c['claim'],
                          url=rel('news/ai-claims/index.html#' + c['id']), label=VERIFICATION[c['verification']][0]))

    end = date.fromisoformat(max(i['date'] for i in items))
    start = end - timedelta(days=WEEKS * 7 - 1)
    items = [i for i in items if date.fromisoformat(i['date']) >= start]
    days = (end - start).days + 1
    day_w = PLOT_W / days

    # Stack the marks of one lane and day: articles, then claims, then papers.
    rank = {'news': 0, 'explainer': 1, 'claim': 2, 'paper': 3}
    cells = {}
    for i in sorted(items, key=lambda i: (rank[i['kind']], i['title'])):
        cells.setdefault((i['lane'], i['date']), []).append(i)
    lanes = [l for l in ORDER if any(i['lane'] == l for i in items)]
    height, top = {}, {}
    y = 34
    for l in lanes:
        deepest = max(len(v) for (lane, _), v in cells.items() if lane == l)
        top[l], height[l] = y, max(34, deepest * STEP + 16)
        y += height[l]
    total = y + 6

    def name(l):
        return fields[l]['name'] if l in fields else EXTRA[l][0]

    def colour(l):
        return fields[l]['colour'] if l in fields else EXTRA[l][1]

    axis = ''
    d = start
    while d <= end:
        x = LABEL_W + ((d - start).days + 0.5) * day_w
        if d.weekday() == 0:
            # A Monday at the right edge still needs room for the full month abbreviation.
            label_x = min(x, LABEL_W + PLOT_W - 24)
            axis += (f'<line class="nc-tick" x1="{x:.1f}" y1="26" x2="{x:.1f}" y2="{total:.0f}"/>'
                     f'<text class="nc-date" x="{label_x:.1f}" y="18" text-anchor="middle">{d:%-d %b}</text>')
        d += timedelta(days=1)
    rows = ''
    for l in lanes:
        rows += (f'<line class="nc-lane" x1="0" y1="{top[l]:.0f}" x2="{LABEL_W + PLOT_W:.0f}" y2="{top[l]:.0f}"/>'
                 f'<circle cx="6" cy="{top[l] + 17:.0f}" r="4.5" style="fill:var({colour(l)})"/>'
                 f'<text class="nc-lane-name" x="18" y="{top[l] + 21:.0f}">{esc(name(l))}</text>')
    selected = next((i for i in items if featured and i['id'] == 'a-' + featured['slug']), None) or \
        max((i for i in items if i['kind'] in ('news', 'explainer')), key=lambda i: i['date'])
    marks = ''
    for (l, day), stack in cells.items():
        x = LABEL_W + ((date.fromisoformat(day) - start).days + 0.5) * day_w
        for k, i in enumerate(stack):
            yy = top[l] + 12 + k * STEP
            on = ' is-selected' if i is selected else ''
            marks += (f'<a class="nc-mark nc-{i["kind"]}{on}" href="{esc(i["url"])}" data-select="{esc(i["id"])}" tabindex="-1">'
                      f'<title>{esc(i["title"])} ({short_date(i["date"])})</title>{_mark(i["kind"], x, yy, colour(l))}</a>')
    svg = (f'<svg class="news-chronicle" viewBox="0 0 {LABEL_W + PLOT_W} {total:.0f}" role="img" '
           f'aria-label="News, explainers, selected papers and AI claims from {short_date(start.isoformat())} to {short_date(end.isoformat())}, '
           f'by field of quantum science. Every item is also listed in the news archives.">'
           f'{axis}{rows}<g class="nc-marks">{marks}</g></svg>')

    counts = {k: sum(i['kind'] == k for i in items) for k, _ in KINDS}
    filters = ''.join(f'<button type="button" class="nc-filter" aria-pressed="true" data-kind="{k}">{_icon(k)}{label}'
                      f'<span>{counts[k]}</span></button>' for k, label in KINDS)
    data = {i['id']: dict(kind=dict(KINDS)[i['kind']].removesuffix('s') if i['kind'] != 'news' else 'News', date=short_date(i['date']),
                          field=name(i['lane']), colour=colour(i['lane']), title=i['title'], text=i['text'], url=i['url'],
                          label=i['label'], figure=bool(i.get('figure'))) for i in items}
    sel = data[selected['id']]
    figure = first_figure(root, selected['article']) if selected.get('article') else ''
    panel = (f'<section class="nc-panel" aria-live="polite" style="--field:var({sel["colour"]})"><div class="nc-panel-text">'
             f'<p class="nc-meta"><span class="nc-kind">{esc(sel["kind"])}</span> · {esc(sel["date"])} · <span class="nc-field">{esc(sel["field"])}</span></p>'
             f'<h2><a class="nc-title" href="{esc(sel["url"])}">{esc(sel["title"])}</a></h2>'
             f'<p class="nc-label">{esc(sel["label"])}</p><p class="nc-text">{esc(sel["text"])}</p>'
             f'<p><a class="nc-open" href="{esc(sel["url"])}">Read it →</a></p></div>'
             f'<div class="nc-figure">{figure}</div></section>')
    return ('<link rel="stylesheet" href="chronicle.css"><script defer src="chronicle.js"></script>'
            f'<div class="news-chronicle-wrap" data-selected="{esc(selected["id"])}">'
            f'<div class="nc-filters" role="group" aria-label="Show">{filters}</div>'
            f'<div class="nc-scroll">{svg}</div>{panel}'
            f'<script type="application/json" id="nc-data">{json.dumps(data, ensure_ascii=False).replace("</", "<\\/")}</script></div>')
