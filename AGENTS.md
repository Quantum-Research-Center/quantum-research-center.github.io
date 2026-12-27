# Structural principles for website content

The following principles guide all future content creation and revision across the website, including courses, research explanations, news, and interactive learning material. Apply them at a depth appropriate to the page's purpose; they are quality standards, not a mandatory six-part page template. Existing content will be updated in subsequent work.

## What makes a book “best-written”?

1. **Clarity of exposition** – Concepts are introduced gradually, with each new idea building on previously established intuition.
2. **Narrative flow** – The author treats the subject as a story, using analogies, real-world motivations, and purposeful examples rather than isolated definitions.
3. **Pedagogical design** – Thoughtful exercises, summaries, and “what-if” explorations encourage active learning and deeper comprehension.
4. **Concise, precise language** – No superfluous jargon; terminology is defined the first time it appears and reused consistently.
5. **Balanced rigor and accessibility** – Formal proofs are presented with intuition-boosting explanations, so readers can follow the logical structure without feeling lost.
6. **Visual presentation** – The visual carries the argument; clean typography, consistent formatting and the absence of visual clutter let the reader focus on the content (see *Visual-first presentation* below).

# Site maps

Public pages, `website-map/` and `sitemap.xml` are build output and are not committed. Whenever adding, renaming, or removing a public page, run `python3 scripts/build_all.py`, then `python3 scripts/check_site.py` to ensure every link resolves and every page is reachable. The shared inventory automatically discovers public HTML pages, including standalone pages and nested directories; redirects, noindex pages, and build inputs are excluded.

# Math on pages

Set every mathematical expression with the local MathJax bundle rather than a unicode or HTML approximation: `\(n\)`, `\(2^n\)`, `\(\ket{n,k}\)`, `\(z^n+1\)`, `\(E_G\)` in place of `2<sup>n</sup>`, `|n,k⟩`, `zⁿ + 1`, `E<sub>G</sub>`. Inline math is `\(...\)` and display math is `\[...\]`; `scripts/build.py` adds the MathJax script tags whenever a page body contains either delimiter. The macros `\ket`, `\bra`, `\braket`, `\ketbra` and `\tr` come from `assets/mathjax-config.js`.

Inside an SVG, HTML math cannot be nested in `<text>`, so put the TeX on the label as `data-tex` (math only) or `data-math` (prose around `\(...\)`) and let the config typeset it into the figure.

Measured numbers and script-written readouts stay plain monospace text unless the script typesets them again with `MathJax.tex2svgPromise`; `tools/majorana.js` in the `software` repository shows that pattern, including coalescing while a drag updates the value.

# Visual-first presentation

The site presents quantum science visually. Every page leads with a visual that carries its content, such as a map, a diagram, a figure that shows a process step by step, an interactive model, or a still of one. Text supports the visual as its caption, its labels, its narration, or a short panel beside it. It is not the main body. The quantum map is the site's interface: the homepage is the map, and its layers show courses, news, research projects, and tools. Every page has the same bar, the logo on the left and Map, Courses, News, Research and Tools on the right, each section opening its front: the map with its layer on, or the front page of the section's own repository (one `<header class="site-bar">`, styled once in `styles.css`; a page adds only its own tools to it), and starts with a breadcrumb from the map (`site_crumbs` in `scripts/site_navigation.py`: Map › section › list › page). A section still on the map (`news/`) opens the map at its layer from its front address, and its plain list is `<section>/list.html`. A section in its own repository opens that repository's front page: Courses at `education/`, Research at `research/`, Tools at `software/` (games are listed with the tools). A section that has moved to its own repository (so far Tools, in `software`; Courses, in `education`; and Research, in `research`) builds its pages inside the site's frame and joins the site through its manifest; see `scripts/components.py`. Every page belongs to one of the four sections and is linked from that section's panel on the map.

- **Content, not decoration.** Every mark, line, size and colour in a visual must encode something in the data or the argument. Do not add ornamental illustrations, stock imagery, decorative widgets, or a figure added to fill a quota. Leave a figure out rather than add one that decorates.
- **Built from the site's data.** Generate visuals in the build scripts (`scripts/*.py`, `quantum-map/build.py`) from the content files and the quantum map's places and crosswalk, so they change when the content does. Do not hand-draw a figure that copies data held elsewhere. Reuse a tool's or game's own drawing instead of a screenshot.
- **One visual language.** Use the quantum map's six fields and their colours as the shared frame. Keep one figure style. For interaction, use one pattern: select a part of the figure and read it in one panel. `figure-panels.js` implements that pattern for any page.
- **Text stays reachable.** Every visual has an accessible name and description, and its content can also be read as text: its panels, the archive lists, the map's browse tree. Without JavaScript, a figure still shows a meaningful state, and its marks remain links. Text moves behind the visual; it is not deleted.
- **Checked as rendered.** Before calling a visual done, render it at desktop and phone widths and in both light and dark themes. Labels must not collide or leave the frame.

In courses and articles, each section leads with the figure that carries its argument, and the prose explains what the figure shows and why it holds. Clarity still comes before volume. One figure that carries the argument is better than several that decorate it. Cut any paragraph that only repeats what the figure already shows.

# Register

The site is a place for the serious pursuit of quantum knowledge. Name fields, pages and sections plainly, in the discipline's own terms. Do not use marketing devices such as counts used as boasts, calls to action, urgency, slogans, or rhetorical questions as headings and navigation. Say plainly what is established and what is not yet known.

# Working economically

The repository is large, and an assistant re-reads its whole conversation on every step, so keep what enters it small.

- **Read sources, not output.** Every page listed in `.gitignore` is build output; read and edit its source (`content/`, `content/quantum-map/`, the section's `build.py`; the courses' sources are in the `education` repository, `<course>/content/`). `_site/` and `_video/` hold about 900 MB of build and video output: search with `git grep`, or pass `--exclude-dir=_site --exclude-dir=_video` to `grep -r`.
- **Query large files.** Look up entries in files over about 100 KB (`content/quantum-map/places/*.json`, `threads.json`, `exercises.json`, `ai-lab-watch.json`, notebooks, the vendored MathJax) with `python3 quantum-map/build.py find TERM`, `jq`, or `grep -n`, then read only the lines you need. Read only the section of a procedure document that the step needs.
- **Check what changed.** While working, run `python3 scripts/check_changed.py`. It rebuilds the site, checks links, runs the course checks and tests that the changed files affect, and prints one line a step. Run `sh scripts/check_all.sh` once before pushing.
- **Check rendering as text.** `node scripts/render_check.mjs PAGE.html ... [--act]` reports script and MathJax errors, pages wider than a phone, long inline formulas, and figure labels that overlap or leave the frame, at 1300 and 390 px in both themes. Take screenshots (`--shots DIR`) only of the figure that needs a visual judgement.
- **arXiv.** `python3 scripts/arxiv_papers.py fetch` lists the uncovered papers of the latest announcement; `text ID ...` saves full texts to `.cache/arxiv/` and reports versions, dates and AI-use statements.
- **One task per session.** Start recurring runs (the daily news, `content/DAILY-UPDATE.md`; the daily map growth, `content/quantummap-daily.md`) and unrelated tasks in a fresh session. A helper script needed twice belongs in `scripts/`, not in a scratch folder.
