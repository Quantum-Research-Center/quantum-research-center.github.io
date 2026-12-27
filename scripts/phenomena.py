"""Six quantum phenomena, one for each field of the quantum map, drawn for the landing page.

Each figure is computed from the physics it shows, so its marks carry the phenomenon itself: the arrival points of the
two-slit experiment are sampled from the interference pattern, Grover's amplitudes follow the rotation formula, the
Bell curve is the singlet's correlation, the BB84 rows follow the protocol, the condensate profiles follow the ideal
Bose gas in a harmonic trap, and the Ramsey fringes follow the two-pulse response. Every figure draws in its field's
colour (var(--field), set by the page) and the page's ink, so it follows the light and dark themes.
"""
import math
import random

W, H = 320, 190  # every figure's viewBox


def svg(ident, title, desc, body):
    return (f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="{ident}-t {ident}-d" class="ph-figure">'
            f'<title id="{ident}-t">{title}</title><desc id="{ident}-d">{desc}</desc>{body}</svg>')


def path(points):
    return 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in points)


def label(x, y, text, anchor='middle', cls='ph-label'):
    return f'<text class="{cls}" x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}">{text}</text>'


# Quantum mechanics: the two-slit pattern built up one particle at a time --------------------------------------------

def two_slit():
    def intensity(u):  # u in [-1, 1] across the screen: two-slit fringes under the single-slit envelope
        fringe = math.cos(3.2 * math.pi * u) ** 2
        s = 1.25 * math.pi * u
        envelope = (math.sin(s) / s) ** 2 if s else 1.0
        return fringe * envelope

    rng = random.Random(7)

    def arrivals(n):
        out = []
        while len(out) < n:
            u = rng.uniform(-1, 1)
            if rng.random() < intensity(u):
                out.append(u)
        return out

    top, bottom = 22, 168
    y_of = lambda u: (top + bottom) / 2 + u * (bottom - top) / 2
    body = ''
    # The source and the two slits, at the left.
    body += f'<circle class="ph-ink" cx="14" cy="{(top + bottom) / 2}" r="3"/>'
    mid = (top + bottom) / 2
    body += (f'<path class="ph-wall" d="M44 {top}V{mid - 14}M44 {mid - 7}V{mid + 7}M44 {mid + 14}V{bottom}"/>')
    for k in range(1, 4):  # wavefronts from the source, then from each slit
        body += f'<path class="ph-wave" d="M{14 + 9 * k} {mid - 9 * k}A{9 * k} {9 * k} 0 0 1 {14 + 9 * k} {mid + 9 * k}"/>'
    # Three screens with 20, 200 and 2,000 arrivals.
    for i, n in enumerate((20, 200, 2000)):
        x0 = 76 + i * 64
        body += f'<rect class="ph-screen" x="{x0}" y="{top}" width="44" height="{bottom - top}"/>'
        r = 1.4 if n < 1000 else 0.75
        body += ''.join(f'<circle class="ph-dot" cx="{x0 + 3 + rng.random() * 38:.1f}" cy="{y_of(u):.1f}" r="{r}"/>' for u in arrivals(n))
        body += label(x0 + 22, bottom + 15, f'{n:,}')
    # The predicted pattern, |ψ₁ + ψ₂|², beside the last screen.
    curve = [(276 + 34 * intensity(u), y_of(u)) for u in [j / 200 - 1 for j in range(401)]]
    body += f'<path class="ph-curve" d="{path(curve)}"/>' + label(293, bottom + 15, 'pattern')
    return svg('ph-slit', 'Two-slit interference built up from single arrivals',
               'Particles pass two slits one at a time. Screens with 20, 200 and 2,000 arrivals: each arrival is a single point, '
               'and together they fill the interference fringes, whose predicted intensity is drawn at the right.', body)


# Quantum computing: Grover's search amplifies the marked item ----------------------------------------------------

