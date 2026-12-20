"""Shared, script-independent drawings for the reader, cover and slides."""
from itertools import combinations, product
from math import atan2, log2, sqrt

from bs4 import BeautifulSoup


def polygon(points, kind='tg-hull'):
    coords = ' '.join(f'{x:.3f},{y:.3f}' for x, y in points)
    return f'<polygon class="{kind}" points="{coords}"/>'


def sites(points):
    return ''.join(f'<circle class="tg-site" cx="{x}" cy="{y}" r="4"/>' for x, y in points)


def panel(title, description, marks, label, href):
    return (f'<a href="{href}"><svg viewBox="0 0 160 120" role="img" aria-label="{description}">'
            f'{marks}</svg><span>{title}</span><span>\\({label}\\)</span></a>')


def offsets():
    # Thresholds outside, between and beyond the two projections.
    marks = []
    for t in [60, 180, 300]:
        split = 110 < t < 250
        rank = 2 if split else 1
        marks.append(f'<path class="{"tg-cut" if split else "tg-grid"}" d="M{t} 16V108"/>'
                     f'<text x="{t}" y="132" class="tg-small" text-anchor="middle" '
                     f'data-math="rank \\({rank}\\)">rank {rank}</text>')
    return ('<a href="#cut-integral"><svg viewBox="0 0 360 150" class="tg-svg" role="img" '
            'aria-label="A rising wire with three vertical cuts. Only the middle cut lies in '
            'the highlighted interval of offsets and gives rank two.">'
            '<path class="tg-wire" d="M110 78L250 24"/><path class="tg-axis" d="M22 100H338"/>'
            '<path class="tg-grid" d="M110 78V100M250 24V100"/><path class="tg-range" d="M110 100H250"/>'
            + sites([(110, 78), (250, 24)]) + ''.join(marks) + '</svg></a>')


def comparison(cover=False):
    points = [(30, 102), (130, 102), (80, 102 - 50 * sqrt(3))]
    links = (['01-shared-labels.html#section-1-2', '06-euclidean-prices.html#section-6-2',
              '09-entanglement-transformations.html#section-9-1'] if cover else
             ['#wire-scale', '#shared-scale', '#network-scale'])
    wire = '<path class="tg-wire" d="M30 102H130"/>'
    return (
        '<span class="tg-figure tg-strip" role="group" aria-label="Euclidean prices on a unit triangle">'
        + panel('One EPR pair', 'A single edge joins two of the three sites.',
                wire + sites(points), r'1', links[0])
        + panel('One GHZ bit', 'One label fills the hull of all three sites.',
                polygon(points) + sites(points), r'\tfrac32', links[1])
        + panel('Three EPR pairs', 'Three edges carry independent labels.',
                polygon(points, 'tg-wire') + sites(points), r'3', links[2])
        + '</span>')


def difference_body():
    # Use the same coordinate scale throughout. The cyclic edge vectors sum to zero.
    h = 56 * sqrt(3) / 2
    triangle = [(-28, h / 2), (28, h / 2), (0, -h / 2)]
    edges = [(x - a, y - b) for (x, y), (a, b) in zip(triangle, triangle[-1:] + triangle[:-1])]
    differences = [(x - a, y - b) for (x, y), (a, b) in product(triangle, repeat=2)]
    hexagon = sorted(set(differences) - {(0, 0)}, key=lambda p: atan2(p[1], p[0]))
    assert {tuple(map(sum, zip(*s))) for n in (1, 2) for s in combinations(edges, n)} == set(hexagon)

    def centred(points):
        return [(80 + x, 60 + y) for x, y in points]

    first = polygon(centred(triangle)) + sites(centred(triangle))
    second = polygon(centred(hexagon)) + sites(centred(hexagon)) + '<circle class="tg-dot" cx="80" cy="60" r="3"/>'
    # Each pair of generating segments spans one rhombus, with a common vertex at zero.
    third = ''.join(polygon(centred([(0, 0), (x, y), (x + a, y + b), (a, b)]))
                    for (x, y), (a, b) in combinations(edges, 2))
    third += ''.join(f'<path class="tg-wire" d="M80 60l{x} {y}"/>' for x, y in edges)
    return ('<div class="tg-strip">'
            + panel('Triangle', 'A triangle with unit sides.', first, 'T', '#triangle-upper')
            + panel('Differences', 'All vertex differences give six outer points and zero.',
                    second, 'T+(-T)', '#triangle-lower')
            + panel('Edge segments', 'Three edge vectors from the centre span three rhombi in the same hexagon.',
                    third, r'\sum_{i=1}^3[0,v_i]', '#segment-law') + '</div>')


