#!/usr/bin/env python3
"""Build the Quantum Programming course.

The chapters come from the lecture notebooks in notebooks/: run checks/execute_notebooks.py
and notebook_pages.py (in the course's virtual environment) after changing a notebook.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from course_builder import Course, build

COURSE = Course(book_key='qp', search_prompt='Search the course outline.',
    root=ROOT,
    title='Quantum Programming',
    tagline='Lecture notebooks in Qiskit',
    subtitle='Quantum programming with Qiskit, from state vectors to IBM hardware',
    about='Eighteen chapters, one for each lecture notebook: states, gates and circuits; no-cloning and teleportation; the algorithms of Deutsch, Deutsch and Jozsa, Grover, the Fourier transform, phase estimation and order finding; and transpilation, primitives, Aer and IBM Runtime, ending with project problems. Every code cell was run with the pinned versions, and each chapter can be downloaded as its notebook.',
    prerequisites='Basic linear algebra and Python. Chapter 1 reviews the postulates of quantum mechanics and Chapter 2 the Dirac notation used throughout.',
    extra='<p><a href="TESTING.md">Tested environment</a> · <a href="requirements.txt">Pinned dependencies</a></p>',
    description='Quantum programming with Qiskit: lecture notebooks on states, gates, circuits, algorithms, transpilation, noise and IBM hardware, by Mithilesh Kumar.',
    resources='<nav class="book-resources" aria-label="Related courses"><a href="../computing/index.html">Quantum Computing</a><a href="../algorithms/index.html">Quantum Algorithms</a></nav>',
    search_example='Bloch sphere, Grover, or transpilation',
    guide=(),
    lesson_note='This chapter reproduces a lecture notebook. Every code cell was run with the pinned versions in TESTING.md, and its output is shown below it; the notebook itself can be downloaded at the top of the chapter.',
    draft_note=' are lecture notebooks with their code outputs.',
    styles=('assets/notebook.css',),
    scripts=('assets/animations.js',),
)

if __name__ == '__main__':
    build(COURSE)