def grover(n=16, marked=11):
    theta = math.asin(1 / math.sqrt(n))
    body = ''
    left, width, base, height = 14, 66, 150, 112
    for k in range(4):
        x0 = left + k * (width + 10)
        a_marked = math.sin((2 * k + 1) * theta)
        a_other = math.cos((2 * k + 1) * theta) / math.sqrt(n - 1)
        bar = width / n
        for i in range(n):
            a = a_marked if i == marked else a_other
            h = abs(a) * height
            body += (f'<rect class="{"ph-bar-on" if i == marked else "ph-bar"}" x="{x0 + i * bar + 0.5:.1f}" y="{base - h:.1f}" '
                     f'width="{bar - 1:.1f}" height="{h:.1f}"/>')
        body += f'<path class="ph-axis" d="M{x0} {base}H{x0 + width}"/>'
        body += label(x0 + width / 2, base + 15, f'step {k}' if k else 'start')
        body += label(x0 + width / 2, base + 29, f'P = {a_marked ** 2:.2f}', cls='ph-note')
    return svg('ph-grover', 'Grover search amplifying the marked item among sixteen',
               f'Bars are the amplitudes of sixteen items, one marked. At the start every amplitude is 1/4. Each step reflects the '
               f'amplitudes about their mean: the marked amplitude grows and the others shrink, so after three steps the marked item is '
               f'found with probability {math.sin(7 * theta) ** 2:.2f}.', body)


# Quantum information: entangled correlations beyond any local model ------------------------------------------------

def bell():
    left, right, top, bottom = 34, 306, 18, 150
    x_of = lambda t: left + (right - left) * t / math.pi
    y_of = lambda e: bottom - (bottom - top) * (e + 1) / 2  # +1 at the top
    ts = [math.pi * j / 200 for j in range(201)]
    quantum = [(x_of(t), y_of(-math.cos(t))) for t in ts]
    local = [(x_of(t), y_of(-1 + 2 * t / math.pi)) for t in ts]
    gap = quantum[:101] + local[:101][::-1]
    body = f'<path class="ph-fill" d="{path(gap)}Z"/><path class="ph-fill" d="{path(quantum[100:] + local[100:][::-1])}Z"/>'
    body += f'<path class="ph-axis" d="M{left} {top}V{bottom}H{right}M{left} {y_of(0):.1f}H{right}"/>'
    body += f'<path class="ph-line" d="{path(local)}"/><path class="ph-curve" d="{path(quantum)}"/>'
    for t, text in ((0, '0°'), (math.pi / 2, '90°'), (math.pi, '180°')):
        body += label(x_of(t), bottom + 14, text)
    body += label(left - 5, top + 4, '+1', 'end') + label(left - 5, y_of(0) + 4, '0', 'end') + label(left - 5, bottom + 4, '−1', 'end')
    # The entangled pair is the more strongly correlated: below the line before 90°, above it after.
    body += label(x_of(0.27 * math.pi), y_of(-0.93), 'entangled pair', 'start', 'ph-key')
    body += label(x_of(0.6 * math.pi), y_of(0.02), 'best local model', 'start', 'ph-note')  # under the line, right of 90°
    body += label((left + right) / 2, bottom + 32, 'angle between the two measurements')
    return svg('ph-bell', 'Correlations of an entangled pair against the best local model',
               'The correlation of the two outcomes as the angle between the measurement directions grows from 0 to 180 degrees. '
               'For the entangled pair it follows minus the cosine of the angle; the best model in which each particle carries its '
               'answers locally follows the straight line. The shaded gap is what Bell inequalities test.', body)


# Quantum communication: BB84 key distribution ----------------------------------------------------------------------

