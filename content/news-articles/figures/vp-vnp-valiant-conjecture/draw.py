"""Draw the figures for the VP versus VNP article. Run: python3 draw.py (writes the .svg files beside it).

Marks use classes from news/editorial.css (.fig-*) so the inlined SVG follows the site theme.
Labels carrying data-tex are typeset by MathJax on the page; the plain text is the fallback.
"""
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent


def svg(width, height, body):
    return f'<svg viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg">{body}</svg>\n'


def text(x, y, s, cls='fig-text', anchor='start', extra=''):
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" text-anchor="{anchor}"{extra}>{escape(s)}</text>'


def tex(x, y, plain, latex, cls='fig-label', anchor='start'):
    return text(x, y, plain, cls, anchor, f' data-tex="{escape(latex)}"')


def line(p, q, cls='fig-link'):
    return f'<path d="M{p[0]:.1f},{p[1]:.1f} L{q[0]:.1f},{q[1]:.1f}" class="{cls}"/>'


def circuit():
    """A five-gate circuit whose output has eight terms: (x1+y1)(x2+y2)(x3+y3)."""
    W, H = 640, 390
    out = []
    xs = [(70 + 180 * i, 250) for i in range(3)]
    ys = [(150 + 180 * i, 250) for i in range(3)]
    plus = [(110 + 180 * i, 170) for i in range(3)]
    t1, t2 = (200, 100), (380, 42)
    for i in range(3):
        out += [line(xs[i], plus[i]), line(ys[i], plus[i])]
    out += [line(plus[0], t1), line(plus[1], t1), line(t1, t2), line(plus[2], t2)]
    for i in range(3):
        for (x, y), lab in ((xs[i], f'x{i + 1}'), (ys[i], f'y{i + 1}')):
            out.append(f'<rect x="{x - 20}" y="{y - 14}" width="40" height="28" rx="4" class="fig-box"/>')
            out.append(tex(x, y + 5, lab, f'{lab[0]}_{lab[1]}', 'fig-label', 'middle'))
    for (x, y), op, cls in [(p, '+', 'fig-box') for p in plus] + [(t1, '×', 'fig-box-claimed'), (t2, '×', 'fig-box-claimed')]:
        out.append(f'<circle cx="{x}" cy="{y}" r="18" class="{cls}"/>')
        out.append(text(x, y + 6, op, 'fig-label', 'middle', ' font-size="18"'))
    out.append(tex(320, 304, '(x1+y1)(x2+y2)(x3+y3)', r'(x_1+y_1)(x_2+y_2)(x_3+y_3)', 'fig-text', 'middle'))
    out.append(text(320, 328, '= x1x2x3 + x1x2y3 + … + y1y2y3', 'fig-muted', 'middle',
                    f' data-tex="{escape(r"=x_1x_2x_3+x_1x_2y_3+\dots+y_1y_2y_3")}"'))
    out.append(text(320, 356, '5 gates, 8 terms', 'fig-label', 'middle'))
    out.append(text(320, 378, 'with n pairs: 2n − 1 gates, 2ⁿ terms', 'fig-muted', 'middle',
                    f' data-tex="{escape(r"\text{with } n \text{ pairs: } 2n-1 \text{ gates, } 2^n \text{ terms}")}"'))
    return svg(W, H, ''.join(out))


def boxed(x, y, w, h, lines, cls='fig-box', head=None):
    """A box with an optional bold first line and centred text lines (plain, or (plain, tex))."""
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" class="{cls}"/>']
    ty = y + 22
    if head:
        out.append(text(x + w / 2, ty, head, 'fig-label', 'middle'))
        ty += 20
    for ln in lines:
        if isinstance(ln, tuple):
            out.append(tex(x + w / 2, ty, ln[0], ln[1], 'fig-text', 'middle'))
        else:
            out.append(text(x + w / 2, ty, ln, 'fig-text', 'middle'))
        ty += 18
    return ''.join(out)


def arrow(p, q, cls='fig-link'):
    """A straight arrow from p to q with a small open head."""
    import math
    dx, dy = q[0] - p[0], q[1] - p[1]
    a = math.atan2(dy, dx)
    h1 = (q[0] - 8 * math.cos(a - 0.45), q[1] - 8 * math.sin(a - 0.45))
    h2 = (q[0] - 8 * math.cos(a + 0.45), q[1] - 8 * math.sin(a + 0.45))
    return (line(p, q, cls) + f'<path d="M{h1[0]:.1f},{h1[1]:.1f} L{q[0]:.1f},{q[1]:.1f} L{h2[0]:.1f},{h2[1]:.1f}" class="{cls}"/>')


