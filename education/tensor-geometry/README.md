# Tensor Geometry and Entanglement

An advanced, self-contained course on the geometry of tensors. It starts from
shared labels and wires and builds up to Strassen's asymptotic spectrum, the
Euclidean prices of OpenAI's November 2026 manuscripts, and the arithmetic
version from December 2026. Throughout, every tensor statement is also read as
a statement about multipartite entanglement and SLOCC conversion. Chapters 1–2
are drafted. The course page lists the planned sequence of nine chapters.

Edit `content/*.html`, `chapters.json`, `content/exercises.json`, and
`content/summary.json`. Root HTML and the search index are generated. The
figures are inline SVG in the manuscripts. `assets/tensors.js` makes the figures
marked `data-tg` interactive, and `assets/tensors.css` styles them. Labels
inside an SVG that need mathematics carry `data-tex` or `data-math`.

```sh
python3 education/tensor-geometry/build.py
python3 education/checks/check_courses.py --course tensor-geometry
python3 education/tensor-geometry/tools/check_examples.py
```

`tools/check_examples.py` (numpy) recomputes every small calculation stated in
the chapters: shared-label products, the trace pairing of the matrix tensor,
Strassen's seven products, the cut ranks in the Chapter 2 table, the proof that
W has rank three, and the border approximation of W.

The research these chapters build toward has not been peer reviewed. Keep three
kinds of statement apart: what a chapter proves, established results with
references, and announced claims, which must be labelled as unreviewed wherever
they appear.
