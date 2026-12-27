"""Figures and numbering for Qubit Mechanics.

A manuscript places a figure as an empty slot, <figure data-qm="kind" id="..."><figcaption>…</figcaption></figure>.
`prepare(soup)` draws every slot as static SVG, so each figure is a complete drawing without JavaScript, and adds
the controls that assets/qubit.js binds. The script redraws the same marks from the same formulas; the initial
values of the controls are the state drawn here.

`prepare` also numbers the statements of a chapter. Definitions, theorems, lemmas, propositions, corollaries,
postulates and examples share one counter per chapter (Definition 2.1, Theorem 2.2, Example 2.3); figures have
their own (Figure 2.1). A link <a data-ref href="#id"></a> with no text is filled with the number of its target.

The Bloch sphere is drawn with the same camera as the single-qubit tool (scripts/tools.py in the software
repository), so the course's spheres and the tool's have the same orientation; the camera basis is emitted on the
<svg> as data-basis for the script. The few camera functions are copied below, since the tools now live in their own
repository; keep AZIMUTH and ELEVATION equal to the tool's.
"""
from html import escape
import math
from pathlib import Path


from bs4 import BeautifulSoup

# The camera of the single-qubit tool: azimuth and elevation in degrees, an orthographic view looking down at the sphere.
AZIMUTH, ELEVATION = 32.0, 17.0


def camera_basis():
    """Right, up and forward unit vectors of the camera."""
    azimuth, elevation = math.radians(AZIMUTH), math.radians(ELEVATION)
    forward = (-math.cos(elevation) * math.sin(azimuth), math.cos(elevation) * math.cos(azimuth), -math.sin(elevation))
    length = math.hypot(forward[1], -forward[0])
    right = (forward[1] / length, -forward[0] / length, 0.0)
    up = (right[1] * forward[2] - right[2] * forward[1], right[2] * forward[0] - right[0] * forward[2],
          right[0] * forward[1] - right[1] * forward[0])
    return right, up, forward


RIGHT, UP, FORWARD = camera_basis()


def _project(point, center, radius):
    x, y, z = point
    return (center[0] + radius * (x * RIGHT[0] + y * RIGHT[1] + z * RIGHT[2]),
            center[1] - radius * (x * UP[0] + y * UP[1] + z * UP[2]))


def _facing(point):
    """True when a point on the sphere is on the hemisphere turned towards the camera."""
    return sum(a * b for a, b in zip(point, FORWARD)) < 0


def _arcs(point_at, center, radius, steps=180):
    """Split a closed 3D curve into the runs in front of, or behind, the sphere: [(visible, svg path)]."""
    samples = []
    for index in range(steps):
        point = point_at(2 * math.pi * index / steps)
        samples.append((_project(point, center, radius), _facing(point)))
    start = next((index for index in range(steps) if samples[index][1] != samples[index - 1][1]), 0)
    ordered = samples[start:] + samples[:start]
    runs = []
    for index, sample in enumerate(ordered):
        if runs and runs[-1][0] == sample[1]:
            runs[-1][1].append(index)
        else:
            runs.append([sample[1], [index]])
    total = len(ordered)
    paths = []
    for visible, indices in runs:
        points = [ordered[index % total][0] for index in range(indices[0] - 1, indices[-1] + 2)]
        paths.append((visible, 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in points)))
    return paths


KINDS = ('Definition', 'Theorem', 'Lemma', 'Proposition', 'Corollary', 'Postulate', 'Example')


def f(x):
    return f'{x:.1f}'


def esc(s):
    return escape(str(s), quote=True)


# ---------- SVG pieces ----------

def arrow(x1, y1, x2, y2, cls, head=9):
    """A line with a filled head; zero-length arrows draw nothing."""
    dx, dy = x2 - x1, y2 - y1
    n = math.hypot(dx, dy)
    if n < 1:
        return ''
    ux, uy = dx / n, dy / n
    h = min(head, n * 0.6)
    bx, by = x2 - ux * h, y2 - uy * h
    px, py = -uy * h * 0.45, ux * h * 0.45
    return (f'<line class="qm-shaft {cls}" x1="{f(x1)}" y1="{f(y1)}" x2="{f(bx)}" y2="{f(by)}"/>'
            f'<polygon class="qm-head {cls}" points="{f(x2)},{f(y2)} {f(bx + px)},{f(by + py)} {f(bx - px)},{f(by - py)}"/>')


def tag(name, x, y, tex, cls='', anchor='middle'):
    """A movable TeX label: the script moves the group, MathJax typesets the text inside it."""
    return (f'<g class="qm-tag {cls}" data-tag="{name}" transform="translate({f(x)} {f(y)})">'
            f'<text x="0" y="0" text-anchor="{anchor}" data-tex="{esc(tex)}">{esc(tex)}</text></g>')


def label(x, y, tex, cls='qm-label', anchor='middle'):
    return f'<text class="{cls}" x="{f(x)}" y="{f(y)}" text-anchor="{anchor}" data-tex="{esc(tex)}">{esc(tex)}</text>'


def svg(fid, view, title, desc, body, cls=''):
    return (f'<svg class="qm-svg {cls}" viewBox="{view}" role="img" aria-labelledby="{fid}-title {fid}-desc" '
            f'xmlns="http://www.w3.org/2000/svg"><title id="{fid}-title">{esc(title)}</title>'
            f'<desc id="{fid}-desc">{esc(desc)}</desc>{body}</svg>')


def layer(content):
    return f'<g data-layer="dynamic">{content}</g>'


# ---------- controls ----------

def slider(name, text, lo, hi, step, value, unit=''):
    shown = f'{value:g}{unit}'
    return (f'<label>{text} <input type="range" name="{name}" min="{lo}" max="{hi}" step="{step}" value="{value}">'
            f'<output data-for="{name}" data-unit="{unit}">{shown}</output></label>')


def select(name, text, options, value):
    opts = ''.join(f'<option value="{k}"{" selected" if k == value else ""}>{esc(v)}</option>' for k, v in options)
    return f'<label>{text} <select name="{name}">{opts}</select></label>'


def button(action, text, aria=None):
    a = f' aria-label="{esc(aria)}"' if aria else ''
    return f'<button type="button" data-action="{action}"{a}>{text}</button>'


def controls(*rows):
    return '<div class="qm-controls">' + ''.join(f'<div class="qm-row">{r}</div>' for r in rows) + '</div>'


def readout(text=''):
    return f'<p class="qm-readout" data-readout aria-live="polite">{esc(text)}</p>'


# ---------- planes ----------

class Plane:
    def __init__(self, cx, cy, scale):
        self.cx, self.cy, self.s = cx, cy, scale

    def __call__(self, x, y):
        return self.cx + self.s * x, self.cy - self.s * y

    def grid(self, lo, hi, box):
        x0, y0, x1, y1 = box
        out = ''
        for k in range(lo, hi + 1):
            X, _ = self(k, 0)
            _, Y = self(0, k)
            cls = 'qm-axis' if k == 0 else 'qm-grid'
            if x0 <= X <= x1:
                out += f'<line class="{cls}" x1="{f(X)}" y1="{y0}" x2="{f(X)}" y2="{y1}"/>'
            if y0 <= Y <= y1:
                out += f'<line class="{cls}" x1="{x0}" y1="{f(Y)}" x2="{x1}" y2="{f(Y)}"/>'
        return out

    def arrow(self, a, b, cls, head=9):
        return arrow(*self(*a), *self(*b), cls, head)

    def circle(self, r=1, cls='qm-unit'):
        return f'<circle class="{cls}" cx="{f(self.cx)}" cy="{f(self.cy)}" r="{f(r * self.s)}"/>'


