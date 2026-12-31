# Maintaining the website

This document is for people who edit, build and publish the Quantum Research Center website. The
[README](README.md) describes the website itself.

## The repositories

The website is built from six repositories of the Quantum-Research-Center organization, checked out side by side:

| Repository | What it builds | Served at |
|---|---|---|
| `quantum-research-center.github.io` (this one) | the landing page, the frame and shared styles, companies, conferences, the sitemap, the not-found page that forwards old addresses | `/` |
| `map` | the quantum map, its place pages and its open dataset | `/map/` |
| `education` | the courses and their front page | `/education/` |
| `news` | articles, the AI claims, the articles' feed | `/news/` |
| `research` | research questions, the selected papers and their feed, Theorem of the Day, projects, students, the bibliography | `/research/` |
| `software` | the tools and games | `/software/` |

Each part's README says how to build, test and preview it, and where its procedures are:
- the daily papers: `content/DAILY-PAPERS.md` in `research`;
- the daily news update (articles and AI claims): `content/DAILY-UPDATE.md` in `news`;
- the map's daily growth: `content/quantummap-daily.md` in `map`;
- each course's notes: `AGENTS.md` or `README.md` in `education`.

[AGENTS.md](AGENTS.md) holds the writing standards and the rules for maths and figures that every part follows.
The two directories are described in [companies/README.md](companies/README.md) and
[conferences/README.md](conferences/README.md).

## How the parts join

The parts share published files and nothing else:

- **The frame**, `assets/shell.json`, written by `scripts/site_shell.py`: the bar and its links, the footer, the
  MathJax tags, the six fields of the map with their colours, and the content versions of the shared scripts and
  stylesheets. Every part builds its pages inside it, reading it from this checkout beside it, or from the live site.
- **The part files**, each part's `part.json` and `sitemap.xml`, which the part writes and publishes at every deploy.
  `part.json` (contract 1) holds the part's pages as `[title, site path, kind, context, [place ids]]`, its bar menu as
  `[label, site path, note]` with its front page last, and what its landing figure needs: the map's fields and
  places with their positions, the courses by chapter, the tools' drawings and their stylesheet. The reader's browser
  reads these files directly, so **a part's deploy reaches the site without a build of the site**:
  - the landing page (`assets/landing.js` adds to the sky what the site holds at each place, and draws the four figures);
  - the bar's search and menus (`navigation.js`);
  - the sitemap: the site's `sitemap.xml` is an index of `sitemap-site.xml` (this site's pages) and each part's
    `sitemap.xml`.

  Each part's file is fetched with revalidation, so a reader sees a new deploy on the next page load.
