# Daily news update

The scheduled cloud routine follows this procedure once a day. It extends
[PAPERS.md](PAPERS.md) and [NEWS.md](NEWS.md); read both first. The routine
approves its own selections and pushes to `main`, so every check below is a
publishing gate, not a suggestion. If a gate fails and cannot be fixed, publish
nothing (or only the parts that pass) and say so in the final report.

## 0. Start clean

```sh
python3 -m pip install -r requirements.txt
python3 scripts/build_all.py
python3 scripts/check_site.py
python3 -m unittest discover -s tests
```

If any of these fails before you change anything, stop and report: the repository
is already inconsistent and someone must look at it.

Let `TODAY` be today's date (UTC). If `content/papers/` already has
papers with `approved_on` equal to `TODAY`, the update has already run; stop.

## 1. Papers: fetch

```sh
python3 scripts/arxiv_papers.py fetch            # the latest announcement, with abstracts
python3 scripts/arxiv_papers.py fetch --recent   # the last five announcements, titles only
```

`fetch` reads arXiv's quant-ph listing (new submissions and cross-lists, not
replacements), drops every paper already in `content/papers/`, writes the rest
to `content/arxiv-inbox.json` and prints one line per paper. It never
overwrites the inbox with an empty result. Read an abstract from the inbox
with `jq '.papers[] | select(.id=="<id>")' content/arxiv-inbox.json`.

- New listings appear Monday to Friday at about 00:00–01:00 UTC (20:00 US
  Eastern the evening before); there are none on Saturday or Sunday, and
  holidays pause them. When today's listing is not up, or is already covered, use
  `--recent` and choose from the uncovered papers of earlier days.
- The export API (`fetch --api`) has refused requests with HTTP 403 since
  2 December 2026; do not write a scraper of your own around it.

## 2. Papers: choose two per area

Shortlist two papers for each of `foundations`, `computing` and
`information` (six in total). Prefer substantive theorems or experiments
with a clear question and result over incremental or purely numerical work.
Skip any ID already in `content/papers/`. If an area has no paper worth covering,
cover fewer rather than padding.

## 3. Papers: write the entries

Read each paper's full text, not just the abstract:

```sh
python3 scripts/arxiv_papers.py text <id> <id> ...
```

This saves each text to `.cache/arxiv/<id>.txt` (from the arXiv HTML, or
the PDF when the HTML is missing or truncated) and prints the version,
the submission date, any AI-use statement and the acknowledgements. Read
the acknowledgements yourself as well: AI use is sometimes credited in unusual
wording. Some papers keep their supplementary derivations only in the PDF;
fetch it when the text refers to them. Write the entry in the existing
schema, at the depth of the most recent approved entries (compare two of them
before writing):

- `problem`, `result`, `significance`, `limitations`, `kind`, `version`,
  `submitted`, `verified_on: TODAY`, `summary_basis`, `topic`.
- `description`: paragraphs on the setting, the precise question, the main
  theorem or measurement, and what remains open.
- `methods`: two techniques, each with `explanation`, `math` (paragraphs that
  derive the idea: definitions, the key identity or inequality, why it works)
  and `transfer`. Mark derivations that are not in the paper as editorial.
  Set `methods_source_section` and `methods_basis`.
- Voice: plain, direct prose with no filler, and no bare lists of facts. Say
  what problem forced each idea.

Check claims numerically wherever you can (a short Python script): rederive
special cases from the paper's general theorem and check that the stated
limits and constants agree. Published formulas do contain errors (2610.32923
had a sign error in a special case). If the paper is wrong, say so in the
entry; do not copy the error.

### TeX rules (these broke previous entries)

- Write entries from Python with raw strings. In a plain string, `\t`, `\f`,
  `\n`, `\b` turn `\times`, `\frac`, `\nu`, `\beta` into control characters
  without any error. A prime (`M'`) ends a `r'...'` string, so use
  triple-quoted raw strings or `^\prime`.
- After writing, scan each new file in `content/papers/` for `[\x00-\x1f]` inside strings. There
  must be none.
- `\boldsymbol` is not loaded; use `\mathbf`. The site's `\braket` takes two
  arguments; write expectation values as `\langle X\rangle`.
- Long inline math (`\(...\)`) overflows on phones, since only display math
  (`\[...\]`) scrolls in its own box. Put any long formula in display math,
  with its punctuation inside.

## 4. Papers: approve and build

Add each entry as `content/papers/<id>.json` with status `candidate`, update
`reviewed_on` in `content/papers/_collection.json`, then:

```sh
python3 scripts/arxiv_papers.py approve <id> <id> ... --date TODAY
python3 scripts/build_all.py
```

Validation rejects the TeX traps listed above (control characters,
`\boldsymbol`, `\lambdabar`) in papers, articles and the AI claims feed.
If headless Chrome or Chromium is available, render each new paper page:

```sh
node scripts/render_check.mjs news/papers/<id>/index.html ...
```

It reports MathJax errors, script errors and phone-width overflow as text.
Fix every problem and rebuild. If no browser is available, check the TeX by
eye against the rules above, and note in the report that the pages were not
rendered.

If an approved paper is the arXiv version of a story an article already
covers, add its ID to that article's `related_papers`.

## 4b. AI claims

Update `content/ai-claims.json` (rules in NEWS.md, "AI claims feed"). Add an
entry for:

- each paper approved today whose AI statement credits an AI system with the
  main idea, proof, algorithm or counterexample for a known problem (link it
  with `paper`);
- each claim of the past three days, from any field, that an AI system solved or
  substantially solved a known problem, found by searching news and lab
  announcements (OpenAI, Google DeepMind, Anthropic, other labs, Lean and
  Mathlib announcements, the Erdős-problems AI-contributions wiki), even if it
  is unverified. Read the claimant's own announcement before writing, and give
  it as the first source.

Watch the three labs every day, whether or not the news search finds
anything. Run `python3 scripts/ai_lab_watch.py`. It lists every item not seen
before from these sources:

- OpenAI: the news feed (which carries its science blog), the preprints in
  `openai/math`, and new `openai` repositories.
- Google: the DeepMind and Google Research blogs, and new `google-deepmind`
  repositories.
- Anthropic: the `/news` and `/research` pages, the projects in
  `anthropics/formal-math`, and new `anthropics` repositories.

Titles about proofs, algorithms, quantum or mathematics are marked `*`. Open
every marked item and every new preprint or formal-math project. Judge each
one: a claim on a known problem goes in the feed, and any other substantial
quantum result is a candidate for step 5. Also check whether it is a
write-up of a paper already covered: a lab blog post often repeats an arXiv
preprint. Then run it again with `--record`, so tomorrow lists only newer
items. If a source cannot be read, the script says so and keeps that
source's state; name it in the report. GitHub allows 60 anonymous requests
an hour; set `GITHUB_TOKEN` if a run is rate-limited.

Recheck the statuses of entries from the past month that are not yet
`confirmed` or `refuted`, and update them when a review, formalization or
correction has appeared. For a claim about a problem in
`content/ai-problem-claims.json`, update that register entry too. Set
`reviewed_on` to `TODAY`. If nothing new qualifies, still set `reviewed_on`
and say so in the report.

## 5. Article (only when the news justifies one)

Search for quantum-technology news from the past three days: experiments,
companies, government programmes, notable results. Publish an article only
if a story is substantive and covered by at least one primary source (a
paper, an official announcement, a company release) plus a reputable report,
and if it is not already covered in `content/news-articles/`. Most days
there will be nothing; then skip this step and say so in the report.

Trade news often re-reports old results: check the date on the primary
source itself (the paper, the release) before treating an item as new.
Quantum Computing Report's `/news/` page is a usable dated index.

When writing one, follow the schema in NEWS.md: `status: "published"`,
`published: TODAY`, `author: "Quantum Research Center"`, attributed claims,
explicit announcement dates, a clear line between goals, funding,
demonstrations and products, and `source_refs` on the sections. Link
`related_papers` when an approved paper is relevant. Add a banner as NEWS.md
describes (one new function in `draw_banners.py`); do not add other figures.

## 6. Gate and publish

```sh
python3 scripts/build_all.py
python3 scripts/check_site.py
python3 -m unittest discover -s tests
git status
```

All must pass. `git status` must show changes only under `content/`, because
the pages are build output and git ignores them; an unexpected file means
something went wrong. Then commit with the message `news: daily update TODAY`
and push to `main`. The push publishes the site once its checks pass.

When the update is run by hand in someone's working copy, commit only the
files this update changed, leave any other uncommitted work alone, and leave
the push to the editor. To catch up on missed days, run one batch per day and
approve each with `--date` set to that day; `verified_on` and `summary_basis`
keep the date the paper was actually read.

## 7. Report

End with a short report: the papers approved (ID, title, area), the AI claims
added or updated, the new lab items (OpenAI, Google, Anthropic) and what was
done with each, whether an article was published and why or why not, any gate that failed or step that
was skipped, and any error found in a paper.