def push(pt, origin, dist):
    """A point `dist` px beyond pt, away from origin: where a label at a vector's tip goes."""
    dx, dy = pt[0] - origin[0], pt[1] - origin[1]
    n = math.hypot(dx, dy) or 1
    return pt[0] + dx / n * dist, pt[1] + dy / n * dist + 5


# ---------- Bloch sphere ----------

def bproj(p, c, r):
    return _project(p, c, r)


def front(p):
    return _facing(p)


def bloch_base(c, r, labels=True):
    grid = ''
    curves = [lambda t: (math.cos(t), math.sin(t), 0.0),
              lambda t: (math.sin(t), 0.0, math.cos(t)),
              lambda t: (0.0, math.sin(t), math.cos(t))]
    for i, curve in enumerate(curves):
        for visible, path in _arcs(curve, c, r):
            grid += f'<path class="qm-sphere-line{"" if visible else " is-behind"}{" qm-equator" if i == 0 else ""}" d="{path}"/>'
    axes = ''
    names = (((0, 0, 1), r'\ket0'), ((0, 0, -1), r'\ket1'), ((1, 0, 0), r'\ket+'),
             ((-1, 0, 0), r'\ket-'), ((0, 1, 0), r'\ket{+i}'), ((0, -1, 0), r'\ket{-i}'))
    for p, name in names:
        x, y = bproj(p, c, r)
        axes += f'<line class="qm-bloch-axis" x1="{f(c[0])}" y1="{f(c[1])}" x2="{f(x)}" y2="{f(y)}"/>'
        if labels:
            dx, dy = x - c[0], y - c[1]
            n = math.hypot(dx, dy) or 1
            lx, ly = c[0] + dx * (1 + 22 / n), c[1] + dy * (1 + 22 / n) + 5
            axes += label(lx, ly, name, 'qm-axis-label')
    return (f'<circle class="qm-sphere" cx="{f(c[0])}" cy="{f(c[1])}" r="{f(r)}"/>'
            f'<g class="qm-sphere-grid">{grid}</g>{axes}'
            f'<circle class="qm-origin" cx="{f(c[0])}" cy="{f(c[1])}" r="2.5"/>')


def bloch_attrs(c, r):
    basis = ','.join(f'{v:.6f}' for v in (*RIGHT, *UP, *FORWARD))
    return f'data-basis="{basis}" data-center="{f(c[0])},{f(c[1])}" data-radius="{f(r)}"'


def bvec(theta, phi):
    t, p = math.radians(theta), math.radians(phi)
    return (math.sin(t) * math.cos(p), math.sin(t) * math.sin(p), math.cos(t))


def bloch_state(v, c, r, cls='qm-a', dot=True):
    x, y = bproj(v, c, r)
    fx, fy = bproj((v[0], v[1], 0), c, r)
    out = (f'<line class="qm-guide" x1="{f(c[0])}" y1="{f(c[1])}" x2="{f(fx)}" y2="{f(fy)}"/>'
           f'<line class="qm-guide" x1="{f(x)}" y1="{f(y)}" x2="{f(fx)}" y2="{f(fy)}"/>'
           + arrow(c[0], c[1], x, y, cls))
    if dot:
        out += f'<circle class="qm-tip {cls}" cx="{f(x)}" cy="{f(y)}" r="4.5"/>'
    return out


def tip_tag(name, v, c, r, tex, cls=''):
    """A label beside a vector's tip, turned a right angle from the radial direction, so that it never lands on
    the axis labels, which sit beyond the tips of the six cardinal states."""
    x, y = bproj(v, c, r)
    return tag(name, *beside((x, y), c), tex, cls)


def beside(t, c):
    dx, dy = t[0] - c[0], t[1] - c[1]
    n = math.hypot(dx, dy)
    if n < 8:
        return t[0] + 18, t[1] - 12
    ux, uy = dx / n, dy / n
    return t[0] + ux * 6 - uy * 32, t[1] + uy * 6 + ux * 32 + 5


# ---------- the figures ----------

def phasor(fid):
    P = Plane(200, 200, 100)
    r1, a1, r2, a2 = 1.2, 30, 1.0, 50
    z = (r1 * math.cos(math.radians(a1)), r1 * math.sin(math.radians(a1)))
    w = (r2 * math.cos(math.radians(a2)), r2 * math.sin(math.radians(a2)))
    zw = (z[0] * w[0] - z[1] * w[1], z[0] * w[1] + z[1] * w[0])
    static = P.grid(-1, 1, (20, 20, 380, 380)) + P.circle() + label(388, 194, r'\operatorname{Re}', 'qm-small', 'end') + label(212, 30, r'\operatorname{Im}', 'qm-small', 'start') + label(P(1, 0)[0] + 6, P(1, 0)[1] + 16, '1', 'qm-small', 'start') + label(P(0, 1)[0] - 8, P(0, 1)[1] - 6, 'i', 'qm-small', 'end')
    dyn = (f'<path class="qm-arc qm-a" d="{arc_path(P, 0.35, 0, a1)}"/>'
           + P.arrow((0, 0), (z[0], -z[1]), 'qm-faint') + P.arrow((0, 0), w, 'qm-b') + P.arrow((0, 0), zw, 'qm-c') + P.arrow((0, 0), z, 'qm-a'))
    tags = (tag('z', *push(P(*z), P(0, 0), 14), 'z', 'qm-a') + tag('zbar', *push(P(z[0], -z[1]), P(0, 0), 14), r'\bar z', 'qm-faint')
            + tag('w', *push(P(*w), P(0, 0), 14), 'w', 'qm-b') + tag('zw', *push(P(*zw), P(0, 0), 14), 'zw', 'qm-c'))
    body = svg(fid, '0 0 400 400', 'Complex numbers as arrows in the plane',
               'The complex plane with the unit circle. The arrow z has length 1.2 and angle 30 degrees; its conjugate is its mirror image below the real axis. The arrow w has length 1 and angle 50 degrees. Their product zw has length 1.2, the product of the lengths, and angle 80 degrees, the sum of the angles.',
               static + layer(dyn) + tags)
    ctl = controls(slider('r1', r'\(\lvert z\rvert\)', 0.2, 1.5, 0.05, r1) + slider('a1', r'\(\arg z\)', -180, 180, 'any', a1, '°'),
                   slider('r2', r'\(\lvert w\rvert\)', 0.2, 1.2, 0.05, r2) + slider('a2', r'\(\arg w\)', -180, 180, 1, a2, '°'),
                   button('play', 'Rotate z by phase factors'))
    return body, ctl + readout()


def arc_path(P, rad, a0, a1):
    pts = []
    n = max(2, int(abs(a1 - a0) / 4) + 2)
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / (n - 1))
        pts.append(P(rad * math.cos(a), rad * math.sin(a)))
    return 'M' + 'L'.join(f'{f(x)} {f(y)}' for x, y in pts)


BASES = {'standard': ((1, 0), (0, 1)), 'skewed': ((1, 0.4), (0.5, 1.1)), 'narrow': ((1, 0.25), (0.9, 0.7))}


def lattice(P, b1, b2, cls='qm-lattice', k=6):
    out = ''
    for i in range(-k, k + 1):
        for a, b in ((b1, b2), (b2, b1)):
            p, q = P(i * a[0] - 8 * b[0], i * a[1] - 8 * b[1]), P(i * a[0] + 8 * b[0], i * a[1] + 8 * b[1])
            out += f'<line class="{cls}" x1="{f(p[0])}" y1="{f(p[1])}" x2="{f(q[0])}" y2="{f(q[1])}"/>'
    return out


