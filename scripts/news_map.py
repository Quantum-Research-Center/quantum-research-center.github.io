"""News on the homepage field map, with one article at each marked location."""

from collections import defaultdict
from html import escape
from math import cos, sin, sqrt

from homepage import _map_svg
from research_index import _field, _places

LABELS = {
    'alice-bob-rsa-2048-cat-qubits': 'Cat-code RSA',
    'anthropic-lattice-quantum-algorithms': 'Lattice attack',
    'atom-computing-355-million-series-d': 'Atom Computing',
    'beyond-the-qubit-count': 'Qubit counts',
    'd-wave-first-gate-model-sale-quantumct': 'D-Wave gate model',
    'google-ai-formally-verified-quantum-programs': 'Verified programs',
    'google-contextuality-willow-science': 'Contextuality test',
    'google-quantum-computer-mit-on-premises': 'Google at MIT',
    'google-quantum-echoes-classical-simulation': 'Quantum Echoes',
    'gordon-bell-femoco-exascale-classical': 'Classical simulation',
    'government-industry-pqc-statements': 'PQC urgency',
    'haldane-gap-proof': 'Haldane gap',
    'ibm-nighthawk-r3-1040-qubit-plan': 'IBM Nighthawk',
    'ibm-ornl-amd-error-correction-platform': 'QEC testbed',
    'ibm-quantum-investor-day-30-billion-projection': 'IBM projection',
    'ibm-silicon-spin-error-correction': 'Silicon QEC',
    'intel-to-acquire-classiq': 'Intel–Classiq',
    'matrix-multiplication-exponent-nine-fourths': 'Matrix exponent',
    'measurement-based-quantum-computing-introduction': 'Measurement computing',
    'microsoft-pqc-transition-end-2027': 'Microsoft PQC',
    'mip-star-equals-re-verified': 'MIP* = RE',
    'mutually-unbiased-bases-dimension-six': 'Dimension-six bases',
    'npt-bound-entanglement': 'Bound entanglement',
    'openai-yang-mills-existence': 'Yang–Mills proof',
    'psi-aaronson-ambainis-conjecture': 'Aaronson–Ambainis',
    'q-ctrl-290-million-series-c': 'Q-CTRL funding',
    'qkd-pqc-8000-km-sc26-demo': '8,000 km network',
    'quantinuum-color-code-error-record': 'Color-code errors',
    'quantinuum-real-time-gpu-decoding-helios': 'GPU decoding',
    'quantum-safe-security': 'Quantum-safe security',
    'quartic-query-separation': 'Quartic speedup',
    'riverlane-140-million-series-d': 'Riverlane funding',
    'silicon-nuclear-spin-phase-locking': 'Nuclear spins',
    'unitary-synthesis-boolean-oracle': 'Unitary synthesis',
}


def news_map(root, articles, article_path, topics):
    world, places, crosswalk = _places(root)
    markers, outside = defaultdict(list), defaultdict(list)
    panels = []
    offsets = defaultdict(int)
    field_first = {}
    for article in articles:
        ids = [i for i in crosswalk.get(article_path(article), []) if i in places and places[i].get('pos')]
        if not ids:
            outside['Mathematics and computing' if article['topic'] == 'discoveries' else topics[article['topic']]].append(article)
            continue
        place = places[ids[0]]
        field = _field(places, ids[0])
        field_first.setdefault(field['id'], article['slug'])
        n = offsets[ids[0]]
        offsets[ids[0]] += 1
        angle = n * 2.39996
        radius = 0 if n == 0 else 640 * sqrt(n)
        markers[field['id']].append(dict(id=article['slug'], name=LABELS.get(article['slug'], article['title'][:22]), title=article['title'],
                                         place=place['name'], pos=[place['pos'][0] + radius * cos(angle),
                                                                   place['pos'][1] + radius * sin(angle)]))
        panels.append((article, field, place))
    selected = next((field['id'] for _, field, _ in panels), world[0]['id'])
    svg = _map_svg(world, markers, selected, {}, {}, news_markers=True)
    svg = svg.replace('aria-labelledby="home-title"',
                      'aria-label="Quantum science field map with one pin per mapped news article. Select a pin to read its article."')
    for field in world:
        slug = field_first.get(field['id'])
        if slug:
            svg = svg.replace(f'href="#field-{field["id"]}" data-select="{field["id"]}"',
                              f'href="#article-{slug}" data-select="{slug}"')
        else:
            svg = svg.replace(f'href="#field-{field["id"]}" data-select="{field["id"]}"',
                              f'href="../quantum-map/index.html#place={field["id"]}"')

    article_panels = ''.join(
        f'<section class="field-panel" id="article-{escape(a["slug"])}" data-panel="{escape(a["slug"])}" '
        f'style="--field:var({field["colour"]})">'
        f'<h2>{escape(a["title"])}</h2><p>{escape(a["summary"])}</p>'
        f'<h3>{escape(field["name"])} · {escape(place["name"])}</h3>'
        f'<ul><li>{escape(topics[a["topic"]])} · <time datetime="{a["published"]}">{a["published"]}</time></li></ul>'
        f'<p class="field-open"><a href="articles/{escape(a["slug"])}/index.html">Read the article →</a></p>'
        f'</section>' for a, field, place in panels)
    other = ''.join(f'<section class="nm-other-group"><h3>{escape(name)}</h3><ul>' + ''.join(
        f'<li><a href="articles/{escape(a["slug"])}/index.html">{escape(a["title"])}</a></li>' for a in stories)
        + '</ul></section>' for name, stories in outside.items())
    return ('<link rel="stylesheet" href="homepage.css"><link rel="stylesheet" href="map.css">'
            '<script defer src="../figure-panels.js"></script>'
            '<section class="home-fields news-map" data-panels="article-" data-stack="860">'
            '<div class="fields-layout"><div class="fields-figure">' + svg + '</div>'
            f'<div class="field-panels">{article_panels}</div></div>'
            + (f'<section class="nm-other"><h2>Beyond the mapped fields</h2>{other}</section>' if other else '')
            + '</section>')