- **The manifests**, each part's `qrc.json`: its pages, the places of the map each one concerns, and part-specific data
  (the courses' outlines, the projects, the papers' methods, the map's fields and places). This repository keeps a
  copy of each in `content/components/` for its checks only, never for content (`scripts/components.py`):
  - the link checks, and which places a page may name;
  - the six fields in the frame, and the landing page's still sky (`scripts/sky.py`), from the map's copy.

  The copies change only when you refresh them: `python3 scripts/components.py fetch` reads them from the checkouts
  beside this one. Refresh the map's copy, and push, when the fields or the places change; the landing page needs
  no refresh, since it always redraws the sky from the live map in the reader's browser. The not-found page, `404.html`, sends an address
  that moved on to its new one from the fixed rules in `COMPONENTS`.
- **The papers**, which the news links from its articles and AI claims: it reads their titles and places from research's
  `qrc.json`, and the papers' pages link the articles about them from the news's. A paper is therefore published (research)
  before the claim or article that names it (news).
- **The map's data**, `map/data/places.json` and `map/moves.json`, which the other parts read for their place links
  and proof moves.
- **The bar's enhancements**, in `navigation.js` and `styles.css`, which every page of every part loads from the site's
  root. They read the parts' `part.json` files and, for the site's own few pages, `assets/site-index.json`
  (`scripts/site_index.py`):
  - a search of the whole site behind a magnifier (also Ctrl K or ⌘K): every page, and every course section and
    subsection; a page with its own search, as a course's book search, keeps only its own magnifier;
  - a menu of each section's main pages, opened by hovering the section's name or by the down arrow on it; the name
    still opens the section's front page, and touch screens follow the link.

  A change here reaches every part at once, without rebuilding the parts.

To see a part inside the site, run `python3 scripts/components.py link NAME` (or without a name for all). That links
the checkout beside this one in as its folder (git-ignored), so a local server at this checkout's root serves every
part. The browser checks below need those links.

A change to the frame reaches the parts at their next build: each part's Pages workflow runs on every push and once a
day. Push this repository before a part that needs a new frame.

## Editing, building and checking

The site needs only Python 3 and its standard library (Node and Chrome for the browser checks):

```sh
python3 scripts/build_all.py        # the site's own pages, frame, landing page and sitemap
python3 scripts/check_site.py       # every local link and anchor resolves, every page is reachable
python3 scripts/run_tests.py        # every test, in parallel
```

While editing, `python3 scripts/check_changed.py` runs the build, the link check and only the tests the uncommitted
changes affect. `node scripts/render_check.mjs PAGE.html ...` renders pages in headless Chrome at desktop and phone
widths in both themes, and reports script and MathJax errors, overflow, and figure labels that overlap or leave their
frame. With the parts linked in, it renders their pages too. `python3 scripts/check_parts.py` checks every link between the site and the linked parts, which no part checks
alone (a course page to a map place, a news page to research); the pre-push check runs it.

Run every check with `sh scripts/check_all.sh` before pushing; install it once as the pre-push hook
(`ln -s ../../scripts/check_all.sh .git/hooks/pre-push`). It skips a commit that already passed. GitHub Actions only
builds and deploys (`.github/workflows/checks.yml`): every push to `main`, and a daily run for the organization's other
repositories, publishes a fresh build to GitHub Pages, whose source must be **GitHub Actions**. External links are checked weekly
(`.github/workflows/links.yml`; locally `python3 scripts/check_links.py`).

`python3 scripts/dashboard.py [--fetch] [--open]` writes a local dashboard of the organization to
`.cache/dashboard/index.html`, never committed or deployed. It reads the map, news and research checkouts beside this one.

## Moving a page to a part, or adding a part

A part joins in four steps:
1. Register it in `COMPONENTS` in `scripts/components.py`, with the folder it is served under. Its old addresses go
   in `moved` and `fronts`, so the not-found page sends them on to their new addresses.
2. Fetch its manifest, and have its build write `part.json` and `sitemap.xml` (the format above); list it in
   `PART_OF` in `navigation.js` if the bar has a section for it.
3. Add its folder to `.gitignore`, for the local link.
4. Give its section a front in `FRONTS` in `scripts/site_navigation.py`.

The part publishes with its own Pages workflow (Source: **GitHub Actions**).

## The organization's other repositories

Every public repository of the organization appears at `https://quantumresearch.center/<repository-name>/`:

- **Published by itself:** a repository with GitHub Pages enabled serves its own site at that address. All six above
  do; set **GitHub Actions** as the Pages source, and leave the custom domain unset (see
  [GitHub's documentation](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/about-custom-domains-and-github-pages#using-a-custom-domain-across-multiple-repositories)).
- **Published by this site:** every other public repository is copied in at each deploy (`scripts/project_sites.py`).
  It appears as is when it has an `index.html` at its top, otherwise as a page made from its README.
- **The site's bar on the projects' own pages:** `scripts/project_bar.py` builds `assets/project-bar.js` and
  `assets/project-bar.css` from the site's own bar, scripts and styles. Each project's `pages.yml` adds the two tags to its
  pages when it deploys ("Add the site's bar"), and `project_sites.py` does so for the repositories it copies. The files are
  read live, so a change here reaches every project page without a deploy of the project.

Use relative links in a project's pages, or root-relative ones that include `/<repository-name>/`. Private, archived
and forked repositories are not published, and a name that clashes with a folder of this site is skipped.

To push every repository of the organization that has something to push, run `sh scripts/push_all.sh`: the site first, then
the others. With `--wait` it waits for the site's deploy in between; `--dry-run` only lists the commits.

## Styles and accessibility

`styles.css` is loaded by every page and owns the design tokens (`:root`, with dark-mode values under
`html[data-theme=dark]`). Use `var(--ink)`, `var(--muted)`, `var(--line)`, `var(--blue)` and the other tokens
instead of hex colours, including in the parts' stylesheets, so both themes and the high-contrast settings keep
working. Its last section holds the shared accessibility rules (focus ring, underlined prose links, reduced motion,
`prefers-contrast`, Windows high-contrast mode). `assets/editorial.css` and `assets/refinements.css` style the
editorial pages of every part.

`tests/test_accessibility.py` checks every page's markup (language, title, one `<h1>`, skip link, alt text, named
links and buttons, labelled form fields, unique ids, zoom allowed), and `tests/test_palette_contrast.py` checks the
token palette against WCAG AA contrast in both themes.

## Adding pages to this repository

This repository's own pages are few: the landing page (`scripts/landing.py`: the statement and the sky, every place
of the map where the map draws it, built in still by `scripts/sky.py` from the map's copy; `assets/landing.js` then
adds from the parts' `part.json` what the site holds at each place and the four parts' figures, and
points each place at the course section that teaches it, else the research question on it, else the map; without JavaScript it
shows the statement, the still sky and a link to each part), and companies and conferences (`scripts/companies.py`,
`scripts/conferences.py`). A new kind of output needs a rule in `.gitignore`; the pre-push check
fails if a build leaves anything uncommitted. `sitemap-site.xml` lists this site's pages, and `sitemap.xml` indexes it with the parts' sitemaps. `python3 scripts/check_site.py` fails on a page that nothing links to.