def combination(fid):
    P = Plane(200, 210, 60)
    b1, b2 = BASES['standard']
    c1, c2 = 1.5, 1.0
    v = (c1 * b1[0] + c2 * b2[0], c1 * b1[1] + c2 * b2[1])
    m = (c1 * b1[0], c1 * b1[1])
    dyn = (f'<g clip-path="url(#{fid}-clip)">{lattice(P, b1, b2)}</g>'
           + P.arrow((0, 0), m, 'qm-a') + P.arrow(m, v, 'qm-b') + P.arrow((0, 0), b1, 'qm-basis', 7) + P.arrow((0, 0), b2, 'qm-basis', 7) + P.arrow((0, 0), v, 'qm-c'))
    tags = (tag('b1', *push(P(*b1), P(0, 0), 13), r'b_1', 'qm-ink') + tag('b2', *push(P(*b2), P(0, 0), 13), r'b_2', 'qm-ink')
            + tag('v', *push(P(*v), P(0, 0), 14), 'v', 'qm-c'))
    body = svg(fid, '0 0 400 400', 'A vector as a combination of basis vectors',
               'The plane with the basis b1 = (1, 0), b2 = (0, 1). The vector v = 1.5 b1 + 1 b2 is reached by walking 1.5 steps along b1 and then 1 step along b2. The grid lines are the lines of constant coordinate for this basis.',
               f'<defs><clipPath id="{fid}-clip"><rect x="10" y="10" width="380" height="380"/></clipPath></defs>'
               f'<rect class="qm-frame" x="10" y="10" width="380" height="380"/>' + layer(dyn) + tags)
    ctl = controls(slider('c1', r'\(c_1\)', -2, 2, 0.05, c1) + slider('c2', r'\(c_2\)', -2, 2, 0.05, c2),
                   select('basis', 'Basis', (('standard', 'Standard basis'), ('skewed', 'A skewed basis'), ('narrow', 'A nearly parallel basis')), 'standard')
                   + '<span class="qm-note">Changing the basis keeps \\(v\\) fixed and recomputes its coordinates.</span>')
    return body, ctl + readout()


def projection(fid):
    P = Plane(200, 250, 110)
    al, be, ln = 20, 70, 1.3
    u = (math.cos(math.radians(al)), math.sin(math.radians(al)))
    v = (ln * math.cos(math.radians(be)), ln * math.sin(math.radians(be)))
    ip = u[0] * v[0] + u[1] * v[1]
    p = (ip * u[0], ip * u[1])
    line = (P(-1.8 * u[0], -1.8 * u[1]), P(1.8 * u[0], 1.8 * u[1]))
    dyn = (f'<line class="qm-span" x1="{f(line[0][0])}" y1="{f(line[0][1])}" x2="{f(line[1][0])}" y2="{f(line[1][1])}"/>'
           f'<line class="qm-perp" x1="{f(P(*v)[0])}" y1="{f(P(*v)[1])}" x2="{f(P(*p)[0])}" y2="{f(P(*p)[1])}"/>'
           + P.arrow((0, 0), p, 'qm-c') + P.arrow((0, 0), u, 'qm-a') + P.arrow((0, 0), v, 'qm-b')
           + bars(ip, ln))
    tags = (tag('u', *push(P(*u), P(0, 0), 14), 'u', 'qm-a') + tag('v', *push(P(*v), P(0, 0), 14), 'v', 'qm-b')
            + tag('p', *proj_label(P, u, v, p), r'\braket{u}{v}\,u', 'qm-c'))
    static = (f'<rect class="qm-frame" x="10" y="90" width="380" height="300"/>'
              + label(16, 34, r'\lvert\braket{u}{v}\rvert', 'qm-small', 'start') + label(16, 66, r'\lVert u\rVert\,\lVert v\rVert', 'qm-small', 'start'))
    body = svg(fid, '0 0 400 400', 'Projection of one vector onto another',
               f'A unit vector u at 20 degrees and a vector v of length 1.3 at 70 degrees. Dropping a perpendicular from v onto the line through u gives the projection, of length {ip:.2f}. The two bars at the top compare the absolute inner product {ip:.2f} with the product of lengths 1.30; the first is never longer.',
               static + layer(dyn) + tags)
    ctl = controls(slider('alpha', r'Direction of \(u\)', 0, 180, 1, al, '°') + slider('beta', r'Direction of \(v\)', 0, 360, 1, be, '°'),
                   slider('len', r'\(\lVert v\rVert\)', 0.3, 1.6, 0.05, ln))
    return body, ctl + readout()


def proj_label(P, u, v, p):
    mx, my = P(p[0] / 2, p[1] / 2)
    dx, dy = P(*v)[0] - P(*p)[0], P(*v)[1] - P(*p)[1]
    n = math.hypot(dx, dy)
    if n < 4:
        dx, dy, n = u[1], u[0], 1
    return mx - dx / n * 22, my - dy / n * 22 + 5


def bars(ip, prod):
    x0, k = 120, 150
    return (f'<rect class="qm-bar qm-c" x="{x0}" y="22" width="{f(abs(ip) * k)}" height="16"/>'
            f'<rect class="qm-bar qm-ink" x="{x0}" y="54" width="{f(prod * k)}" height="16"/>')


def gram(fid):
    P = Plane(130, 270, 100)
    v1, v2 = GRAM_V1, gram_v2(57)
    dyn = gram_marks(P, v1, v2, 0)
    tags = (tag('v1', *push(P(*v1), P(0, 0), 14), 'v_1', 'qm-a') + tag('v2', *push(P(*v2), P(0, 0), 14), 'v_2', 'qm-b')
            + ''.join(tag(n, -50, -50, t, c + ' qm-hidden') for n, t, c in (('e1', 'e_1', 'qm-a'), ('e2', 'e_2', 'qm-c'), ('w2', 'w_2', 'qm-c'))))
    body = svg(fid, '0 0 400 330', 'Gram–Schmidt orthonormalisation in the plane',
               'Two independent vectors v1 and v2 drawn from a common origin, with the unit circle for reference. The steps that follow normalise v1 to e1, subtract from v2 its projection on e1 to obtain w2, and normalise w2 to e2.',
               P.circle(1, 'qm-unit') + P.grid(0, 0, (10, 10, 390, 320)) + layer(dyn) + tags)
    steps = ''.join(f'<p class="qm-step" data-step="{i}"{"" if i == 0 else " hidden"}>{t}</p>' for i, t in enumerate((
        r'Step 0. Two independent vectors \(v_1\) and \(v_2\), neither of unit length, not orthogonal.',
        r'Step 1. Normalise the first: \(e_1=v_1/\lVert v_1\rVert\).',
        r'Step 2. Remove from \(v_2\) its component along \(e_1\): \(w_2=v_2-\braket{e_1}{v_2}\,e_1\), which is orthogonal to \(e_1\).',
        r'Step 3. Normalise the remainder: \(e_2=w_2/\lVert w_2\rVert\). Now \(\{e_1,e_2\}\) is orthonormal and spans the same plane.')))
    ctl = controls(button('prev', 'Previous step') + button('next', 'Next step') + button('play', 'Play all steps'),
                   slider('angle', r'Direction of \(v_2\)', 30, 150, 1, 57, '°'))
    return body, ctl + f'<div class="qm-steps">{steps}</div>' + readout()


GRAM_V1, GRAM_L2 = (1.6, 0.5), 1.65


def gram_v2(angle):
    return (GRAM_L2 * math.cos(math.radians(angle)), GRAM_L2 * math.sin(math.radians(angle)))


def gram_vectors(v1, v2):
    n1 = math.hypot(*v1)
    e1 = (v1[0] / n1, v1[1] / n1)
    ip = e1[0] * v2[0] + e1[1] * v2[1]
    w2 = (v2[0] - ip * e1[0], v2[1] - ip * e1[1])
    n2 = math.hypot(*w2)
    e2 = (w2[0] / n2, w2[1] / n2)
    return e1, ip, w2, e2


