#!/usr/bin/env python3
"""Build the Tensor Geometry and Entanglement course."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from course_builder import METHOD_GUIDE, Course, build
from explore import build_explore

COURSE_TITLE = 'Tensor Geometry and Entanglement'
COURSE_SUBTITLE = 'Euclidean and arithmetic geometry of tensors, from shared labels to matrix multiplication and multipartite entanglement'
COURSE_ABOUT = 'Three parties can share one label that all of them see, or a separate label between each pair of them. Which arrangement is worth more, and how many of one does it take to make the other? The matrix multiplication exponent and the conversion of multipartite entangled states are both answers to this question. We place the parties at points of a plane and ask what price a shared label can carry. It turns out that a wire costs its length and a label shared by three parties costs half the perimeter of their triangle. This geometry, together with an arithmetic version that tolerates two kinds of error, is the subject of the course.'
COURSE_PREREQUISITES = 'Linear algebra: bases, linear maps, matrix rank, and determinants. Tensor products, the quantum reading of tensors as states, and every tool from the theory of tensors are developed from the beginning. Familiarity with qubits and pure states, at the level of the basic <a href="../information/index.html">Quantum Information</a> course, makes the quantum side easier but is not required. No algebraic geometry or number theory is assumed.'
PLAN = [
    dict(number=3, title='Many copies', question='How many shared bits does each copy of a triangle of wires need?', builds_on=['section-1-3', 'section-2-2', 'section-2-4'],
         summary='Matrix products compose under tensor powers, so the exponent \\(\\omega\\) is a rate. Asymptotic rank, asymptotic restriction, and the number of GHZ states needed per copy.'),
    dict(number=4, title='The asymptotic spectrum', question='Which numbers can never increase under local maps?', builds_on=['section-2-1', 'chapter-03'],
         summary='Numbers that add over direct sums, multiply over tensor products, and never increase under local maps. Strassen’s duality theorem, support functionals, and the W-to-GHZ conversion rate.'),
    dict(number=5, title='Cuts and widths', question='What does an average over all straight cuts measure?', builds_on=['section-2-3', 'chapter-04'],
         summary='Averaging the logarithm of the Schmidt rank over all straight cuts of the plane gives the mean width of a point set. Why that average is not yet a price.'),
    dict(number=6, title='Euclidean prices', question='Can a wire cost exactly its length?', builds_on=['section-1-2', 'chapter-04', 'chapter-05'],
         summary='Wires cost their length; a shared label costs the mean width of its sites; a triangle of wires then needs \\(r\\ge n^2\\). How a tripod geometry is claimed to give \\(9/4\\).'),
    dict(number=7, title='Quantum functionals', question='Do the entropies of quantum states give prices too?', builds_on=['section-2-3', 'chapter-04'],
         summary='Entanglement polytopes and the entropies of marginals as points of the same spectrum.'),
    dict(number=8, title='Arithmetic tensor geometry', question='Which rank bounds survive two kinds of error at once?', builds_on=['section-2-4', 'chapter-06'],
         summary='Rank bounds that survive a small error and an error divisible by a power of two, the little Coppersmith–Winograd tensor that cut ranks cannot see, and field traces.'),
    dict(number=9, title='Entanglement transformations', question='What does the geometry say about converting entangled states?', builds_on=['section-2-1', 'chapter-06', 'chapter-07'],
         summary='What the geometry says about converting multipartite states, what is proved, and what remains open.'),
]

COURSE_EXTRA = (
    '<p><strong>Status of the research.</strong> The course follows manuscripts that OpenAI released in November and December 2026: '
    '<a href="https://github.com/openai/math/blob/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf">Euclidean geometry in the asymptotic spectrum of tensors</a>, '
    '<a href="https://github.com/openai/math/blob/main/preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/paper.pdf">The matrix multiplication exponent is nine fourths</a>, and '
    '<a href="https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf">Arithmetic tensor geometry</a>. '
    'None of them has been peer reviewed. Each chapter separates three kinds of statement: what is proved in the chapter, established results that are cited, and announced claims that have not been checked by independent experts. '
    'See the news article <a href="../../news/articles/matrix-multiplication-exponent-nine-fourths/index.html">on the nine-fourths claim</a> for the announcement.</p>'
    '<p id="course-plan"><strong>Plan of the course.</strong> Chapters 1–2 are drafted. The planned sequence continues as a chain of consequences:</p><ol start="3">'
    + ''.join(f'<li><strong>{p["title"]}.</strong> {p["summary"]}</li>' for p in PLAN) + '</ol>'
    '<p>The <a href="explore.html">map and slides</a> show the same plan as a graph, with a short slide deck for every chapter and section.</p>'
    '<p>Conventions: logarithms are base two; parties are named \\(A,B,C\\) and indices \\(i,j,k\\); a tensor is unnormalized unless it is called a state. Each chapter has worked checks, ten exercises with hints and reasoned solutions, and small calculations that the verifier in <code>tools/check_examples.py</code> repeats.</p>'
)

COURSE = Course(
    root=ROOT,
    title=COURSE_TITLE,
    tagline='Shared labels, prices, and entanglement',
    subtitle=COURSE_SUBTITLE,
    about=COURSE_ABOUT,
    prerequisites=COURSE_PREREQUISITES,
    extra=COURSE_EXTRA,
    description='Tensor rank, Strassen’s asymptotic spectrum, Euclidean and arithmetic tensor geometry, the matrix multiplication exponent, and multipartite entanglement.',
    resources='<nav class="book-resources" aria-label="Related courses"><a href="explore.html">Map and slides</a><a href="../information-theory/index.html">Quantum Information Theory</a><a href="../information/index.html">Quantum Information</a></nav>',
    search_example='wire, restriction, or border rank',
    guide=METHOD_GUIDE,
    styles=('assets/tensors.css',),
    scripts=('assets/tensors.js',),
)

if __name__ == '__main__':
    build(COURSE)
    build_explore(COURSE, PLAN)
