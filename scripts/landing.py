"""The site's landing page: a statement of purpose, the whole quantum map at once (the sky), and the site's four other
parts, each led by a figure.

The page holds only the map's shape: the sky is built in still (scripts/sky.py, from the site's copy of the map's
manifest), so it shows at once and without JavaScript. Everything else comes from the parts in the reader's browser:
each part publishes part.json at <mount>/part.json when it deploys (its pages and the places they concern, its bar
menu, and what its figure needs), and assets/landing.js adds to the sky what the site holds at each place and draws
the four figures. A new article, course section, question or tool therefore reaches this page as soon as its part's
deploy finishes, without a build of the site. Without JavaScript the page shows the statement, the still sky (each
place a link to it on the map) and a link to each part.

The map was the landing page until 2026-12-27; an old address with a map view in its fragment (#place=…, #dir=…,
#layers=…) is sent on to the map.
"""
from html import escape

import components
import sky

FORWARD = ('<script>if (/^#(place|dir|layers|course|move|thread|threads|@)/.test(location.hash)) '
           "location.replace('map/index.html' + location.hash);</script>")
PARTS = {'c': 'Courses', 'n': 'News', 'r': 'Research', 't': 'Tools'}
LEAD = ('<h1 id="landing-title">Quantum Research Center</h1>'
        '<p class="sky-lede">Quantum theory predicts what we observe with a precision no other theory has reached, yet what it '
        'tells us about the world itself is still open. The Center exists to pursue that understanding in the open: to learn '
        'the theory from its first principles, to follow research as it happens, and to work on the questions that remain.</p>')
# Each part: its anchor, heading, front page, the sentence that reads its figure, and the link below it. The figure is
# drawn by assets/landing.js; the sentence is shown with it.
SECTIONS = [
    ('news', 'News', 'news/index.html', 'Results arrive faster than they are understood. The newest reports, each with the figure of '
     'its result.', 'All news'),
    ('courses', 'Courses', 'education/index.html', 'Understanding is built in an order. Each course follows the courses it builds '
     'on; a dashed arrow marks one that helps without being required.', 'The courses and their prerequisites'),
    ('research', 'Research', 'research/index.html', 'Each project begins with a question the theory raises and does not yet '
     'answer: what quantum theory assumes and forbids, what quantum systems can do, and what lies beyond the theory. Beside them, the new '
     'papers read in full on the latest day, each marked with the field of its topic.', 'All research'),
    ('tools', 'Tools', 'software/index.html', 'Models to set and watch, each shown by its own drawing.', 'Tools and games'),
]


def esc(value):
    return escape(str(value), quote=True)


def landing_body(root=None):
    buttons = ''.join(f'<button type="button" data-k="{k}" aria-pressed="false">{name}</button>' for k, name in PARTS.items())
    drawn = sky.build(components.manifests(root).get('map', {})) if root else None
    still, hues = '', ''
    if drawn:
        still = drawn[0]
        hues = '<style>' + ''.join(f'.sky .f{i}{{--c:var({esc(f["colour"])})}}' for i, f in enumerate(drawn[1])) + '</style>'
    body = (FORWARD + hues + '<section class="sky-hero" aria-labelledby="landing-title">'
            f'<div class="sky-frame" data-sky>{still}</div><div class="sky-side">' + LEAD +
            '<div class="sky-parts" role="group" aria-labelledby="sky-parts-label" hidden><span id="sky-parts-label">Show on the map</span>'
            f'{buttons}</div><div class="sky-reading" aria-live="polite"></div>'
            '<p class="sky-more"><a href="map/index.html">Open the map</a> · <a href="map/places/index.html">Every place, as a list</a></p>'
            '</div></section><div class="landing-parts"><ul class="lp-key" aria-label="The six fields and their colours" hidden></ul>')
    for ident, name, href, sentence, more in SECTIONS:
        body += (f'<section class="landing-part landing-{ident}" id="{ident}" aria-labelledby="{ident}-title"><h2 id="{ident}-title">'
                 f'<a href="{esc(href)}">{name}</a></h2><p class="landing-sentence" hidden>{sentence}</p>'
                 f'<div class="lp-slot" data-part="{ident}"></div><p class="landing-more"><a href="{esc(href)}">{more} →</a></p></section>')
    # MathJax, which assets/landing.js loads only when a title it inserts holds TeX (the stamped addresses stay current).
    return body + ('</div><template data-mathjax><script src="assets/mathjax-config.js"></script>'
                   '<script src="assets/vendor/mathjax/tex-svg.js"></script></template>')