def gram_marks(P, v1, v2, step):
    e1, ip, w2, e2 = gram_vectors(v1, v2)
    return P.arrow((0, 0), v1, 'qm-a') + P.arrow((0, 0), v2, 'qm-b')


MATRICES = {'shear': (1, 1, 0, 1), 'rotation': (0.5, -0.866, 0.866, 0.5), 'reflection': (1, 0, 0, -1),
            'stretch': (1.6, 0, 0, 0.5), 'projection': (1, 0, 0, 0), 'symmetric': (1.25, 0.75, 0.75, 1.25)}


def transformed_grid(P, m, k=4):
    a, b, c, d = m
    out = ''
    for i in range(-k, k + 1):
        for (x0, y0, x1, y1) in ((i, -k, i, k), (-k, i, k, i)):
            p = P(a * x0 + b * y0, c * x0 + d * y0)
            q = P(a * x1 + b * y1, c * x1 + d * y1)
            out += f'<line class="{"qm-axis" if i == 0 else "qm-lattice"}" x1="{f(p[0])}" y1="{f(p[1])}" x2="{f(q[0])}" y2="{f(q[1])}"/>'
    return out


def image_circle(P, m, n=72):
    a, b, c, d = m
    pts = [P(a * math.cos(t) + b * math.sin(t), c * math.cos(t) + d * math.sin(t)) for t in (2 * math.pi * i / n for i in range(n))]
    return 'M' + 'L'.join(f'{f(x)} {f(y)}' for x, y in pts) + 'Z'


def matrix_map(fid):
    P = Plane(200, 200, 55)
    m = MATRICES['shear']
    a, b, c, d = m
    sq = [P(0, 0), P(a, c), P(a + b, c + d), P(b, d)]
    dyn = (f'<g clip-path="url(#{fid}-clip)">{transformed_grid(P, m)}</g>'
           f'<polygon class="qm-cell" points="{" ".join(f"{f(x)},{f(y)}" for x, y in sq)}"/>'
           f'<path class="qm-image" d="{image_circle(P, m)}"/>'
           + P.arrow((0, 0), (a, c), 'qm-a') + P.arrow((0, 0), (b, d), 'qm-b'))
    tags = tag('e1', *push(P(a, c), P(0, 0), 16), r'Ae_1', 'qm-a') + tag('e2', *push(P(b, d), P(0, 0), 16), r'Ae_2', 'qm-b')
    body = svg(fid, '0 0 400 400', 'A linear map acting on the whole plane',
               'The shear with matrix rows (1, 1) and (0, 1) applied to the plane. Grid lines stay parallel and evenly spaced. The first basis vector stays where it is; the second is carried to (1, 1). The unit square becomes a parallelogram of area 1, the determinant, and the unit circle becomes an ellipse.',
               f'<defs><clipPath id="{fid}-clip"><rect x="10" y="10" width="380" height="380"/></clipPath></defs>'
               f'<rect class="qm-frame" x="10" y="10" width="380" height="380"/>{P.circle(1, "qm-unit")}' + layer(dyn) + tags)
    entries = ''.join(f'<label class="qm-entry"><span class="visually-hidden">Matrix entry {n}</span><input type="number" name="{n}" step="0.1" min="-3" max="3" value="{v:g}"></label>'
                      for n, v in zip(('a', 'b', 'c', 'd'), m))
    ctl = controls(select('preset', 'Matrix', (('shear', 'Shear'), ('rotation', 'Rotation by 60°'), ('reflection', 'Reflection'), ('stretch', 'Stretch'), ('projection', 'Projection'), ('symmetric', 'Symmetric')), 'shear')
                   + f'<span class="qm-matrix" role="group" aria-label="Matrix entries">\\(A=\\)<span class="qm-matrix-grid">{entries}</span></span>',
                   slider('t', 'Progress of the map', 0, 1, 0.01, 1) + button('play', 'Animate from the identity'))
    return body, ctl + readout()


def eigen(fid):
    P = Plane(200, 200, 55)
    m = (2, 1, 1, 2)
    t = 20
    dyn = eigen_marks(P, m, t)
    x = (math.cos(math.radians(t)), math.sin(math.radians(t)))
    ax = (m[0] * x[0] + m[1] * x[1], m[2] * x[0] + m[3] * x[1])
    tags = tag('x', *push(P(*x), P(0, 0), 14), 'x', 'qm-a') + tag('ax', *push(P(*ax), P(0, 0), 14), 'Ax', 'qm-b')
    body = svg(fid, '0 0 400 400', 'Searching for directions that a matrix keeps',
               'The symmetric matrix with rows (2, 1) and (1, 2). A unit vector x at 20 degrees and its image Ax, which points in a different direction. The dashed lines at 45 and 135 degrees are the eigenvector directions, along which Ax is a multiple of x: by 3 and by 1. The faint ellipse is the image of the unit circle.',
               f'<rect class="qm-frame" x="10" y="10" width="380" height="380"/>{P.circle(1, "qm-unit")}' + P.grid(0, 0, (10, 10, 390, 390)) + layer(dyn) + tags)
    ctl = controls(select('preset', 'Matrix', (('symmetric', 'Symmetric: rows (2, 1), (1, 2)'), ('pauli', 'Pauli X: rows (0, 1), (1, 0)'), ('shear', 'Shear: rows (1, 1), (0, 1)'), ('rotation', 'Rotation by 90°'), ('diagonal', 'Diagonal: 2 and 1/2')), 'symmetric'),
                   slider('t', r'Direction of \(x\)', 0, 360, 'any', t, '°') + button('play', 'Turn x around the circle'))
    return body, ctl + readout()


EIGEN = {'symmetric': (2, 1, 1, 2), 'pauli': (0, 1, 1, 0), 'shear': (1, 1, 0, 1), 'rotation': (0, -1, 1, 0), 'diagonal': (2, 0, 0, 0.5)}


def real_eigenlines(m):
    a, b, c, d = m
    tr, det = a + d, a * d - b * c
    disc = tr * tr / 4 - det
    if disc < -1e-12:
        return []
    out = []
    for lam in sorted({tr / 2 + math.sqrt(max(disc, 0)), tr / 2 - math.sqrt(max(disc, 0))}):
        if abs(b) > 1e-9:
            v = (b, lam - a)
        elif abs(c) > 1e-9:
            v = (lam - d, c)
        else:
            v = (1, 0) if abs(lam - a) < 1e-9 else (0, 1)
        n = math.hypot(*v)
        out.append((lam, (v[0] / n, v[1] / n)))
    if abs(b) < 1e-9 and abs(c) < 1e-9 and abs(a - d) < 1e-9:
        return [(a, (1, 0))]
    return out


def eigen_marks(P, m, t):
    a, b, c, d = m
    x = (math.cos(math.radians(t)), math.sin(math.radians(t)))
    ax = (a * x[0] + b * x[1], c * x[0] + d * x[1])
    out = f'<path class="qm-image" d="{image_circle(P, m)}"/>'
    for lam, v in real_eigenlines(m):
        p, q = P(-3.4 * v[0], -3.4 * v[1]), P(3.4 * v[0], 3.4 * v[1])
        out += f'<line class="qm-eigenline" x1="{f(p[0])}" y1="{f(p[1])}" x2="{f(q[0])}" y2="{f(q[1])}"/>'
    return out + P.arrow((0, 0), ax, 'qm-b') + P.arrow((0, 0), x, 'qm-a')


def amplitudes(theta, phi, gamma):
    t = math.radians(theta) / 2
    return (math.cos(t), math.radians(gamma)), (math.sin(t), math.radians(gamma + phi))


