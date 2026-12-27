# Quantum map: the daily procedure

This is Part B of the quantum map's description; Part A, the design, is in [quantummap.md](quantummap.md), and every §A reference below points there. A session needs only this document and the Part A sections its steps name, chiefly:

- §A4 (data schema) when writing or changing entries;
- §A7 (milestones) and §A8 (breadth-first growth) when choosing the day's work;
- §A5 (the builder's checks) when `check` fails;
- §A6 (the interface) only when a session changes the map's page.

Look sections up by heading (`grep -n '^## A4' content/quantummap.md`) instead of reading the whole design.

A session takes 1–3 hours. It ends with a pushed commit in which `check` and the site checks pass, or with nothing committed and the reason in the log.

## B1. Start clean

```sh
git pull
python3 scripts/build_all.py
python3 scripts/check_site.py
python3 -m unittest discover -s tests
python3 quantum-map/build.py check
```

If anything fails before you change anything, stop and fix it, or report it. Do not build new work on an inconsistent tree.

## B2. Orient

1. Read the last three entries in `content/quantum-map/LOG.md`, including their "Next" lines.
2. Run `python3 quantum-map/build.py report`.
3. Choose today's work:
   - one **expansion** batch (§B3), unless a milestone is still open (§A7)
   - plus one **improvement track** (§B4)

   Prefer whatever the previous log's "Next" line says, then the oldest problems in the report.

## B3. Expansion: add a batch of places

**One region per session.** Choose one parent, or a few siblings, from the frontier, and add its children. Working within one region keeps the work coherent and the review easy.

**Batch size:** 15–40 places. Fewer, carefully chosen places beat many vague ones.

1. **Survey the region.** Use two or three authoritative overviews, such as the standard textbook chapter or a recent review. List the region's natural subdivisions at the next level only.
2. **Prevent duplicates.** Run `python3 quantum-map/build.py find <term>` for every candidate, including its aliases. If a place already exists elsewhere, add an `also_in` instead of a duplicate.
3. **Decide what is a place.** A place is something a learner could look up and be taught as a unit: it has a name in the literature and a definable content. A heading, a single equation, a notation or a person is not a place. People and institutions belong in layers.
4. **Write the entries.** Leave out `pos`. Fill in `kind`, `parent`, `aliases` and `sources`, and for every result its `standing` (with `assumes` when it is conditional), judged from the sources as §A4 Places says. Write a `summary` (§B6) for as many as you can do well. The rest stay stubs: an honest stub is better than a weak summary.
5. **Add roads.** For each new place, add `prereqs` where they are clear. A prerequisite is something needed to understand it, not merely related to it. Update existing places whose `prereqs` or `related` should now include the new ones.
6. **Place them.**
   ```sh
   python3 quantum-map/build.py place
   python3 quantum-map/build.py check
   ```
   `place` writes `pos` for the new entries only. Inspect the diff: only new places should gain `pos`, and no existing `pos` may change.
7. **Check by eye.** Build, then screenshot the region at the new places' `minzoom`, and one zoom step above and below. `--view` takes world x, y and zoom (the parent's `pos`):
   ```sh
   python3 quantum-map/build.py
   node tests/js/quantum_map_browser.js --view X,Y,Z --shot /tmp/region.png [--dark]
   ```
   Or serve the repository (`python3 -m http.server 8000`) and open `/quantum-map/`. Without Chrome, `build.py preview` draws an SVG approximation. Look for:
   - unreadable crowding, or new labels hidden at every zoom
   - places sitting far from their prerequisites
   - territories that look absurd (slivers, enclaves)

   Fix these by adjusting data (`minzoom`, roads, parent), never by moving existing places.
8. **Update the parent.** Set `children_complete` on the parent if the batch covered its main parts.

## B4. Improvement tracks

Pick one track per session. Rotate the tracks so that none falls more than a week behind; the log shows when each last ran.