def strategy():
    """The plan both proofs share: circuit -> low-rank pieces -> prices -> two branches -> permanent."""
    W, H = 680, 560
    out = []
    out.append(boxed(170, 10, 340, 62, ['its output is a sum of pieces, each of low rank', 'across one balanced cut of the variables'], head='Step 1: assume a small circuit'))
    out.append(arrow((340, 72), (340, 96)))
    out.append(boxed(170, 98, 340, 62, ['Strassen’s asymptotic spectrum makes every', 'shared index a wire with a length'], head='Step 2: price the tensors'))
    out.append(arrow((340, 160), (340, 184)))
    out.append(boxed(170, 186, 340, 44, [], head='Which geometries can prices have?'))
    out.append(arrow((290, 230), (180, 262)))
    out.append(arrow((390, 230), (500, 262)))
    out.append(boxed(20, 264, 310, 190, ['Euclidean shapes are prices.', 'Test polynomial: a network of wires', 'on the complete graph.', 'Moving two hubs makes every low-rank', 'piece cheaper than the network,', 'unless the circuit is large:'], 'fig-box-claimed', head='Flat case'))
    out.append(tex(175, 440, 'log L ≥ ℓ k^(3/2) / 16', r'\log L\ge \ell k^{3/2}/16', 'fig-label', 'middle'))
    out.append(boxed(350, 264, 310, 190, ['Prices fall short of Euclidean.', 'The geometry compresses computations:', 'counts of runs can be cut into pieces.', 'A small circuit would give a program', 'that speeds itself up; a diagonal', 'program then has value'], 'fig-box-open', head='Contracting case'))
    out.append(tex(505, 440, 'V = 1 + V', r'V=1+V', 'fig-label', 'middle'))
    out.append(arrow((175, 454), (290, 486)))
    out.append(arrow((505, 454), (390, 486)))
    out.append(boxed(140, 488, 400, 62, [('the permanent and HC_m express both test polynomials', r'\text{the permanent and }\mathrm{HC}_m\text{ express both test polynomials}'), 'by substitution (Valiant 1979)'], head='Step 4: transfer the bound'))
    return svg(W, H, ''.join(out))


def hubs():
    """The flat case in a picture: moving the hubs of a balanced cut shortens the wires to them."""
    import math
    W, H = 680, 330
    out = []
    S = [110, 145, 180, 215, 250]
    T = [-70, -35, 0, 35, 70]
    R = 105

    def panel(cx, shift, title, note):
        cy = 150
        pt = lambda a: (cx + R * math.cos(math.radians(a)), cy - R * math.sin(math.radians(a)))
        o1, o2 = (cx - shift, cy), (cx + shift, cy)
        res = []
        res.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" class="fig-ref"/>')
        for a in S:
            res.append(line(pt(a), o1, 'fig-line-1'))
        for a in T:
            res.append(line(pt(a), o2, 'fig-line-2'))
        if shift:
            res.append(f'<path d="M{o1[0]:.1f},{o1[1]:.1f} L{o2[0]:.1f},{o2[1]:.1f}" class="fig-link" style="stroke-width:5"/>')
            res.append(tex(cx, cy - 12, 'd · log L', r'd\cdot\log L', 'fig-label', 'middle'))
        for a in S:
            x, y = pt(a)
            res.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" class="fig-fill-1"/>')
        for a in T:
            x, y = pt(a)
            res.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" class="fig-hollow"/>')
        for o in (o1, o2) if shift else (o1,):
            res.append(f'<rect x="{o[0] - 6:.1f}" y="{o[1] - 6:.1f}" width="12" height="12" class="fig-node"/>')
        res.append(text(cx, 22, title, 'fig-label', 'middle'))
        res.append(text(cx, 290, note[0], 'fig-text', 'middle'))
        res.append(tex(cx, 308, note[1][0], note[1][1], 'fig-text', 'middle') if isinstance(note[1], tuple) else text(cx, 308, note[1], 'fig-text', 'middle'))
        return ''.join(res)

    out.append(panel(170, 0, 'Hubs at the centre', ('price of the wires to the hubs', '= price of the network itself')))
    out.append(panel(510, 42, 'Hubs moved apart', ('shorter wires to the hubs, but the', ('bridge between them costs d · log L', r'\text{bridge between them costs } d\cdot\log L'))))
    return svg(W, H, ''.join(out))


if __name__ == '__main__':
    (HERE / 'circuit.svg').write_text(circuit())
    (HERE / 'strategy.svg').write_text(strategy())
    (HERE / 'hubs.svg').write_text(hubs())
    print('wrote circuit.svg, strategy.svg, hubs.svg')