def bloch_fig(fid):
    c, r = (200, 200), 150
    th, ph, ga = 60, 30, 0
    v = bvec(th, ph)
    anti = (-v[0], -v[1], -v[2])
    ax, ay = bproj(anti, c, r)
    dyn = (f'<circle class="qm-antipode" cx="{f(ax)}" cy="{f(ay)}" r="4"/>' + bloch_state(v, c, r)
           + amp_marks(th, ph, ga))
    static = bloch_base(c, r) + amp_frame()
    tags = tip_tag('psi', v, c, r, r'\ket\psi', 'qm-a') + tip_tag('perp', anti, c, r, r'\ket{\psi^\perp}', 'qm-faint')
    body = svg(fid, '0 0 640 400', 'A qubit state on the Bloch sphere, with its two amplitudes',
               'Left: the Bloch sphere with the state at polar angle 60 degrees and azimuth 30 degrees, and a faint point at the opposite end of the diameter for the orthogonal state. Right: the two amplitudes as arrows in small complex planes, alpha = cos 30 degrees and beta = sin 30 degrees times a phase of 30 degrees, and bars for the probabilities 0.75 and 0.25.',
               static + layer(dyn) + tags, 'qm-wide')
    presets = ''.join(button(f'preset:{t}:{p}', rf'\({k}\)', f'Preset {a}') for k, a, t, p in (
        (r'\ket0', '|0⟩', 0, 0), (r'\ket1', '|1⟩', 180, 0), (r'\ket+', '|+⟩', 90, 0), (r'\ket-', '|−⟩', 90, 180), (r'\ket{+i}', '|+i⟩', 90, 90), (r'\ket{-i}', '|−i⟩', 90, 270)))
    ctl = controls(slider('theta', r'\(\theta\)', 0, 180, 1, th, '°') + slider('phi', r'\(\varphi\)', 0, 360, 1, ph, '°'),
                   slider('gamma', r'Global phase \(\gamma\)', 0, 360, 1, ga, '°'),
                   '<span class="qm-note">States:</span>' + presets)
    return body, ctl + readout()


AMP = ((440, 120), (570, 120))
AMP_R = 50


def amp_frame():
    out = ''
    for (x, y), name in zip(AMP, (r'\alpha', r'\beta')):
        out += (f'<circle class="qm-unit" cx="{x}" cy="{y}" r="{AMP_R}"/>'
                f'<line class="qm-grid" x1="{x - AMP_R - 6}" y1="{y}" x2="{x + AMP_R + 6}" y2="{y}"/>'
                f'<line class="qm-grid" x1="{x}" y1="{y - AMP_R - 6}" x2="{x}" y2="{y + AMP_R + 6}"/>'
                + label(x, y + AMP_R + 24, name, 'qm-label'))
    out += f'<line class="qm-axis" x1="400" y1="360" x2="620" y2="360"/>'
    out += label(440, 384, r'\lvert\alpha\rvert^2', 'qm-small') + label(570, 384, r'\lvert\beta\rvert^2', 'qm-small')
    out += f'<line class="qm-grid" x1="400" y1="250" x2="620" y2="250"/>' + label(396, 254, '1', 'qm-small', 'end')
    return out


def amp_marks(theta, phi, gamma):
    (ra, pa), (rb, pb) = amplitudes(theta, phi, gamma)
    out = ''
    for (x, y), rr, pp, cls in ((AMP[0], ra, pa, 'qm-a'), (AMP[1], rb, pb, 'qm-b')):
        out += arrow(x, y, x + AMP_R * rr * math.cos(pp), y - AMP_R * rr * math.sin(pp), cls, 7)
    for (x, _), p, cls in ((AMP[0], ra * ra, 'qm-a'), (AMP[1], rb * rb, 'qm-b')):
        out += f'<rect class="qm-bar {cls}" x="{x - 22}" y="{f(360 - 110 * p)}" width="44" height="{f(110 * p)}"/>'
    return out


AXES = {'z': ((0, 0, 1), r'Z'), 'x': ((1, 0, 0), r'X'), 'y': ((0, 1, 0), r'Y')}


def measure(fid):
    c, r = (200, 200), 150
    th, ph = 60, 0
    v = bvec(th, ph)
    m = (0, 0, 1)
    dyn = axis_marks(m, c, r) + bloch_state(v, c, r) + hist_marks(0, 0, (1 + v[2]) / 2)
    tags = tip_tag('psi', v, c, r, r'\ket\psi', 'qm-a')
    static = bloch_base(c, r) + hist_frame()
    body = svg(fid, '0 0 640 400', 'Measuring a qubit along an axis',
               'Left: the Bloch sphere with the state at polar angle 60 degrees and the measurement axis along z, drawn as a thick diameter. Right: an empty histogram for the outcomes +1 and −1, with dashed marks at the predicted probabilities 0.75 and 0.25.',
               static + layer(dyn) + tags, 'qm-wide')
    ctl = controls(slider('theta', r'State \(\theta\)', 0, 180, 1, th, '°') + slider('phi', r'State \(\varphi\)', 0, 360, 1, ph, '°'),
                   select('axis', 'Measure', (('z', 'Z, the computational basis'), ('x', 'X, the basis |+⟩, |−⟩'), ('y', 'Y, the basis |+i⟩, |−i⟩')), 'z'),
                   button('once', 'Measure once') + button('many', 'Measure 200 fresh copies') + button('reset', 'Prepare again and clear'))
    return body, ctl + readout()


def axis_marks(m, c, r):
    p, q = bproj(m, c, r), bproj((-m[0], -m[1], -m[2]), c, r)
    return (f'<line class="qm-maxis" x1="{f(q[0])}" y1="{f(q[1])}" x2="{f(p[0])}" y2="{f(p[1])}"/>'
            f'<circle class="qm-pole qm-plus" cx="{f(p[0])}" cy="{f(p[1])}" r="6"/><circle class="qm-pole qm-minus" cx="{f(q[0])}" cy="{f(q[1])}" r="6"/>')


HIST = (440, 570)


def hist_frame():
    out = f'<line class="qm-axis" x1="400" y1="340" x2="620" y2="340"/><line class="qm-grid" x1="400" y1="100" x2="620" y2="100"/>'
    out += label(396, 104, '1', 'qm-small', 'end') + label(396, 344, '0', 'qm-small', 'end')
    out += label(HIST[0], 364, '+1', 'qm-label') + label(HIST[1], 364, '-1', 'qm-label')
    out += label(510, 60, r'\text{frequency of each outcome}', 'qm-small')
    return out


def hist_marks(plus, minus, p):
    n = plus + minus
    out = ''
    for x, k, q, cls in ((HIST[0], plus, p, 'qm-a'), (HIST[1], minus, 1 - p, 'qm-b')):
        h = 240 * (k / n if n else 0)
        out += f'<rect class="qm-bar {cls}" x="{x - 30}" y="{f(340 - h)}" width="60" height="{f(h)}"/>'
        out += f'<line class="qm-expect" x1="{x - 40}" y1="{f(340 - 240 * q)}" x2="{x + 40}" y2="{f(340 - 240 * q)}"/>'
        out += f'<text class="qm-count" x="{x}" y="{f(334 - h)}" text-anchor="middle">{k}</text>'
    return out


def rotate(v, n, a):
    """Rotate v about the unit axis n by angle a (Rodrigues)."""
    c, s = math.cos(a), math.sin(a)
    d = sum(x * y for x, y in zip(n, v))
    cr = (n[1] * v[2] - n[2] * v[1], n[2] * v[0] - n[0] * v[2], n[0] * v[1] - n[1] * v[0])
    return tuple(v[i] * c + cr[i] * s + n[i] * d * (1 - c) for i in range(3))


