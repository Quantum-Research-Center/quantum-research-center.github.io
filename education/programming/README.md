# Quantum Programming

Mithilesh Kumar's lecture notebooks on quantum programming with Qiskit
(github.com/drmithileshkumar/qiskit), one chapter per notebook: introduction, state vectors,
gates, circuits, no-cloning, teleportation, Deutsch, Deutsch–Jozsa, Grover, the quantum
Fourier transform, phase estimation, order finding, the hidden subgroup problem,
transpilation, primitives, Aer, IBM Runtime, and end-term projects.

The notebooks in `notebooks/` are the source. Edit a notebook, then run
`checks/execute_notebooks.py` and `notebook_pages.py` in the course's virtual environment,
which regenerate `content/*.html`, `chapters.json` and `assets/notebooks/`, and then
`python3 education/programming/build.py`. Do not edit `content/*.html` by hand. See
[TESTING.md](TESTING.md) for the environment and [AGENTS.md](AGENTS.md) for conventions.
