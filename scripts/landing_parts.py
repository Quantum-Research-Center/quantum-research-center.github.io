"""The landing page's four parts, each led by a figure computed from its manifest (scripts/components.py):

- News: every article and paper of the last thirteen weeks (or since the first), one point each, by day and in the field of its topic;
- Courses: each course as its chapters in order, each chapter in the field of the topics it teaches;
- Research: each open question with the papers and articles on its topics, week by week over the same weeks;
- Tools: each tool by its own drawing (the software repository's manifest carries it, styled by its tools.css).

Every mark is a link to the page it stands for, so the figures need no script.
"""
import datetime
from collections import Counter
from html import escape

import components

WEEKS = 13
DAY_W, DOT = 7, 6.2       # a day's column and the spacing of the points stacked in it (figure units)
NEWEST = 6


def esc(value):
    return escape(str(value), quote=True)


class Fields:
    """The field of any place on the map, and the CSS colour of a field."""
    def __init__(self, root):
        m = components.manifests(root).get('map', {})
        self.colour = {f['id']: f['colour'] for f in m.get('fields', [])}
        self.name = {f['id']: f['name'] for f in m.get('fields', [])}
        self.of = {p['id']: p.get('field') for p in m.get('pages', []) if p.get('kind') == 'place'}
        self.of.update({f: f for f in self.colour})

    def first(self, places):
        """The field of the first of these places the map knows."""
        return next((self.of[p] for p in places if self.of.get(p)), None)

    def most(self, places):
        """The field most of these places belong to (the first such on a tie)."""
        counts = Counter(self.of[p] for p in places if self.of.get(p))
        return max(counts, key=lambda f: (counts[f], -list(counts).index(f))) if counts else None

    def var(self, field):
        return f'var({self.colour[field]})' if field in self.colour else 'var(--muted)'


def when(page):
    return datetime.date.fromisoformat((page.get('lastmod') or page['date'])[:10])


def long_date(day):
    return f'{day.day} {day:%B %Y}'