PLOT = (400, 80, 620, 320)  # x0, y0, x1, y1 of the p_1(t) plot; time runs over two full turns


def precession(fid):
    c, r = (200, 200), 150
    tilt, start = 90, 0
    n = (math.sin(math.radians(tilt)), 0, math.cos(math.radians(tilt)))
    v0 = bvec(start, 0)
    dyn = prec_marks(n, v0, 0, c, r)
    static = bloch_base(c, r) + plot_frame()
    tags = tip_tag('psi', v0, c, r, r'\ket{\psi(t)}', 'qm-a') + tip_tag('n', n, c, r, r'\hat n', 'qm-green')
    body = svg(fid, '0 0 640 400', 'Precession of a qubit about the axis of its Hamiltonian',
               'Left: the Bloch sphere with the rotation axis n along x and the state starting at the north pole. Its orbit is the great circle through the poles, perpendicular to the axis. Right: the probability of outcome 1 against time, oscillating between 0 and 1 over two periods.',
               static + layer(dyn) + tags, 'qm-wide')
    ctl = controls(slider('tilt', r'Axis tilt from \(z\)', 0, 90, 1, tilt, '°') + slider('start', r'Initial \(\theta\)', 0, 180, 1, start, '°'),
                   button('play', 'Play') + button('reset', 'Back to t = 0'))
    return body, ctl + readout()


def plot_frame():
    x0, y0, x1, y1 = PLOT
    out = f'<line class="qm-axis" x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}"/><line class="qm-axis" x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}"/>'
    out += f'<line class="qm-grid" x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}"/>'
    out += label(x0 - 6, y0 + 4, '1', 'qm-small', 'end') + label(x0 - 6, y1 + 4, '0', 'qm-small', 'end')
    out += label(x1, y1 + 22, 't', 'qm-small', 'end') + label(x0 + 4, y0 - 14, r'p_1(t)', 'qm-small', 'start')
    for k in (1, 2):
        x = x0 + (x1 - x0) * k / 2
        out += f'<line class="qm-grid" x1="{f(x)}" y1="{y0}" x2="{f(x)}" y2="{y1}"/>' + label(x - 2 if k == 2 else x, y1 + 22, rf'{k}T', 'qm-small', 'end' if k == 2 else 'middle')
    return out


def prec_marks(n, v0, phase, c, r):
    x0, y0, x1, y1 = PLOT
    orbit, curve = [], []
    for i in range(121):
        a = 4 * math.pi * i / 120
        v = rotate(v0, n, a)
        if i <= 60:
            orbit.append((bproj(v, c, r), front(v)))
        curve.append((x0 + (x1 - x0) * i / 120, y1 - (y1 - y0) * (1 - v[2]) / 2))
    path = 'M' + 'L'.join(f'{f(x)} {f(y)}' for (x, y), _ in orbit)
    cpath = 'M' + 'L'.join(f'{f(x)} {f(y)}' for x, y in curve)
    v = rotate(v0, n, phase)
    nx, ny = bproj(n, c, r)
    mx, my = bproj((-n[0], -n[1], -n[2]), c, r)
    px = x0 + (x1 - x0) * phase / (4 * math.pi)
    py = y1 - (y1 - y0) * (1 - v[2]) / 2
    return (f'<line class="qm-naxis" x1="{f(mx)}" y1="{f(my)}" x2="{f(nx)}" y2="{f(ny)}"/>'
            f'<circle class="qm-npole" cx="{f(nx)}" cy="{f(ny)}" r="5"/>'
            f'<path class="qm-orbit" d="{path}"/><path class="qm-curve" d="{cpath}"/>'
            + bloch_state(v, c, r)
            + f'<line class="qm-now" x1="{f(px)}" y1="{y0}" x2="{f(px)}" y2="{y1}"/><circle class="qm-tip qm-a" cx="{f(px)}" cy="{f(py)}" r="5"/>')


def two_qubit(fid):
    amps = (1.0, 0.0, 0.0, 0.0)
    dyn = two_marks(amps)
    static = two_frame()
    body = svg(fid, '0 0 640 360', 'Two-qubit amplitudes as a matrix, its Schmidt coefficients, and the states of the parts',
               'Left: the four amplitudes of a two-qubit state arranged as a two by two matrix, rows for qubit A and columns for qubit B; the state shown is |00⟩, with all weight in the top left cell. Middle: its Schmidt coefficients, one equal to 1 and one 0, so the state is a product. Right: the Bloch vectors of the two qubits on their own, both of full length pointing to |0⟩.',
               static + layer(dyn), 'qm-wide')
    sliders = ''.join(slider(n, rf'\(a_{{{n[1:]}}}\)', -1, 1, 0.01, v) for n, v in zip(('a00', 'a01', 'a10', 'a11'), amps))
    presets = ''.join(button(f'preset:{k}', rf'\({t}\)', f'Preset {a}') for k, t, a in (
        ('00', r'\ket{00}', '|00⟩'), ('0+', r'\ket0\ket+', '|0⟩|+⟩'), ('phi', r'\ket{\Phi^+}', 'Φ+'), ('psi', r'\ket{\Psi^-}', 'Ψ−'), ('part', r'\tfrac{\sqrt3}{2}\ket{00}+\tfrac12\ket{11}', 'partly entangled')))
    ctl = controls(sliders, '<span class="qm-note">States:</span>' + presets, button('play', 'Entangle: rotate from |00⟩ to |Φ⁺⟩'))
    return body, ctl + readout()


TQ = (70, 70, 110)  # left, top and cell size of the amplitude matrix
DISCS = ((490, 180), (596, 180))
DISC_R = 42


def two_frame():
    x, y, s = TQ
    out = ''
    for i in range(2):
        for j in range(2):
            out += f'<rect class="qm-cellframe" x="{x + j * s}" y="{y + i * s}" width="{s}" height="{s}"/>'
            out += label(x + j * s + s / 2, y + i * s + s - 8, rf'\ket{{{i}{j}}}', 'qm-tiny')
    out += label(x + s, y - 34, r'\text{qubit } B', 'qm-small') + label(x - 30, y + s - 14, r'\text{qubit}', 'qm-small', 'end')
    for j in range(2):
        out += label(x + j * s + s / 2, y - 10, str(j), 'qm-small')
    for i in range(2):
        out += label(x - 12, y + i * s + s / 2 + 5, str(i), 'qm-small', 'end')
    out += label(x - 30, y + s + 5, r'A', 'qm-small', 'end')
    out += f'<line class="qm-axis" x1="320" y1="290" x2="430" y2="290"/>' + label(375, 48, r'\text{Schmidt weights}', 'qm-small') + label(345, 314, r'\lambda_1^2', 'qm-small') + label(405, 314, r'\lambda_2^2', 'qm-small')
    out += f'<line class="qm-grid" x1="320" y1="70" x2="430" y2="70"/>'
    for (cx, cy), name in zip(DISCS, (r'\rho_A', r'\rho_B')):
        out += (f'<circle class="qm-sphere" cx="{cx}" cy="{cy}" r="{DISC_R}"/>'
                f'<line class="qm-grid" x1="{cx - DISC_R}" y1="{cy}" x2="{cx + DISC_R}" y2="{cy}"/>'
                f'<line class="qm-grid" x1="{cx}" y1="{cy - DISC_R}" x2="{cx}" y2="{cy + DISC_R}"/>'
                + label(cx, cy + DISC_R + 26, name, 'qm-label') + label(cx, cy - DISC_R - 8, r'z', 'qm-tiny'))
    return out


