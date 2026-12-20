# Quantum Programming course

## Scope

The course reproduces Mithilesh Kumar's lecture notebooks (github.com/drmithileshkumar/qiskit),
one chapter per notebook, in the notebooks' order and with their content. The user asked for
the notebooks' exact chapters and content; do not restructure, rewrite, or add teaching material
unless asked. Clear errors are corrected silently and deprecated code is updated so every cell
runs with the pinned versions. Follow the user's current instructions over earlier plans.

## Workflow

- `notebooks/*.ipynb` are the source of truth. Edit them, never `content/*.html` or the
  generated root pages.
- `checks/execute_notebooks.py` (course virtual environment) runs every notebook and stores
  its outputs; cells tagged `skip-execution` are not run (`site-animation`,
  `site-needs-account`). The cell tagged `site-hidden` (LaTeX macros) is left off the pages.
- `notebook_pages.py` converts notebooks to `content/*.html`, `chapters.json`, and output
  images in `assets/notebooks/`; `build.py` renders the pages (system Python).
- `education/checks/check_courses.py --course programming` checks headings, links, and that
  every code cell appears on its page.
- Never embed credentials or submit hardware jobs from checks. Do not commit unless asked.
