"""The site's landing page: one phenomenon from each of the quantum map's six fields, computed and drawn from its physics
(scripts/phenomena.py), then the site's four other parts, each with its newest or first items.

Everything listed is read from the component repositories' manifests (scripts/components.py), so the page follows what
each part publishes. The map was the landing page until 2026-12-27; an old address with a map view in its fragment
(#place=…, #dir=…, #layers=…) is sent on to the map.
"""
import datetime
from html import escape

import components

NEWS_ITEMS = 6
QUESTIONS = 8
FORWARD = ('<script>if (/^#(place|dir|layers|course|move|thread|threads|@)/.test(location.hash)) '
           "location.replace('map/index.html' + location.hash);</script>")
# The field of the quantum map each research category belongs to (as the research repository groups them).
RESEARCH_FIELDS = {'foundations-of-quantum-mechanics': 'quantum-mechanics', 'quantum-computation': 'quantum-computing',
                   'quantum-information': 'quantum-information', 'quantum-technology': 'quantum-technology'}


def esc(value):
    return escape(str(value), quote=True)


def long_date(value):
    day = datetime.date.fromisoformat(value)
    return f'{day.day} {day:%B %Y}'


def landing_body(root):
    manifests = components.manifests(root)
    fields = components.fields(root)
    colour = {f['id']: f['colour'] for f in fields}
    news = manifests.get('news', {}).get('pages', [])
    latest = sorted((p for p in news if p['kind'] in ('news', 'paper') and p.get('date')),
                    key=lambda p: (p.get('lastmod') or p['date'], p['href']), reverse=True)
    courses = manifests.get('education', {}).get('courses', [])
    questions = [p for p in manifests.get('research', {}).get('pages', []) if p['kind'] == 'question']
    tools = [p for p in manifests.get('software', {}).get('pages', []) if p['kind'] in ('tool', 'game')]

    def dot(field):
        return f'<span class="dot" style="background:var({esc(colour[field])})"></span>' if field in colour else ''

    def part(ident, name, href, sentence, items, more):
        return (f'<section class="landing-part" id="{ident}" aria-labelledby="{ident}-title"><h2 id="{ident}-title"><a href="{esc(href)}">{name}</a></h2>'
                f'<p class="landing-sentence">{sentence}</p><ul class="landing-items">{items}</ul>'
                f'<p class="landing-more"><a href="{esc(href)}">{more} →</a></p></section>')

    news_items = ''.join(
        f'<li><a href="news/{esc(p["href"])}">{esc(p["title"])}</a><span>{"Article" if p["kind"] == "news" else "Paper"} · '
        f'{long_date(p.get("lastmod") or p["date"])}</span></li>' for p in latest[:NEWS_ITEMS])
    entry = [c for c in courses if c.get('level') == 'basics']
    course_items = ''.join(f'<li><a href="education/{esc(c["path"])}">{esc(c["title"])}</a>'
                           f'{"<span>Entry course</span>" if c in entry else ""}</li>'
                           for c in entry + [c for c in courses if c not in entry])
    question_items = ''.join(f'<li class="with-dot">{dot(RESEARCH_FIELDS.get(p["href"].split("/")[0]))}<a href="research/{esc(p["href"])}">{esc(p["title"])}</a></li>'
                             for p in questions[:QUESTIONS])
    tool_items = ''.join(f'<li><a href="software/{esc(p["href"])}">{esc(p["title"])}</a><span>{"Game" if p["kind"] == "game" else "Interactive model"}</span></li>'
                         for p in tools)

    body = (FORWARD + '<header class="editorial-intro compact landing-intro"><p class="eyebrow">Quantum Research Center</p>'
            '<h1>The quantum world, field by field</h1>'
            '<p>Six fields make up quantum science, and each is built on phenomena with no classical counterpart. Here is one from '
            'each, drawn from its own equations. Every figure opens its place on the quantum map, where the courses, news, research '
            'and tools about it meet.</p></header>')
    # The six fields, each by one of its phenomena, computed and drawn in the field's colour (scripts/phenomena.py).
    from phenomena import PHENOMENA
    named = {f['id']: f for f in fields}
    cards = ''
    for field, place, title, draw, text in PHENOMENA:
        f = named.get(field, {'name': field, 'colour': '--ink'})
        cards += (f'<li class="phenomenon" style="--field:var({esc(f["colour"])})">'
                  f'<p class="ph-field"><a href="map/index.html#place={esc(field)}"><span class="dot"></span>{esc(f["name"])}</a></p>'
                  f'<h3><a href="map/places/{esc(place)}.html">{esc(title)}</a></h3>'
                  f'<figure>{draw()}<figcaption>{text}</figcaption></figure></li>')
    body += ('<section class="phenomena" aria-labelledby="phenomena-title"><h2 id="phenomena-title" class="visually-hidden">Six fields, six phenomena</h2>'
             f'<ol class="phenomena-grid">{cards}</ol></section>')
    body += '<div class="landing-parts">'
    body += part('news', 'News', 'news/index.html', 'Articles and selected research papers, newest first.', news_items, 'All news')
    body += part('courses', 'Courses', 'education/index.html', 'Courses in the order they can be taken.', course_items,
                 'The courses and their prerequisites')
    body += part('research', 'Research', 'research/index.html', 'Open questions, each developed as a model, a worked calculation, '
                 'and an account of what is established and what is not.', question_items, 'Every question, field by field')
    body += part('tools', 'Tools', 'software/index.html', 'Models to set and watch, and games played by quantum rules.', tool_items,
                 'Tools and games')
    return body + '</div>'