def news_figure(root, f, news):
    """One point per article or paper over the last WEEKS weeks: its day across, stacked up from the axis; articles
    as rings, papers as dots; each in the field of its first topic."""
    dated = sorted((p for p in news if p['kind'] in ('news', 'paper') and p.get('date')), key=lambda p: (when(p), p['href']))
    if not dated:
        return '', [], None
    last = when(dated[-1])
    # The last WEEKS weeks, or from the first item if the news is younger than that.
    first = max(last - datetime.timedelta(days=WEEKS * 7 - 1), when(dated[0]))
    span = (last - first).days + 1
    shown = [p for p in dated if when(p) >= first]
    days = {}
    for p in shown:
        days.setdefault(when(p), []).append(p)
    tallest = max(len(v) for v in days.values())
    width, height, base = span * DAY_W + 8, tallest * DOT + 34, tallest * DOT + 10
    marks = ''
    for day, items in sorted(days.items()):
        x = (day - first).days * DAY_W + DAY_W / 2 + 4
        # Articles at the foot of the column, then papers.
        for i, p in enumerate(sorted(items, key=lambda p: (p['kind'] != 'news', p['href']))):
            y = base - DOT / 2 - i * DOT
            colour = f.var(f.first(p.get('places', [])))
            shape = (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.3" fill="none" stroke="{colour}" stroke-width="1.4"/>' if p['kind'] == 'news'
                     else f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.5" fill="{colour}"/>')
            kind = 'Article' if p['kind'] == 'news' else 'Paper'
            marks += f'<a href="news/{esc(p["href"])}">{shape}<title>{esc(p["title"])} ({kind}, {long_date(day)})</title></a>'
    ticks = ''
    for n in range(span):
        day = first + datetime.timedelta(days=n)
        if day.day == 1 or (n == 0 and day.day < 20):  # a month's name where it starts, or at the start if room before the next
            x = n * DAY_W + 4
            ticks += (f'<line class="lp-tick" x1="{x}" x2="{x}" y1="{base}" y2="{base + 5}"/>'
                      f'<text class="lp-axis" x="{x + 2}" y="{base + 17}">{day:%B}</text>')
    svg = (f'<svg class="lp-news" viewBox="0 0 {width} {height:.0f}" role="img" aria-labelledby="lp-news-title">'
           f'<title id="lp-news-title">Articles and papers from {long_date(first)} to {long_date(last)}, one point each by day, '
           f'in the field of the topic each concerns</title>'
           f'<line class="lp-base" x1="0" x2="{width}" y1="{base}" y2="{base}"/>{ticks}{marks}</svg>')
    newest = list(reversed(dated))[:NEWEST]
    return svg, newest, first


def course_figure(f, courses):
    """Each course as its chapters in order, a block per chapter in the field most of its topics belong to."""
    def places(node):
        number, title, href, own, children = node
        return list(own) + [p for c in children for p in places(c)]

    def row(c):
        blocks = ''
        for node in c.get('tree', []):
            number, title, href = node[0], node[1], node[2]
            field = f.most(places(node))
            blocks += (f'<a class="lp-chapter" href="education/{esc(href)}" style="--c:{f.var(field)}" '
                       f'title="{esc(number)}. {esc(title)}"><span class="visually-hidden">{esc(number)}. {esc(title)}</span></a>')
        return (f'<li><a class="lp-course" href="education/{esc(c["path"])}">{esc(c["title"])}</a>'
                f'<span class="lp-chapters">{blocks}</span></li>')

    entry = [c for c in courses if c.get('level') == 'basics']
    rest = [c for c in courses if c not in entry]
    return (f'<div class="lp-courses"><h3>Entry courses</h3><ol>{"".join(row(c) for c in entry)}</ol>'
            f'<h3>Advanced courses</h3><ol>{"".join(row(c) for c in rest)}</ol></div>')


def research_figure(f, questions, news, fields_of):
    """Each open question with the papers and articles on its topics, week by week over the last WEEKS weeks."""
    dated = [p for p in news if p['kind'] in ('news', 'paper') and p.get('date')]
    if not dated:
        return ''
    last, start = max(when(p) for p in dated), min(when(p) for p in dated)
    first = max(last - datetime.timedelta(days=WEEKS * 7 - 1), start)  # the news figure's weeks
    weeks = (last - first).days // 7 + 1
    rows, counts = [], []
    for q in questions:
        mine = set(q.get('places', []))
        weekly = [0] * weeks
        for p in dated:
            if when(p) >= first and mine & set(p.get('places', [])):
                weekly[(when(p) - first).days // 7] += 1
        counts.append(weekly)
        rows.append(q)
    top = max((max(w) for w in counts), default=0) or 1
    out = ''
    for q, weekly in zip(rows, counts):
        field = fields_of(q)
        bars = ''.join(f'<rect x="{i * 8}" y="{24 - max(1.2, 22 * n / top):.1f}" width="6" height="{max(1.2, 22 * n / top):.1f}"'
                       f'{"" if n else " class=\"lp-zero\""}/>' for i, n in enumerate(weekly))
        total = sum(weekly)
        out += (f'<li style="--c:{f.var(field)}"><a href="research/{esc(q["href"])}">{esc(q["title"])}</a>'
                f'<svg class="lp-weeks" viewBox="0 0 {weeks * 8 - 2} 24" role="img" aria-label="{total} papers and articles on its '
                f'topics in the last {weeks} weeks">{bars}</svg><span class="lp-total">{total}</span></li>')
    return f'<ol class="lp-questions">{out}</ol>'


def tool_figure(tools):
    """Each tool by its own drawing, as the Tools page shows it; a game without a drawing by its name."""
    tiles = ''.join(f'<li><a href="software/{esc(t["href"])}"><span class="tool-preview">{t["figure"]}</span>'
                    f'<span class="lp-scale">{esc(t.get("scale", ""))}</span><span class="lp-tool">{esc(t["title"])}</span></a></li>'
                    for t in tools if t.get('figure'))
    others = ''.join(f'<li><a href="software/{esc(t["href"])}">{esc(t["title"])}</a> <span>{"Game" if t["kind"] == "game" else "Tool"}</span></li>'
                     for t in tools if not t.get('figure'))
    return f'<ul class="lp-tools">{tiles}</ul>' + (f'<ul class="lp-others">{others}</ul>' if others else '')
