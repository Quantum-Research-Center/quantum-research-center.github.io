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

COURSE_TITLE = 'Tensor Geometry and Entanglement'
COURSE_SUBTITLE = 'The new Euclidean and arithmetic geometry of tensors, and what it says about entangled quantum states'
COURSE_ABOUT = 'Three laboratories want to share entanglement. They can hold GHZ states, in which all three are correlated together, or EPR pairs, each shared by two of them. If every laboratory may only act on its own systems, how many GHZ states does it take to make one EPR pair between each pair of laboratories, and how many EPR pairs to make a GHZ state? Written as tensors, a GHZ state is the diagonal tensor, the indicator function of the triples \\((s,s,s)\\), and an EPR pair is the diagonal tensor on two parties, which we call a wire. Making the three wires from one diagonal tensor is the same algebraic problem as multiplying matrices with few multiplications, so its answer is governed by the matrix multiplication exponent \\(\\omega\\). The course studies a new way to bound such conversions, from manuscripts released in November and December 2026 that have not yet been peer reviewed. Place the laboratories at points of a plane, and give every tensor a price that local processing can never increase. The manuscripts announce prices under which a wire costs its length per bit and a diagonal tensor on three parties costs half the perimeter of their triangle. Comparing the price before and after a conversion then bounds what the conversion can achieve. An arithmetic version of the geometry asks which of these bounds still hold when the conversion is only approximate.'
COURSE_PREREQUISITES = 'Linear algebra: bases, linear maps, matrix rank, and determinants. Tensor products, the quantum reading of tensors as states, and every tool from the theory of tensors are developed from the beginning. Familiarity with qubits and pure states, at the level of the basic <a href="../information/index.html">Quantum Information</a> course, makes the quantum side easier but is not required. No algebraic geometry or number theory is assumed.'
COURSE_EXTRA = (
    '<p><strong>Status of the research.</strong> The course follows manuscripts that OpenAI released in November and December 2026: '
    '<a href="https://github.com/openai/math/blob/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf">Euclidean geometry in the asymptotic spectrum of tensors</a>, '
    '<a href="https://github.com/openai/math/blob/main/preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/paper.pdf">The matrix multiplication exponent is nine fourths</a>, and '
    '<a href="https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf">Arithmetic tensor geometry</a>. '
    'None of them has been peer reviewed. Each chapter separates three kinds of statement: what is proved in the chapter, established results that are cited, and announced claims that have not been checked by independent experts. '
    'See the news article <a href="../../news/articles/matrix-multiplication-exponent-nine-fourths/index.html">on the nine-fourths claim</a> for the announcement.</p>'
    '<p><strong>Scope.</strong> The course is about one body of new mathematics, the Euclidean and arithmetic geometry of tensors, and its application to quantum mechanics and entanglement. It develops only the tensor theory that this geometry is built on: restriction, rank, many copies and Strassen’s asymptotic spectrum. Quantum mechanics enters as a reading of the results, a tensor divided by its length being a state and a restriction being a conversion by local operations, never as a separate theory from which results are borrowed.</p>'
    '<p><strong>Plan of the course.</strong> Chapters 1 and 2 build the objects: tensors as functions on products of finite index sets, read as multipartite states, and the conversions that local maps allow, read as SLOCC. '
    'Chapters 3 and 4 pass to many copies, where conversions become rates, as they are for entangled states in a laboratory, and Strassen’s spectral points decide every conversion; the matrix multiplication exponent \\(\\omega\\) is one such rate: asymptotically, a triangle of EPR pairs of dimension \\(n\\) needs a GHZ state of \\(\\omega\\log_2n\\) bits. '
    'Chapters 5 and 6 develop the new geometry: the parties are placed in a plane and each wire is priced by its length, which explains why such prices prove \\(\\omega\\ge2\\) and what a tripod must do to prove more. '
    'Chapter 7 compares those prices with the quantum functionals, the spectral points built from reduced states. Chapter 8 develops the arithmetic geometry, which asks which bounds survive two kinds of error at once. Chapter 9 collects the applications as rates for converting GHZ states, EPR pairs and many-party entanglement.</p>'
    '<p>The <a href="explore.html">map and slides</a> show the same course as a graph, with a short slide deck for every chapter and section.</p>'
    '<p>Conventions: logarithms are base two; parties are named \\(A,B,C\\) and indices \\(i,j,k\\); a tensor is unnormalized unless it is called a state. Each chapter has worked checks, ten exercises with hints and reasoned solutions, and small calculations that the verifier in <code>tools/check_examples.py</code> repeats.</p>'
)

COURSE = Course(
    root=ROOT,
    title=COURSE_TITLE,
    tagline='New tensor geometry, applied to entanglement',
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
)



def write_explore(body):
    page = replace(COURSE, styles=COURSE.styles + ('../computing/assets/explore.css',), scripts=COURSE.scripts + ('../computing/assets/explore.js',))
    page.chapters = CHAPTERS  # navigation() reads the manifest that build() attaches
    (ROOT / 'explore.html').write_text(shell(page, 'explore', 'Map and slides', body))
    version_pages(ROOT)


CHAPTERS = json.loads((ROOT / 'chapters.json').read_text())

if __name__ == '__main__':
    build(COURSE)
    build_explore(ROOT, COURSE_TITLE, CHAPTERS, [], write_explore)