def svd2(a, b, c, d):
    """Singular values of the real 2 × 2 matrix [[a, b], [c, d]], largest first."""
    s1 = a * a + b * b + c * c + d * d
    det = a * d - b * c
    disc = math.sqrt(max(s1 * s1 / 4 - det * det, 0))
    return math.sqrt(s1 / 2 + disc), math.sqrt(max(s1 / 2 - disc, 0))


def two_marks(amps):
    a, b, c, d = amps
    n = math.sqrt(a * a + b * b + c * c + d * d) or 1
    a, b, c, d = a / n, b / n, c / n, d / n
    x, y, s = TQ
    out = ''
    for i, j, v in ((0, 0, a), (0, 1, b), (1, 0, c), (1, 1, d)):
        side = (s - 26) * abs(v)
        cx, cy = x + j * s + s / 2, y + i * s + s / 2 - 6
        out += f'<rect class="qm-amp {"qm-a" if v >= 0 else "qm-b"}" x="{f(cx - side / 2)}" y="{f(cy - side / 2)}" width="{f(side)}" height="{f(side)}"/>'
    s1, s2 = svd2(a, b, c, d)
    for k, lam in enumerate((s1 * s1, s2 * s2)):
        h = 220 * lam
        out += f'<rect class="qm-bar qm-c" x="{330 + 60 * k}" y="{f(290 - h)}" width="30" height="{f(h)}"/>'
    rA = (2 * (a * c + b * d), a * a + b * b - c * c - d * d)
    rB = (2 * (a * b + c * d), a * a + c * c - b * b - d * d)
    for (cx, cy), (rx, rz), cls in ((DISCS[0], rA, 'qm-a'), (DISCS[1], rB, 'qm-b')):
        out += arrow(cx, cy, cx + DISC_R * rx, cy - DISC_R * rz, cls, 7)
        out += f'<circle class="qm-tip {cls}" cx="{f(cx + DISC_R * rx)}" cy="{f(cy - DISC_R * rz)}" r="3.5"/>'
    return out


def ball(fid):
    c, r = (200, 200), 150
    t1, p1, t2, p2, p = 0, 0, 90, 0, 0.5
    dyn = ball_marks(bvec(t1, p1), bvec(t2, p2), p, c, r) + rho_marks(bvec(t1, p1), bvec(t2, p2), p)
    static = bloch_base(c, r) + rho_frame()
    body = svg(fid, '0 0 640 400', 'Mixtures of qubit states inside the Bloch ball',
               'Left: the Bloch ball with two pure states, |0⟩ at the north pole and |+⟩ on the equator, joined by a chord. The equal mixture is the midpoint of the chord, inside the ball. A second, dashed chord through the same point joins the two antipodal states that are its eigenvectors. Right: the density matrix of the mixture, its purity and its eigenvalues.',
               static + layer(dyn) + tip_tag('r1', bvec(t1, p1), c, r, r'\psi_1', 'qm-a') + tip_tag('r2', bvec(t2, p2), c, r, r'\psi_2', 'qm-b'), 'qm-wide')
    ctl = controls(slider('t1', r'\(\psi_1\): \(\theta\)', 0, 180, 1, t1, '°') + slider('p1', r'\(\varphi\)', 0, 360, 1, p1, '°'),
                   slider('t2', r'\(\psi_2\): \(\theta\)', 0, 180, 1, t2, '°') + slider('p2', r'\(\varphi\)', 0, 360, 1, p2, '°'),
                   slider('p', r'Weight \(p\) of \(\psi_1\)', 0, 1, 0.01, p) + button('play', 'Sweep the weight'))
    return body, ctl + readout()


def ball_marks(r1, r2, p, c, rad):
    m = tuple(p * a + (1 - p) * b for a, b in zip(r1, r2))
    out = ''
    A, B = bproj(r1, c, rad), bproj(r2, c, rad)
    out += f'<line class="qm-chord" x1="{f(A[0])}" y1="{f(A[1])}" x2="{f(B[0])}" y2="{f(B[1])}"/>'
    n = math.sqrt(sum(x * x for x in m))
    if n > 1e-6:
        u = tuple(x / n for x in m)
        E, F = bproj(u, c, rad), bproj(tuple(-x for x in u), c, rad)
        out += (f'<line class="qm-eigenchord" x1="{f(E[0])}" y1="{f(E[1])}" x2="{f(F[0])}" y2="{f(F[1])}"/>'
                f'<circle class="qm-antipode" cx="{f(E[0])}" cy="{f(E[1])}" r="4"/><circle class="qm-antipode" cx="{f(F[0])}" cy="{f(F[1])}" r="4"/>')
    M = bproj(m, c, rad)
    out += (f'<circle class="qm-tip qm-a" cx="{f(A[0])}" cy="{f(A[1])}" r="5"/><circle class="qm-tip qm-b" cx="{f(B[0])}" cy="{f(B[1])}" r="5"/>'
            + arrow(c[0], c[1], M[0], M[1], 'qm-c') + f'<circle class="qm-mix" cx="{f(M[0])}" cy="{f(M[1])}" r="6"/>')
    return out


RHO = (430, 70, 80)


def rho_frame():
    x, y, s = RHO
    out = label(x - 22, y + s + 5, r'\rho=', 'qm-label', 'end')
    out += f'<path class="qm-bracket" d="M{x - 6} {y}h-6v{2 * s}h6M{x + 2 * s + 6} {y}h6v{2 * s}h-6"/>'
    out += f'<line class="qm-axis" x1="420" y1="350" x2="620" y2="350"/>' + label(455, 372, r'\lambda_+', 'qm-small') + label(525, 372, r'\lambda_-', 'qm-small') + label(595, 372, r'\tr\rho^2', 'qm-small')
    out += f'<line class="qm-grid" x1="420" y1="260" x2="620" y2="260"/>' + label(416, 264, '1', 'qm-small', 'end')
    return out


def rho_marks(r1, r2, p):
    m = tuple(p * a + (1 - p) * b for a, b in zip(r1, r2))
    x, y, s = RHO
    entries = (f'{(1 + m[2]) / 2:.3f}', cx_text(m[0] / 2, -m[1] / 2), cx_text(m[0] / 2, m[1] / 2), f'{(1 - m[2]) / 2:.3f}')
    out = ''
    for k, t in enumerate(entries):
        i, j = divmod(k, 2)
        out += f'<text class="qm-entry-text" x="{f(x + j * s + s / 2)}" y="{f(y + i * s + s / 2 + 5)}" text-anchor="middle">{t}</text>'
    n = math.sqrt(sum(v * v for v in m))
    for k, val in enumerate(((1 + n) / 2, (1 - n) / 2, (1 + n * n) / 2)):
        h = 90 * val
        out += f'<rect class="qm-bar {("qm-c", "qm-c", "qm-ink")[k]}" x="{440 + 70 * k}" y="{f(350 - h)}" width="34" height="{f(h)}"/>'
    return out


def cx_text(re, im):
    if abs(im) < 5e-4:
        return f'{re:.3f}'
    return f'{re:.3f}{"−" if im < 0 else "+"}{abs(im):.3f}i'


CHANNELS = {'dephasing': 'Dephasing', 'depolarizing': 'Depolarizing', 'damping': 'Amplitude damping'}


def channel_map(kind, p, v):
    x, y, z = v
    if kind == 'dephasing':
        return ((1 - p) * x, (1 - p) * y, z)
    if kind == 'depolarizing':
        return ((1 - p) * x, (1 - p) * y, (1 - p) * z)
    s = math.sqrt(1 - p)
    return (s * x, s * y, p + (1 - p) * z)


