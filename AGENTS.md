# Structural principles for website content

The following principles guide all future content creation and revision across the website, including courses, research explanations, news, and interactive learning material. Apply them at a depth appropriate to the page's purpose; they are quality standards, not a mandatory six-part page template. Existing content will be updated in subsequent work.

## What makes a book “best-written”?

1. **Clarity of exposition** – Concepts are introduced gradually, with each new idea building on previously established intuition.
2. **Narrative flow** – The author treats the subject as a story, using analogies, real-world motivations, and purposeful examples rather than isolated definitions.
3. **Pedagogical design** – Thoughtful exercises, summaries, and “what-if” explorations encourage active learning and deeper comprehension.
4. **Concise, precise language** – No superfluous jargon; terminology is defined the first time it appears and reused consistently.
5. **Balanced rigor and accessibility** – Formal proofs are presented with intuition-boosting explanations, so readers can follow the logical structure without feeling lost.
6. **Visual presentation** – The visual carries the argument; clean typography, consistent formatting and the absence of visual clutter let the reader focus on the content (see *Visual-first presentation* below).

# Sitemap

Public pages and `sitemap.xml` are build output and are not committed. Whenever adding, renaming, or removing a public page, run `python3 scripts/build_all.py`, then `python3 scripts/check_site.py` to ensure every link resolves and every page is reachable. The shared inventory automatically discovers public HTML pages, including standalone pages and nested directories; redirects, noindex pages, and build inputs are excluded.

# Math on pages

Set every mathematical expression with the local MathJax bundle rather than a unicode or HTML approximation: `\(n\)`, `\(2^n\)`, `\(\ket{n,k}\)`, `\(z^n+1\)`, `\(E_G\)` in place of `2<sup>n</sup>`, `|n,k⟩`, `zⁿ + 1`, `E<sub>G</sub>`. Inline math is `\(...\)` and display math is `\[...\]`; `scripts/build.py` adds the MathJax script tags whenever a page body contains either delimiter. The macros `\ket`, `\bra`, `\braket`, `\ketbra` and `\tr` come from `assets/mathjax-config.js`.

Inside an SVG, HTML math cannot be nested in `<text>`, so put the TeX on the label as `data-tex` (math only) or `data-math` (prose around `\(...\)`) and let the config typeset it into the figure.

Measured numbers and script-written readouts stay plain monospace text unless the script typesets them again with `MathJax.tex2svgPromise`; `tools/majorana.js` in the `software` repository shows that pattern, including coalescing while a drag updates the value.

# Visual-first presentation

The site presents quantum science visually. Every page leads with a visual that carries its content, such as a map, a diagram, a figure that shows a process step by step, an interactive model, or a still of one. Text supports the visual as its caption, its labels, its narration, or a short panel beside it. It is not the main body. The site has five parts, each in its own repository and built inside the site's frame: the quantum map (`map`, at `map/`), the courses (`education`), the news (`news`), research (`research`) and the tools and games (`software`). This repository holds the frame, the shared styles, the landing page (`scripts/landing.py`) and the directories, and joins the parts through their manifests (`scripts/components.py`). The quantum map is the shared reference: every page names the places it concerns, and the map's layers show courses, news, research projects and tools at those places. Every page has the same bar, the logo on the left (it leads to the landing page) and Map, Courses, News, Research and Tools on the right, each opening its part's front page (one `<header class="site-bar">`, styled once in `styles.css`; a page adds only its own tools to it), and starts with a breadcrumb from its section (`site_crumbs` in `scripts/site_navigation.py`: section › list › page, such as Courses › course › chapter; a section's front page has none, and news pages have their tabs instead). A page ends with what the site has at the same places of the map in its other parts (`navigation.js`), so no page is a dead end. A research project's own site takes the bar, its breadcrumb (Research › project) and this ending from `assets/project-bar.js` when it deploys (`scripts/project_bar.py`). Every page belongs to one of the parts and is linked from its front page, and from that section's panel on the map.

- **Content, not decoration.** Every mark, line, size and colour in a visual must encode something in the data or the argument. Do not add ornamental illustrations, stock imagery, decorative widgets, or a figure added to fill a quota. Leave a figure out rather than add one that decorates.
- **Built from the site's data.** Generate visuals in the build scripts (`scripts/*.py`, and each part's own builder) from the content files and the quantum map's places, so they change when the content does. Do not hand-draw a figure that copies data held elsewhere. Reuse a tool's or game's own drawing instead of a screenshot.
- **One visual language.** Use the quantum map's six fields and their colours as the shared frame. Keep one figure style. For interaction, use one pattern: select a part of the figure and read it in one panel. `figure-panels.js` implements that pattern for any page.
- **Text stays reachable.** Every visual has an accessible name and description, and its content can also be read as text: its panels, the archive lists, the map's browse tree. Without JavaScript, a figure still shows a meaningful state, and its marks remain links. Text moves behind the visual; it is not deleted.
- **Checked as rendered.** Before calling a visual done, render it at desktop and phone widths and in both light and dark themes. Labels must not collide or leave the frame.

In courses and articles, each section leads with the figure that carries its argument, and the prose explains what the figure shows and why it holds. Clarity still comes before volume. One figure that carries the argument is better than several that decorate it. Cut any paragraph that only repeats what the figure already shows.

# Register

The site is a place for the serious pursuit of quantum knowledge. Name fields, pages and sections plainly, in the discipline's own terms. Do not use marketing devices such as counts used as boasts, calls to action, urgency, slogans, or rhetorical questions as headings and navigation. Say plainly what is established and what is not yet known.

# Working economically

The parts' repositories are large, and an assistant re-reads its whole conversation on every step, so keep what enters it small.

- **Read sources, not output.** Every page listed in `.gitignore` is build output; read and edit its source (`content/`, the section's `build.py`; each part's sources are in its own repository: the map's in `map/content/`, the courses' in `education/<course>/content/`). Build output (`_site/` here, the built pages in each part's repository) is ignored by git: search with `git grep`, or pass `--exclude-dir=_site` to `grep -r`.
- **Query large files.** Look up entries in files over about 100 KB (the map repository's `content/places/*.json` and `threads.json`, `exercises.json`, `ai-lab-watch.json`, notebooks, the vendored MathJax) with `python3 build.py find TERM` in the map repository, `jq`, or `grep -n`, then read only the lines you need. Read only the section of a procedure document that the step needs.
- **Check what changed.** While working, run `python3 scripts/check_changed.py`. It rebuilds the site, checks links, runs the tests that the changed files affect, and prints one line a step; each part's repository has its own checks and tests. Run `sh scripts/check_all.sh` once before pushing.
- **Check rendering as text.** `node scripts/render_check.mjs PAGE.html ... [--act]` reports script and MathJax errors, pages wider than a phone, long inline formulas, and figure labels that overlap or leave the frame, at 1300 and 390 px in both themes. Take screenshots (`--shots DIR`) only of the figure that needs a visual judgement.
- **arXiv.** In the `research` repository, `python3 scripts/arxiv_papers.py fetch` lists the uncovered papers of the latest announcement; `text ID ...` saves full texts to `.cache/arxiv/` and reports versions, dates and AI-use statements.
- **One task per session.** Start recurring runs (the daily papers, `content/DAILY-PAPERS.md` in the `research` repository; the daily news, `content/DAILY-UPDATE.md` in the `news` repository; the daily map growth, `content/quantummap-daily.md` in the `map` repository) and unrelated tasks in a fresh session. A helper script needed twice belongs in `scripts/`, not in a scratch folder.