def bb84(n=12):
    rng = random.Random(4)
    bits = [rng.randrange(2) for _ in range(n)]
    alice = [rng.choice('+x') for _ in range(n)]
    bob = [rng.choice('+x') for _ in range(n)]
    result = [b if a == c else rng.randrange(2) for b, a, c in zip(bits, alice, bob)]
    col = lambda i: 74 + i * 20
    rows = {'Alice’s bit': 22, 'her basis': 46, 'photon': 72, 'Bob’s basis': 98, 'his result': 122, 'key': 150}
    body = ''.join(label(64, y + 4, name, 'end', 'ph-note') for name, y in rows.items())
    for i in range(n):
        x = col(i)
        kept = alice[i] == bob[i]
        if kept:
            body += f'<rect class="ph-keep" x="{x - 9}" y="10" width="18" height="150" rx="3"/>'
        body += label(x, rows['Alice’s bit'] + 4, str(bits[i]))
        body += label(x, rows['her basis'] + 4, '+' if alice[i] == '+' else '×', cls='ph-basis')
        angle = {('+', 0): 90, ('+', 1): 0, ('x', 0): 45, ('x', 1): 135}[alice[i], bits[i]]  # polarisation of the photon
        dx, dy = 7 * math.cos(math.radians(angle)), -7 * math.sin(math.radians(angle))
        body += f'<path class="ph-photon" d="M{x - dx:.1f} {rows["photon"] - dy:.1f}L{x + dx:.1f} {rows["photon"] + dy:.1f}"/>'
        body += label(x, rows['Bob’s basis'] + 4, '+' if bob[i] == '+' else '×', cls='ph-basis')
        body += label(x, rows['his result'] + 4, str(result[i]))
        if kept:
            body += label(x, rows['key'] + 4, str(bits[i]), cls='ph-keybit')
    return svg('ph-bb84', 'Twelve photons of the BB84 protocol',
               'Alice encodes each bit as a photon polarised in one of two bases, rectilinear or diagonal, chosen at random; Bob '
               'measures each photon in a basis he also chooses at random. They compare bases, not bits: where the bases agree '
               '(the highlighted columns) his result equals her bit, and those bits form the key.', body)


# Quantum matter and fields: Bose–Einstein condensation -------------------------------------------------------------

def condensate():
    body = ''
    gauss = lambda p, s: math.exp(-p * p / (2 * s * s))
    for i, t in enumerate((1.2, 0.9, 0.5)):  # T / Tc
        fraction = max(0.0, 1 - t ** 3)  # condensed fraction of an ideal Bose gas in a harmonic trap
        thermal, core = 0.55 * math.sqrt(t), 0.07
        x0, width, base, height = 14 + i * 104, 88, 142, 116
        # Densities with equal atom numbers: peak heights scale with fraction / width.
        density = lambda p: (1 - fraction) * gauss(p, thermal) / thermal + fraction * gauss(p, core) / core
        coldest = 0.125 / (0.55 * math.sqrt(0.5)) + 0.875 / core  # the peak density of the coldest panel (T = 0.5 Tc)
        scale = height / coldest  # one scale for all three panels, so their heights compare
        pts = [(x0 + width * (p + 1.6) / 3.2, base - min(height, density(p) * scale)) for p in [j / 100 - 1.6 for j in range(321)]]
        body += f'<path class="ph-fill" d="{path(pts)}V{base}H{x0}Z"/><path class="ph-curve" d="{path(pts)}"/>'
        body += f'<path class="ph-axis" d="M{x0} {base}H{x0 + width}"/>'
        body += label(x0 + width / 2, base + 15, f'T = {t} T<tspan class="ph-sub" dy="2">c</tspan>')
        body += label(x0 + width / 2, base + 30, f'{fraction:.0%} condensed' if fraction else 'thermal cloud', cls='ph-note')
    return svg('ph-bec', 'A Bose–Einstein condensate forming as a gas is cooled',
               'The momentum distribution of a trapped gas of bosons at 1.2, 0.9 and 0.5 times the critical temperature. Above it the '
               'distribution is a broad thermal cloud; below it a narrow peak of atoms in the lowest state rises out of the cloud, '
               'holding 27 and then 88 percent of the atoms.', body)


# Quantum technology: Ramsey fringes, the signal an atomic clock locks to ------------------------------------------

