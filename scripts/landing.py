"""The site's landing page: every place of the quantum map at once, with what the site holds there (scripts/sky.py),
then the site's four other parts, each led by a figure from its manifest (scripts/landing_parts.py).

Everything listed is read from the component repositories' manifests (scripts/components.py), so the page follows what
each part publishes. The map was the landing page until 2026-12-27; an old address with a map view in its fragment
(#place=…, #dir=…, #layers=…) is sent on to the map.
"""
from html import escape

import components

FORWARD = ('<script>if (/^#(place|dir|layers|course|move|thread|threads|@)/.test(location.hash)) '
           "location.replace('map/index.html' + location.hash);</script>")
# The field of the quantum map each research category belongs to (as the research repository groups them).
RESEARCH_FIELDS = {'foundations-of-quantum-mechanics': 'quantum-mechanics', 'quantum-computation': 'quantum-computing',
                   'quantum-information': 'quantum-information', 'quantum-technology': 'quantum-technology'}


def esc(value):
    return escape(str(value), quote=True)


def landing_body(root):
    manifests = components.manifests(root)
    fields = components.fields(root)
    news = manifests.get('news', {}).get('pages', [])
    courses = manifests.get('education', {}).get('courses', [])
    questions = [p for p in manifests.get('research', {}).get('pages', []) if p['kind'] == 'question']
    tools = [p for p in manifests.get('software', {}).get('pages', []) if p['kind'] in ('tool', 'game')]

    def part(ident, name, href, sentence, figure, more):
        return (f'<section class="landing-part landing-{ident}" id="{ident}" aria-labelledby="{ident}-title"><h2 id="{ident}-title">'
                f'<a href="{esc(href)}">{name}</a></h2><p class="landing-sentence">{sentence}</p>{figure}'
                f'<p class="landing-more"><a href="{esc(href)}">{more} →</a></p></section>')

    # The opening figure: every place of the map at once, with what the site holds there (scripts/sky.py).
    import sky
    drawn = sky.build(root)
    lead = ('<h1 id="landing-title">Quantum Research Center</h1>'
            '<p class="sky-lede">Quantum theory predicts what we observe with a precision no other theory has reached, yet what it '
            'tells us about the world itself is still open. The Center exists to pursue that understanding in the open: to learn '
            'the theory from its first principles, to follow research as it happens, and to work on the questions that remain.</p>')
    if drawn:
        svg = drawn[0]
        hues = ''.join(f'.sky .f{i}{{--c:var({esc(f["colour"])})}}' for i, f in enumerate(fields))
        buttons = ''.join(f'<button type="button" data-k="{k}" aria-pressed="false">{name}</button>'
                          for k, name in sky.PARTS.items())
        body = (FORWARD + f'<style>{hues}</style><section class="sky-hero" aria-labelledby="landing-title">'
                f'<div class="sky-frame">{svg}</div><div class="sky-side">{lead}'
                f'<div class="sky-parts" role="group" aria-labelledby="sky-parts-label" hidden><span id="sky-parts-label">Show on the map</span>{buttons}</div>'
                '<div class="sky-reading" aria-live="polite"></div>'
                '<p class="sky-more"><a href="map/index.html">Open the map</a> · <a href="map/places/index.html">Every place, as a list</a></p>'
                '</div></section>')
    else:  # a map manifest without positions: the page opens with its title alone
        body = FORWARD + f'<header class="editorial-intro compact landing-intro">{lead}</header>'
    # The four parts, each led by a figure from its manifest (scripts/landing_parts.py).
    import landing_parts as lp
    f = lp.Fields(root)
    key = ''.join(f'<li><span class="dot" style="background:var({esc(x["colour"])})"></span>{esc(x["name"])}</li>' for x in fields)
    key += '<li><span class="dot" style="background:var(--muted)"></span>No topic on the map yet</li>'
    key = f'<ul class="lp-key" aria-label="The six fields and their colours">{key}</ul>'
    timeline, newest, since = lp.news_figure(root, f, news)
    newest_items = ''.join(f'<li><a href="news/{esc(p["href"])}">{esc(p["title"])}</a><span>{"Article" if p["kind"] == "news" else "Paper"} · '
                           f'{lp.long_date(lp.when(p))}</span></li>' for p in newest)
    body += f'<div class="landing-parts">{key}'
    body += part('news', 'News', 'news/index.html', f'Every article and paper since {lp.long_date(since) if since else ""}, one point each by the day '
                 'it appeared and in the field of its topic; rings are articles, dots are papers.',
                 f'<div class="lp-news-grid"><figure class="lp-figure">{timeline}</figure>'
                 f'<div><h3>Newest</h3><ul class="landing-items">{newest_items}</ul></div></div>', 'All news')
    body += part('courses', 'Courses', 'education/index.html', 'Each course as its chapters in order, each chapter in the field of '
                 'the topics it teaches. The entry courses come first.', lp.course_figure(f, courses), 'The courses and their prerequisites')
    body += part('research', 'Research', 'research/index.html', 'Open questions, each developed as a model, a worked calculation and an '
                 'account of what is established. Beside each, the papers and articles on its topics, week by week.',
                 lp.research_figure(f, questions, news, lambda q: RESEARCH_FIELDS.get(q['href'].split('/')[0])), 'Every question, field by field')
    body += part('tools', 'Tools', 'software/index.html', 'Models to set and watch, each shown by its own drawing.',
                 lp.tool_figure(tools), 'Tools and games')
    return body + '</div>'