| Track | Work | Session target |
|---|---|---|
| **D — Describe** | Turn the oldest stubs into `described`: summary and sources. | 20–30 places |
| **R — Roads** | Audit `prereqs` and `related` in one region; add missing roads; remove ones that are merely related; fix cycles. Try routing to a few places in the region and check that the route makes sense. | 1 region |
| **L — Link** | Start from the report's count of site pages on no place and from `suggest-links`; extend the places of papers, news, courses, chapters, tools and games added since the last run, in the repository that holds each page (`places.json` in `news`, `education` and `research`; `content/*.json` in `software`), then `python3 scripts/components.py fetch` here, following "Attaching a page" (§A6 Layers). | all new content |
| **P — Page** | Write one place page (§B7) for a well-connected place that has site resources and is often on routes. | 1 page |
| **C — Crowding** | Resolve the report's crowded labels and full territories: raise `minzoom`, shorten names (keeping the full name as an alias), or split an overloaded parent by adding an intermediate level. | the whole list |
| **F — Foundation and features** | Milestone work (§A7), engine performance, interface polish or new layers. One focused change per session, with tests. | 1 change |
| **T — Thread** | Write one new thread (§A4 Threads), or extend one: add stations where the idea does real work, turn gaps that are now places into stations, and check each line against its source. Then read the thread panel as a reader would, and record the confluences it adds in the log. | 1 thread |
| **Q — Quality review** | Read 30 random `described` places end to end, as a reader would. Correct facts, tighten wording, check sources. Read a full route from start to destination. | 30 places + 1 route |

A suggested week:
- Mon D
- Tue R
- Wed L
- Thu D
- Fri P
- Sat C, F or T
- Sun Q

The log and the report take precedence over the suggestion.

## B5. Finish

```sh
python3 quantum-map/build.py check
python3 scripts/build_all.py
python3 scripts/check_site.py
python3 -m unittest discover -s tests
```

All must pass. Then:

1. Add the log entry (§B9).
2. Commit only data and source: `content/quantum-map/`, `quantum-map/*.py|*.in|*.css|*.js` and tests. Use a message such as `map: Quantum error correction › Topological codes +24 places; roads audit`.
3. Push.

If a gate fails and cannot be fixed this session:
- Commit nothing that fails.
- Revert the batch, or narrow it to the part that passes.
- Write the failure in the log.

## B6. Writing a summary

Summaries follow the site's voice (AGENTS.md: clarity, precision, no filler):

- **First sentence: what it is,** in terms a reader one level up the map would understand. Use a word that is the name of another place only if that place exists, and add it to `related` or `prereqs`.
- **Second sentence (optional): why it matters,** meaning what it makes possible, what it is used for or what it is famous for.
- No "X is a topic in Y", "this concept", "various", "etc.", or hype ("revolutionary", "powerful").
- Use the same term for the same thing everywhere; check how neighbouring places phrase it.
- Math goes in `\(...\)` and only when it is clearer than words. Names stay plain text.
- **Be accurate before you are complete.** If you are unsure of a claim, check a source or leave it out.

Example:
- Weak: "Quantum teleportation is an important protocol in quantum information."
- Good: "A protocol that transfers an unknown qubit state from one party to another using a shared entangled pair and two classical bits, without the qubit itself travelling. It is the basic primitive behind quantum repeaters and gate teleportation."

## B7. Writing a place page

A place page is the detailed explanation behind a card. It follows AGENTS.md and the book voice: motivate the idea with a genuine question, build it from what the prerequisites established, and define every term at first use. Give a figure only where geometry or structure makes the idea clearer. Check every equation and worked example, by hand or numerically, before it goes in.

Structure, at a depth that suits the place (not a mandatory template):

- the question it answers
- the idea, developed step by step
- one worked example
- where it leads, in prose: why the places it unlocks need it

The builder adds the title, the summary as the standfirst, the map links, and the lists of prerequisites, places it leads to, related places, site pages, papers and sources (§A5 Outputs). Do not repeat those lists in the body, and do not start it with a `#` heading.

**Before writing.** The place needs a `summary` and `sources`, which `check` requires for any place with a page, and its `prereqs` should be recorded, because they are what "Before this" lists and what the body may assume. Link to the site's existing course chapters instead of repeating them.

**Syntax.** Write the body in `content/quantum-map/pages/<id>.md`, in this small markdown. `check` reports anything outside it rather than guessing.

- `## Heading` and `### Heading`; paragraphs separated by blank lines
- lists with `- ` or `1. `; a line indented by two spaces continues the item above
- inline math `\(...\)`; display math on its own lines, from `\[` to `\]`. TeX is never touched by the other rules, so `*` and `_` are safe inside it.
- `**bold**`, `*italic*`, `` `code` ``
- `[text](/path/from/site/root.html)` for site pages (checked to exist) and `[text](https://…)` for external pages
- `[[place-id]]` links another place, to its page if it has one and to the map otherwise; the text is the place's name. Inside a sentence, give lowercase text: `[[lattice-surgery|lattice surgery]]`.
- no raw HTML

