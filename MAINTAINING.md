# Maintaining the website

This document is for people who edit, build and publish the Quantum Research Center website. The
[README](README.md) describes the website itself.

## Content procedures

Recurring updates follow written procedures, which an AI assistant can follow as well as a person:

- [content/PAPERS.md](content/PAPERS.md): curating research papers, from fetching arXiv to approval.
- [content/NEWS.md](content/NEWS.md): general-audience articles, the homepage selection, the AI claims feed and
  the register of claims about open problems.
- [content/DAILY-UPDATE.md](content/DAILY-UPDATE.md): the daily news update, which combines both and gates
  publication on the site checks.
- [content/quantummap.md](content/quantummap.md): the design of the quantum map, and
  [content/quantummap-daily.md](content/quantummap-daily.md): its daily growth procedure; its log is
  `content/quantum-map/LOG.md`.
- [content/VIDEO.md](content/VIDEO.md): narrated article videos.
- [conferences/README.md](conferences/README.md) and [companies/README.md](companies/README.md): the two
  directories and how their entries are verified.
- [AGENTS.md](AGENTS.md): writing standards for all pages, and the rules for maths, site maps and figures.
  The courses live in the `education` repository; each has its own `AGENTS.md` or `README.md` there.

## Editorial automation

The optional [daily editorial pipeline](scripts/editorial/README.md) prepares
a sourced article, narrated slide video and X draft, with version-specific
editor approval and resumable publication. It is separate from the daily paper
curation routine. Credentials and a production scheduler must be configured
before live automation can run.

## Editing and building

The repository holds sources only. Every public page is generated from them, is ignored by git, and has to be
built once after cloning. Edit the sources, then rebuild and check:

```sh
python3 -m pip install -r requirements.txt
python3 scripts/build_all.py        # build everything; discovers every <section>/build.py
python3 scripts/check_site.py       # every local link and anchor resolves and every page is reachable
python3 -m unittest discover -s tests
```

While editing, `python3 scripts/check_changed.py` runs the build, the link check, and only the course checks and
tests that the uncommitted changes affect, in about a minute. `node scripts/render_check.mjs PAGE.html ...` renders
pages in headless Chrome at desktop and phone widths in both themes and reports script and MathJax errors, overflow,
and figure labels that overlap or leave their frame (`--shots DIR` also saves each figure).

`python3 scripts/dashboard.py [--fetch] [--open]` writes a local dashboard to `.cache/dashboard/index.html`,
which is never committed or deployed. It leads with the organisation drawn on the quantum map: the website's
fields with their place counts, each project beside the field it works in and outlined by the state of its local
clone, and the projects outside the map. Below are the daily routines and their last dates, what each project
still lacks (a description, a `qrc.json` manifest, a projects-page entry), and the content inventory. Until the
projects carry `qrc.json`, their fields come from the places listed for them in the research repository's
`projects.json`, the same list the quantum map's research layer draws (through that repository's manifest).

Each course is being given an outline, `<course>/outline.md` in the `education` repository: its chapters, sections and subsections, a
heading that teaches a topic ending with that place's `{id}`. Course changes start there. `python3 course_outline.py
draft COURSE` (in that repository) writes a first outline from the chapter headings; `check` reports place ids that are not on the map and
headings that differ between the outline and the chapters. The quantum map's courses layer draws each section that names
a place as one stop.

`python3 scripts/build.py` alone rebuilds the shared pages and maps, once the other builders have run.
It refuses to overwrite generated pages that were edited by hand.

Paper entries live in `content/papers/`, one file each. The paper list shows the latest 40; every paper also
appears in a monthly archive at `news/papers/archive/<YYYY-MM>/`, and the list's search covers all of them.

The tools and games live in their own repository, `software`, served at `/software/` (see its README).
Components in their own repositories join the site through two files. The site publishes its frame, `assets/shell.json`,
which holds the bar, footer, stylesheets and MathJax, written by `scripts/news_articles.py`. Each component publishes
`qrc.json`, its pages and the map places each is about. The site keeps a copy of each manifest in `content/components/`.
Refresh it with `python3 scripts/components.py fetch` after the component changes its pages or places. To preview a
component inside the site, run `python3 scripts/components.py link`, which links the checkout beside this one in as its
folder (git-ignored). The site's old addresses for moved pages forward to their new ones (`COMPONENTS` in
`scripts/components.py`). Push the site before a component that needs a new frame, since the component's build reads
the live `assets/shell.json`. The courses are in the `education` repository, served at `/education/` (see its README): each course has its own `build.py`, and the outlines reach the map's courses layer through that repository's manifest. News curation is
described in `content/PAPERS.md`. General-audience articles and homepage selection are described in
`content/NEWS.md`.

Run every check and test with `sh scripts/check_all.sh` before pushing; install it once as the pre-push hook
(`ln -s ../../scripts/check_all.sh .git/hooks/pre-push`) so a failing push never leaves the machine. GitHub Actions
only builds and deploys (`.github/workflows/checks.yml`): every push to `main` publishes a fresh build to GitHub
Pages, which must have **GitHub Actions** as its
source. Sources such as `content/` and `scripts/` are not published. It also checks external links weekly (`.github/workflows/links.yml`; run locally with `python3 scripts/check_links.py`).

## Organization project websites

The organization site owns `quantumresearch.center`, and every public repository of the organization appears at
`https://quantumresearch.center/<repository-name>/`, in one of two ways:

- **Published by the main site (no setup).** Each deploy, and an hourly scheduled run, copies every other public
  repository into the site under its name (`scripts/project_sites.py`): its files as they are when it has an
  `index.html` at the top, otherwise a page made from its README with a link to the repository. Pushes to a
  project therefore appear within the hour, or at once by running the workflow by hand from the Actions tab.
- **Published by the project itself.** A repository with GitHub Pages enabled (for example one that needs a
  build step, like `impossibilities`) is left alone: GitHub serves its own Pages site at the same address.
  Select **GitHub Actions** as its Pages source, deploy its built output with a Pages workflow, and leave its
  custom domain unset. See
  [GitHub's custom-domain documentation](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/about-custom-domains-and-github-pages#using-a-custom-domain-across-multiple-repositories).

Either way, use relative asset and navigation links, or root-relative ones that include `/<repository-name>/`;
plain root-relative paths such as `/assets/` point to the main website instead of the project. Private,
archived and forked repositories are not published, and a repository named like a section of the main site
(`education`, `research`, `tools`, ...) is skipped so it cannot replace that section.

## Styles and accessibility

`styles.css` is loaded by every page and owns the design tokens (`:root`, with dark-mode values under
`html[data-theme=dark]`). Use `var(--ink)`, `var(--muted)`, `var(--line)`, `var(--blue)` and the other tokens
instead of hex colours, including in course stylesheets, so both themes and the high-contrast settings keep
working. Its last section holds the shared accessibility rules (focus ring, underlined prose links, reduced
motion, `prefers-contrast`, Windows high-contrast mode).

`tests/test_accessibility.py` checks every page's markup (language, title, one `<h1>`, skip link, alt text,
named links and buttons, labelled form fields, unique ids, zoom allowed), and
`tests/test_palette_contrast.py` checks the token palette against WCAG AA contrast in both themes.

## Shared templates

Content is separate from presentation: `scripts/build.py` renders research pages,
`scripts/news_articles.py` renders the homepage and public articles, and the course
builders (in the `education` repository) render their reader layouts, from the templates in `scripts/templates/` and that repository's `templates/`. The site's builders use `scripts/site_navigation.py`; the component repositories take the same bar from `assets/shell.json`
for **Home · News · Education · Research · Tools**, including relative links and the active
section. `navigation.js` decorates utility buttons only; primary links retain their
visible labels with or without JavaScript.

After changing shared navigation or styles, rebuild everything (the Computing build also refreshes its
offline download):

```sh
python3 scripts/build_all.py
python3 -m unittest discover -s tests
```

## Adding pages and keeping maps current

Add a page by adding its source and, for a new section, a `<section>/build.py`, which `scripts/build_all.py` discovers. A new kind of output also needs a rule in `.gitignore`; CI fails if a build leaves anything uncommitted. Both the interactive website graph (`website-map/`) and the search-engine sitemap (`sitemap.xml`) are built from one shared inventory of the public HTML pages, including new standalone sections and nested pages; redirects, noindex pages, and build inputs are excluded. Run `python3 scripts/check_site.py` before finishing, since a page that nothing links to fails it.
