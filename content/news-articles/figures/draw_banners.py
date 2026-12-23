"""Draw the article banners. Run: python3 draw_banners.py (writes <slug>/banner.svg beside it).

Banners are original, text-free illustrations of each story's subject, 1200x400.
Marks use the .fig-* classes from news/editorial.css, so the inlined SVG follows the
site theme; no ids, scripts or event handlers (the build rejects them).
"""
import json
import math
import re
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
W, H = 1200, 400


def svg(body, fit='slice'):
    return (f'<svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid {fit}" xmlns="http://www.w3.org/2000/svg">'
            f'<rect width="{W}" height="{H}" class="fig-bg"/>{body}</svg>\n')


def line(x1, y1, x2, y2, cls='fig-link'):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" class="{cls}"/>'


def circle(x, y, r, cls):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" class="{cls}"/>'


def rect(x, y, w, h, cls, rx=0):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" class="{cls}"/>'


def path(points, cls, close=False):
    d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in points) + (' Z' if close else '')
    return f'<path d="{d}" class="{cls}"/>'


def grid(x0, y0, x1, y1, step, cls='fig-grid'):
    out = [line(x, y0, x, y1, cls) for x in range(int(x0), int(x1) + 1, step)]
    out += [line(x0, y, x1, y, cls) for y in range(int(y0), int(y1) + 1, step)]
    return ''.join(out)


def arrow(x1, y1, x2, y2, cls='fig-link', head=12):
    a = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2 - head * math.cos(a - 0.45), y2 - head * math.sin(a - 0.45))
    p2 = (x2 - head * math.cos(a + 0.45), y2 - head * math.sin(a + 0.45))
    return line(x1, y1, x2, y2, cls) + path([p1, (x2, y2), p2], cls)


# ---------------------------------------------------------------- banners

def cat_qubits():
    """Two coherent-state lobes with interference fringes, beside a field of qubits."""
    out = [grid(0, 0, W, H, 40)]
    cx, cy = 300, 200
    for dx in (-130, 130):
        for r, cls in ((96, 'fig-wash-1'), (64, 'fig-wash-1'), (34, 'fig-fill-1')):
            out.append(circle(cx + dx, cy, r, cls))
    for k in range(-5, 6):
        x = cx + k * 11
        h = 70 * math.cos(k * math.pi / 5.5) ** 2 + 18
        out.append(line(x, cy - h, x, cy + h, 'fig-line-2' if k % 2 == 0 else 'fig-grid'))
    rnd = random.Random(2048)
    for i in range(26):
        for j in range(11):
            x, y = 640 + i * 21, 60 + j * 28
            cls = 'fig-fill-1' if rnd.random() < 0.82 else 'fig-fill-muted'
            out.append(circle(x + (j % 2) * 10, y, 5, cls))
    return svg(''.join(out))


def qubit_count():
    """Two chips: a large noisy array and a small reliable one, with error bars beneath."""
    out = [grid(0, 0, W, H, 40)]
    rnd = random.Random(7)
    out.append(rect(80, 50, 560, 300, 'fig-box', 10))
    for i in range(16):
        for j in range(8):
            bad = rnd.random() < 0.35
            out.append(circle(115 + i * 33, 85 + j * 33, 8, 'fig-hollow' if bad else 'fig-fill-muted'))
    out.append(rect(760, 110, 210, 180, 'fig-box-claimed', 10))
    for i in range(4):
        for j in range(3):
            out.append(circle(800 + i * 44, 150 + j * 50, 11, 'fig-fill-1'))
    for k, h in enumerate((150, 120, 95, 60, 38, 22)):
        out.append(rect(1010 + k * 26, 330 - h, 16, h, 'fig-fill-2' if k < 3 else 'fig-fill-1'))
    out.append(line(1000, 330, 1170, 330, 'fig-axis'))
    return svg(''.join(out))


def qec_platform():
    """A square-lattice processor and a GPU rack joined by a fast feedback loop."""
    out = [grid(0, 0, W, H, 40)]
    x0, y0, s = 110, 80, 40
    for i in range(7):
        for j in range(7):
            x, y = x0 + i * s, y0 + j * s
            if i < 6: out.append(line(x, y, x + s, y, 'fig-link'))
            if j < 6: out.append(line(x, y, x, y + s, 'fig-link'))
    for i in range(7):
        for j in range(7):
            out.append(circle(x0 + i * s, y0 + j * s, 9, 'fig-fill-1' if (i + j) % 2 else 'fig-node'))
    out.append(rect(860, 70, 240, 260, 'fig-box', 8))
    for k in range(6):
        y = 92 + k * 39
        out.append(rect(882, y, 196, 28, 'fig-wash-2', 4))
        for m in range(8):
            out.append(rect(894 + m * 22, y + 8, 14, 12, 'fig-fill-2', 2))
    # feedback loop: measurements out (top), corrections back (bottom)
    out.append(path([(400, 140), (520, 90), (720, 90), (850, 140)], 'fig-line-1'))
    out.append(arrow(820, 125, 852, 140, 'fig-line-1', 16))
    out.append(path([(850, 260), (720, 310), (520, 310), (400, 260)], 'fig-line-2'))
    out.append(arrow(430, 275, 398, 260, 'fig-line-2', 16))
    for x in range(470, 790, 60):
        out.append(circle(x, 90, 5, 'fig-fill-1'))
        out.append(circle(x + 30, 310, 5, 'fig-fill-2'))
    return svg(''.join(out))


def india_mission():
    """Four connected hubs: computing, communication, sensing and materials."""
    out = [grid(0, 0, W, H, 40)]
    hubs = [(210, 200), (480, 110), (720, 290), (990, 200)]
    for a in range(4):
        for b in range(a + 1, 4):
            out.append(line(*hubs[a], *hubs[b], 'fig-grid'))
    for x, y in hubs:
        out.append(circle(x, y, 92, 'fig-wash-1'))
    x, y = hubs[0]  # computing: a small qubit lattice
    for i in range(4):
        for j in range(4):
            out.append(circle(x - 45 + i * 30, y - 45 + j * 30, 7, 'fig-fill-1'))
    x, y = hubs[1]  # communication: a fibre carrying a wave
    out.append(line(x - 70, y, x + 70, y, 'fig-axis'))
    out.append(path([(x - 70 + t, y - 26 * math.sin(t / 9)) for t in range(0, 141, 3)], 'fig-line-2'))
    x, y = hubs[2]  # sensing: concentric field rings around a probe
    for r in (18, 36, 54, 72):
        out.append(circle(x, y, r, 'fig-measure'))
    out.append(circle(x, y, 8, 'fig-fill-2'))
    x, y = hubs[3]  # materials: a hexagonal crystal
    for i in range(-1, 2):
        for j in range(-1, 2):
            cx, cy = x + i * 46 + (j % 2) * 23, y + j * 40
            hexa = [(cx + 24 * math.cos(math.pi / 3 * k + math.pi / 6), cy + 24 * math.sin(math.pi / 3 * k + math.pi / 6)) for k in range(6)]
            out.append(path(hexa, 'fig-link', True))
            out.append(circle(cx, cy, 4, 'fig-fill-1'))
    return svg(''.join(out))


def intel_classiq():
    """A software stack descending onto a spin-qubit chip."""
    out = [grid(0, 0, W, H, 40)]
    for k, w in enumerate((560, 470, 380)):
        x, y = 600 - w / 2, 30 + k * 52
        out.append(rect(x, y, w, 40, 'fig-wash-1', 6))
        out.append(rect(x, y, w, 40, 'fig-box-claimed' if k == 0 else 'fig-box', 6))
        rnd = random.Random(k)
        cx = x + 18
        while cx < x + w - 40:
            seg = rnd.choice((22, 34, 48))
            out.append(rect(cx, y + 15, seg, 10, 'fig-fill-1' if k == 0 else 'fig-fill-muted', 3))
            cx += seg + 12
    out.append(arrow(600, 190, 600, 226, 'fig-line-1', 14))
    out.append(rect(330, 232, 540, 140, 'fig-box', 10))
    for m in range(13):
        x = 360 + m * 40
        out.append(line(x, 232, x, 218, 'fig-axis'))
        out.append(line(x, 372, x, 386, 'fig-axis'))
    for row in range(2):
        y = 276 + row * 52
        out.append(line(370, y, 830, y, 'fig-grid'))
        for m in range(12):
            out.append(circle(390 + m * 38, y, 10, 'fig-fill-1' if (m + row) % 3 else 'fig-fill-2'))
    return svg(''.join(out))


def mbqc():
    """A cluster state measured column by column; outcomes feed forward."""
    out = [grid(0, 0, W, H, 40)]
    cols, rows, x0, y0, s = 13, 5, 120, 80, 80
    for i in range(cols):
        for j in range(rows):
            x, y = x0 + i * s, y0 + j * s
            if i < cols - 1: out.append(line(x, y, x + s, y, 'fig-grid' if i < 5 else 'fig-link'))
            if j < rows - 1: out.append(line(x, y, x, y + s, 'fig-grid' if i < 5 else 'fig-link'))
    for i in range(cols):
        for j in range(rows):
            x, y = x0 + i * s, y0 + j * s
            if i < 5:
                out.append(circle(x, y, 10, 'fig-fill-muted'))
            elif i == 5:
                out.append(circle(x, y, 12, 'fig-fill-2'))
                out.append(line(x - 10, y + 10, x + 10, y - 10, 'fig-cross'))
            else:
                out.append(circle(x, y, 10, 'fig-node'))
    out.append(path([(x0 + 5 * s, 30), (x0 + 6.5 * s, 30)], 'fig-line-2'))
    out.append(arrow(x0 + 6.3 * s, 30, x0 + 7 * s, 30, 'fig-line-2', 12))
    return svg(''.join(out))


def new_york():
    """A central research hub linked to regional hubs, over a faint street grid."""
    out = [grid(0, 0, W, H, 40)]
    hub = (600, 210)
    regions = [(200, 120), (330, 300), (470, 90), (760, 320), (900, 110), (1030, 260)]
    rnd = random.Random(23)
    for x, y in regions:
        out.append(line(*hub, x, y, 'fig-link'))
        for _ in range(5):
            a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(28, 56)
            out.append(line(x, y, x + r * math.cos(a), y + r * math.sin(a), 'fig-grid'))
            out.append(circle(x + r * math.cos(a), y + r * math.sin(a), 4, 'fig-fill-muted'))
        out.append(circle(x, y, 22, 'fig-wash-2'))
        out.append(circle(x, y, 10, 'fig-fill-2'))
    for r, cls in ((88, 'fig-wash-1'), (56, 'fig-wash-1'), (30, 'fig-fill-1')):
        out.append(circle(*hub, r, cls))
    return svg(''.join(out))


