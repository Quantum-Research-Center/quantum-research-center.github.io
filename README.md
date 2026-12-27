# Quantum Research Center

The hub of [quantumresearch.center](https://quantumresearch.center), an educational and research website on
quantum science. The website has five parts, each built and served from its own repository: the quantum map, the
courses, the news, research, and the tools and games. This repository holds what joins them: the landing page, the
shared frame and styles every page uses, the directories of companies and conferences, and the website map.

## What is on the website

**News.** Three streams, each item sourced:

- *Articles*: general-audience news and explainers on experiments, companies, government programmes and notable
  results, with claims attributed to their sources.
- *Research papers*: a daily selection of new arXiv papers in quantum foundations, computing and information.
  Each has its own page with the question, the result, its limitations and the main proof techniques derived step
  by step. Older papers are kept in monthly archives, and the list has search and an RSS feed.
- *AI claims*: a dated feed of claims that an AI system solved or substantially solved a known problem, with
  what each claim says, who checked it and how, and a register of such claims about major open problems.

**Education.** Self-paced courses, written as textbooks with worked examples, exercises with solutions and
interactive experiments. Qubit Mechanics is the entry course; every other course builds on it.

- *Basics*: Qubit Mechanics, Quantum Computing, Quantum Algorithms, Quantum Programming, Quantum Information and
  Quantum Hardware.
- *Advanced*: Quantum Foundations, Quantum Information Theory, Quantum Error Correction, Quantum Cryptography,
  Interpretations of Quantum Mechanics, Quantum Mechanics, Consciousness, and Intelligence, Quantum Experiments,
  and Tensor Geometry and Entanglement.

Several courses also have slide decks and a map of their chapters.

**Research.** Research questions in four fields (foundations of quantum mechanics, quantum computation, quantum
information and quantum technologies), each developed as a model, a worked calculation and an account of what is
established and what is not. The section also holds a bibliography, Theorem of the Day (a theorem with a complete
proof and a new result derived from it), people and their contributions, student projects, and the Center's
projects.

**Landing page.** Every place of the quantum map at once, where the map draws it, each brighter the more of the
site concerns it; pointing at a place shows its courses, news, research and tools. Below it, the latest news, the
courses, research questions and tools.

**Quantum map.** A zoomable map of quantum science, from fields and subfields down to topics and well-known
theorems. Prerequisites are drawn as roads with directions between topics, recurring ideas are drawn as threads
across fields, and topics are linked by the proof strategies their theorems share. Papers, news and course pages
are attached to the topics they are about.

**Tools and games.** Interactive models of quantum states (one-, two- and three-qubit state visualizers and a
Majorana constellation explorer), and puzzles whose rules come from real quantum effects.

**Directories.** Quantum companies by country and quantum conferences by date and place, each entry with its
sources and the date it was last checked.

**Website map.** An interactive network of every public page, built with the site.

The site works without JavaScript; scripts add interaction, search and filtering. It has light and dark themes
and follows WCAG AA contrast.

Public repositories of the organization appear under the same domain, at
`https://quantumresearch.center/<repository-name>/`.

## Where the parts live

| Part | Sources | Published at |
|---|---|---|
| Landing page, frame, directories | `scripts/landing.py`, `scripts/site_shell.py`, `content/companies.json`, `content/conferences.json` | `/`, `/companies/`, `/conferences/` |
| News | the [`news`](https://github.com/Quantum-Research-Center/news) repository; it publishes `part.json`, which the landing page, search and bar read live, and the site keeps a copy of its manifest in `content/components/news.json` | `/news/` |
| Courses | the [`education`](https://github.com/Quantum-Research-Center/education) repository; it publishes `part.json`, which the landing page, search and bar read live, and the site keeps a copy of its manifest in `content/components/education.json` | `/education/` |
| Research | the [`research`](https://github.com/Quantum-Research-Center/research) repository; it publishes `part.json`, which the landing page, search and bar read live, and the site keeps a copy of its manifest in `content/components/research.json` | `/research/` |
| Quantum map | the [`map`](https://github.com/Quantum-Research-Center/map) repository; it publishes `part.json`, which the landing page, search and bar read live, and the site keeps a copy of its manifest in `content/components/map.json` | `/map/` (until 2026-12-27 `/quantum-map/`, which forwards) |
| Tools and games | the [`software`](https://github.com/Quantum-Research-Center/software) repository; it publishes `part.json`, which the landing page, search and bar read live, and the site keeps a copy of its manifest in `content/components/software.json` | `/software/` |
| Directories | `content/companies.json`, `content/conferences.json` | `/companies/`, `/conferences/` |

The repository holds sources only; every page is generated from them. To build, check or publish the site, or
to update its content, see [MAINTAINING.md](MAINTAINING.md).

## License

The code is under the [Apache License 2.0](LICENSE). The quantum map's dataset, published at
`/map/data/` by the `map` repository, is under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
