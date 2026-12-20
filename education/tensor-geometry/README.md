# Tensor Geometry and Entanglement

An advanced, self-contained course on the geometry of tensors. It starts from
diagonal tensors and wires and builds up to Strassen's asymptotic spectrum, the
Euclidean prices of OpenAI's November 2026 manuscripts, and the arithmetic
version from December 2026. The course connects restriction to multipartite entanglement and SLOCC conversion.
Arithmetic error terms and sums of tensor networks need separate interpretation. All nine
chapters are drafted. Each chapter separates what it proves, what it cites, and
what is announced in unreviewed preprints.

Scope: the course covers only this new geometry, the tensor theory it is built
on, and its application to quantum mechanics and entanglement. Do not add
material from other frameworks (for example diagrammatic or categorical quantum
mechanics, or derivations of the quantum postulates); quantum statements enter
only as readings of tensor results.

Edit `content/*.html`, `chapters.json`, `content/exercises.json`, and
`content/summary.json`. Root HTML and the search index are generated. The
figures are inline SVG in the manuscripts or generated from their
`data-geometry` slots in `geometry_figures.py`. The reader and the slide deck
use the same builder. A generated figure with local links reused on a slide
needs its chapter filename in `data-reader`. `assets/tensors.js` makes the figures
marked `data-tg` interactive, and `assets/tensors.css` styles them. Labels
inside an SVG that need mathematics carry `data-tex` or `data-math`.

## Map and slides

`explore.html` shows the course as a graph: the course, its chapters and their
sections. Selecting a node opens its slide deck
below the graph. The arrow keys move through the whole course in reading order,
and *Present* shows the slides full screen. `education/course_explore.py`, shared
with Quantum Computing, builds the page from `content/slides.html` and
`chapters.json`; its script and styles are `../computing/assets/explore.js` and
`explore.css`. Each drafted section needs at least
one slide. Chapter overview slides are generated; a chapter's own `data-links`
go on an empty `<section data-node="chapter-NN">`. `build_explore` also takes a
list of planned chapters, shown hollow, for a course that is not finished.

A slide has a heading, one visual, at most one line of text, and a
`.tg-narration` with what a presenter would say. A visual is either a new SVG
or `<figure data-reuse="figure-id">`, which copies a chapter figure (and its
interactivity) without the caption. `data-links` on a section lists the nodes it
builds on. These links appear in the graph for the selected node. Mark announced
claims with `data-flag="unreviewed"`, and give sources with `data-source`.

Slides are laid out on a fixed 1280×720 canvas, so the panel, full screen and
video frames look the same. `explore.html?frame#/slide-<id>` shows only the
canvas at full window size. A video script can capture these frames at
1920×1080 and speak each slide's narration over them.

```sh
python3 education/tensor-geometry/build.py
python3 education/checks/check_courses.py --course tensor-geometry
python3 education/tensor-geometry/tools/check_examples.py
```

`tools/check_examples.py` (numpy) recomputes every small calculation stated in
the chapters: products of diagonal tensors, the trace pairing of the matrix tensor,
Strassen's seven products, the cut ranks in the Chapter 2 table, the proof that
W has rank three, the border approximation of W, the triangle difference body, the two-site
copying construction, repeated identity blocks and the finite two-error estimate.
The numerical checks cover examples, not the proofs of the preprints.

The research these chapters build toward has not been peer reviewed. Keep three
kinds of statement apart: what a chapter proves, established results with
references, and announced claims, which must be labelled as unreviewed wherever
they appear.