def eth():
    """Exponential curves that only change their base, and one that bends away."""
    out = [grid(0, 0, W, H, 40)]
    x0, y0, x1, y1 = 80, 360, 1140, 40
    out.append(path([(x0, y1), (x0, y0), (x1, y0)], 'fig-axis'))
    def curve(f, cls):
        pts = []
        for k in range(0, 401):
            t = k / 400
            v = f(t)
            pts.append((x0 + t * (x1 - x0), y0 - min(v, 1.0) * (y0 - y1)))
            if v >= 1.0: break
        return path(pts, cls)
    # c^n family: same shape, the base only moves where each curve leaves the panel
    for exit_t in (0.28, 0.4, 0.52, 0.64):
        a = 6.0 / exit_t
        out.append(curve(lambda t, a=a: (math.exp(a * t) - 1) / (math.exp(6.0) - 1), 'fig-ref'))
    out.append(curve(lambda t: (math.exp(6.0 / 0.76 * t) - 1) / (math.exp(6.0) - 1), 'fig-line-1'))
    # subexponential: exponent grows like n / sqrt(log n), so the curve keeps bending away
    out.append(curve(lambda t: (math.exp(5.2 * t / math.sqrt(0.35 + t)) - 1) / (math.exp(6.0) - 1) * 0.9, 'fig-line-2'))
    return svg(''.join(out))


def yang_mills():
    """A gauge lattice with link variables, one highlighted plaquette and a flux tube."""
    out = []
    x0, y0, s = 60, 40, 80
    for i in range(15):
        for j in range(5):
            x, y = x0 + i * s, y0 + j * s
            if i < 14: out.append(arrow(x + 12, y, x + s - 12, y, 'fig-link', 8))
            if j < 4: out.append(arrow(x, y + 12, x, y + s - 12, 'fig-link', 8))
    for a, b in ((2, 1), (3, 1), (3, 2), (2, 2)):
        out.append(rect(x0 + a * s + 4, y0 + b * s + 4, s - 8, s - 8, 'fig-wash-1', 4))
    out.append(rect(x0 + 3 * s + 4, y0 + 1 * s + 4, s - 8, s - 8, 'fig-wash-1', 4))
    for (a, b, c, d) in ((3, 1, 4, 1), (4, 1, 4, 2), (4, 2, 3, 2), (3, 2, 3, 1)):
        out.append(arrow(x0 + a * s, y0 + b * s, x0 + c * s, y0 + d * s, 'fig-line-1', 14))
    qa, qb = (x0 + 8 * s, y0 + 2 * s), (x0 + 12 * s, y0 + 2 * s)
    out.append(rect(qa[0], qa[1] - 26, qb[0] - qa[0], 52, 'fig-wash-2', 26))
    for k in range(-1, 2):
        out.append(line(qa[0] + 20, qa[1] + 11 * k, qb[0] - 20, qb[1] + 11 * k, 'fig-line-2'))
    for i in range(15):
        for j in range(5):
            out.append(circle(x0 + i * s, y0 + j * s, 5, 'fig-node'))
    for x, y in (qa, qb):
        out.append(circle(x, y, 16, 'fig-fill-2'))
    return svg(''.join(out))


