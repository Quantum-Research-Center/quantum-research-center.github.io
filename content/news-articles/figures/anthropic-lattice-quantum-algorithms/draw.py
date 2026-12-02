"""Draw the figure for the Anthropic lattice article. Run: python3 draw.py (writes the .svg file beside it).

Marks use classes from news/editorial.css (.fig-*) so the inlined SVG follows the site theme.
Labels carrying data-tex are typeset by MathJax on the page; the plain text is the fallback.
"""
import math
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent

G1, G2 = (1.0, 0.2), (0.3, 1.0)          # a short, nearly orthogonal basis
H1 = (5 * G1[0] + 2 * G2[0], 5 * G1[1] + 2 * G2[1])   # a long, skewed basis of the same lattice:
H2 = (2 * G1[0] + 1 * G2[0], 2 * G1[1] + 1 * G2[1])   # the change of basis [[5, 2], [2, 1]] has determinant 1


def svg(width, height, body):
    return f'<svg viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg">{body}</svg>\n'


def text(x, y, s, cls='fig-text', anchor='start', extra=''):
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" text-anchor="{anchor}"{extra}>{escape(s)}</text>'


def tex(x, y, plain, latex, cls='fig-label', anchor='start'):
    return text(x, y, plain, cls, anchor, f' data-tex="{escape(latex)}"')


def arrow(x1, y1, x2, y2, cls, title, head=11):
    a = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2 - head * math.cos(a - 0.4), y2 - head * math.sin(a - 0.4))
    p2 = (x2 - head * math.cos(a + 0.4), y2 - head * math.sin(a + 0.4))
    return (f'<path d="M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f} M{p1[0]:.1f},{p1[1]:.1f} L{x2:.1f},{y2:.1f} '
            f'L{p2[0]:.1f},{p2[1]:.1f}" class="{cls}"><title>{escape(title)}</title></path>')


def lattice():
    """One lattice, two bases, and a target point near a lattice point."""
    W, H = 500, 330
    s, ox, oy = 50, 90, 290
    P = lambda u, v: (ox + s * u, oy - s * v)
    out = []
    for i in range(-6, 12):
        for j in range(-6, 12):
            u, v = i * G1[0] + j * G2[0], i * G1[1] + j * G2[1]
            x, y = P(u, v)
            if 16 <= x <= W - 16 and 16 <= y <= H - 16:
                out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" class="fig-fill-muted"/>')
    x0, y0 = P(0, 0)
    out.append(f'<circle cx="{x0:.1f}" cy="{y0:.1f}" r="5" class="fig-node"><title>Origin</title></circle>')
    out.append(arrow(x0, y0, *P(*H1), 'fig-line-2', 'Long basis vector c1 = 5 b1 + 2 b2'))
    out.append(arrow(x0, y0, *P(*H2), 'fig-line-2', 'Long basis vector c2 = 2 b1 + b2'))
    out.append(arrow(x0, y0, *P(*G1), 'fig-line-1', 'Short basis vector b1'))
    out.append(arrow(x0, y0, *P(*G2), 'fig-line-1', 'Short basis vector b2'))
    bx, by = P(*G1)
    out.append(tex(bx + 2, by + 22, 'b1', r'\mathbf b_1', 'fig-label'))
    bx, by = P(*G2)
    out.append(tex(bx - 26, by - 4, 'b2', r'\mathbf b_2', 'fig-label'))
    cx, cy = P(*H1)
    out.append(tex(cx + 10, cy + 4, 'c1', r'\mathbf c_1', 'fig-label'))
    cx, cy = P(*H2)
    out.append(tex(cx + 10, cy + 18, 'c2', r'\mathbf c_2', 'fig-label'))
    # a lattice point v and a target t = v + e with a small error e
    v = (3 * G1[0] + 3 * G2[0], 3 * G1[1] + 3 * G2[1])
    t = (v[0] - 0.25, v[1] + 0.38)
    vx, vy = P(*v)
    tx, ty = P(*t)
    out.append(f'<path d="M{tx:.1f},{ty:.1f} L{vx:.1f},{vy:.1f}" class="fig-measure"/>')
    out.append(f'<circle cx="{vx:.1f}" cy="{vy:.1f}" r="5.5" class="fig-fill-1"><title>Closest lattice point v</title></circle>')
    out.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="6" class="fig-hollow"><title>Target t = v + e</title></circle>')
    out.append(tex(tx - 10, ty + 2, 't', r'\mathbf t', 'fig-label', 'end'))
    out.append(tex(vx + 10, vy + 6, 'v', r'\mathbf v', 'fig-label'))
    out.append(tex((tx + vx) / 2 + 8, (ty + vy) / 2 - 4, 'e', r'\mathbf e', 'fig-label'))
    return svg(W, H, ''.join(out))


if __name__ == '__main__':
    for name, draw in {'lattice.svg': lattice}.items():
        (HERE / name).write_text(draw())
        print('wrote', name)
