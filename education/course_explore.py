"""Build explore.html: a course as a graph of chapters and sections, with a slide deck for each node.

Used by Tensor Geometry and Entanglement and by Quantum Computing. The page's script and
styles are computing/assets/explore.js and explore.css; their class names keep the tg- prefix
of the course that introduced them.

Slides are authored in content/slides.html (or another file the course names), one
<section data-node="..."> per node:

    <section data-node="section-1-2" data-links="section-1-1">     # links: other nodes this one builds on
      <article class="tg-slide" id="slide-1-2-identity" data-flag="unreviewed" data-source="...">
        <h3>Heading</h3>
        <svg class="tg-svg" viewBox="0 0 900 400">...</svg>          # or <figure data-reuse="figure-id"></figure>
        <p class="tg-slide-line">One line for the screen.</p>
        <div class="tg-narration"><p>What a presenter would say.</p></div>
      </article>
    </section>

A chapter is a dict with stem, title, question and sections (each with id, number, title).
Chapter overview slides are generated from these, and the slides of planned chapters, if any,
from the plan passed to build_explore. A chapter's own links go on an empty
<section data-node="chapter-NN" data-links="..."></section>.
Every slide has a stable id and its own narration, so a video can be made from the deck later.
"""
from copy import copy
from html import escape as esc
import json

from bs4 import BeautifulSoup

FLAGS = {'unreviewed': 'Announced claim, not yet peer reviewed'}


def reuse_figures(root, chapters, soup):
    """Replace <figure data-reuse="id"> with the chapter's own figure, without its caption."""
    figures = {}
    for c in chapters:
        chapter = BeautifulSoup((root / 'content' / f'{c["stem"]}.html').read_text(), 'html.parser')
        for fig in chapter.select('figure[id]'):
            figures[fig['id']] = fig
    uses = {}
    for slot in soup.select('figure[data-reuse]'):
        source = figures.get(slot['data-reuse'])
        if source is None:
            raise ValueError('Slide reuses an unknown figure: ' + slot['data-reuse'])
        fig = copy(source)
        for caption in fig.select('figcaption'):
            caption.decompose()
        fig['class'] = fig.get('class', []) + ['tg-slide-figure']
        # A figure reused on several slides gets a numbered suffix on every id
        # inside it, and the aria references follow, so ids stay unique.
        n = uses[source['id']] = uses.get(source['id'], 0) + 1
        suffix = '' if n == 1 else f'-{n}'
        fig['id'] = 'slide-' + fig['id'] + suffix
        if suffix:
            for el in fig.find_all(id=True):
                el['id'] += suffix
            for attr in ('aria-labelledby', 'aria-describedby'):
                for el in fig.find_all(attrs={attr: True}):
                    el[attr] = ' '.join(ref + suffix for ref in el[attr].split())
        slot.replace_with(fig)