def ramsey(ratio=10):
    left, right, top, bottom = 14, 306, 20, 146
    sinc2 = lambda v: (math.sin(v) / v) ** 2 if v else 1.0
    response = lambda d: sinc2(d / 2) * math.cos(d * ratio / 2) ** 2  # detuning in units of 1/τ; free time T = ratio · τ
    span = 3 * math.pi
    x_of = lambda d: left + (right - left) * (d + span) / (2 * span)
    y_of = lambda p: bottom - (bottom - top) * p
    pts = [(x_of(d), y_of(response(d))) for d in [span * (j / 300 - 1) for j in range(601)]]
    envelope = [(x_of(d), y_of(sinc2(d / 2))) for d in [span * (j / 300 - 1) for j in range(601)]]
    body = f'<path class="ph-line" d="{path(envelope)}"/><path class="ph-fill" d="{path(pts)}V{bottom}H{left}Z"/><path class="ph-curve" d="{path(pts)}"/>'
    body += f'<path class="ph-axis" d="M{left} {bottom}H{right}"/>'
    half = math.pi / ratio  # the central fringe's half width at half height
    body += f'<path class="ph-mark" d="M{x_of(-half):.1f} {y_of(0.5):.1f}H{x_of(half):.1f}"/>'
    body += label(x_of(0) + 10, y_of(1.0) + 2, 'the clock locks here', 'start', 'ph-key')
    body += label((left + right) / 2, bottom + 15, 'laser detuning from the atomic transition')
    body += label(x_of(span * 0.62), y_of(0.42), 'single pulse', 'middle', 'ph-note')
    return svg('ph-ramsey', 'Ramsey fringes of a two-pulse atomic interferometer',
               'The probability that an atom is excited by two short pulses separated by a free time ten times the pulse length, as '
               'the laser is detuned. Fringes spaced by 2π divided by the free time sit under the broad response of a single pulse; '
               'an atomic clock steers its laser to the narrow central fringe.', body)


# The six, with the field each belongs to, the place it opens on the map, and what the figure shows. -----------------

PHENOMENA = [
    ('quantum-mechanics', 'double-slit-experiment', 'Interference, one particle at a time', two_slit,
     'Particles sent through two slits one at a time land at single points, yet thousands of them fill the fringes of a wave that '
     'passed both slits. The strips hold 20, 200 and 2,000 arrivals; the curve is the predicted intensity \\(|\\psi_1+\\psi_2|^2\\).'),
    ('quantum-computing', 'grovers-algorithm', 'Search by amplitude amplification', grover,
     'Among sixteen unsorted items, each Grover step reflects every amplitude about their mean, and the marked item’s amplitude '
     'grows. After three steps it is found with probability 0.96; a classical search looks at about eight.'),
    ('quantum-information', 'bell-inequalities', 'Entanglement beyond any local model', bell,
     'Measured along directions an angle \\(\\theta\\) apart, the two halves of an entangled pair correlate as \\(-\\cos\\theta\\). '
     'Any model in which each particle carries its own answers stays on the straight line or inside it; the CHSH combination of '
     'four angles reaches \\(2\\sqrt2\\) against the local bound 2.'),
    ('quantum-communication', 'bb84-protocol', 'A secret key from random bases', bb84,
     'Alice sends each bit in a basis chosen at random, and Bob measures in his own random basis. They then compare bases only: '
     'where they agree, his bits equal hers. An eavesdropper who measures the photons disturbs about a quarter of the kept bits, '
     'and a test on a sample shows it.'),
    ('quantum-matter-and-fields', 'boseeinstein-condensation', 'Bose–Einstein condensation', condensate,
     'Below a critical temperature a gas of bosons piles into its lowest state: a narrow peak of atoms almost at rest rises out of '
     'the broad thermal cloud. In a harmonic trap the condensed fraction grows as \\(1-(T/T_c)^3\\).'),
    ('quantum-technology', 'atomic-clocks', 'Ramsey fringes, the heart of an atomic clock', ramsey,
     'Two short pulses separated by a free time \\(T\\) make an atom answer with fringes spaced \\(2\\pi/T\\) in the laser’s '
     'detuning. An atomic clock steers its laser to the central fringe; the longer the free time, the narrower the fringe.'),
]