def hull(points):
    pts = sorted(set((round(x, 1), round(y, 1)) for x, y in points))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def channel_marks(kind, p, c, r):
    sample = [channel_map(kind, p, bvec(t, ph)) for t in range(0, 181, 10) for ph in range(0, 360, 15)]
    h = hull([bproj(v, c, r) for v in sample])
    out = f'<polygon class="qm-image-body" points="{" ".join(f"{f(x)},{f(y)}" for x, y in h)}"/>'
    curves = [lambda t: (math.cos(t), math.sin(t), 0.0), lambda t: (math.sin(t), 0.0, math.cos(t)), lambda t: (0.0, math.sin(t), math.cos(t))]
    for curve in curves:
        pts = [bproj(channel_map(kind, p, curve(2 * math.pi * i / 72)), c, r) for i in range(73)]
        out += f'<path class="qm-image-line" d="M{"L".join(f"{f(x)} {f(y)}" for x, y in pts)}"/>'
    v = bvec(60, 30)
    w = channel_map(kind, p, v)
    out += bloch_state(v, c, r, 'qm-faint', False) + bloch_state(w, c, r, 'qm-c')
    return out


def channel(fid):
    c, r = (200, 200), 150
    kind, p = 'dephasing', 0.5
    body = svg(fid, '0 0 400 400', 'A noisy channel deforming the Bloch ball',
               'The Bloch ball and its image under dephasing of strength 0.5: an ellipsoid squeezed to half width in the equatorial directions and unchanged along z. A sample state at polar angle 60 degrees, faint, is carried to the shorter vector of its image.',
               bloch_base(c, r) + layer(channel_marks(kind, p, c, r)))
    ctl = controls(select('kind', 'Channel', tuple(CHANNELS.items()), kind) + slider('p', r'Strength \(p\)', 0, 1, 0.01, p),
                   button('play', 'Increase the strength from 0 to 1'))
    return body, ctl + readout()


def collapse(fid):
    """A projective measurement as a transition: one state, two outcomes, each with its weight and its record."""
    body = (f'<line class="qm-col" x1="110" y1="30" x2="110" y2="210"/><line class="qm-col" x1="430" y1="30" x2="430" y2="210"/>'
            + label(110, 22, r'\text{before}', 'qm-small') + label(430, 22, r'\text{after}', 'qm-small')
            + f'<circle class="qm-node" cx="110" cy="120" r="26"/>' + label(110, 126, r'\ket\psi', 'qm-label')
            + label(110, 176, r'\alpha\ket0+\beta\ket1', 'qm-small')
            + arrow(138, 112, 400, 66, 'qm-a') + arrow(138, 128, 400, 174, 'qm-b')
            + f'<circle class="qm-node" cx="430" cy="60" r="26"/>' + label(430, 66, r'\ket0', 'qm-label')
            + f'<circle class="qm-node" cx="430" cy="180" r="26"/>' + label(430, 186, r'\ket1', 'qm-label')
            + label(262, 76, r'\lvert\alpha\rvert^2', 'qm-label') + label(262, 176, r'\lvert\beta\rvert^2', 'qm-label')
            + label(470, 66, r'\text{record } 0', 'qm-small', 'start') + label(470, 186, r'\text{record } 1', 'qm-small', 'start'))
    return svg(fid, '0 0 600 230', 'A measurement in the computational basis as a branching transition',
               'One state alpha |0⟩ + beta |1⟩ before the measurement. Two arrows lead to the states after it: to |0⟩ with probability |alpha|² and outcome record 0, and to |1⟩ with probability |beta|² and record 1.', body), ''


def trine(fid):
    c, R = (200, 190), 140
    body = (f'<circle class="qm-sphere" cx="{c[0]}" cy="{c[1]}" r="{R}"/><line class="qm-grid" x1="{c[0] - R}" y1="{c[1]}" x2="{c[0] + R}" y2="{c[1]}"/>'
            f'<line class="qm-grid" x1="{c[0]}" y1="{c[1] - R}" x2="{c[0]}" y2="{c[1] + R}"/>'
            + label(c[0] - 10, c[1] - R - 8, 'z', 'qm-tiny', 'end') + label(c[0] + R + 8, c[1] + 4, 'x', 'qm-tiny', 'start'))
    for k in range(3):
        a = math.pi / 2 - 2 * math.pi * k / 3  # Bloch vector (sin 2πk/3, 0, cos 2πk/3), x to the right, z up
        x, y = c[0] + R * math.cos(a), c[1] - R * math.sin(a)
        body += arrow(c[0], c[1], x, y, ('qm-a', 'qm-b', 'qm-c')[k])
        lx, ly = push((x, y), c, 20)
        body += label(lx + (16 if k == 0 else 0), ly + (10 if k == 0 else 0), rf'E_{k + 1}', 'qm-label', 'start' if k == 0 else 'middle')
    return svg(fid, '0 0 400 380', 'The trine measurement in the x–z plane of the Bloch ball',
               'A great circle of the Bloch sphere in the x–z plane with three Bloch vectors 120 degrees apart, the first at the north pole. Each is the direction of one element of the measurement, two thirds of the projector onto that state. The three vectors sum to zero, which is why the elements sum to the identity.', body), ''


DRAW = {'phasor': phasor, 'combination': combination, 'projection': projection, 'gram': gram, 'matrix': matrix_map,
        'eigen': eigen, 'bloch': bloch_fig, 'measure': measure, 'precession': precession, 'two-qubit': two_qubit,
        'ball': ball, 'channel': channel, 'collapse': collapse, 'trine': trine}
SPHERES = {'bloch', 'measure', 'precession', 'ball', 'channel'}


def chapter_number(soup):
    sec = soup.find('section', id=lambda i: i and i.startswith('section-'))
    return sec['id'].split('-')[1]


def prepare(soup):
    n = chapter_number(soup)
    figures = 0
    for fig in soup.select('figure[data-qm]'):
        kind = fig['data-qm']
        fid = fig['id']
        body, extra = DRAW[kind](fid)
        figures += 1
        fig['class'] = (fig.get('class') or []) + ['book-drawing', 'qm-figure']
        attrs = bloch_attrs((200, 200), 150) if kind in SPHERES else ''
        cap = fig.find('figcaption')
        if cap is None:
            raise ValueError(f'Figure {fid} needs a caption')
        num = soup.new_tag('span', attrs={'class': 'qm-fignum'})
        num.string = f'Figure {n}.{figures}. '
        cap.insert(0, num)
        fig['data-number'] = f'{n}.{figures}'
        if 'qm-wide' in body:
            title = fig.find('figcaption').get_text(' ', strip=True)[:80]
            body = f'<div class="drawing-scroll" role="region" tabindex="0" aria-label="Figure {n}.{figures}; scroll sideways on small screens">{body}</div>'
        stage = BeautifulSoup(f'<div class="qm-stage" {attrs}>{body}</div>{extra}', 'html.parser')
        cap.insert_before(stage)
    count = 0
    for box in soup.select('.definition-box, .statement-box, .example-box'):
        lab = box.find(class_=['definition-label', 'statement-label', 'example-label'])
        kind = lab.get('data-kind') or ('Definition' if 'definition-box' in box['class'] else 'Example' if 'example-box' in box['class'] else None)
        if kind not in KINDS:
            raise ValueError(f'Unknown statement kind in chapter {n}: {kind}')
        count += 1
        name = lab.decode_contents().strip()
        lab.clear()
        lab.append(BeautifulSoup(f'<span class="qm-kind">{kind} {n}.{count}</span>' + (f' · {name}' if name else ''), 'html.parser'))
        box['data-number'] = f'{kind} {n}.{count}'
    for ref in soup.select('a[data-ref]'):
        target = soup.find(id=ref['href'][1:])
        if target is None or not target.get('data-number'):
            raise ValueError(f'Reference to unnumbered {ref["href"]} in chapter {n}')
        num = target['data-number']
        ref.string = num if ' ' in num else f'Figure {num}'
        del ref['data-ref']
