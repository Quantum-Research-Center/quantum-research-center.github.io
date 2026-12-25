#!/usr/bin/env python3
"""Build the Tensor Geometry and Entanglement course."""
from dataclasses import replace
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from asset_versions import version_pages
from course_builder import METHOD_GUIDE, Course, build, shell
from course_explore import build_explore
from geometry_figures import comparison, draw_figures

COURSE_TITLE = 'Tensor Geometry and Entanglement'
COURSE_SUBTITLE = 'Euclidean and arithmetic tensor geometry'
COURSE_ABOUT = (
    comparison(cover=True)
    + r'This course develops <em>Euclidean and arithmetic tensor geometry</em>—a new mathematical framework that assigns tensors geometric <em>prices</em> that local linear maps can never increase—and applies it to multipartite quantum entanglement. '
    r'In the three diagrams above, three tensor factors sit at the corners of a unit equilateral triangle: a single edge is a pairwise wire (quantum reading: one EPR pair) of price \(1\), a shaded triangle is a three-way shared bit (one GHZ bit) of price \(\tfrac32\), and three independent edges form the matrix-multiplication tensor (three EPR pairs) of price \(3\). '
    r'Comparing these prices bounds how many copies of one tensor are needed to build another. The course builds the tensor theory from scratch, derives where these geometric prices come from, and examines how much of them survives approximate conversions.'
)
COURSE_PREREQUISITES = 'Start with bases, linear maps, matrix rank and determinants. Chapter 5 uses a definite integral. Chapter 7 uses reduced density matrices, introduced in <a href="../information/index.html">Quantum Information</a>. Chapter 8 develops the number theory it uses.'
COURSE_EXTRA = (
    r'<p><strong>Reading path.</strong> Chapters 1–4 develop tensors, local linear restrictions, and asymptotic conversion rates, and interpret them as local transformations of entangled states. '
    r'<a href="05-cuts-widths.html">Chapter 5</a> computes a price by averaging cuts and tests where that method fails. '
    r'<a href="06-euclidean-prices.html">Chapter 6</a> derives the triangle formula from geometric assumptions. Chapter 7 compares it with entropy. '
    r'<a href="08-arithmetic.html">Chapter 8</a> follows the same shared bit through a small error and a divisibility constraint. Chapter 9 returns to conversion rates.</p>'
    r'<p><strong>Sources and status.</strong> The course distinguishes its own derivations, cited results and claims from OpenAI’s unreviewed manuscripts. '
    '<a href="https://github.com/openai/math/blob/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf">Euclidean geometry in the asymptotic spectrum of tensors</a>, '
    '<a href="https://github.com/openai/math/blob/main/preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/paper.pdf">The matrix multiplication exponent is nine fourths</a>, and '
    '<a href="https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf">Arithmetic tensor geometry</a>. '
    'The <a href="../../news/articles/matrix-multiplication-exponent-nine-fourths/index.html">news article on matrix multiplication</a> discusses the separate claim about the exponent.</p>'
    r'<p>All logarithms use base two. We keep tensors unnormalized until interpreting them as quantum states. The <a href="explore.html">map and slides</a> follow the same examples.</p>'
)

COURSE = Course(book_key='tg',
    root=ROOT,
    title=COURSE_TITLE,
    tagline='Euclidean and arithmetic tensor geometry',
    subtitle=COURSE_SUBTITLE,
    about=COURSE_ABOUT,
    prerequisites=COURSE_PREREQUISITES,
    extra=COURSE_EXTRA,
    description='The new Euclidean and arithmetic geometry of tensors and its application to multipartite entanglement: diagonal tensors as GHZ states, wires as EPR pairs, prices as bounds on entanglement conversion.',
    resources='<nav class="book-resources" aria-label="Related courses"><a href="explore.html">Map and slides</a><a href="../information-theory/index.html">Quantum Information Theory</a><a href="../information/index.html">Quantum Information</a></nav>',
    search_example='wire, restriction, or border rank',
    guide=METHOD_GUIDE,
    styles=('assets/tensors.css',),
    scripts=('assets/tensors.js',),
    landing_map=dict(
        colour='--topic-information',
        actions=[('Map and slides', 'explore.html')],
    ),
)



def write_explore(body):
    page = replace(COURSE, styles=COURSE.styles + ('../shared/explore.css',), scripts=COURSE.scripts + ('../shared/explore.js',))
    page.chapters = CHAPTERS  # navigation() reads the manifest that build() attaches
    (ROOT / 'explore.html').write_text(shell(page, 'explore', 'Map and slides', body))
    version_pages(ROOT)


CHAPTERS = json.loads((ROOT / 'chapters.json').read_text())

if __name__ == '__main__':
    build(COURSE, prepare_manuscript=draw_figures)
    build_explore(ROOT, COURSE_TITLE, CHAPTERS, [], write_explore, prepare=draw_figures)
