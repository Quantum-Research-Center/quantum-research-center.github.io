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
COURSE_SUBTITLE = 'Euclidean and arithmetic geometry of tensors, from shared labels to matrix multiplication and multipartite entanglement'
COURSE_ABOUT = 'Three parties can share one label that all of them see, or a separate label between each pair of them. Which arrangement is worth more, and how many of one does it take to make the other? The matrix multiplication exponent and the conversion of multipartite entangled states are both answers to this question. We place the parties at points of a plane and ask what price a shared label can carry. It turns out that a wire costs its length and a label shared by three parties costs half the perimeter of their triangle. This geometry, together with an arithmetic version that tolerates two kinds of error, is the subject of the course.'
COURSE_PREREQUISITES = 'Linear algebra: bases, linear maps, matrix rank, and determinants. Tensor products, the quantum reading of tensors as states, and every tool from the theory of tensors are developed from the beginning. Familiarity with qubits and pure states, at the level of the basic <a href="../information/index.html">Quantum Information</a> course, makes the quantum side easier but is not required. No algebraic geometry or number theory is assumed.'
COURSE_EXTRA = (
    '<p><strong>Status of the research.</strong> The course follows manuscripts that OpenAI released in November and December 2026: '
    '<a href="https://github.com/openai/math/blob/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf">Euclidean geometry in the asymptotic spectrum of tensors</a>, '
    '<a href="https://github.com/openai/math/blob/main/preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/paper.pdf">The matrix multiplication exponent is nine fourths</a>, and '
    '<a href="https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf">Arithmetic tensor geometry</a>. '
    'None of them has been peer reviewed. Each chapter separates three kinds of statement: what is proved in the chapter, established results that are cited, and announced claims that have not been checked by independent experts. '
    'See the news article <a href="../../news/articles/matrix-multiplication-exponent-nine-fourths/index.html">on the nine-fourths claim</a> for the announcement.</p>'
    '<p><strong>Plan of the course.</strong> Chapters 1 and 2 build the objects: tensors as records of shared labels, and the conversions that local maps allow. '
    'Chapters 3 and 4 pass to many copies, where the exponent \\(\\omega\\) becomes a rate and Strassen’s spectral points decide every conversion. '
    'Chapters 5 and 6 place the parties in a plane and price each wire by its length, which explains why such prices prove \\(\\omega\\ge2\\) and what a tripod must do to prove more. '
    'Chapter 7 compares those prices with the quantum functionals, Chapter 8 asks which bounds survive two kinds of error at once, and Chapter 9 reads the results as rates for converting entangled states.</p>'
    '<p>The <a href="explore.html">map and slides</a> show the same course as a graph, with a short slide deck for every chapter and section.</p>'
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



def write_explore(body):
    page = replace(COURSE, styles=COURSE.styles + ('../computing/assets/explore.css',), scripts=COURSE.scripts + ('../computing/assets/explore.js',))
    page.chapters = CHAPTERS  # navigation() reads the manifest that build() attaches
    (ROOT / 'explore.html').write_text(shell(page, 'explore', 'Map and slides', body))
    version_pages(ROOT)


CHAPTERS = json.loads((ROOT / 'chapters.json').read_text())

if __name__ == '__main__':
    build(COURSE)
    build_explore(ROOT, COURSE_TITLE, CHAPTERS, [], write_explore)