def blocks():
    # Two binary labels wholly on the left and right (one on each), one crossing.
    tiles = []
    for i, j in product(range(2), repeat=2):
        x, y = 14 + 62 * j, 14 + 62 * i
        tile = ''.join(f'<rect class="tg-cell{" tg-on" if a == b else ""}" '
                       f'x="{x + 26*b}" y="{y + 26*a}" width="24" height="24"/>'
                       for a, b in product(range(2), repeat=2))
        tiles.append(tile)
    return (r'<div class="tg-blocks"><a href="#block-proof" aria-label="Proof of the rank bound"><svg viewBox="0 0 140 140" role="img" '
            r'aria-label="Four identical two by two identity tiles in two rows and two columns. '
            r'The lower rows repeat the upper rows.">' + ''.join(tiles) + r'</svg></a>'
            r'<div>\[Y_{\rm cut}=\begin{pmatrix}I_2 &amp; I_2\\ I_2 &amp; I_2\end{pmatrix}\]'
            r'<p>One crossing bit<br/>Four tiles<br/><span>Rank \(2\)</span></p></div></div>')


def detour():
    y = 150 - 50 * sqrt(3)
    return (f'<div class="tg-detour"><a href="#detour-formula" aria-label="Derivation of the detour price"><svg viewBox="0 0 200 166" role="img" '
            f'aria-label="A unit base and the two equal sides meeting at the new site.">'
            f'<polygon class="tg-hull" points="50,150 100,{y} 150,150"/>'
            f'<path class="tg-wire" d="M50 150H150"/>'
            f'<path class="tg-range" fill="none" d="M50 150L100 {y}L150 150"/>'
            + sites([(50, 150), (150, 150), (100, y)])
            + '</svg></a><div><span>Direct route</span><strong>1.000</strong>'
              '<span>Via third site</span><strong data-via="">2.000</strong>'
              '<span>Extra price</span><strong data-extra="">0.500</strong></div></div>')


def stability(fig):
    inputs = {i['name']: float(i['value']) for i in fig.select('input')}
    eta = log2(1 + 3 * inputs['error'] / 100) + inputs['bits'] / (inputs['bits'] + inputs['power'])
    if eta >= 1:
        raise ValueError('Initial two-error parameters must satisfy eta < 1')
    loss = (3 * eta + 1.5 * log2(3) / inputs['copies']) / (1 - eta)
    bound = max(0, 1.5 - loss - 1.5 * inputs['choices'] / inputs['copies'])
    return (f'<div class="tg-cost"><span>Target per copy</span><strong>1.500</strong>'
            f'<div class="tg-track"><span style="width:100%"></span></div>'
            f'<span>Lower bound per copy</span><strong data-bound="">{bound:.3f}</strong>'
            f'<div class="tg-track"><span data-fill="" style="width:{100 * bound / 1.5:.4f}%"></span></div></div>')


def draw_figures(soup):
    for slot in soup.select('[data-geometry]'):
        kind = slot['data-geometry']
        if kind == 'stability':
            drawing = stability(slot.find_parent('figure'))
        else:
            drawing = {'comparison': comparison, 'difference': difference_body, 'blocks': blocks,
                       'detour': detour, 'offsets': offsets}[kind]()
        fragment = BeautifulSoup(drawing, 'html.parser')
        for link in fragment.select('a[href^="#"]'):
            if slot.find_parent('article', class_='tg-slide'):
                link['href'] = slot.find_parent('figure')['data-reader'] + link['href']
        slot.replace_with(fragment)