def pentagon():
    """An evaluation staircase: many entrants, fewer at each stage, a few at the top."""
    out = [grid(0, 0, W, H, 40)]
    steps = [(80, 330, 340), (420, 250, 320), (740, 170, 380)]
    for x, y, w in steps:
        out.append(rect(x, y, w, H - y, 'fig-box', 0))
    rnd = random.Random(350)
    for k in range(20):
        out.append(circle(110 + (k % 10) * 30, 300 - (k // 10) * 26, 9, 'fig-fill-muted'))
    for k in range(10):
        out.append(circle(450 + (k % 5) * 50, 222 - (k // 5) * 26, 9, 'fig-node'))
    for k in range(6):
        out.append(circle(790 + k * 52, 142, 11, 'fig-fill-1'))
    out.append(arrow(330, 290, 440, 230, 'fig-line-2', 14))
    out.append(arrow(680, 210, 780, 150, 'fig-line-2', 14))
    return svg(''.join(out))


def color_code():
    """Triangular colour codes at distances 3, 5 and 7, built from three-coloured faces."""
    out = [grid(0, 0, W, H, 40)]
    def triangle(cx, base, d, size):
        rows = d
        h = size * math.sqrt(3) / 2
        cls = ['fig-wash-1', 'fig-wash-2', 'fig-fill-muted-soft']
        for r in range(rows):
            for c in range(r + 1):
                x = cx + (c - r / 2) * size
                y = base - (rows - 1 - r) * h
                up = [(x, y - h * 0.62), (x - size / 2, y + h * 0.38), (x + size / 2, y + h * 0.38)]
                out.append(path(up, cls[(r + 2 * c) % 3], True))
                out.append(path(up, 'fig-link', True))
                out.append(circle(x, y - h * 0.62, 4, 'fig-fill-1'))
        return h
    triangle(200, 300, 3, 70)
    triangle(520, 320, 5, 56)
    triangle(930, 340, 7, 46)
    return svg(''.join(out))


def quantum_safe():
    """A two-dimensional lattice with a skewed basis, a hidden closest point, and a padlock."""
    out = []
    a, b = (70, -16), (24, -56)
    for i in range(-12, 22):
        for j in range(-8, 14):
            x, y = 40 + i * a[0] + j * b[0], 380 + i * a[1] + j * b[1]
            if -10 < x < W + 10 and -10 < y < H + 10:
                out.append(circle(x, y, 5, 'fig-fill-muted'))
    ox, oy = 40 + 4 * a[0] + 2 * b[0], 380 + 4 * a[1] + 2 * b[1]
    out.append(arrow(ox, oy, ox + 2 * a[0], oy + 2 * a[1], 'fig-line-1', 14))
    out.append(arrow(ox, oy, ox + 2 * b[0], oy + 2 * b[1], 'fig-line-1', 14))
    out.append(circle(ox, oy, 8, 'fig-fill-1'))
    tx, ty = ox + 4.4 * a[0] + 1.45 * b[0], oy + 4.4 * a[1] + 1.45 * b[1]
    out.append(circle(tx, ty, 46, 'fig-measure'))
    out.append(circle(tx, ty, 9, 'fig-fill-2'))
    lx, ly = 900, 90
    out.append(rect(lx - 30, ly - 20, 240, 270, 'fig-bg', 12))
    out.append(f'<path d="M{lx+30},{ly+80} V{ly+40} A60,60 0 0 1 {lx+150},{ly+40} V{ly+80}" class="fig-line-1"/>')
    out.append(rect(lx, ly + 80, 180, 140, 'fig-box-claimed', 14))
    out.append(circle(lx + 90, ly + 140, 14, 'fig-fill-1'))
    out.append(rect(lx + 84, ly + 146, 12, 40, 'fig-fill-1', 3))
    return svg(''.join(out))


def aaronson_ambainis():
    """A cube of inputs with one influential direction, and the classical query tree it allows."""
    out = [grid(0, 0, W, H, 40)]
    # four-dimensional cube drawn as two offset three-dimensional cubes
    base = [(0, 0), (150, 0), (0, 150), (150, 150)]
    def cube(ox, oy):
        front = [(ox + x, oy + y) for x, y in base]
        back = [(x + 60, y - 45) for x, y in front]
        return front + back
    a, b = cube(90, 150), cube(330, 190)
    edges = [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)]
    for (i, j) in edges:
        out.append(line(*a[i], *a[j], 'fig-link'))
        out.append(line(*b[i], *b[j], 'fig-link'))
    for k in range(8):  # the influential coordinate: edges joining the two cubes
        out.append(line(*a[k], *b[k], 'fig-line-1'))
    rnd = random.Random(2008)
    for p in a + b:
        out.append(circle(*p, 9, 'fig-fill-1' if rnd.random() < .5 else 'fig-node'))
    out.append(arrow(700, 220, 780, 220, 'fig-line-2', 14))
    # classical decision tree: query the influential bit, fix it, repeat
    def tree(x, y, depth, spread):
        if depth == 0:
            out.append(rect(x - 9, y - 9, 18, 18, 'fig-fill-muted', 3))
            return
        for sgn in (-1, 1):
            nx, ny = x + sgn * spread, y + 80
            out.append(line(x, y, nx, ny, 'fig-link'))
            tree(nx, ny, depth - 1, spread / 2)
        out.append(circle(x, y, 13, 'fig-fill-2' if depth == 3 else 'fig-fill-1'))
    tree(980, 70, 3, 112)
    return svg(''.join(out))


def mip_re():
    """A verifier questioning two entangled provers, and a chain of ever smaller games feeding back on itself."""
    out = [grid(0, 0, W, H, 40)]
    out.append(rect(40, 40, 460, 320, 'fig-wash-1', 18))
    pa, pb, v = (130, 110), (130, 290), (390, 200)
    # entanglement between the provers: a wave joining them, no line to the verifier
    wave = [(pa[0] - 30 + 14 * math.sin(k / 3), pa[1] + 24 + k * (pb[1] - pa[1] - 48) / 24) for k in range(25)]
    out.append(path(wave, 'fig-line-2'))
    for p in (pa, pb):
        out.append(arrow(v[0] - 46, v[1] + (p[1] - v[1]) * .25 - 8, p[0] + 34, p[1] - 8, 'fig-link', 12))
        out.append(arrow(p[0] + 34, p[1] + 8, v[0] - 46, v[1] + (p[1] - v[1]) * .25 + 8, 'fig-line-1', 12))
        out.append(circle(*p, 26, 'fig-fill-1'))
    out.append(rect(v[0] - 40, v[1] - 40, 80, 80, 'fig-box', 8))
    # compression: each game simulated by an exponentially smaller one
    x, size, boxes = 560, 210, []
    while size > 14:
        boxes.append((x, 200, size))
        x += size + 40
        size *= .55
    for i, (bx, by, s) in enumerate(boxes):
        out.append(rect(bx, by - s / 2, s, s, 'fig-wash-2' if i else 'fig-box', 6))
        out.append(grid(bx + s / 4, by - s / 4, bx + 3 * s / 4, by + s / 4, max(4, int(s / 6)), 'fig-grid'))
        if i + 1 < len(boxes):
            nx = boxes[i + 1][0]
            out.append(arrow(bx + s + 6, by, nx - 8, by, 'fig-line-1', 10))
    # self-reference: the smallest game hands back to the first
    lx, _, ls = boxes[-1]
    fx = boxes[0][0] + boxes[0][2] / 2
    out.append(path([(lx + ls / 2, 200 + ls / 2 + 6), (lx + ls / 2, 345), (fx, 345)], 'fig-line-2'))
    out.append(arrow(fx, 345, fx, 200 + boxes[0][2] / 2 + 6, 'fig-line-2', 12))
    return svg(''.join(out))


def verified_programs():
    """Quantum circuit wires with gates on the left, feeding a proof tree whose root is checked."""
    out = [grid(0, 0, W, H, 40)]
    out.append(rect(40, 60, 560, 280, 'fig-wash-1', 18))
    rnd = random.Random(2611)
    ys = [100 + 50 * k for k in range(5)]
    for y in ys:
        out.append(line(70, y, 570, y, 'fig-link'))
    for x in range(110, 560, 62):
        a = rnd.randrange(5)
        if rnd.random() < .45 and a < 4:  # two-qubit gate: control dot and target box
            b = a + 1 + rnd.randrange(4 - a)
            out.append(line(x, ys[a], x, ys[b], 'fig-line-1'))
            out.append(circle(x, ys[a], 6, 'fig-fill-1'))
            out.append(rect(x - 13, ys[b] - 13, 26, 26, 'fig-box', 4))
        else:
            out.append(rect(x - 14, ys[a] - 14, 28, 28, 'fig-fill-2' if rnd.random() < .3 else 'fig-box', 4))
    out.append(arrow(615, 200, 690, 200, 'fig-line-2', 14))
    # proof tree: leaves at the bottom, root at the top right
    leaves = [(740 + 60 * k, 320) for k in range(8)]
    level = leaves
    for p in leaves:
        out.append(rect(p[0] - 10, p[1] - 10, 20, 20, 'fig-fill-muted', 3))
    while len(level) > 1:
        nxt = []
        for k in range(0, len(level), 2):
            (x1, y1), (x2, y2) = level[k], level[k + 1]
            px, py = (x1 + x2) / 2, y1 - 70
            out.append(line(x1, y1 - 10, px, py + 10, 'fig-link'))
            out.append(line(x2, y2 - 10, px, py + 10, 'fig-link'))
            nxt.append((px, py))
        for q in nxt:
            out.append(circle(*q, 11 if len(nxt) > 1 else 22, 'fig-node' if len(nxt) > 1 else 'fig-fill-1'))
        level = nxt
    rx, ry = level[0]
    out.append(path([(rx - 10, ry), (rx - 3, ry + 8), (rx + 11, ry - 9)], 'fig-line-2'))
    return svg(''.join(out))


def nighthawk_link():
    """Two large square-lattice chips joined by a row of couplers, beside a smaller chip."""
    out = [grid(0, 0, W, H, 40)]
    def chip(x0, y0, nx, ny, s, cls_a, cls_b):
        parts = [rect(x0 - 22, y0 - 22, (nx - 1) * s + 44, (ny - 1) * s + 44, 'fig-box', 10)]
        for i in range(nx):
            for j in range(ny):
                x, y = x0 + i * s, y0 + j * s
                if i < nx - 1: parts.append(line(x, y, x + s, y, 'fig-link'))
                if j < ny - 1: parts.append(line(x, y, x, y + s, 'fig-link'))
        for i in range(nx):
            for j in range(ny):
                parts.append(circle(x0 + i * s, y0 + j * s, 6, cls_a if (i + j) % 2 else cls_b))
        return parts
    out += chip(70, 130, 5, 5, 34, 'fig-fill-muted', 'fig-node')
    out += chip(330, 70, 9, 9, 33, 'fig-fill-1', 'fig-node')
    out += chip(800, 70, 9, 9, 33, 'fig-fill-1', 'fig-node')
    out.append(rect(640, 60, 140, 285, 'fig-wash-2', 6))
    for k in range(10):
        y = 82 + k * 27
        out.append(path([(612, y), (650, y), (672, y - 8), (748, y - 8), (770, y), (808, y)], 'fig-line-2'))
    return svg(''.join(out))


def control_software():
    """A noisy drive signal passing through a control layer and leaving as shaped pulses on a row of qubits."""
    out = [grid(0, 0, W, H, 40)]
    rnd = random.Random(290)
    pts = [(60 + k * 6, 200 + 60 * math.sin(k / 6) + rnd.uniform(-22, 22)) for k in range(55)]
    out.append(path(pts, 'fig-line-2'))
    out.append(arrow(400, 200, 450, 200, 'fig-line-1', 14))
    out.append(rect(460, 90, 230, 220, 'fig-wash-1', 10))
    out.append(rect(460, 90, 230, 220, 'fig-box-claimed', 10))
    for k in range(5):
        y = 120 + k * 38
        out.append(line(485, y, 665, y, 'fig-grid'))
        out.append(rect(485 + (k * 37) % 120, y - 7, 46, 14, 'fig-fill-1', 3))
    out.append(arrow(700, 200, 750, 200, 'fig-line-1', 14))
    for j in range(3):
        y0 = 120 + j * 80
        env = [(770 + k * 4, y0 - 36 * math.exp(-((k - 30) / 11) ** 2) * (1 if j != 1 else math.cos((k - 30) / 4))) for k in range(61)]
        out.append(path(env, 'fig-line-1'))
        out.append(line(770, y0, 1014, y0, 'fig-axis'))
        out.append(circle(1060, y0, 13, 'fig-fill-1' if j != 1 else 'fig-fill-2'))
        out.append(line(1014, y0, 1047, y0, 'fig-link'))
    out.append(path([(1060, 120), (1060, 280)], 'fig-link'))
    return svg(''.join(out))


def qpu_scheduler():
    """A job queue feeding one scheduler, which dispatches to racks of classical nodes and to a square-lattice quantum chip."""
    out = [grid(0, 0, W, H, 40)]
    for k in range(6):
        y = 70 + k * 46
        w = 70 + (k * 53) % 110
        out.append(rect(60, y, w, 26, 'fig-fill-1' if k % 3 else 'fig-fill-2', 4))
        out.append(arrow(60 + w + 10, y + 13, 300, 200, 'fig-link', 10))
    out.append(rect(310, 130, 150, 140, 'fig-wash-1', 10))
    out.append(rect(310, 130, 150, 140, 'fig-box-claimed', 10))
    for k in range(4):
        out.append(line(330, 160 + k * 27, 440, 160 + k * 27, 'fig-grid'))
    for k, ty in enumerate((90, 200, 310)):
        out.append(arrow(470, 200, 600, ty, 'fig-line-1', 14))
    for r in range(2):
        x0 = 620 + r * 120
        out.append(rect(x0, 40, 96, 120, 'fig-box', 6))
        for k in range(5):
            out.append(rect(x0 + 10, 52 + k * 21, 76, 13, 'fig-fill-muted', 2))
    out.append(rect(620, 250, 216, 110, 'fig-box', 6))
    for k in range(4):
        out.append(rect(632 + k * 50, 268, 40, 74, 'fig-wash-2', 4))
    x0, y0, s = 930, 120, 34
    out.append(rect(x0 - 24, y0 - 24, 4 * s + 48, 4 * s + 48, 'fig-box', 10))
    for i in range(5):
        for j in range(5):
            x, y = x0 + i * s, y0 + j * s
            if i < 4: out.append(line(x, y, x + s, y, 'fig-link'))
            if j < 4: out.append(line(x, y, x, y + s, 'fig-link'))
    for i in range(5):
        for j in range(5):
            out.append(circle(x0 + i * s, y0 + j * s, 6, 'fig-fill-1' if (i + j) % 2 else 'fig-node'))
    out.append(arrow(840, 200, 896, 200, 'fig-line-2', 12))
    out.append(arrow(840, 100, 896, 160, 'fig-line-2', 12))
    return svg(''.join(out))


def contextuality():
    """A 3x3 magic-square table of +1/-1 cells with row and column checks, beside a grid of qubits joined in one GHZ chain."""
    out = [grid(0, 0, W, H, 40)]
    x0, y0, s = 140, 80, 80
    out.append(rect(x0 - 30, y0 - 30, 3 * s + 60, 3 * s + 60, 'fig-wash-1', 10))
    vals = [[1, 1, 1], [1, -1, -1], [-1, 1, -1]]
    for i in range(3):
        for j in range(3):
            cx, cy = x0 + j * s + s / 2 - 10, y0 + i * s + s / 2 - 10
            out.append(rect(cx - 26, cy - 26, 52, 52, 'fig-box', 6))
            out.append(circle(cx, cy, 15, 'fig-fill-1' if vals[i][j] > 0 else 'fig-fill-2'))
    for i in range(3):
        y = y0 + i * s + s / 2 - 10
        out.append(arrow(x0 + 3 * s + 20, y, x0 + 3 * s + 60, y, 'fig-line-1', 10))
        x = x0 + i * s + s / 2 - 10
        out.append(arrow(x, y0 + 3 * s + 10, x, y0 + 3 * s + 50, 'fig-line-2', 10))
    gx, gy, g = 640, 70, 52
    out.append(rect(gx - 34, gy - 34, 9 * g + 68, 5 * g + 68, 'fig-wash-2', 10))
    order = []
    for r in range(6):
        cols = range(10) if r % 2 == 0 else range(9, -1, -1)
        order += [(c, r) for c in cols]
    order = order[:47]
    for (c1, r1), (c2, r2) in zip(order, order[1:]):
        out.append(line(gx + c1 * g, gy + r1 * g, gx + c2 * g, gy + r2 * g, 'fig-line-1'))
    on = set(order)
    for r in range(6):
        for c in range(10):
            x, y = gx + c * g, gy + r * g
            if x > W - 20: continue
            out.append(circle(x, y, 9, 'fig-fill-1' if (c, r) in on else 'fig-node'))
    out.append(circle(gx, gy, 16, 'fig-box-claimed'))
    return svg(''.join(out))


def femoco():
    """A cage-shaped metal-sulfur cluster of atoms joined by bonds, beside rows of computer cabinets, a few of them active."""
    out = [grid(0, 0, W, H, 40)]
    cx, cy = 310, 200
    out.append(circle(cx, cy, 165, 'fig-wash-1'))
    # two cubane halves sharing a centre: vertices left to right along the axis
    metal = [(-150, 0), (-85, -70), (-85, 70), (-78, 4), (78, -4), (85, -70), (85, 70), (150, 0)]
    sulfur = [(-128, -62), (-128, 62), (-104, -2), (128, -62), (128, 62), (104, 2), (0, -104), (0, 104), (0, -46)]
    bonds = [(0, 0), (0, 1), (0, 2), (1, 0), (2, 1), (1, 2), (3, 2), (3, 0), (2, 2),
             (7, 3), (7, 4), (7, 5), (5, 3), (6, 4), (5, 5), (4, 5), (4, 3), (6, 5),
             (1, 6), (5, 6), (2, 7), (6, 7), (3, 8), (4, 8)]
    for m, q in bonds:
        (x1, y1), (x2, y2) = metal[m], sulfur[q]
        out.append(line(cx + x1, cy + y1, cx + x2, cy + y2, 'fig-line-1'))
    for m in range(1, 7):
        x1, y1 = metal[m]
        out.append(line(cx + x1, cy + y1, cx, cy + 12, 'fig-link'))
    for x, y in sulfur:
        out.append(circle(cx + x, cy + y, 11, 'fig-fill-2'))
    for i, (x, y) in enumerate(metal):
        out.append(circle(cx + x, cy + y, 17 if i < 7 else 21, 'fig-fill-1'))
    out.append(circle(cx, cy + 12, 10, 'fig-box-claimed'))
    x0, y0 = 620, 60
    for r in range(4):
        for c in range(16):
            x, y = x0 + c * 34, y0 + r * 74
            on = r == 1 and 4 <= c < 8
            out.append(rect(x, y, 26, 58, 'fig-box', 4))
            for k in range(4):
                out.append(rect(x + 5, y + 8 + k * 12, 16, 5, 'fig-fill-1' if on else 'fig-fill-muted', 2))
    return svg(''.join(out))


def hybrid_link():
    """Two pairs of nearby nodes joined by short wavy quantum links, connected through a middle node by long arcs."""
    out = [grid(0, 0, W, H, 40)]
    sites = {'chi': [(150, 230), (215, 290)], 'ams': [(640, 120)], 'bio': [(1000, 230), (1080, 300)]}
    for (x, y), r in (((180, 260), 120), ((640, 120), 80), ((1040, 265), 120)):
        out.append(circle(x, y, r, 'fig-wash-1'))
    # long classical arcs carrying post-quantum key exchange, drawn as chains of short segments
    def arc(p, q, lift):
        pts = []
        for i in range(41):
            t = i / 40
            x = p[0] + (q[0] - p[0]) * t
            y = p[1] + (q[1] - p[1]) * t - lift * 4 * t * (1 - t)
            pts.append((x, y))
        return ''.join(line(*pts[i], *pts[i + 1], 'fig-line-2') for i in range(0, 40, 2))
    out.append(arc(sites['chi'][0], sites['ams'][0], 90))
    out.append(arc(sites['ams'][0], sites['bio'][0], 60))
    # short wavy quantum links inside each metro pair
    for a, b in (sites['chi'], sites['bio']):
        n = 24
        pts = []
        for i in range(n + 1):
            t = i / n
            x = a[0] + (b[0] - a[0]) * t
            y = a[1] + (b[1] - a[1]) * t
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy)
            off = 7 * math.sin(t * 6 * math.pi)
            pts.append((x - dy / L * off, y + dx / L * off))
        out.append(path(pts, 'fig-line-1'))
    for group in sites.values():
        for x, y in group:
            out.append(rect(x - 26, y - 20, 52, 40, 'fig-box', 6))
            out.append(circle(x, y, 9, 'fig-fill-1'))
    # a key passed along the relay, drawn as small squares near the middle node
    for k, (x, y) in enumerate(((560, 128), (600, 116), (680, 116), (720, 128))):
        out.append(rect(x - 6, y - 6, 12, 12, 'fig-fill-2' if k % 3 else 'fig-fill-muted', 2))
    return svg(''.join(out))


def riemann():
    """The critical strip with zeros on its centre line, and the prime staircase they encode."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('rh_draw', HERE / 'riemann-hypothesis-lean-proof' / 'draw.py')
    rh = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rh)
    out = [rect(150, 0, 120, H, 'fig-wash-1')]
    out.append(line(210, 0, 210, H, 'fig-measure'))
    for t in rh.ZEROS[:22]:
        for y in (200 - t * 3.2, 200 + t * 3.2):
            if 6 < y < H - 6:
                out.append(circle(210, y, 6, 'fig-fill-1'))
    for x in (60, 90, 120):
        out.append(circle(x, 200, 6, 'fig-hollow'))
    lo, hi = 2, 60
    X = lambda x: 360 + (x - lo) / (hi - lo) * 800
    Y = lambda v: 360 - v / 62 * 320
    pts, prev = [(X(lo), Y(0))], 0.0
    for k in range(2, hi + 1):
        v = rh.psi(k)
        if v != prev:
            pts += [(X(k), Y(prev)), (X(k), Y(v))]
            prev = v
    out.append(path(pts + [(X(hi), Y(prev))], 'fig-link'))
    xs = [lo + i * (hi - lo) / 700 for i in range(701)]
    out.append(path([(X(x), Y(rh.explicit(x, 40))) for x in xs], 'fig-line-1'))
    out.append(line(X(lo), Y(lo), X(hi), Y(hi), 'fig-ref'))
    return svg(''.join(out))


def matrix_exponent():
    """Two matrices meeting in a product, and three wires joined at one hub."""
    out = []
    def block(x0, y0, n, s, cls):
        for i in range(n):
            for j in range(n):
                out.append(rect(x0 + j * s, y0 + i * s, s - 6, s - 6, cls, 3))
    block(70, 80, 5, 48, 'fig-fill-muted-soft')
    out.append(rect(70 + 2 * 48 - 3, 77, 6 + 48, 5 * 48, 'fig-wash-1', 4))
    block(380, 80, 5, 48, 'fig-fill-muted-soft')
    out.append(rect(377, 80 + 3 * 48 - 3, 5 * 48, 48 + 6, 'fig-wash-1', 4))
    block(690, 80, 5, 48, 'fig-fill-muted-soft')
    out.append(rect(690 + 2 * 48, 80 + 3 * 48, 42, 42, 'fig-fill-1', 3))
    hub, tips = (1060, 200), ((980, 90), (1150, 130), (1040, 320))
    for t in tips:
        out.append(line(hub[0], hub[1], t[0], t[1], 'fig-line-2'))
        out.append(circle(t[0], t[1], 16, 'fig-node'))
    out.append(path([tips[0], tips[1], tips[2]], 'fig-ref', close=True))
    out.append(circle(hub[0], hub[1], 9, 'fig-fill-2'))
    return svg(''.join(out))


def vp_vnp():
    """A layered arithmetic circuit narrowing to one output, beside a wide fan of terms."""
    random.seed(7)
    out = []
    layers = [12, 9, 6, 4, 2, 1]
    pos = []
    for li, n in enumerate(layers):
        y = 350 - li * 62
        xs = [120 + (k + 0.5) * 520 / n for k in range(n)]
        pos.append([(x, y) for x in xs])
    for li in range(1, len(layers)):
        for (x, y) in pos[li]:
            for (px, py) in random.sample(pos[li - 1], min(2, len(pos[li - 1]))):
                out.append(line(px, py, x, y, 'fig-link'))
    for li, row in enumerate(pos):
        for (x, y) in row:
            out.append(circle(x, y, 9 if li else 7, 'fig-fill-1' if li == len(layers) - 1 else 'fig-node'))
    top = pos[-1][0]
    for k in range(28):
        x = 760 + k * 15
        out.append(line(top[0] + 12, top[1], x, 330, 'fig-ref'))
    out.append(rect(752, 330, 28 * 15, 26, 'fig-wash-2', 4))
    return svg(''.join(out))


def haldane():
    """A ring of spin-one sites with valence bonds, and a gap between two energy bands."""
    out = []
    cx, cy, r = 300, 200, 140
    n = 14
    pts = [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    for k in range(n):
        a, b = pts[k], pts[(k + 1) % n]
        if k % 2 == 0:
            out.append(line(a[0], a[1], b[0], b[1], 'fig-line-1'))
        else:
            out.append(line(a[0], a[1], b[0], b[1], 'fig-ref'))
    for x, y in pts:
        out.append(circle(x, y, 15, 'fig-node'))
        out.append(circle(x - 5, y, 3.5, 'fig-fill-1'))
        out.append(circle(x + 5, y, 3.5, 'fig-fill-1'))
    out.append(rect(640, 300, 460, 40, 'fig-wash-1', 6))
    out.append(line(660, 320, 1080, 320, 'fig-line-2'))
    out.append(rect(640, 50, 460, 140, 'fig-wash-2', 6))
    for k in range(13):
        out.append(line(660, 180 - k * 10, 1080, 180 - k * 10, 'fig-link'))
    out.append(line(860, 194, 860, 312, 'fig-ref'))
    return svg(''.join(out))


def mub():
    """Three crossing families of parallel lines over a six-by-six grid of phases."""
    out = []
    for i in range(6):
        for j in range(6):
            x, y = 90 + j * 46, 70 + i * 46
            a = 2 * math.pi * ((i * j) % 6) / 6
            out.append(circle(x, y, 15, 'fig-node'))
            out.append(line(x, y, x + 12 * math.cos(a), y - 12 * math.sin(a), 'fig-line-1'))
    cx, cy = 820, 200
    for k, cls in enumerate(('fig-line-1', 'fig-line-2', 'fig-ref')):
        a = math.pi * k / 3
        for t in range(-3, 4):
            ox, oy = -math.sin(a) * t * 26, math.cos(a) * t * 26
            out.append(line(cx + ox - 170 * math.cos(a), cy + oy - 170 * math.sin(a),
                            cx + ox + 170 * math.cos(a), cy + oy + 170 * math.sin(a), cls))
    return svg(''.join(out))


def unitary_synthesis():
    """A circuit of wires and gate blocks, with oracle blocks reading from a long strip of bits."""
    random.seed(11)
    out = []
    for k in range(7):
        y = 80 + k * 34
        out.append(line(60, y, 820, y, 'fig-link'))
    for i in range(9):
        x = 100 + i * 80
        if i % 2:
            out.append(rect(x - 22, 180, 44, 130, 'fig-fill-2', 4))
            out.append(line(x, 310, x, 345, 'fig-ref'))
        else:
            out.append(rect(x - 20, 64, 40, 246, 'fig-box', 4))
    for j in range(60):
        out.append(rect(60 + j * 12.5, 345, 9, 18, 'fig-fill-1' if random.random() < 0.5 else 'fig-fill-muted-soft', 2))
    for k in range(4):
        out.append(rect(880 + k * 60, 120 + k * 30, 180 - k * 40, 180 - k * 40, 'fig-wash-1', 6))
    return svg(''.join(out))


def quartic_queries():
    """A tournament bracket over columns of bits, beside a staircase climbing toward a ceiling."""
    random.seed(5)
    out = []
    for i in range(8):
        x = 70 + i * 62
        for r in range(9):
            out.append(rect(x, 40 + r * 22, 40, 18, 'fig-fill-1' if (i == 5 or random.random() > 0.12) else 'fig-fill-2', 3))
    lvl = [70 + 20 + i * 62 for i in range(8)]
    y = 250
    while len(lvl) > 1:
        nxt = []
        for a, b in zip(lvl[0::2], lvl[1::2]):
            out.append(line(a, y, a, y + 22, 'fig-link'))
            out.append(line(b, y, b, y + 22, 'fig-link'))
            out.append(line(a, y + 22, b, y + 22, 'fig-link'))
            nxt.append((a + b) / 2)
        lvl = nxt
        y += 22
    out.append(circle(lvl[0], y + 8, 7, 'fig-fill-2'))
    steps = [(640, 330), (740, 300), (820, 260), (900, 230), (1000, 120)]
    pts = []
    for (x, yy), (x2, _) in zip(steps, steps[1:] + [(1140, 0)]):
        pts += [(x, yy), (x2, yy)]
    out.append(path(pts, 'fig-line-1'))
    out.append(line(640, 110, 1140, 110, 'fig-line-2'))
    out.append(line(640, 230, 1000, 230, 'fig-ref'))
    return svg(''.join(out))


def eu_quantum_act():
    """A network of linked centres feeding one shared computing hub, beside a padlock built from lattice points."""
    random.seed(26)
    out = []
    hub = (420, 200)
    nodes = [(120 + 70 * i + random.uniform(-20, 20), 60 + random.uniform(0, 280)) for i in range(9)]
    for i, a in enumerate(nodes):
        out.append(line(a[0], a[1], hub[0], hub[1], 'fig-link'))
        b = nodes[(i + 1) % len(nodes)]
        out.append(line(a[0], a[1], b[0], b[1], 'fig-ref'))
    for x, y in nodes:
        out.append(circle(x, y, 12, 'fig-node'))
    out.append(rect(hub[0] - 50, hub[1] - 40, 100, 80, 'fig-fill-1', 8))
    for k in range(4):
        out.append(line(hub[0] - 38, hub[1] - 24 + 16 * k, hub[0] + 38, hub[1] - 24 + 16 * k, 'fig-node'))
    out.append(path([(820, 200), (820, 140), (850, 105), (910, 105), (940, 140), (940, 200)], 'fig-line-2'))
    out.append(rect(790, 200, 180, 140, 'fig-wash-2', 10))
    for i in range(6):
        for j in range(5):
            out.append(circle(812 + i * 27, 222 + j * 24, 3.5, 'fig-fill-2' if (i * 3 + j * 5) % 7 < 3 else 'fig-fill-muted'))
    return svg(''.join(out))


def npt_bound():
    """Pairs of linked nodes entering a sealed box from which nothing emerges."""
    out = []
    for k in range(7):
        y = 60 + k * 44
        out.append(circle(80, y, 10, 'fig-node'))
        out.append(circle(260, y, 10, 'fig-node'))
        out.append(line(90, y, 250, y, 'fig-ref'))
        out.append(line(270, y, 420, 200, 'fig-link'))
    out.append(rect(420, 90, 300, 220, 'fig-fill-muted-soft', 10))
    for i in range(8):
        for j in range(8):
            out.append(circle(450 + i * 34, 112 + j * 25, 3, 'fig-fill-2' if (i + j) % 5 == 0 else 'fig-fill-muted'))
    out.append(line(720, 200, 900, 200, 'fig-ref'))
    out.append(circle(960, 200, 12, 'fig-hollow'))
    out.append(circle(1100, 200, 12, 'fig-hollow'))
    out.append(line(972, 200, 1088, 200, 'fig-grid'))
    return svg(''.join(out))


def module_lattice():
    """A skewed lattice with one row of closely spaced points picked out, fed by stacked copies of a small lattice patch."""
    out = []
    g1, g2 = (34.0, 7.0), (22.0, 44.0)
    for i in range(-30, 40):
        for j in range(-10, 10):
            x, y = 60 + i * g1[0] + j * g2[0], 190 + i * g1[1] - j * g2[1]
            if 20 <= x <= 700 and 20 <= y <= 380:
                on = j == 0
                out.append(circle(x, y, 6 if on else 3.5, 'fig-fill-1' if on else 'fig-fill-muted'))
    out.append(line(20, 190 - 40 * g1[1] / g1[0], 700, 190 + 640 * g1[1] / g1[0], 'fig-line-1'))
    for k in range(6):
        x0, y0 = 860 + k * 18, 70 + k * 40
        out.append(rect(x0, y0, 220, 90, 'fig-wash-2', 8))
        for i in range(7):
            for j in range(3):
                out.append(circle(x0 + 22 + i * 29 + j * 6, y0 + 22 + j * 23, 3, 'fig-fill-2'))
    out.append(arrow(850, 210, 730, 210, 'fig-link'))
    return svg(''.join(out))

def qec_decoder():
    """A grid of qubits streaming syndrome bits into a decoder chip, which sends corrections back."""
    out = [grid(0, 0, W, H, 40)]
    for i in range(7):
        for j in range(5):
            x, y = 90 + i * 60, 80 + j * 60
            out.append(circle(x, y, 9, 'fig-node' if (i + j) % 2 == 0 else 'fig-hollow'))
    for k in range(6):
        y = 110 + k * 36
        for b in range(9):
            x = 520 + b * 26
            out.append(rect(x, y - 7, 14, 14, 'fig-fill-1' if (b * 7 + k * 3) % 5 < 2 else 'fig-fill-muted-soft', 2))
    out.append(rect(800, 120, 200, 160, 'fig-wash-1', 8))
    out.append(rect(840, 160, 120, 80, 'fig-fill-2', 6))
    for k in range(6):
        out.append(line(800, 140 + k * 24, 780, 140 + k * 24, 'fig-link'))
        out.append(line(1000, 140 + k * 24, 1020, 140 + k * 24, 'fig-link'))
    out.append(path([(900, 280), (900, 360), (300, 360), (300, 345)], 'fig-line-2'))
    out.append(arrow(300, 360, 300, 335, 'fig-line-2'))
    return svg(''.join(out))


def kirigami_decoding():
    """A folded 30-qubit code block, a GPU decoder, and a tree of branching circuit paths."""
    out = [grid(0, 0, W, H, 40)]
    cx, cy = 230, 200
    pts = []
    for k in range(30):
        r = 135 if k % 2 == 0 else 95
        a = 2 * math.pi * k / 30
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    for k in range(15):
        x1, y1 = pts[k]
        x2, y2 = pts[29 - k]
        if k % 3 == 0:
            out.append(line(x1, y1, x2, y2, 'fig-line-2'))
    out.append(path(pts, 'fig-link', True))
    for k, (x, y) in enumerate(pts):
        out.append(circle(x, y, 7, 'fig-node' if k % 2 == 0 else 'fig-hollow'))
    out.append(line(cx, cy - 165, cx, cy + 165, 'fig-link'))
    out.append(rect(470, 140, 170, 120, 'fig-wash-1', 8))
    out.append(rect(505, 170, 100, 60, 'fig-fill-2', 6))
    for k in range(5):
        out.append(line(470, 155 + k * 22, 450, 155 + k * 22, 'fig-link'))
        out.append(line(640, 155 + k * 22, 660, 155 + k * 22, 'fig-link'))
    out.append(arrow(380, 200, 465, 200, 'fig-line-2'))
    nodes = [(700, 200)]
    level = nodes
    for depth in range(1, 6):
        nxt = []
        n = 2 ** depth
        for i in range(n):
            y = 200 + (i - (n - 1) / 2) * (330 / n)
            nxt.append((700 + depth * 90, y))
        for i, (x, y) in enumerate(nxt):
            px, py = level[i // 2]
            out.append(line(px, py, x, y, 'fig-line-2' if i % 7 == 3 else 'fig-link'))
        level = nxt
    for x, y in [(700, 200)] + level:
        out.append(circle(x, y, 4, 'fig-fill-1'))
    out.append(arrow(645, 200, 690, 200, 'fig-line-2'))
    return svg(''.join(out))


def pqc_statement():
    """Three linked agency nodes and nine company nodes joined in one network, and an arrow from an open padlock to a padlock built from lattice points."""
    out = [grid(0, 0, W, H, 40)]
    agencies = [(110, 110), (110, 200), (110, 290)]
    companies = [(330 + 130 * math.cos(a), 200 + 150 * math.sin(a)) for a in [math.pi * (-0.5 + k / 8) for k in range(9)]]
    for a in agencies:
        for c in companies:
            out.append(line(a[0], a[1], c[0], c[1], 'fig-ref'))
    out.append(line(110, 110, 110, 290, 'fig-line-2'))
    for x, y in agencies:
        out.append(circle(x, y, 16, 'fig-fill-1'))
    for x, y in companies:
        out.append(circle(x, y, 9, 'fig-node'))
    out.append(path([(600, 210), (600, 150), (625, 120), (675, 120), (700, 150), (700, 175)], 'fig-ref'))
    out.append(rect(575, 210, 150, 120, 'fig-wash-1', 10))
    out.append(circle(650, 260, 12, 'fig-hollow'))
    out.append(line(650, 272, 650, 300, 'fig-link'))
    out.append(arrow(750, 260, 845, 260, 'fig-line-2'))
    out.append(path([(910, 210), (910, 150), (935, 120), (985, 120), (1010, 150), (1010, 210)], 'fig-line-2'))
    out.append(rect(880, 210, 160, 130, 'fig-wash-2', 10))
    for i in range(6):
        for j in range(5):
            out.append(circle(902 + i * 23 + (j % 2) * 8, 230 + j * 22, 3.5, 'fig-fill-2' if (i + 2 * j) % 5 < 2 else 'fig-fill-muted'))
    return svg(''.join(out))


def proqure_testbeds():
    """Eleven small testbed panels of different kinds (photon loops, chip grids, ion chains, atom arrays, spin dots) wired to one evaluation hub, with a dashed arrow to a larger machine outline."""
    out = [grid(0, 0, W, H, 40)]
    hub = (720, 200)
    slots = [(90 + 120 * (k % 4), 70 + 95 * (k // 4)) for k in range(12)][:11]
    for x, y in slots:
        out.append(line(x + 40, y + 30, hub[0] - 50, hub[1], 'fig-ref'))
    for k, (x, y) in enumerate(slots):
        out.append(rect(x, y, 80, 60, 'fig-wash-1', 6))
        kind = k % 5
        cx, cy = x + 40, y + 30
        if kind == 0:  # photonic loop
            out.append(circle(cx, cy, 16, 'fig-hollow'))
            out.append(circle(cx + 16, cy, 4, 'fig-fill-2'))
        elif kind == 1:  # superconducting chip grid
            for i in range(3):
                for j in range(3):
                    out.append(circle(cx - 18 + 18 * i, cy - 16 + 16 * j, 4, 'fig-node'))
        elif kind == 2:  # ion chain
            out.append(line(x + 10, cy, x + 70, cy, 'fig-link'))
            for i in range(5):
                out.append(circle(x + 16 + 12 * i, cy, 4, 'fig-fill-1'))
        elif kind == 3:  # neutral-atom array
            for i in range(4):
                for j in range(3):
                    out.append(circle(cx - 21 + 14 * i, cy - 14 + 14 * j, 2.8, 'fig-fill-2' if (i + j) % 3 else 'fig-fill-muted'))
        else:  # silicon spin dots under gates
            for i in range(4):
                out.append(rect(x + 12 + 15 * i, y + 14, 10, 12, 'fig-wash-2', 2))
                out.append(circle(x + 17 + 15 * i, y + 40, 4, 'fig-node'))
    out.append(circle(hub[0], hub[1], 48, 'fig-wash-2'))
    out.append(circle(hub[0], hub[1], 30, 'fig-hollow'))
    out.append(path([(hub[0] - 14, hub[1]), (hub[0] - 3, hub[1] + 12), (hub[0] + 16, hub[1] - 12)], 'fig-line-2'))
    out.append(arrow(790, 200, 880, 200, 'fig-ref'))
    out.append(rect(900, 90, 220, 220, 'fig-wash-1', 12))
    for i in range(7):
        for j in range(7):
            out.append(circle(930 + 27 * i, 120 + 27 * j, 4, 'fig-fill-muted'))
    return svg(''.join(out))


def atom_series_d():
    """A neutral-atom array whose atoms are grouped into logical-qubit blocks, with an arrow to a row of on-premises cabinets of growing size."""
    out = [grid(0, 0, W, H, 40)]
    for bi in range(4):
        for bj in range(2):
            out.append(rect(70 + 120 * bi, 70 + 130 * bj, 104, 116, 'fig-wash-1', 8))
    for i in range(16):
        for j in range(8):
            x, y = 86 + 30 * i - (6 if i % 4 >= 2 else 0) + (0 if i % 4 < 2 else 6), 86 + 28 * j + (18 if j >= 4 else 0)
            out.append(circle(x, y, 4.5, 'fig-fill-2' if (i * 5 + j * 3) % 7 else 'fig-fill-muted'))
    out.append(arrow(580, 200, 680, 200, 'fig-ref'))
    for k, (w, h) in enumerate(((90, 140), (110, 190), (130, 250))):
        x = 710 + sum((90, 110, 130)[:k]) + 30 * k
        y = 330 - h
        out.append(rect(x, y, w, h, 'fig-wash-2', 6))
        out.append(rect(x + 12, y + 14, w - 24, 26, 'fig-fill-muted-soft', 3))
        for r in range(int((h - 60) // 22)):
            out.append(line(x + 14, y + 56 + 22 * r, x + w - 14, y + 56 + 22 * r, 'fig-link'))
    out.append(line(700, 330, 1150, 330, 'fig-ref'))
    return svg(''.join(out))


def ibm_investor_day():
    """Three processor chips of growing size, then a bar chart whose early bars are solid and later bars dashed outlines, for projections."""
    out = [grid(0, 0, W, H, 40)]
    x = 70
    for n in (4, 6, 8):
        size = 26 * n + 20
        y = 200 - size / 2
        out.append(rect(x, y, size, size, 'fig-wash-1', 8))
        for i in range(n):
            for j in range(n):
                out.append(circle(x + 23 + 26 * i, y + 23 + 26 * j, 4, 'fig-node' if (i + 2 * j) % 5 else 'fig-fill-2'))
        x += size + 30
    out.append(arrow(x - 10, 200, x + 50, 200, 'fig-ref'))
    bx, base = x + 80, 340
    out.append(line(bx - 10, base, 1160, base, 'fig-axis'))
    heights = [20, 32, 48, 70, 110, 170, 250]
    for k, h in enumerate(heights):
        cls = 'fig-fill-1' if k < 3 else 'fig-ref'
        out.append(rect(bx + 46 * k, base - h, 30, h, cls, 3))
    return svg(''.join(out))


def on_premises_lab():
    """A cloud of networked nodes, an arrow, then a cutaway lab building with a cryostat among benches."""
    out = [grid(0, 0, W, H, 40)]
    rnd = random.Random(12)
    pts = [(120 + rnd.random() * 260, 110 + rnd.random() * 180) for _ in range(14)]
    for k, (x, y) in enumerate(pts):
        for x2, y2 in pts[k + 1:]:
            if math.hypot(x - x2, y - y2) < 95:
                out.append(line(x, y, x2, y2, 'fig-ref'))
    out.append(circle(250, 200, 150, 'fig-wash-1'))
    for x, y in pts:
        out.append(circle(x, y, 7, 'fig-node'))
    out.append(arrow(430, 200, 560, 200, 'fig-link', 16))
    # building cutaway
    bx, by, bw, bh = 610, 70, 520, 290
    out.append(rect(bx, by, bw, bh, 'fig-wash-2', 6))
    out.append(path([(bx - 20, by + 10), (bx + bw / 2, by - 40), (bx + bw + 20, by + 10)], 'fig-axis'))
    out.append(line(bx, by + bh, bx + bw, by + bh, 'fig-axis'))
    # cryostat: stacked plates narrowing downward
    cx = bx + bw / 2
    y = by + 30
    for k, half in enumerate((90, 76, 62, 48, 36)):
        out.append(rect(cx - half, y, 2 * half, 10, 'fig-fill-1', 3))
        if k < 4:
            for dx in (-0.6, 0, 0.6):
                out.append(line(cx + dx * half, y + 10, cx + dx * half * 0.85, y + 42, 'fig-link'))
        y += 42
    out.append(rect(cx - 18, y - 2, 36, 26, 'fig-fill-2', 4))
    # benches with screens
    for x0 in (bx + 30, bx + bw - 150):
        out.append(line(x0, by + bh - 60, x0 + 120, by + bh - 60, 'fig-axis'))
        out.append(line(x0 + 10, by + bh - 60, x0 + 10, by + bh, 'fig-link'))
        out.append(line(x0 + 110, by + bh - 60, x0 + 110, by + bh, 'fig-link'))
        out.append(rect(x0 + 30, by + bh - 110, 60, 42, 'fig-wash-1', 3))
    return svg(''.join(out))


def openai_number_theory():
    """Zeros on a critical line, two bars adding to a third, a triangle of wires, and a spiral path from 1 to e^z."""
    out = [grid(0, 0, W, H, 40)]
    # Critical strip with zeros on its centre line.
    out.append(rect(90, 0, 120, H, 'fig-wash-1'))
    out.append(line(150, 0, 150, H, 'fig-measure'))
    for t in (14.13, 21.02, 25.01, 30.42, 32.94, 37.59, 40.92, 43.33, 48.01, 49.77, 52.97, 56.45):
        for y in (200 - t * 3.3, 200 + t * 3.3):
            if 8 < y < H - 8:
                out.append(circle(150, y, 6, 'fig-fill-1'))
    # a + b = c: two bars laid end to end match a third; ticks mark prime factors.
    x0, w1, w2 = 290, 40, 180
    out.append(rect(x0, 130, w1, 34, 'fig-fill-muted-soft', 3))
    out.append(rect(x0 + w1, 130, w2, 34, 'fig-wash-2', 3))
    out.append(rect(x0, 236, w1 + w2, 34, 'fig-fill-2', 3))
    out.append(line(x0, 110, x0, 290, 'fig-ref'))
    out.append(line(x0 + w1 + w2, 110, x0 + w1 + w2, 290, 'fig-ref'))
    for k in range(1, 4):
        out.append(line(x0 + w1 + k * w2 / 4, 124, x0 + w1 + k * w2 / 4, 170, 'fig-link'))
    for k in range(1, 9):
        out.append(line(x0 + k * (w1 + w2) / 9, 230, x0 + k * (w1 + w2) / 9, 276, 'fig-link'))
    # A tensor: three points of a plane joined by wires through a hub.
    cx, cy, r = 680, 205, 105
    tips = [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in (-math.pi / 2, math.pi / 6, 5 * math.pi / 6)]
    out.append(path(tips, 'fig-ref', close=True))
    for t in tips:
        out.append(line(cx, cy, t[0], t[1], 'fig-line-2'))
        out.append(circle(t[0], t[1], 17, 'fig-node'))
    out.append(circle(cx, cy, 9, 'fig-fill-2'))
    # The path u = exp(s z), 0 <= s <= 1, from 1 to e^z, winding once round 0.
    ox, oy, sc = 1000, 205, 34
    out.append(line(ox - 150, oy, ox + 170, oy, 'fig-axis'))
    out.append(line(ox, oy - 185, ox, oy + 185, 'fig-axis'))
    zr, zi = 1.3, 2 * math.pi + 0.9
    pts = []
    for i in range(401):
        s = i / 400
        m = math.exp(s * zr)
        pts.append((ox + sc * m * math.cos(s * zi), oy - sc * m * math.sin(s * zi)))
    out.append(path(pts, 'fig-line-1'))
    out.append(circle(ox + sc, oy, 6, 'fig-fill-muted'))
    out.append(circle(pts[-1][0], pts[-1][1], 7, 'fig-fill-1'))
    out.append(circle(ox, oy, 4, 'fig-hollow'))
    return svg(''.join(out))


def coherent_core():
    """A grid of processor qubits in which a scattered subset, the coherent core, is drawn filled and joined, the other qubits hollow with short dashed field ticks into the core; on the right, a scatter of predicted against measured values hugging a diagonal."""
    import random
    rng = random.Random(7)
    out = [grid(0, 0, W, H, 40)]
    out.append(rect(60, 50, 520, 300, 'fig-wash-1', 12))
    pts = [(100 + 55 * i, 80 + 48 * j) for i in range(9) for j in range(6)]
    core = {3, 4, 9, 10, 11, 16, 17, 22, 23, 24, 29, 30, 35, 41, 42, 47}
    for k in core:
        for m in core:
            if m > k and abs(pts[k][0] - pts[m][0]) + abs(pts[k][1] - pts[m][1]) <= 60:
                out.append(line(*pts[k], *pts[m], 'fig-line-2'))
    for k, (x, y) in enumerate(pts):
        if k in core:
            out.append(circle(x, y, 9, 'fig-fill-2'))
        else:
            near = [m for m in core if abs(pts[m][0] - x) + abs(pts[m][1] - y) <= 60]
            for m in near[:1]:
                mx, my = pts[m]
                out.append(line(x + (mx - x) * 0.25, y + (my - y) * 0.25, x + (mx - x) * 0.6, y + (my - y) * 0.6, 'fig-ref'))
            out.append(circle(x, y, 7, 'fig-hollow'))
    out.append(arrow(610, 200, 690, 200, 'fig-ref'))
    out.append(line(740, 340, 1140, 340, 'fig-axis'))
    out.append(line(740, 340, 740, 60, 'fig-axis'))
    out.append(line(760, 330, 1120, 80, 'fig-link'))
    for _ in range(50):
        t = rng.random()
        x = 770 + 340 * t
        y = 322 - 236 * t + rng.gauss(0, 16)
        out.append(circle(x, y, 5, 'fig-fill-1'))
    return svg(''.join(out))


def software_hardware_tender():
    """A software layer feeding three interchangeable hardware modules (ion chain, atom array, chip), one slot still open, with a mesa skyline."""
    out = [grid(0, 0, W, H, 40)]
    # mesa skyline along the bottom
    out.append(path([(0, 360), (120, 360), (160, 320), (330, 320), (370, 360), (760, 360), (800, 330), (980, 330), (1010, 360), (W, 360)], 'fig-axis'))
    # software layer: a long band of stacked blocks
    sx, sy, sw = 170, 60, 860
    out.append(rect(sx, sy, sw, 70, 'fig-wash-2', 8))
    for k in range(8):
        out.append(rect(sx + 20 + k * 104, sy + 18, 84, 34, 'fig-fill-1' if k % 3 == 0 else 'fig-wash-1', 4))
    centres = [300, 600, 900]
    for cx in centres:
        out.append(arrow(cx, sy + 70, cx, 196, 'fig-link', 12))
    # module 1: ion chain in a trap
    cx, cy = centres[0], 250
    out.append(rect(cx - 110, cy - 45, 220, 90, 'fig-box', 8))
    out.append(line(cx - 90, cy - 22, cx + 90, cy - 22, 'fig-axis'))
    out.append(line(cx - 90, cy + 22, cx + 90, cy + 22, 'fig-axis'))
    for k in range(7):
        out.append(circle(cx - 72 + k * 24, cy, 7, 'fig-node'))
    # module 2: neutral-atom array
    cx = centres[1]
    out.append(rect(cx - 110, cy - 45, 220, 90, 'fig-box', 8))
    for i in range(7):
        for j in range(3):
            out.append(circle(cx - 78 + i * 26, cy - 26 + j * 26, 5, 'fig-fill-2' if (i + j) % 4 == 0 else 'fig-node'))
    # module 3: open slot, dashed via the 'claimed' box style, with a chip outline inside
    cx = centres[2]
    out.append(rect(cx - 110, cy - 45, 220, 90, 'fig-box-open', 8))
    out.append(rect(cx - 40, cy - 30, 80, 60, 'fig-hollow', 6))
    for k in range(4):
        out.append(line(cx - 40 - 14, cy - 21 + k * 14, cx - 40, cy - 21 + k * 14, 'fig-link'))
        out.append(line(cx + 40, cy - 21 + k * 14, cx + 40 + 14, cy - 21 + k * 14, 'fig-link'))
    return svg(''.join(out))


def dual_rail_sale():
    """Seventeen dual-rail qubits drawn as pairs of resonators, each holding one photon in one rail; one pair empty and flagged; a building outline at right."""
    out = [grid(0, 0, W, H, 40)]
    x0, y0, dx, dy = 110, 95, 118, 95
    k = 0
    for row in range(3):
        for col in range(6):
            if k >= 17:
                break
            x, y = x0 + col * dx, y0 + row * dy
            out.append(rect(x - 42, y - 26, 38, 52, 'fig-box', 10))
            out.append(rect(x + 4, y - 26, 38, 52, 'fig-box', 10))
            if k == 9:
                out.append(rect(x - 48, y - 32, 96, 64, 'fig-box-open', 14))
            else:
                cx = x - 23 if (k * 7) % 3 else x + 23
                out.append(circle(cx, y, 9, 'fig-fill-1' if k % 4 else 'fig-fill-2'))
            k += 1
    # coupling lines between neighbouring pairs
    for row in range(3):
        for col in range(5):
            if row * 6 + col + 1 < 17:
                x, y = x0 + col * dx, y0 + row * dy
                out.append(line(x + 42, y, x + dx - 42, y, 'fig-link'))
    # building at right
    bx, by = 900, 120
    out.append(rect(bx, by, 220, 210, 'fig-wash-2', 6))
    out.append(path([(bx - 16, by + 10), (bx + 110, by - 46), (bx + 236, by + 10)], 'fig-axis'))
    out.append(line(bx, by + 210, bx + 220, by + 210, 'fig-axis'))
    for i in range(3):
        out.append(rect(bx + 30 + i * 62, by + 40, 36, 44, 'fig-wash-1', 3))
    out.append(rect(bx + 86, by + 130, 48, 80, 'fig-fill-1', 3))
    out.append(arrow(800, 220, 880, 220, 'fig-link', 14))
    return svg(''.join(out))


def export_controls():
    """Four controlled items, left to right: a cryostat stack of cold plates, a mirror pair forming a resonator cavity, a chip with power lines entering from its back, and a sheet of design software; a dashed licence gate crosses each item's arrow."""
    out = [grid(0, 0, W, H, 40)]
    cy = 175
    # 1. cryostat: stacked cold plates joined by rods
    x = 150
    for i, w in enumerate((150, 126, 102, 78)):
        y = 70 + i * 52
        out.append(rect(x - w / 2, y, w, 14, 'fig-fill-1' if i == 3 else 'fig-box', 4))
        if i < 3:
            for dx in (-w / 2 + 14, w / 2 - 14):
                out.append(line(x + dx * 0.8, y + 14, x + dx * 0.8, y + 52, 'fig-axis'))
    # 2. resonator cavity: two curved mirrors with a standing wave
    x = 450
    out.append(path([(x - 92, cy - 70), (x - 76, cy), (x - 92, cy + 70)], 'fig-axis'))
    out.append(path([(x + 92, cy - 70), (x + 76, cy), (x + 92, cy + 70)], 'fig-axis'))
    wave = [(x - 76 + t * 1.52, cy + 26 * math.sin(t / 100 * 3 * math.pi)) for t in range(101)]
    out.append(path(wave, 'fig-link'))
    out.append(rect(x - 70, cy - 4, 140, 8, 'fig-wash-1', 4))
    # 3. chip with backside power delivery: transistor layer on top, power rails from below
    x = 750
    out.append(rect(x - 90, cy - 70, 180, 34, 'fig-box', 4))
    for i in range(6):
        out.append(rect(x - 80 + i * 28, cy - 64, 18, 22, 'fig-fill-2', 3))
    out.append(rect(x - 90, cy - 30, 180, 60, 'fig-wash-2', 4))
    for i in range(4):
        out.append(line(x - 66 + i * 44, cy + 70, x - 66 + i * 44, cy - 36, 'fig-link'))
    out.append(line(x - 100, cy + 70, x + 100, cy + 70, 'fig-axis'))
    # 4. design software: a sheet of code lines with a cold-operation mark
    x = 1030
    out.append(rect(x - 70, cy - 85, 140, 170, 'fig-box', 10))
    for i, w in enumerate((90, 60, 100, 70, 84, 50)):
        out.append(line(x - 50, cy - 55 + i * 24, x - 50 + w, cy - 55 + i * 24, 'fig-axis'))
    out.append(circle(x + 44, cy + 60, 14, 'fig-fill-2'))
    # licence gates and arrows
    for gx in (150, 450, 750, 1030):
        out.append(arrow(gx - 60, 330, gx + 60, 330, 'fig-link', 12))
        out.append(rect(gx - 6, 300, 12, 60, 'fig-box-open', 3))
    return svg(''.join(out))


def pqc_deadline():
    """A timeline whose milestone marker moves two ticks earlier; above it two interlocking
    padlock shackles, one solid (classical) and one drawn from lattice points (post-quantum),
    for hybrid cryptography; on the right a row of switches for changing algorithms by configuration."""
    out = [grid(0, 0, W, H, 40)]
    # timeline
    y = 330
    out.append(line(80, y, 1120, y, 'fig-axis'))
    ticks = [140 + i * 120 for i in range(9)]
    for x in ticks:
        out.append(line(x, y - 8, x, y + 8, 'fig-axis'))
    old, new = ticks[6], ticks[4]
    out.append(circle(old, y, 12, 'fig-hollow'))
    out.append(circle(new, y, 14, 'fig-fill-1'))
    out.append(arrow(old - 18, y - 34, new + 22, y - 34, 'fig-link', 12))
    # hybrid lock: a body with two shackles, one solid, one of lattice points
    cx, cy = 420, 175
    out.append(rect(cx - 120, cy, 240, 100, 'fig-box', 14))
    out.append(rect(cx - 120, cy, 240, 100, 'fig-wash-1', 14))
    out.append(circle(cx, cy + 50, 12, 'fig-fill-2'))
    out.append(line(cx, cy + 56, cx, cy + 78, 'fig-axis'))
    sx = cx - 40
    arc = [(sx + 55 * math.cos(t), cy - 55 * math.sin(t)) for t in [k * math.pi / 40 for k in range(41)]]
    out.append(path(arc, 'fig-line-2'))
    px = cx + 40
    for k in range(0, 41, 4):
        t = k * math.pi / 40
        out.append(circle(px + 55 * math.cos(t), cy - 55 * math.sin(t), 5, 'fig-fill-1'))
    for k in range(2, 39, 4):
        t = k * math.pi / 40
        out.append(circle(px + 55 * math.cos(t), cy - 55 * math.sin(t), 2.5, 'fig-fill-2'))
    # configuration switches: algorithm slots that can be flipped
    bx, by = 760, 90
    for i in range(4):
        yy = by + i * 52
        out.append(rect(bx, yy, 300, 36, 'fig-box', 8))
        on = i in (1, 3)
        out.append(rect(bx + 220, yy + 8, 60, 20, 'fig-wash-2', 10))
        out.append(circle(bx + (266 if on else 234), yy + 18, 9, 'fig-fill-1' if on else 'fig-fill-2'))
        for j in range(3):
            out.append(line(bx + 20 + j * 60, yy + 18, bx + 60 + j * 60, yy + 18, 'fig-link'))
    return svg(''.join(out))


def silicon_precession():
    """Sample the fitted precession periods on the same time axis."""
    article = json.loads((HERE.parent / 'silicon-nuclear-spin-phase-locking.json').read_text())
    out = []
    for row, stat in enumerate(article['sections'][0]['stats'], 1):
        period = float(stat['value'].split()[0])
        y = 110 if row == 1 else 290
        for step in range(9):
            x = 600 + 128 * (step - 4)
            phase = math.tau * 15 * step / period
            if math.cos(phase) > 0.999:
                out.append(circle(x, y, 54, f'fig-wash-{row}'))
            out.append(circle(x, y, 54, 'fig-axis'))
            out.append(f'<g transform="translate({x} {y}) rotate({math.degrees(phase):.2f}) scale(2)">')
            out.append(arrow(0, 0, 0, -23, f'fig-line-{row}', head=8))
            out.append(circle(0, 0, 3, f'fig-fill-{row}'))
            out.append('</g>')
    return svg(''.join(out), fit='meet')

def silicon_rails():
    """Chip layout (3 rails of 18 dots, triple-dot qubits) and repetition-code
    logical error per round versus distance, from the article's table."""
    article = json.loads((HERE.parent / 'ibm-silicon-spin-error-correction.json').read_text())
    rows = article['sections'][2]['table']['rows']
    out = []
    # chip: three rails of 18 dots, every three dots outlined as one qubit
    x0, dx, gap = 70, 24, 22
    for rail in range(3):
        y = 130 + 70 * rail
        for q in range(6):
            xs = x0 + (3 * dx + gap) * q
            out.append(rect(xs - 14, y - 18, dx * 2 + 28, 36, 'fig-wash-1', rx=18))
            for k in range(3):
                out.append(circle(xs + dx * k, y, 9, 'fig-node'))
    # repetition-code suppression on a log scale
    left, right, top, bottom = 640, 1140, 60, 340
    lo, hi = -7, -2
    def ypos(v):
        return bottom - (math.log10(v) - lo) / (hi - lo) * (bottom - top)
    for e in range(lo, hi + 1):
        out.append(line(left, ypos(10.0 ** e), right, ypos(10.0 ** e), 'fig-grid'))
    out.append(line(left, top, left, bottom, 'fig-axis'))
    for series, row in enumerate(rows, 1):
        m = re.search(r'([0-9.]+)\\times10\^\{(-?[0-9]+)\}', row[1])
        ler9 = float(m.group(1)) * 10 ** int(m.group(2))
        lam = float(row[2])
        pts = []
        for i, d in enumerate((3, 5, 7, 9)):
            x = left + 60 + i * 130
            pts.append((x, ypos(ler9 * lam ** ((9 - d) / 2))))
        out.append(path(pts, f'fig-line-{series}'))
        for x, y in pts:
            out.append(circle(x, y, 9, f'fig-fill-{series}'))
    return svg(''.join(out), fit='meet')


def champions_phase_two():
    """Four Phase 1 hardware panels (superconducting grid, bosonic oscillator, spin-photon chip, photonic loop) pass through one benchmarking gauge; an arrow leads to a larger dashed panel of encoded blocks, the proposed Phase 2 toward fault tolerance."""
    out = [grid(0, 0, W, H, 40)]
    gauge = (600, 200)
    panels = [(110, 40), (110, 120), (110, 200), (110, 280)]
    for x, y in panels:
        out.append(line(x + 160, y + 40, gauge[0] - 52, gauge[1], 'fig-ref'))
    for k, (x, y) in enumerate(panels):
        out.append(rect(x, y + 4, 160, 72, 'fig-wash-1', 8))
        cx, cy = x + 80, y + 40
        if k == 0:  # superconducting qubit grid
            for i in range(5):
                for j in range(2):
                    out.append(circle(cx - 44 + 22 * i, cy - 10 + 20 * j, 4.5, 'fig-node'))
            out.append(line(cx - 44, cy - 10, cx + 44, cy - 10))
            out.append(line(cx - 44, cy + 10, cx + 44, cy + 10))
        elif k == 1:  # bosonic oscillator: two coherent-state blobs in phase space
            out.append(circle(cx, cy, 26, 'fig-hollow'))
            out.append(circle(cx - 14, cy, 7, 'fig-fill-2'))
            out.append(circle(cx + 14, cy, 7, 'fig-fill-2'))
        elif k == 2:  # spins in silicon linked by photons
            for i in range(3):
                out.append(circle(cx - 40 + 40 * i, cy, 6, 'fig-fill-1'))
            out.append(path([(cx - 34, cy), (cx - 20, cy - 12), (cx - 6, cy)], 'fig-line-2'))
            out.append(path([(cx + 6, cy), (cx + 20, cy - 12), (cx + 34, cy)], 'fig-line-2'))
        else:  # photonic interferometer loop
            out.append(rect(cx - 50, cy - 16, 100, 32, 'fig-hollow', 16))
            for i in range(4):
                out.append(circle(cx - 36 + 24 * i, cy - 16, 3.5, 'fig-fill-2'))
    out.append(circle(gauge[0], gauge[1], 52, 'fig-wash-2'))
    out.append(circle(gauge[0], gauge[1], 34, 'fig-hollow'))
    for t in range(7):
        a = math.pi * (1 + t / 6)
        out.append(line(gauge[0] + 28 * math.cos(a), gauge[1] + 28 * math.sin(a), gauge[0] + 34 * math.cos(a), gauge[1] + 34 * math.sin(a), 'fig-link'))
    a = math.pi * 1.72
    out.append(line(gauge[0], gauge[1], gauge[0] + 26 * math.cos(a), gauge[1] + 26 * math.sin(a), 'fig-line-1'))
    out.append(arrow(668, 200, 780, 200, 'fig-ref'))
    out.append(rect(800, 70, 300, 260, 'fig-box-open', 14))
    for i in range(3):
        for j in range(2):
            bx, by = 830 + 90 * i, 100 + 110 * j
            out.append(rect(bx, by, 70, 90, 'fig-wash-1', 8))
            for u in range(3):
                for v in range(4):
                    out.append(circle(bx + 15 + 20 * u, by + 15 + 20 * v, 3.2, 'fig-fill-muted'))
    return svg(''.join(out))


BANNERS = {
    'canada-quantum-champions-phase-two': champions_phase_two,
    'ibm-silicon-spin-error-correction': silicon_rails,
    'silicon-nuclear-spin-phase-locking': silicon_precession,
    'microsoft-pqc-transition-end-2027': pqc_deadline,
    'us-export-controls-quantum-cryogenics-cavities': export_controls,
    'd-wave-first-gate-model-sale-quantumct': dual_rail_sale,
    'new-mexico-microsoft-quantum-applications-center': software_hardware_tender,
    'openai-abc-schanuel-extended-riemann': openai_number_theory,
    'google-quantum-computer-mit-on-premises': on_premises_lab,
    'ibm-quantum-investor-day-30-billion-projection': ibm_investor_day,
    'atom-computing-355-million-series-d': atom_series_d,
    'uk-proqure-phase-one-testbeds': proqure_testbeds,
    'government-industry-pqc-statements': pqc_statement,
    'quantinuum-real-time-gpu-decoding-helios': kirigami_decoding,
    'riverlane-140-million-series-d': qec_decoder,
    'anthropic-lattice-quantum-algorithms': module_lattice,
    'npt-bound-entanglement': npt_bound,
    'eu-quantum-act-proposal': eu_quantum_act,
    'quartic-query-separation': quartic_queries,
    'unitary-synthesis-boolean-oracle': unitary_synthesis,
    'mutually-unbiased-bases-dimension-six': mub,
    'haldane-gap-proof': haldane,
    'matrix-multiplication-exponent-nine-fourths': matrix_exponent,
    'vp-vnp-valiant-conjecture': vp_vnp,
    'riemann-hypothesis-lean-proof': riemann,
    'qkd-pqc-8000-km-sc26-demo': hybrid_link,
    'gordon-bell-femoco-exascale-classical': femoco,
    'google-contextuality-willow-science': contextuality,
    'ibm-fermilab-nvidia-modular-codesign-slurm': qpu_scheduler,
    'q-ctrl-290-million-series-c': control_software,
    'ibm-nighthawk-r3-1040-qubit-plan': nighthawk_link,
    'google-ai-formally-verified-quantum-programs': verified_programs,
    'mip-star-equals-re-verified': mip_re,
    'alice-bob-rsa-2048-cat-qubits': cat_qubits,
    'psi-aaronson-ambainis-conjecture': aaronson_ambainis,
    'beyond-the-qubit-count': qubit_count,
    'ibm-ornl-amd-error-correction-platform': qec_platform,
    'indias-quantum-mission': india_mission,
    'intel-to-acquire-classiq': intel_classiq,
    'measurement-based-quantum-computing-introduction': mbqc,
    'new-york-quantum-study': new_york,
    'openai-exponential-time-hypothesis': eth,
    'openai-yang-mills-existence': yang_mills,
    'pentagon-quantum-350-million': pentagon,
    'quantinuum-color-code-error-record': color_code,
    'quantum-safe-security': quantum_safe,
    'google-quantum-echoes-classical-simulation': coherent_core,
}

if __name__ == '__main__':
    for slug, draw in BANNERS.items():
        folder = HERE / slug
        folder.mkdir(exist_ok=True)
        (folder / 'banner.svg').write_text(draw())
        print('wrote', slug + '/banner.svg')