Once the page is written, look for its key moves (§A4 Arguments): add the place to an argument whose move decides a result here, and note in `LOG.md` a move that recurs but is still below the bar. The page shows them under **Proved the same way**.

Then set `page: true` (and `status: paged` once the place is linked), run `python3 quantum-map/build.py check`, `scripts/build_all.py` and `scripts/check_site.py`, and read the built page, for example with `node tests/js/quantum_map_browser.js --url quantum-map/places/<id>.html --snap page.png`.

## B8. Changes to existing places

| Change | How |
|---|---|
| Rename | Change `name`, add the old name to `aliases`. The id stays. |
| Merge duplicates | Keep the better-placed one. The other is deleted, and its id goes into the survivor's `former_ids`. Move its roads and resources to the survivor. |
| Re-parent | Allowed only if the place still lies inside the new parent's territory. Otherwise it is a relocation. |
| Relocate (moving `pos`) | A last resort for a genuinely misplaced place. Only a place with nothing inside its territory can be relocated. Use `place --relocate <id>`, which re-runs placement for that id, then add ``Relocated `<id>` from [x, y]: reason`` to the log. The never-moves check accepts the move only alongside that line. Avoid relocations in large numbers. |
| Delete | Only for duplicates or places that turned out not to be real places. Put the id in a related place's `former_ids`, so links still resolve. |
| Re-survey (redrawing the world) | Positions are frozen, but prerequisites change as roads are added, so nearness slowly stops matching learning order. `report` shows the learning-neighbour share. About once a year, or sooner if it falls 10 points below its value at the last survey, run `build.py resurvey` (it remembers the root field, orientation and learning-tree fields in `layout.json`; `--trees` changes them). It redraws the coastlines, re-sites every subfield and re-places every place below. Screenshot the world before and after, record it in the log as `Re-surveyed the map on DATE: reason`, with the numbers `resurvey` prints, and commit it on its own. Place ids are unchanged, so links by id keep working; only saved coordinates in URLs land elsewhere. |

## B9. Log entry format

Append to `content/quantum-map/LOG.md`:

```markdown
## 2026-12-08 — Quantum error correction › Topological codes; track R
- Added 24 places (8 described, 16 stubs) under topological-codes, color-codes.
- Roads: +31 prereqs, −4 (were related, not prerequisites). Route linear-algebra → surface-code now 9 steps.
- Report after: 1,212 places (614 described); frontier = Hardware › Photonics topics; 3 crowded labels near stabilizer-formalism.
- Problems: none. / Relocations: none.
- Next: describe the 16 new stubs; run track C on stabilizer cluster.
```

The "Next" line is what the following session starts from.

## B10. Never

- Move existing places as a side effect, or regenerate positions outside a recorded re-survey (§B8).
- Commit generated files (tiles, `index.html`, place pages, `search/`).
- Write placeholder or invented summaries, or cite a source you have not checked.
- Put notation in names, or detail deeper than the breadth-first gate allows (§A8).
- Add a decorative effect: shadows, gradients, or animation beyond the functional map motion of §A6.

## B11. Performance

The renderer must hold 60 fps, which means a draw within 16.7 ms, at any size the map will reach. Check after any change to `map.js` or the tile format:

```sh
python3 quantum-map/build.py synthetic /tmp/qmap-bench --places 50000
node tests/js/quantum_map_browser.js --root /tmp/qmap-bench --throttle 4 --bench 9088,11648,2.4:9088,11648,9.5
```

The benchmark zooms from the whole world to street level and back over the densest area of a throwaway 50,000-place world, and prints draw times. The baseline at M1 (2026-12-08), with the CPU slowed 4×, was 1.4 ms median, 4.2 ms at the 95th percentile and 6.2 ms at worst. At M3 (2026-12-09), with about 50,000 roads in the synthetic world (each place needs the sibling before it; every fifth topic or concept has a related road), it was 1.5 ms, 4.0 ms and 5.8 ms. At M4 (2026-12-09), with the site and papers layers on over 11,000 synthetic pages (`--hash '#layers=site,papers'`), it was 2.2 ms, 4.7 ms and 6.7 ms. Investigate anything over 8 ms at the 95th percentile.