def build_explore(root, title, chapters, plan, write_page, slides_file='slides.html', prepare=None):
    """Build the body of explore.html and hand it to write_page(body), which writes the page.

    prepare(soup), if given, runs on the authored slides after figures are reused, for
    course-specific figure handling.
    """
    soup = BeautifulSoup((root / 'content' / slides_file).read_text(), 'html.parser')
    reuse_figures(root, chapters, soup)
    if prepare:
        prepare(soup)
    authored = {sec['data-node']: sec for sec in soup.select('section[data-node]')}

    nodes, links, decks = [], [], []

    def node(id, label, kind, href, number='', status='drafted'):
        nodes.append(dict(id=id, label=label, kind=kind, href=href, number=number, status=status))

    node('course', title, 'course', 'index.html')
    decks.append(('course', title, None))
    for i, c in enumerate(chapters, 1):
        cid = f'chapter-{i:02}'
        node(cid, c['title'], 'chapter', f'{c["stem"]}.html', str(i))
        links.append(('course', cid, 'tree'))
        decks.append((cid, f'Chapter {i} · {c["title"]}', c))
        for sec in c['sections']:
            node(sec['id'], sec['title'], 'section', f'{c["stem"]}.html#{sec["id"]}', sec['number'])
            links.append((cid, sec['id'], 'tree'))
            decks.append((sec['id'], f'{sec["number"]} {sec["title"]}', None))
    for p in plan:
        cid = f'chapter-{p["number"]:02}'
        node(cid, p['title'], 'chapter', 'index.html#course-plan', str(p['number']), 'planned')
        links.append(('course', cid, 'tree'))
        decks.append((cid, f'Chapter {p["number"]} · {p["title"]}', p))

    ids = {n['id'] for n in nodes}
    for nid, sec in authored.items():
        if nid not in ids:
            raise ValueError('Slides for an unknown node: ' + nid)
        for target in sec.get('data-links', '').split():
            if target not in ids:
                raise ValueError(f'{nid} links to an unknown node: {target}')
            links.append((nid, target, 'uses'))
    for p in plan:
        for target in p['builds_on']:
            if target not in ids:
                raise ValueError(f'Planned chapter {p["number"]} builds on an unknown node: {target}')
            links.append((f'chapter-{p["number"]:02}', target, 'uses'))
    for c in chapters:
        for sec in c['sections']:
            if sec['id'] not in authored:
                raise ValueError('Drafted section without slides: ' + sec['id'])

    titles = {n['id']: (f'{n["number"]} ' if n['kind'] == 'section' else f'Chapter {n["number"]} · ' if n['kind'] == 'chapter' else '') + n['label'] for n in nodes}
    slides, seen = [], set()
    for nid, kicker, meta in decks:
        deck = []
        if meta is not None and 'stem' in meta:  # drafted chapter: overview slide from the manifest
            items = ''.join(f'<li><span>{s["number"]}</span>{esc(s["title"])}</li>' for s in meta['sections'])
            spoken = '; '.join(f'{s["number"]}, {s["title"]}' for s in meta['sections'])
            deck.append(f'<article class="tg-slide tg-slide-overview" id="slide-{nid}"><h3>{esc(meta["question"])}</h3>'
                        f'<ol class="tg-slide-sections">{items}</ol>'
                        f'<div class="tg-narration"><p>{esc(meta["question"])} The chapter has {len(meta["sections"])} sections: {esc(spoken)}.</p></div></article>')
        elif meta is not None:  # planned chapter
            uses = ''.join(f'<li>{esc(titles[t])}</li>' for t in meta['builds_on'])
            deck.append(f'<article class="tg-slide tg-slide-planned" id="slide-{nid}" data-flag="planned"><h3>{meta["question"]}</h3>'
                        f'<p class="tg-slide-line">{meta["summary"]}</p><p class="tg-slide-uses">Builds on</p><ul class="tg-slide-sections">{uses}</ul>'
                        f'<div class="tg-narration"><p>This chapter is planned and not yet written. {meta["summary"]}</p></div></article>')
        if nid in authored:
            deck += [str(a) for a in authored[nid].select('article.tg-slide')]
        if not deck:
            raise ValueError('Node without slides: ' + nid)
        for html in deck:
            art = BeautifulSoup(html, 'html.parser').article
            if art.get('id') in seen or not art.get('id', '').startswith('slide-'):
                raise ValueError('Slide ids must be unique and start with slide-: ' + str(art.get('id')))
            seen.add(art['id'])
            if art.find('h3') is None or art.select_one('.tg-narration') is None:
                raise ValueError('Slide needs a heading and narration: ' + art['id'])
            art['data-deck'] = nid
            art['data-kicker'] = kicker
            art['aria-roledescription'] = 'slide'
            flag = art.get('data-flag')
            foot = []
            if flag == 'planned':
                foot.append('<span class="tg-flag">Planned chapter, not yet written</span>')
            elif flag:
                foot.append(f'<span class="tg-flag">{FLAGS[flag]}</span>')
            if art.get('data-source'):
                foot.append(f'<span>{esc(art["data-source"])}</span>')
            head = BeautifulSoup(f'<p class="tg-slide-kicker">{esc(kicker)}</p>', 'html.parser')
            art.insert(0, head)
            if foot:
                art.select_one('.tg-narration').insert_before(BeautifulSoup('<p class="tg-slide-foot">' + ''.join(foot) + '</p>', 'html.parser'))
            slides.append(str(art))

    graph = dict(nodes=nodes, links=[dict(source=a, target=b, kind=k) for a, b, k in links])
    first = {}
    for html in slides:
        art = BeautifulSoup(html, 'html.parser').article
        first.setdefault(art['data-deck'], art['id'])
    fallback = ''.join(f'<li><a href="#{first[n["id"]]}">{esc(titles[n["id"]])}</a></li>' for n in nodes)
    planned_key = '<span class="tg-key-planned"></span>planned ' if plan else ''
    body = f'''<header class="chapter-header tg-explore-header" id="chapter-top"><p class="book-kicker">{esc(title)} · Map and slides</p><h1>The course as a map</h1>
<p class="chapter-subtitle">Select a chapter or section to see its slides below. Arrows and the space bar move through the course in reading order; <em>Present</em> shows the slides full screen.</p></header>
<div class="tg-explore" id="tg-explore">
<div class="tg-graph" aria-label="Course map">
<div class="tg-graph-tools"><button type="button" data-zoom="in" aria-label="Zoom in">+</button><button type="button" data-zoom="out" aria-label="Zoom out">−</button><button type="button" data-zoom="fit">Fit</button><span class="tg-graph-key"><span class="tg-key-drafted"></span>written {planned_key}<span class="tg-key-uses"></span>builds on (shown for the selected node)</span></div>
<svg class="tg-graph-svg" role="group" aria-label="Chapters and sections; select one to show its slides"></svg>
<noscript><ul class="tg-graph-fallback">{fallback}</ul></noscript>
</div>
<script type="application/json" id="tg-graph-data">{json.dumps(graph, ensure_ascii=False).replace("</", "<\\/")}</script>
<section class="tg-deck" aria-label="Slides">
<div class="tg-deck-bar"><p class="tg-deck-title" aria-live="polite"></p><div class="tg-deck-buttons"><button type="button" data-step="-1" aria-label="Previous slide">←</button><span class="tg-deck-count"></span><button type="button" data-step="1" aria-label="Next slide">→</button><button type="button" class="tg-present-button" data-present>Present</button><a class="tg-deck-read" href="index.html">Read the text</a></div></div>
<div class="tg-stage-frame"><div class="tg-stage">{''.join(slides)}</div><div class="tg-progress" aria-hidden="true"><span></span></div></div>
<details class="tg-narration-panel"><summary>Narration</summary><div class="tg-narration-text"></div></details>
</section>
</div>'''
    write_page(body)
    print(f'Built the map and slides: {len(nodes)} nodes, {len(slides)} slides.')
