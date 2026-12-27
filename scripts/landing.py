"""The site's landing page: the Quantum Research Center's five parts, each in a sentence and its newest or first items.

Everything shown is read from the component repositories' manifests (scripts/components.py), so the page follows what
each part publishes. The map was the landing page until 2026-12-27; an old address with a map view in its fragment
(#place=…, #dir=…, #layers=…) is sent on to the map.
"""
from html import escape

import components

NEWS_ITEMS = 5
FORWARD = ('<script>if (/^#(place|dir|layers|course|move|thread|threads|@)/.test(location.hash)) '
           "location.replace('map/index.html' + location.hash);</script>")


def esc(value):
    return escape(str(value), quote=True)


def landing_body(root):
    manifests = components.manifests(root)
    fields = components.fields(root)
    news = manifests.get('news', {}).get('pages', [])
    latest = sorted((p for p in news if p['kind'] in ('news', 'paper') and p.get('date')), key=lambda p: (p.get('lastmod') or p['date'], p['href']), reverse=True)
    courses = manifests.get('education', {}).get('courses', [])
    questions = [p for p in manifests.get('research', {}).get('pages', []) if p['kind'] == 'question']
    tools = [p for p in manifests.get('software', {}).get('pages', []) if p['kind'] in ('tool', 'game')]

    def items(rows):
        return '<ul class="landing-items">' + ''.join(f'<li><a href="{esc(href)}">{esc(title)}</a>{note}</li>' for href, title, note in rows) + '</ul>'

    def part(ident, name, href, sentence, rows, more):
        return (f'<section class="landing-part" id="{ident}" aria-labelledby="{ident}-title"><h2 id="{ident}-title"><a href="{esc(href)}">{name}</a></h2>'
                f'<p class="landing-sentence">{sentence}</p>{items(rows)}<p class="landing-more"><a href="{esc(href)}">{more} →</a></p></section>')

    fields_strip = '<ul class="landing-fields" aria-label="The six fields of the quantum map">' + ''.join(
        f'<li><a href="map/index.html#place={esc(f["id"])}"><span class="dot" style="background:var({esc(f["colour"])})"></span>{esc(f["name"])}</a></li>'
        for f in fields) + '</ul>'
    body = (FORWARD + '<header class="editorial-intro landing-intro"><p class="eyebrow">Quantum Research Center</p>'
            '<h1>Quantum science: the map, courses, news, research and tools</h1>'
            '<p>The quantum map places every topic of the field; the courses teach it, the news follows new results, research '
            'develops open questions, and the tools let a reader set up a model and watch it.</p></header>')
    body += part('map', 'Map', 'map/index.html', 'The quantum map: six fields, their subfields and topics, and the results proved in them, '
                 'each with its prerequisites and a page.', [], 'Open the map').replace('<ul class="landing-items"></ul>', fields_strip)
    body += part('news', 'News', 'news/index.html', 'Articles and selected research papers, newest first.',
                 [(f'news/{p["href"]}', p['title'], f' <span>{esc(p.get("lastmod") or p["date"])} · {"Article" if p["kind"] == "news" else "Paper"}</span>')
                  for p in latest[:NEWS_ITEMS]], 'All news')
    body += part('courses', 'Courses', 'education/index.html', 'Courses arranged by the order in which they can be taken, from Qubit Mechanics on.',
                 [(f'education/{c["path"]}', c['title'], '') for c in courses], 'The courses and their prerequisites')
    body += part('research', 'Research', 'research/index.html', 'Open questions, each developed as a model, a worked calculation, '
                 'and an account of what is established and what is not.', [(f'research/{p["href"]}', p['title'], '') for p in questions[:6]],
                 'Every question')
    body += part('tools', 'Tools', 'software/index.html', 'Models to set and watch, and games played by quantum rules.',
                 [(f'software/{p["href"]}', p['title'], '') for p in tools], 'Tools and games')
    return body
