#!/usr/bin/env python3
"""Build Qubit Mechanics, the entry course: linear algebra and finite-dimensional quantum mechanics."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from course_builder import METHOD_GUIDE, Course, build
from qm_figures import prepare

COURSE_TITLE = 'Qubit Mechanics'
COURSE_SUBTITLE = 'Linear algebra and finite-dimensional quantum mechanics'
COURSE_ABOUT = (
    'Quantum theory is written in the language of linear algebra. A state is a unit vector, a measurement is an '
    'orthonormal basis or a Hermitian operator, a change in time is a unitary operator, and two systems together live '
    'in a tensor product. This course teaches that language and the theory together, for systems with finitely many '
    'distinguishable outcomes, the qubit above all. The first four chapters build the linear algebra from complex '
    'numbers to the spectral theorem; the last six state the postulates of quantum mechanics and work out what follows '
    'from them, up to density operators, generalised measurements and noise. Every other course on this site starts '
    'from here.'
)
COURSE_PREREQUISITES = (
    'Secondary-school algebra and trigonometry, and the habit of checking a claim on a small example. Matrices and '
    'complex numbers are introduced from the beginning, and no physics is assumed.'
)
COURSE_EXTRA = (
    '<p><strong>How the chapters are written.</strong> Each chapter leads with definitions and worked examples. '
    'Properties, lemmas and theorems are set apart in statement boxes, and each proof is folded beneath its statement '
    'so that a first reading can follow the results and a second can check them. Postulates of quantum mechanics are '
    'marked separately from theorems: they are the assumptions of the theory, and the rest of the chapter derives '
    'their consequences.</p>'
    '<p><strong>Figures.</strong> Most sections open with an interactive figure that draws its subject: complex '
    'multiplication as rotation, a matrix moving the grid of the plane, eigenvectors as the directions an operator '
    'keeps, qubit states on the Bloch sphere, measurement statistics building up shot by shot, precession and Rabi '
    'oscillation, entanglement as the rank of a matrix of amplitudes, mixtures inside the Bloch ball, and noise '
    'deforming it. Each figure shows a meaningful state without JavaScript and is described in its caption.</p>'
    '<p><strong>Where it leads.</strong> <a href="../computing/index.html">Quantum Computing</a>, '
    '<a href="../information/index.html">Quantum Information</a>, <a href="../foundations/index.html">Quantum '
    'Foundations</a>, <a href="../experiments/index.html">Quantum Experiments</a> and '
    '<a href="../programming/index.html">Quantum Programming</a> assume the material of this course; the last section '
    'of Chapter 10 says what each of them takes from it.</p>'
)

COURSE = Course(book_key='qm',
    root=ROOT,
    title=COURSE_TITLE,
    tagline='Linear algebra and finite-dimensional quantum mechanics',
    subtitle=COURSE_SUBTITLE,
    about=COURSE_ABOUT,
    prerequisites=COURSE_PREREQUISITES,
    extra=COURSE_EXTRA,
    description='The entry course: complex vector spaces, inner products, operators and the spectral theorem, then the postulates of quantum mechanics for qubits, measurement, dynamics, entanglement, density operators and quantum channels.',
    resources='<nav class="book-resources" aria-label="Related courses"><a href="../computing/index.html">Quantum Computing</a><a href="../information/index.html">Quantum Information</a><a href="../foundations/index.html">Quantum Foundations</a><a href="../../software/index.html">Tools</a></nav>',
    search_example='Bloch sphere, eigenvalue, or partial trace',
    guide=METHOD_GUIDE,
    lesson_note='Definitions and examples come first in each section. Theorems, lemmas and properties are stated in boxes with their proofs folded beneath; postulates of quantum mechanics are marked as assumptions.',
    draft_note=' are written as drafts: definitions, worked examples, statements with proofs, interactive figures and solved problems.',
    styles=('assets/qubit.css',),
    scripts=('assets/qubit.js',),
    landing_map=dict(
        parts=[
            dict(
                id='linear-algebra',
                title='Part I · Linear Algebra',
                colour='--blue',
                chapters=['01-complex-vectors', '02-inner-products', '03-operators', '04-spectral'],
            ),
            dict(
                id='quantum-mechanics',
                title='Part II · Quantum Mechanics of Qubits',
                colour='--violet',
                chapters=['05-qubit-states', '06-measurement', '07-dynamics', '08-composite', '09-density', '10-operations'],
            ),
        ],
        positions={
            '01-complex-vectors': (210, 210),
            '02-inner-products':  (220, 490),
            '03-operators':       (515, 480),
            '04-spectral':        (525, 205),
            '05-qubit-states':    (910, 205),
            '06-measurement':     (1210, 190),
            '07-dynamics':        (1510, 210),
            '08-composite':       (1500, 490),
            '09-density':         (1200, 500),
            '10-operations':      (915, 485),
        },
        links=[
            ('02-inner-products', '05-qubit-states'),
            ('04-spectral', '06-measurement'),
            ('04-spectral', '07-dynamics'),
            ('05-qubit-states', '07-dynamics'),
            ('05-qubit-states', '08-composite'),
            ('06-measurement', '09-density'),
            ('04-spectral', '10-operations'),
        ],
    ),
)

if __name__ == '__main__':
    build(COURSE, prepare_manuscript=prepare)
