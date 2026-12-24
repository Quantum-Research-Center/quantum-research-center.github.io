"""The Tools section: catalogue integrity and the geometry of both state explorers."""
import copy
import cmath
import json
import math
import re
from html.parser import HTMLParser
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import tools
import schmidt

class ControlAudit(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.labels, self.buttons, self.presets, self.inputs = set(), [], [], []
        self.axes, self.axis_line, self.svgs = [], None, []
        self.axis_handle, self.axis_label = None, None
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'label' and a.get('for'): self.labels.add(a['for'])
        if tag == 'input': self.inputs.append(a)
        if tag == 'button' and 'data-gate' in a: self.buttons.append(a['data-gate'])
        if tag == 'button' and 'data-preset' in a: self.presets.append((a['data-theta'], a['data-phi']))
        if tag == 'button' and 'data-axis-theta' in a: self.axes.append((a['data-axis-theta'], a['data-axis-phi']))
        if tag == 'line' and a.get('id') == 'bloch-naxis': self.axis_line = a
        if tag == 'circle' and a.get('id') == 'bloch-nhandle': self.axis_handle = a
        if tag == 'text' and a.get('id') == 'bloch-nlabel': self.axis_label = a
        if tag == 'svg' and 'data-basis' in a: self.svgs.append(a)

class TwoQubitAudit(HTMLParser):
    """Collects the vector groups, the five menus and the readout cells of the two-qubit page."""
    def __init__(self, text):
        super().__init__()
        self.svgs, self.groups = [], []
        self.menus = {}
        self.menu = None
        self.lines, self.texts = {}, {}
        self.element = None
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'svg' and a.get('class') == 'phasor': self.svgs.append(a)
        if tag == 'g' and 'ph-vec' in a.get('class', '').split(): self.groups.append(a)
        if tag == 'select' and a.get('id'): self.menu = a['id']; self.menus[self.menu] = []
        if tag == 'option' and self.menu: self.menus[self.menu].append(a.get('value', ''))
        if tag in ('line', 'text') and a.get('id'): self.lines[a['id']] = (tag, a)
        self.element = a.get('id') if tag == 'text' else None

    def handle_endtag(self, tag):
        if tag == 'select': self.menu = None

    def handle_data(self, text):
        if self.element and text.strip(): self.texts[self.element] = text


class ToolTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / 'content/tools.json').read_text())

    def test_every_listed_tool_is_published_and_linked(self):
        tools.validate(ROOT, self.data)
        index = (ROOT / 'tools/list.html').read_text()  # the tools and games as a list; tools/index.html opens the map
        sitemap = (ROOT / 'sitemap.xml').read_text()
        for tool in self.data['tools']:
            self.assertTrue((ROOT / tool['href']).is_file(), tool['href'])
            self.assertIn(tool['href'].split('/')[-1], index)
            self.assertIn(tool['href'].removesuffix('index.html'), sitemap)

    def test_rejects_escaped_or_duplicate_tools(self):
        escaped = copy.deepcopy(self.data)
        escaped['tools'][0]['href'] = '../../index.html'
        with self.assertRaises(ValueError): tools.validate(ROOT, escaped)
        duplicate = copy.deepcopy(self.data)
        duplicate['tools'].append(dict(duplicate['tools'][0]))
        with self.assertRaises(ValueError): tools.validate(ROOT, duplicate)

    def test_bloch_camera_is_orthonormal_and_orients_the_axes(self):
        basis = [*tools.RIGHT, *tools.UP]
        dot = lambda a, b: sum(x * y for x, y in zip(a, b))
        self.assertAlmostEqual(dot(tools.RIGHT, tools.RIGHT), 1)
        self.assertAlmostEqual(dot(tools.UP, tools.UP), 1)
        self.assertAlmostEqual(dot(tools.RIGHT, tools.UP), 0)
        centre = tools.project((0, 0, 0))
        zero, one, plus, minus, plus_i = (tools.project(v) for v in
                                          ((0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0), (0, 1, 0)))
        self.assertAlmostEqual(centre[0], tools.CENTER)
        self.assertAlmostEqual(centre[1], tools.CENTER)
        self.assertLess(zero[1], centre[1])          # |0⟩ above the centre
        self.assertGreater(one[1], centre[1])        # |1⟩ below it
        self.assertGreater(plus[0], centre[0])       # |+⟩ to the right
        self.assertLess(minus[0], centre[0])
        self.assertLess(plus_i[1], plus[1])          # |+i⟩ rises above |+⟩
        self.assertEqual(len(basis), 6)

    def test_explorer_controls_match_the_model(self):
        page = (ROOT / 'tools/single-qubit.html').read_text()
        audit = ControlAudit(page)
        self.assertEqual(sorted(audit.buttons), sorted(name for name, _ in tools.GATES))
        self.assertEqual(audit.presets, [(str(theta), str(phi)) for _, theta, phi in tools.PRESETS])
        for field in audit.inputs:
            self.assertIn(field['id'], audit.labels, field['id'])
        self.assertEqual(len(audit.svgs), 1)
        self.assertEqual(audit.svgs[0]['aria-labelledby'], 'bloch-title bloch-desc')
        basis = [float(value) for value in audit.svgs[0]['data-basis'].split(',')]
        self.assertEqual(len(basis), 6)

    def test_two_qubit_reference_maths(self):
        root2 = 1 / 2 ** 0.5
        bell = [root2, 0, 0, root2]
        table, concurrence, plus, minus = tools.two_qubit_observables(bell)
        self.assertAlmostEqual(concurrence, 1)
        self.assertAlmostEqual(plus, root2)
        self.assertAlmostEqual(minus, root2)
        self.assertEqual([round(table[i][i], 6) for i in (1, 2, 3)],
                         [1, -1, 1])                                  # T = diag(1, -1, 1)
        self.assertEqual([round(value, 6) for value in table[0]], [1, 0, 0, 0])
        for mu in range(1, 4):                                        # every marginal vanishes
            self.assertAlmostEqual(table[mu][0], 0)
        product, c_product, *_ = tools.two_qubit_observables([1, 0, 0, 0])
        self.assertAlmostEqual(c_product, 0)
        self.assertEqual([round(product[i][i], 6) for i in range(4)], [1, 0, 0, 1])

    def test_needle_is_the_concurrence_for_every_bell_state(self):
        root2 = 1 / 2 ** 0.5
        for state, concurrence, direction in (([root2, 0, 0, root2], 1, 0),
                                              ([root2, 0, 0, -root2], 1, 180),
                                              ([0, root2, root2, 0], 1, 180),
                                              ([0, root2, -root2, 0], 1, 0),
                                              ([0.5, 0.5, 0.5, 0.5], 0, None)):
            needle = 2 * (state[0] * state[3] - state[1] * state[2])
            self.assertAlmostEqual(abs(needle), tools.concurrence_of(state), places=9)
            self.assertAlmostEqual(tools.concurrence_of(state), concurrence, places=9)
            if direction is None:
                self.assertAlmostEqual(abs(needle), 0, places=9)
            else:
                self.assertAlmostEqual(cmath.phase(needle) * 180 / math.pi % 360, direction, places=6)

    def test_phasor_geometry_puts_the_unit_circle_at_full_amplitude(self):
        self.assertEqual(tools.phasor_tip(0, 0), (tools.PHASOR_CENTER, tools.PHASOR_CENTER))
        x, y = tools.phasor_tip(1, 0)
        self.assertAlmostEqual(x - tools.PHASOR_CENTER, tools.PHASOR_RADIUS)
        self.assertAlmostEqual(y, tools.PHASOR_CENTER)
        x, y = tools.phasor_tip(0.5, 90)
        self.assertAlmostEqual(x, tools.PHASOR_CENTER)
        self.assertAlmostEqual(tools.PHASOR_CENTER - y, tools.PHASOR_RADIUS / 2)

    def test_two_qubit_page_matches_its_static_state(self):
        page = (ROOT / 'tools/two-qubit.html').read_text()
        audit = TwoQubitAudit(page)
        self.assertEqual(len(audit.svgs), 1)
        self.assertEqual([group['data-index'] for group in audit.groups], ['0', '1', '2', '3'])
        names = [name for name, _ in tools.GATES]
        self.assertEqual(audit.menus['menu-state'], [''] + [key for key, _ in tools.TWO_PRESETS])
        self.assertEqual(audit.menus['menu-gate-a'], [''] + names)
        self.assertEqual(audit.menus['menu-gate-b'], [''] + names)
        self.assertEqual(audit.menus['menu-gate-two'], ['', 'CNOT', 'CZ', 'SWAP'])
        self.assertEqual(audit.menus['menu-measure'],
                         ['', 'measure-a', 'measure-b', 'measure-both', 'two-reset'])
        self.assertEqual(audit.texts.get('ph-vec-00-label'), '|00⟩')
        line = audit.lines['ph-vec-00'][1]
        self.assertEqual(round(float(line['x2']), 1), 376.0)   # full amplitude on the real axis
        self.assertEqual(round(float(line['y2']), 1), 220.0)
        for index in (1, 2, 3):                                 # the other three are empty
            self.assertIn('is-empty', audit.groups[index]['class'])
        # <option> holds text only, so the preset labels must not smuggle markup into the menu
        self.assertNotIn('<sup>', page.split('id="menu-state"')[1].split('</select>')[0])
        self.assertIn('Φ⁺', page.split('id="menu-state"')[1].split('</select>')[0])

    def test_two_qubit_static_readouts_agree_with_the_reference(self):
        page = (ROOT / 'tools/two-qubit.html').read_text()
        _, concurrence, plus, minus = tools.two_qubit_observables([1, 0, 0, 0])
        # The page keeps no summary strip: the needle, the dials and the Schmidt panel carry the readouts.
        for retired in ('state-ket', 'inv-concurrence', 'inv-needle', 'inv-schmidt', 'inv-type', 'bar-c'):
            self.assertNotIn(f'id="{retired}"', page)
        self.assertIn(f'id="schmidt-lambda-0">{(1 + math.sqrt(1 - concurrence ** 2)) / 2:.3f}<', page)
        self.assertIn(f'id="schmidt-lambda-1">{(1 - math.sqrt(1 - concurrence ** 2)) / 2:.3f}<', page)
        for key in ('00', '01', '10', '11'):
            self.assertIn(f'id="amp-mag-{key}"', page)
        self.assertIn('id="ph-needle"', page)
        self.assertIn('id="ph-p1"', page)

    def test_phasor_disc_carries_the_concurrence_heat_map(self):
        page = (ROOT / 'tools/two-qubit.html').read_text()
        self.assertIn('<radialGradient id="ph-heat"', page)
        self.assertIn('class="ph-heat" id="ph-heat-disc" cx="220.0" cy="220.0" r="156.0" opacity="0"', page)
        offsets = re.findall(r'<stop offset="([^"]+)" style="stop-color:var\(--heat-(\d)\)"', page)
        self.assertEqual([offset for offset, _ in offsets], ['0', '.25', '.5', '.75', '1'])
        self.assertEqual([index for _, index in offsets], ['0', '1', '2', '3', '4'])
        # the contours mark the concurrence at a quarter, a half and three quarters of the needle's reach
        self.assertEqual(page.count('class="ph-contour"'), 3)
        self.assertEqual(re.findall(r'class="ph-contour"[^>]*r="([\d.]+)"', page), ['39.0', '78.0', '117.0'])
        css = (ROOT / 'tools/tools.css').read_text()
        self.assertIn('.ph-heat{fill:url(#ph-heat);transition:opacity .35s ease}', css)
        self.assertIn('--heat-4:rgba(147,77,54,.32)', css)
        self.assertIn('html[data-theme=dark] .phasor{', css)
        # the strength follows the current concurrence, so the disc cools to plain paper at C = 0
        script = (ROOT / 'tools/two-qubit.js').read_text()
        self.assertIn('heat: byId(\'ph-heat-disc\')', script)
        self.assertIn('parts.heat.style.opacity = c.toFixed(3);', script)

    def test_two_qubit_page_draws_the_schmidt_bases_statically(self):
        page = (ROOT / 'tools/two-qubit.html').read_text()
        form = schmidt.schmidt_form([1, 0, 0, 0])
        self.assertEqual(form.theta_deg, 0)
        plus, minus = tools.project(form.axis_a), tools.project(tuple(-v for v in form.axis_a))
        line = re.search(r'<line class="schmidt-a-line" id="schmidt-a-line" x1="([-\d.]+)" y1="([-\d.]+)"'
                         r' x2="([-\d.]+)" y2="([-\d.]+)"', page)
        self.assertIsNotNone(line)
        self.assertEqual(line.groups(), (f'{minus[0]:.1f}', f'{minus[1]:.1f}',
                                         f'{plus[0]:.1f}', f'{plus[1]:.1f}'))
        # Qubit B's leading arm is cos θ = 1 here, so it reaches the surface; the trailing arm is gone.
        origin = tools.project((0.0, 0.0, 0.0))
        b_line = re.search(r'<line class="schmidt-b-line" id="schmidt-b-plus-line" x1="([-\d.]+)"'
                           r' y1="([-\d.]+)" x2="([-\d.]+)" y2="([-\d.]+)"', page)
        self.assertIsNotNone(b_line)
        self.assertEqual(b_line.groups(), (f'{origin[0]:.1f}', f'{origin[1]:.1f}',
                                           f'{plus[0]:.1f}', f'{plus[1]:.1f}'))
        self.assertIn('class="schmidt-b-line is-empty" id="schmidt-b-minus-line"', page)
        for readout in ('id="schmidt-theta">0°<', 'id="schmidt-lambda-0">1.000<',
                        'id="schmidt-lambda-1">0.000<', 'id="schmidt-chi">—<',
                        'id="schmidt-formula">|ψ⟩ = 1.000 |+a⟩|+b⟩<'):
            self.assertIn(readout, page)

    def test_three_qubit_page_publishes_eight_arrows_and_two_planes(self):
        page = (ROOT / 'tools/three-qubit.html').read_text()
        for key in tools.THREE_KEYS:
            self.assertIn(f'id="ph3-group-{key}"', page)
            self.assertIn(f'id="amp3-mag-{key}"', page)
        self.assertEqual(page.count('class="plane-branch branch-'), 2)
        for bit in (0, 1):
            self.assertIn(f'id="planes-fill-{bit}-near"', page)
            self.assertIn(f'id="planes-fill-{bit}-far"', page)
        self.assertIn('id="planes-edges"', page)
        self.assertIn('id="menu-reference"', page)
        for index, _ in enumerate(tools.THREE_QUBITS):
            self.assertIn(f'<option value="{index}"', page)
        self.assertIn('id="normalize-arrows"', page)
        self.assertIn('src="three-qubit.js', page)

    def test_three_qubit_planes_meet_along_a_line(self):
        state = tools.THREE_STATES['planes']
        branches = [tools.branch_form(state, 0, bit) for bit in (0, 1)]
        axis, angle = tools.plane_meeting(branches)
        self.assertAlmostEqual(angle, 87.5, places=1)
        self.assertAlmostEqual(math.hypot(*axis), 1.0, places=9)
        for _, form in branches:
            normal = tools.plane_normal(form)
            self.assertAlmostEqual(sum(a * b for a, b in zip(axis, normal)), 0.0, places=9)
        # The planes coincide for GHZ, and an empty branch has no normal at all.
        ghz = [tools.branch_form(tools.THREE_STATES['ghz'], 0, bit) for bit in (0, 1)]
        self.assertIsNone(tools.plane_meeting(ghz))
        self.assertIsNone(tools.plane_meeting([(0.5, None), branches[1]]))
        page = (ROOT / 'tools/three-qubit.html').read_text()
        self.assertIn('id="planes-meet-line"', page)
        self.assertIn('id="plane-angle"', page)
        self.assertIn('The planes meet at 87.5° along û = (−0.33, −0.79, 0.52); that diameter is the basis'
                      ' |+û⟩, |−û⟩, at polar 59° and azimuth 248°.', page)
        self.assertIn('class="plane-meet is-empty"', tools.three_planes_svg(tools.THREE_STATES['ghz']))

    def test_three_qubit_shared_basis_is_the_meridian_frame(self):
        state = tools.THREE_STATES['planes']
        branches = [tools.branch_form(state, 0, bit) for bit in (0, 1)]
        axis, angle = tools.plane_meeting(branches)

        def cross(first, second):
            return (first[1] * second[2] - first[2] * second[1],
                    first[2] * second[0] - first[0] * second[2],
                    first[0] * second[1] - first[1] * second[0])

        def dot(first, second):
            return sum(a * b for a, b in zip(first, second))

        helper = (0.0, 0.0, 1.0) if abs(axis[2]) < 0.9 else (1.0, 0.0, 0.0)
        east = cross(helper, axis)
        east = tuple(value / math.hypot(*east) for value in east)
        north = cross(axis, east)
        meridians = []
        for _, form in branches:
            azimuths = [math.degrees(math.atan2(dot(axis_v, north), dot(axis_v, east))) % 180
                        for axis_v in (form.axis_a, form.axis_b)]
            meridians.append(azimuths[0])
            difference = abs(azimuths[0] - azimuths[1]) % 180
            self.assertAlmostEqual(min(difference, 180 - difference), 0.0, places=6)
        gap = abs(meridians[0] - meridians[1]) % 180
        self.assertAlmostEqual(min(gap, 180 - gap), angle, places=6)
        # Exchanging the two non-reference qubits flips both normals, so the shared axis survives.
        def swap_wires(values, first, second):
            swapped = [0j] * 8
            for index, amplitude in enumerate(values):
                bits = [(index >> 2) & 1, (index >> 1) & 1, index & 1]
                bits[first], bits[second] = bits[second], bits[first]
                swapped[(bits[0] << 2) | (bits[1] << 1) | bits[2]] = amplitude
            return swapped
        mirrored = [tools.branch_form(swap_wires(state, 1, 2), 0, bit) for bit in (0, 1)]
        self.assertAlmostEqual(abs(dot(tools.plane_meeting(mirrored)[0], axis)), 1.0, places=9)
        # The readouts name the basis, the two leans per branch and the twist between them.
        line, detail = tools.basis_report(branches)
        self.assertIn('that diameter is the basis |+û⟩, |−û⟩, at polar 59°', line)
        self.assertIn('all four amplitudes survive in each branch', detail)
        self.assertIn('λ₀ = 23°, μ₀ = 13°', detail)
        self.assertIn('λ₁ = 52°, μ₁ = 77°', detail)
        self.assertIn('α = 87.5° between the two meridians', detail)
        ghz = [tools.branch_form(tools.THREE_STATES['ghz'], 0, bit) for bit in (0, 1)]
        self.assertIn('every diameter of their common plane', tools.basis_report(ghz)[0])
        page = (ROOT / 'tools/three-qubit.html').read_text()
        for token in ('id="plane-basis"', 'id="look-along-u"', 'id="planes-meet-plus-label"',
                      'id="planes-meet-minus-label"', '|+û⟩', '|−û⟩', 'The basis the line defines',
                      'Look along û', 'id="planes-meet-line"', 'shared basis |+û⟩, |−û⟩',
                      'The violet diameter is where the two planes cross',
                      'Both branches in the shared basis', 'all four amplitudes survive',
                      'a basis and not a Schmidt basis'):
            self.assertIn(token, page)
        # The shared basis is a different colour from either plane and carries no pale halo, which
        # would read as a white patch over the two translucent plane fills.
        css = (ROOT / 'tools/tools.css').read_text()
        self.assertIn('.plane-meet-line{stroke:var(--violet)', css)
        self.assertIn('.plane-swatch.is-shared{', css)
        self.assertNotIn('plane-meet-casing', css)
        self.assertNotIn('plane-meet-casing', tools.three_planes_svg(state))
        script = (ROOT / 'tools/three-qubit.js').read_text()
        for token in ('look-along-u', 'placeOuterLabel', 'plane-basis', 'axisTilt', 'sharedAxis'):
            self.assertIn(token, script)
        # The live readout carries the same λ, μ, α wording as the static one.
        self.assertIn('the twist α = ', script)
        self.assertIn('λ${SUBSCRIPTS[bit]}', script)
        # The diameter follows the camera.
        self.assertIn('setSegment(parts.meetLine, minus, plus)', script)
        self.assertNotIn('meetCasing', script)

    def test_three_qubit_sphere_can_be_orbited(self):
        page = (ROOT / 'tools/three-qubit.html').read_text()
        self.assertIn('data-azimuth="32.0" data-elevation="17.0"', page)
        self.assertIn('id="planes-grid"', page)
        self.assertIn('id="planes-axes"', page)
        self.assertIn('id="reset-view"', page)
        self.assertIn('to orbit the view', page)
        script = (ROOT / 'tools/three-qubit.js').read_text()
        for token in ('function camera()', 'drawGrid', 'drawAxes', 'renderSphere', 'orbitTo', 'reset-view',
                      'sphere.focus({ preventScroll: true })'):
            self.assertIn(token, script)
        # The camera starts from the angles the static drawing was built with.
        self.assertIn("sphere.dataset.azimuth", script)
        self.assertIn("sphere.dataset.elevation", script)

    def test_three_qubit_branches_match_the_schmidt_decomposition(self):
        state = tools.THREE_STATES['ghz']
        weight, form = tools.branch_form(state, 0, 0)
        self.assertAlmostEqual(weight, 0.5, places=9)
        self.assertAlmostEqual(form.theta_deg, 0.0, places=6)
        weight, form = tools.branch_form(state, 1, 1)
        self.assertAlmostEqual(weight, 0.5, places=9)
        self.assertAlmostEqual(form.theta_deg, 0.0, places=6)
        # A product branch leaves the other branch of |000⟩ empty.
        weight, form = tools.branch_form(tools.THREE_STATES['000'], 0, 1)
        self.assertAlmostEqual(weight, 0.0, places=9)
        self.assertIsNone(form)

    def test_three_qubit_planes_cut_the_sphere(self):
        state = tools.THREE_STATES['planes']
        page = tools.three_planes_svg(state)
        branches = [tools.branch_form(state, 0, bit) for bit in (0, 1)]
        axis, _ = tools.plane_meeting(branches)
        # Each plane is filled where it meets the sphere: the ring is on the sphere and inside the plane.
        for bit in (0, 1):
            _, form = tools.branch_form(state, 0, bit)
            curve = tools.plane_ring(form.axis_a, form.axis_b)
            ring = [curve(2 * math.pi * index / tools.PLANE_RING_STEPS)
                    for index in range(tools.PLANE_RING_STEPS)]
            self.assertAlmostEqual(tools._vec_norm(ring[0]), 1.0, places=9)
            self.assertAlmostEqual(tools._vec_dot(ring[0], tools.plane_normal(form)), 0.0, places=9)
            for half in ('near', 'far'):
                start = page.index(f'id="planes-fill-{bit}-{half}"')
                points = page[page.index('points="', start) + 8:]
                self.assertGreater(len(points[:points.index('"')].split(' ')), 3)
        # Both planes are painted far half first, so every overlap puts the near plane on top.
        self.assertLess(page.index('id="planes-fill-0-far"'), page.index('id="planes-fill-0-near"'))
        self.assertLess(page.index('id="planes-fill-1-far"'), page.index('id="planes-fill-1-near"'))
        self.assertLess(page.index('id="planes-fill-1-far"'), page.index('id="planes-fill-0-near"'))
        # The cut of each disc is the shared diameter itself, which is what makes the violet line
        # read as lying in both planes rather than floating in front of them.
        for bit in (0, 1):
            _, form = tools.branch_form(state, 0, bit)
            curve = tools.plane_ring(form.axis_a, form.axis_b)
            ring = [curve(2 * math.pi * index / tools.PLANE_RING_STEPS)
                    for index in range(tools.PLANE_RING_STEPS)]
            other = tools.plane_normal(branches[1 - bit][1])
            side = 1.0 if tools._vec_dot(other, tools.FORWARD) < 0 else -1.0
            on_the_line = [point for point in tools.clip_half(ring, other, side)
                           if abs(tools._vec_dot(other, point)) < 1e-9]
            self.assertEqual(len(on_the_line), 2)
            for point in on_the_line:
                self.assertLess(tools._vec_norm(tools._vec_cross(point, axis)), 1e-9)
        # A product branch has no plane to fill, so nothing is drawn for GHZ, W or |000⟩.
        for name in ('ghz', 'w', '000'):
            flat = tools.three_planes_svg(tools.THREE_STATES[name])
            for bit in (0, 1):
                for half in ('near', 'far'):
                    self.assertIn(f'class="plane-fill plane-{half} branch-{bit} is-empty"', flat)
        script = (ROOT / 'tools/three-qubit.js').read_text()
        for token in ('branchAmplitudes', 'branchForm', 'drawPlanes', 'menu-reference',
                      'planeCurve', 'clipHalf', 'planes-fill-${bit}-near'):
            self.assertIn(token, script)

    def test_schmidt_sphere_joins_the_four_endpoints(self):
        # |00⟩ has coincident bases, so the quadrilateral has no area and starts hidden.
        page = (ROOT / 'tools/two-qubit.html').read_text()
        self.assertIn('class="schmidt-parallelogram is-empty" id="schmidt-parallelogram"', page)
        state = schmidt.schmidt_state(45, (0, 0, 1), (1, 0, 0), 0)
        page = tools.schmidt_svg(state)
        form = schmidt.schmidt_form(state)
        cos, sin = math.cos(math.radians(form.theta_deg)), math.sin(math.radians(form.theta_deg))
        corners = (tools.project(form.axis_a), tools.project(tuple(cos * v for v in form.axis_b)),
                   tools.project(tuple(-v for v in form.axis_a)),
                   tools.project(tuple(-sin * v for v in form.axis_b)))
        points = ' '.join(f'{x:.1f},{y:.1f}' for x, y in corners)
        self.assertIn(f'class="schmidt-parallelogram" id="schmidt-parallelogram" points="{points}"/>', page)
        script = (ROOT / 'tools/two-qubit.js').read_text()
        self.assertIn("sQuad: byId('schmidt-parallelogram')", script)
        self.assertIn('parts.sQuad.classList.toggle(\'is-empty\', area < 24)', script)
        css = (ROOT / 'tools/tools.css').read_text()
        self.assertIn('.schmidt-parallelogram{fill:var(--heading);fill-opacity:.06;', css)

    def test_schmidt_sphere_follows_the_model_for_any_state(self):
        state = tools.schmidt.schmidt_state(30, (0, 0, 1), (1, 0, 0), 40)
        page = tools.schmidt_svg(state)
        form = schmidt.schmidt_form(state)
        cos, sin = math.cos(math.radians(form.theta_deg)), math.sin(math.radians(form.theta_deg))
        centre = tools.project((0.0, 0.0, 0.0))
        b_plus = tools.project(tuple(cos * v for v in form.axis_b))
        b_minus = tools.project(tuple(-sin * v for v in form.axis_b))
        for line in (f'id="schmidt-b-plus-line" x1="{centre[0]:.1f}" y1="{centre[1]:.1f}"'
                     f' x2="{b_plus[0]:.1f}" y2="{b_plus[1]:.1f}"',
                     f'id="schmidt-b-minus-line" x1="{centre[0]:.1f}" y1="{centre[1]:.1f}"'
                     f' x2="{b_minus[0]:.1f}" y2="{b_minus[1]:.1f}"'):
            self.assertIn(line, page)
        self.assertIn('|+a⟩', page)
        self.assertIn('|−b⟩', page)

    def test_two_qubit_script_defines_the_same_controls(self):
        script = (ROOT / 'tools/two-qubit.js').read_text()
        for name, _ in tools.GATES:
            self.assertIn(name + ': [[', script)
        for key in ('CNOT', 'CZ', 'SWAP'):
            self.assertIn(key, script)
        for key, _ in tools.TWO_PRESETS:
            self.assertIn(key + ':', script.replace("'", ''))
        self.assertIn('fanOffsets', script)
        self.assertIn('ph-needle', script)
        # The display-basis switch is gone; the panel leads with Normalize instead.
        self.assertNotIn('BELL_LABELS', script)
        self.assertNotIn('basis-bell', script)
        page = (ROOT / 'tools/two-qubit.html').read_text()
        self.assertNotIn('Display basis', page)
        self.assertNotIn('id="basis-hint"', page)
        self.assertLess(page.index('id="normalize-arrows"'), page.index('class="amplitude-strip"'))
        for token in ('schmidtForm', 'drawSchmidt', 'schmidt-b-minus-label', 'schmidt-lambda-0',
                      'schmidt-formula', 'menu-state', 'menu-gate-a', 'menu-gate-two', 'menu-measure',
                      'drawDials'):
            self.assertIn(token, script)
        self.assertNotIn('data-gate-a', script)

    def test_two_qubit_arrows_can_be_resized_and_normalized(self):
        page = (ROOT / 'tools/two-qubit.html').read_text()
        self.assertIn('id="normalize-arrows" aria-describedby="state-norm">Normalize</button>', page)
        self.assertIn('id="state-norm">Σ|c|² = 1.000 — the arrows are normalized.<', page)
        self.assertIn('↑/↓', page)
        script = (ROOT / 'tools/two-qubit.js').read_text()
        for token in ('normalize-arrows', 'state-norm', 'MIN_LENGTH', 'pointerAim', 'reshape',
                      'const weight = () =>', 'const scaled = () =>', 'const products = () =>'):
            self.assertIn(token, script)
        # A stretched arrow must not be rescaled behind the user's back; only the button normalizes.
        self.assertNotIn('if (Math.abs(total - 1) > 1e-9)', script)
        css = (ROOT / 'tools/tools.css').read_text()
        self.assertIn('.ph-normalize{', css)
        self.assertIn('.ph-norm.is-unnormalized{color:var(--warm)}', css)
        # The concurrence arrow sits behind the amplitudes, so it is drawn partly transparent.
        self.assertIn('.ph-needle .ph-arrow{stroke:var(--heading);stroke-width:2.6;stroke-opacity:.5}', css)
        self.assertIn('.ph-head-needle{fill:var(--heading);fill-opacity:.5}', css)

    def test_script_defines_every_gate_and_the_shared_camera(self):
        script = (ROOT / 'tools/single-qubit.js').read_text()
        for name, _ in tools.GATES:
            self.assertIn(name + ': [[', script)
        self.assertIn('dataset.basis', script)
        self.assertIn('pointermove', script)

    def test_rotation_controls_build_the_general_gate(self):
        page = (ROOT / 'tools/single-qubit.html').read_text()
        audit = ControlAudit(page)
        self.assertEqual(audit.axes, [(str(polar), str(azimuth)) for _, polar, azimuth in tools.AXIS_PRESETS])
        self.assertEqual(sorted(field['id'] for field in audit.inputs if field['id'].startswith(('axis-', 'rot-'))),
                         ['axis-phi', 'axis-theta', 'rot-gamma', 'rot-theta'])
        for element in ('apply-rotation', 'axis-vector', 'u-00', 'u-01', 'u-10', 'u-11'):
            self.assertIn(f'id="{element}"', page)
        axis = tools.rotation_axis(*tools.AXIS_ANGLES)
        matrix = tools.rotation_matrix(axis, tools.ROTATION_ANGLE, tools.ROTATION_PHASE)
        self.assertIn('id="axis-vector">n̂ = (', page)
        for row in (0, 1):
            for column in (0, 1):
                self.assertIn(f'id="u-{row}{column}">{tools.complex_text(matrix[row][column])}<', page)

    def test_rotation_axis_presets_are_the_axes_they_name(self):
        root2 = 1 / 2 ** 0.5
        self.assertEqual([round(value, 9) for value in tools.rotation_axis(90, 0)], [1, 0, 0])
        self.assertEqual([round(value, 9) for value in tools.rotation_axis(90, 90)], [0, 1, 0])
        self.assertEqual([round(value, 9) for value in tools.rotation_axis(0, 0)], [0, 0, 1])
        for got, want in zip(tools.rotation_axis(45, 0), (root2, 0, root2)):
            self.assertAlmostEqual(got, want)

    def test_rotation_matrix_reproduces_the_named_gates(self):
        root2 = 1 / 2 ** 0.5
        cases = {'X': ((1, 0, 0), 180, 90, ((0, 1), (1, 0))),
                 'Y': ((0, 1, 0), 180, 90, ((0, -1j), (1j, 0))),
                 'Z': ((0, 0, 1), 180, 90, ((1, 0), (0, -1))),
                 'H': ((root2, 0, root2), 180, 90, ((root2, root2), (root2, -root2))),
                 'S': ((0, 0, 1), 90, 45, ((1, 0), (0, 1j)))}
        for name, (axis, theta, gamma, want) in cases.items():
            got = tools.rotation_matrix(axis, theta, gamma)
            for row in (0, 1):
                for column in (0, 1):
                    self.assertAlmostEqual(got[row][column], want[row][column], places=9, msg=name)

    def test_rotation_matrix_is_unitary_and_the_phase_is_global(self):
        for polar, azimuth in ((0, 0), (37, 123), (90, 250), (180, 45)):
            axis = tools.rotation_axis(polar, azimuth)
            for theta, gamma in ((0, 0), (73, 210), (180, 90), (360, 0)):
                unit = tools.rotation_matrix(axis, theta, gamma)
                square = [[sum(unit[row][k] * unit[column][k].conjugate() for k in (0, 1))
                           for column in (0, 1)] for row in (0, 1)]
                for row in (0, 1):
                    for column in (0, 1):
                        self.assertAlmostEqual(square[row][column], 1 if row == column else 0, places=9)
        bare = tools.rotation_matrix((0.6, 0.8, 0), 140, 0)
        phased = tools.rotation_matrix((0.6, 0.8, 0), 140, 17)
        for row in (0, 1):
            for column in (0, 1):
                self.assertAlmostEqual(phased[row][column] * cmath.exp(-1j * math.radians(17)),
                                       bare[row][column], places=9)

    def test_rotation_axis_is_drawn_where_the_state_plane_projects_it(self):
        audit = ControlAudit((ROOT / 'tools/single-qubit.html').read_text())
        axis = tools.rotation_axis(*tools.AXIS_ANGLES)
        tip, tail = tools.project(axis), tools.project(tuple(-value for value in axis))
        line = audit.axis_line
        self.assertEqual((line['x1'], line['y1']), (f'{tail[0]:.1f}', f'{tail[1]:.1f}'))
        self.assertEqual((line['x2'], line['y2']), (f'{tip[0]:.1f}', f'{tip[1]:.1f}'))

    def test_rotation_axis_has_a_labelled_handle_outside_the_rim(self):
        audit = ControlAudit((ROOT / 'tools/single-qubit.html').read_text())
        tip = tools.project(tools.rotation_axis(*tools.AXIS_ANGLES))
        self.assertEqual((audit.axis_handle['cx'], audit.axis_handle['cy']),
                         (f'{tip[0]:.1f}', f'{tip[1]:.1f}'))
        self.assertGreater(float(audit.axis_handle['r']), 10)
        self.assertEqual(audit.axis_label['text-anchor'], 'middle')
        offset = math.hypot(float(audit.axis_label['x']) - tip[0], float(audit.axis_label['y']) - tip[1])
        self.assertGreater(offset, 15)      # clear of the handle at the tip
        self.assertLess(offset, 40)         # and still read as its label

    def test_majorana_cat_state_is_n_stars_round_the_equator(self):
        stars = tools.majorana_stars(tools.MAJORANA_DEFAULT)
        self.assertEqual(len(stars), tools.MAJORANA_N)
        for point in stars:
            self.assertAlmostEqual(tools._vec_norm(point), 1.0, places=9)
            self.assertAlmostEqual(point[2], 0.0, places=9)
        # Roots of zⁿ + 1 are equally spaced, so consecutive azimuths differ by 2π/n.
        angles = sorted(math.atan2(point[1], point[0]) % (2 * math.pi) for point in stars)
        steps = [(second - first) % (2 * math.pi) for first, second in zip(angles, angles[1:] + angles[:1])]
        for step in steps:
            self.assertAlmostEqual(step, 2 * math.pi / tools.MAJORANA_N, places=9)

    def test_majorana_dicke_state_counts_its_poles(self):
        for excited in range(5):
            coefficients = [1 + 0j if index == excited else 0j for index in range(5)]
            stars = tools.majorana_stars(coefficients)
            south = sum(1 for point in stars if point[2] < -0.999999)
            north = sum(1 for point in stars if point[2] > 0.999999)
            self.assertEqual((south, north), (excited, 4 - excited))

    def test_majorana_stars_round_trip_to_their_state(self):
        cases = [tools.MAJORANA_DEFAULT,
                 [1 + 0j if index == 2 else 0j for index in range(5)],
                 [cmath.exp(0.7j * index) / (index + 1) for index in range(5)],
                 [index + 0.5j * index ** 2 for index in range(6)]]
        for coefficients in cases:
            amplitudes = tools.majorana_state(tools.majorana_stars(coefficients))
            norm = math.sqrt(sum(abs(value) ** 2 for value in coefficients))
            expected = [value / norm for value in coefficients]
            # Up to one global phase, fixed by the largest component so the zeros stay harmless.
            pivot = max(range(len(expected)), key=lambda index: abs(expected[index]))
            phase = cmath.exp(1j * (cmath.phase(amplitudes[pivot]) - cmath.phase(expected[pivot])))
            for got, want in zip(amplitudes, expected):
                self.assertAlmostEqual(abs(got / phase - want), 0, places=6)

    def test_majorana_readouts_match_the_known_states(self):
        coherent = [(0.0, 0.0, 1.0)] * tools.MAJORANA_N
        cases = {'cat': (tools.MAJORANA_DEFAULT, 0.0, 0.5),
                 'dicke-2': ([1 + 0j if index == 2 else 0j for index in range(5)], 0.0, 0.375),
                 'w': ([1 + 0j if index == 1 else 0j for index in range(5)], 0.5, 0.421875),
                 'coherent': (tools.majorana_state(coherent), 1.0, 1.0)}
        for name, (coefficients, spin, fidelity) in cases.items():
            report = tools.majorana_report(coefficients)
            self.assertAlmostEqual(report['spin'], spin, places=9, msg=name)
            self.assertAlmostEqual(report['fidelity'], fidelity, places=6, msg=name)

    def test_majorana_polynomial_is_set_as_tex(self):
        self.assertEqual(tools.majorana_polynomial_tex(tools.MAJORANA_DEFAULT), 'P(z)=0.71z^{4}+0.71')
        # The printed polynomial is the one whose roots are the stars, so a product state shows
        # a perfect power of one linear form.
        self.assertEqual(tools.majorana_polynomial_tex([1 + 0j if index == 1 else 0j for index in range(5)]),
                         'P(z)=2.00z')
        product = tools.majorana_state([(1.0, 0.0, 0.0)] * 3)
        self.assertEqual(tools.majorana_polynomial_tex(product), 'P(z)=0.35z^{3}+1.06z^{2}+1.06z+0.35')
        # A coefficient with both parts is bracketed, or it would read as two terms, and a
        # negative term is joined with a minus rather than a signed bracket after a plus.
        self.assertEqual(tools.majorana_polynomial_tex([0.5 + 0.5j, 0.5 - 0.5j]),
                         'P(z)=(0.50-0.50i)z+(0.50+0.50i)')
        self.assertEqual(tools.majorana_polynomial_tex([-0.4 - 0.3j, 0.2 + 0.6j, -0.5]),
                         'P(z)=-0.50z^{2}+(0.28+0.85i)z-(0.40+0.30i)')
        # A coefficient whose real part is a tiny negative must not flip sign for ever.
        self.assertEqual(tools.majorana_term_tex(3.2e-8 - 0.048j), ('-', '0.05i'))
        self.assertEqual(tools.majorana_term_tex(-3.2e-8 + 0.048j), ('+', '0.05i'))

    def test_majorana_page_draws_the_stars_the_build_computed(self):
        page = (ROOT / 'tools/majorana.html').read_text()
        report = tools.majorana_report(tools.MAJORANA_DEFAULT)
        start = page[page.index('data-stars="') + 12:]
        start = start[:start.index('"')]
        drawn = [tuple(float(value) for value in point.split(',')) for point in start.split(' ')]
        self.assertEqual(len(drawn), tools.MAJORANA_N)
        for got, want in zip(drawn, report['stars']):
            for axis in range(3):
                self.assertAlmostEqual(got[axis], want[axis], places=9)
        for index, point in enumerate(report['stars']):
            x, y = tools.project(point)
            self.assertIn(f'id="majorana-star-{index}" cx="{x:.1f}" cy="{y:.1f}"', page)
        for name in ('majorana-title', 'majorana-count', 'majorana-spin', 'majorana-fidelity',
                     'majorana-entanglement', 'majorana-polynomial', 'majorana-n', 'majorana-star',
                     'majorana-theta', 'majorana-phi', 'majorana-reset-view', 'majorana-rows',
                     'majorana-status'):
            self.assertIn(f'id="{name}"', page)
        # The readouts the build printed are the ones the script recomputes, so nothing jumps on load.
        self.assertIn(f'<dd id="majorana-spin">{report["spin"]:.3f}</dd>', page)
        self.assertIn(f'<dd id="majorana-fidelity">{report["fidelity"]:.3f}</dd>', page)
        # The polynomial readout, like the prose, is MathJax rather than a unicode approximation.
        self.assertIn(r'\(P(z)=0.71z^{4}+0.71\)', page)

    def test_majorana_script_and_styles_mirror_the_build(self):
        script = (ROOT / 'tools/majorana.js').read_text()
        for token in ('stateOf', 'starsOf', 'rootsOf', 'coherentOverlap', 'spinLength', 'polynomialTex',
                      'tex2svgPromise',
                      'const RINGS = 48', 'dataset.stars', 'majorana-reset-view',
                      'data-majorana-preset', 'polynomialCoefficients'):
            self.assertIn(token, script)
        style = (ROOT / 'tools/tools.css').read_text()
        for rule in ('.majorana-star', '.majorana-index', '.majorana-polynomial', '.majorana-table'):
            self.assertIn(rule, style)

    def test_majorana_coincident_stars_share_one_label(self):
        stars = [(0.0, 0.0, 1.0)] * 3
        groups = tools.majorana_groups(stars)
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0]['indices'], [0, 1, 2])
        apart = tools.majorana_groups(tools.majorana_stars(tools.MAJORANA_DEFAULT))
        self.assertEqual(len(apart), tools.MAJORANA_N)
        page = tools.majorana_svg('majorana', stars)
        self.assertEqual(page.count('class="majorana-index'), 1)
        self.assertEqual(page.count('id="majorana-star-'), 3)
        self.assertIn('>1·2·3</text>', page)

    def test_script_applies_the_matrix_the_controls_build(self):
        script = (ROOT / 'tools/single-qubit.js').read_text()
        for token in ('rotationMatrix', 'rotationAxis', 'rotationReadout', 'apply-rotation',
                      'data-axis-theta', 'bloch-naxis', 'bloch-npole', 'bloch-nhandle',
                      'bloch-nlabel', 'nearAxis', 'setAxisAngles', 'is-aiming-axis'):
            self.assertIn(token, script)

    def test_applied_rotation_leaves_an_orbit_cone_and_arc(self):
        page = (ROOT / 'tools/single-qubit.html').read_text()
        for element in ('bloch-orbit', 'bloch-cone', 'bloch-arc'):
            self.assertIn(f'id="{element}"', page)
        style = (ROOT / 'tools/tools.css').read_text()
        for rule in ('.bloch-rotation-orbit', '.bloch-rotation-cone', '.bloch-rotation-arc'):
            self.assertIn(rule, style)
        script = (ROOT / 'tools/single-qubit.js').read_text()
        for token in ('rotateVector', 'showRotationOrbit', 'showRotationPath', 'clearRotationPath',
                      'bloch-orbit', 'bloch-cone', 'bloch-arc', 'prefers-reduced-motion'):
            self.assertIn(token, script)

if __name__ == '__main__': unittest.main()
