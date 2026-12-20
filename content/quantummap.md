# Quantum map

The quantum map is a zoomable map of quantum science that works like Google Maps. Zoomed out, you see continents (the major fields). Zooming in reveals countries, cities, towns and streets (subfields, topics, concepts and specific results). Every place has a card, and eventually its own page. Prerequisite links are drawn as roads, and "directions" between two places give a learning route.

The map is never finished. This document has two parts:
- **Part A** defines the map's world: its coordinates, data, builder and interface.
- **Part B** is the procedure to follow every day to add places and improve the ones already there.

Read Part A once. Then follow Part B, starting at §B1, each session.

It replaced the mind-map that was at `/map/` (`map/build.py`, `map/topics.json`, removed at M6). That map laid topics out by physics simulation, so they moved whenever data changed; it could not grow into a real map. Its 379 topics were a seed list only (§A9), and its layout and code were not reused. `/map/` now forwards to the quantum map: `/map/#topic-id` opens the same topic as a place, through `former_ids` where the import renamed it.

---

# Part A — The design

## A1. Non-negotiable properties

These are what make it feel like a map rather than a diagram. Every change must preserve them.

1. **Fixed geography.** A place, once placed, never moves. Adding the 10,000th place does not shift the first 9,999. Readers learn where things are, and shared links keep pointing to the same spot. The one exception is a re-survey (§B8), a deliberate, logged redraw of the whole map, at most about once a year.
2. **Nearness is learning order.** Distance from the centre counts how far a topic is into learning (§A3), and what stands next to a topic is what it builds on, what builds on it, or what builds on the same thing. In a learning-tree field each topic stands one ring outward of its main prerequisite; in an onion field the rings count prerequisite steps across the whole map. Roads run outward from what is needed to what needs it, except where a road crosses from a deep onion topic into a tree field.
3. **Semantic zoom.** Each place has a minimum zoom at which it appears. Zoomed out, you see only continents. Each zoom step reveals the next level of detail, and the levels never compete for space on screen.
4. **Breadth before depth.** As on a real map, the coarse levels are complete everywhere before fine detail is drawn anywhere. A continent with no countries next to one with street-level detail looks broken.
5. **Honest emptiness.** Unmapped territory is shown as uncharted, never filled with invented content. A place may exist with only a name ("Not yet described") until someone writes a real description. Placeholder sentences such as "X is included under Y" are forbidden.
6. **Every view is a URL.** Position, zoom, the selected place, active layers and directions are all in the address bar.
7. **Fast at any size.** The browser loads only what is in view (tiles, §A6), so the map stays fast as it grows.

## A2. Files

```
content/quantum-map/           data (committed; private, not published)
  world.json                   the continents: places of kind continent, plus colour token and coastline
  layout.json                  the survey: centre, step length, core depth, field order, sectors, and the learning-tree
                               fields with their ring gaps and starts (§A3)
  places/<continent>.json      every other place in that continent; one file per continent keeps diffs small
  crosswalk.json               {"<site page path>": ["place-id", …]}: existing content → places (§A6 Layers)
  threads.json                 the deep ideas that run through many places (§A4 Threads)
  arguments.json               the proof moves that decide results in many places (§A4 Arguments)
  strategies.json              the proof strategies that theorems in different fields share (§A4 Strategies)
  LOG.md                       one entry per session (§B9)
quantum-map/
  build.py                     builder: place, check, report, build (picked up by scripts/build_all.py)
  template.html.in             page shell
  map.css, map.js              interface (hand-written source)
  index.html                   generated: the map page
  tiles/{z}/{x}/{y}.json       generated: per-tile features
  search.json                  generated: search index
  cards/<continent>.json       generated: what each place card shows, loaded when a place in that continent is selected
  routes.json                  generated: prerequisite graph for directions
  layers.json                  generated: per place, how many site pages and papers or stories are about it
  threads.json                 generated: the threads, each with its course
  moves.json, strategies.json  generated: the proof moves and the strategies, for their panels
  places/<id>.html             generated: one page per place that has a page body
content/quantum-map/pages/<id>.md   hand-written body of a place page
```

Generated files are build output. Never edit them by hand, and never commit them (AGENTS.md). Change the data or the source, then rebuild.

## A3. Coordinates and zoom

- The world is the square `[0, 65536) × [0, 65536)` in **world units**. Positions are integers.
- At zoom `z`, one world unit is `2^z / 256` screen pixels. At `z = 0` the whole world fits in a 256 px square. Each zoom step doubles the scale, as on web maps. Fractional zoom is allowed while interacting.
- Tiles are 256 px: at zoom `z` there are `2^z × 2^z` tiles, and each covers `65536 / 2^z` world units on a side.

| Zoom | Map analogy | Place kinds that first appear | Expected count at maturity |
|---|---|---|---|
| 0–1 | world | continents (fields) | 6–10 |
| 2–3 | countries | subfields | 50–100 |
| 4–5 | cities | topics | 500–1,000 |
| 6–7 | towns | concepts | 5,000 |
| 8–9 | streets | results, algorithms, protocols, named codes, experiments, platforms | 50,000 |
| 10–12 | addresses | fine detail: variants, lemmas, specific constructions | unbounded |

Each level has room for the next. Spacing between neighbouring places halves with every zoom step, so a level never runs out of space for its own children. That is why the world can grow without moving anything.

**The onion.** The world is laid out as concentric rings around its centre `[32768, 32768]`. A topic's **steps** are 1 + the longest chain of topic prerequisites below it, so Hilbert space is step 1 and everything it needs comes before it. Ring `k` is at distance `step × (k − ½)` from the centre, where `step` (`layout.json`, about 1,900 units) is set by the survey so that the deepest topic still fits in the world.

- **The core** is the steps that hold nothing but Quantum mechanics (steps 1–3 at the 2026-12-10 survey). Quantum mechanics fills it, as a slightly irregular disk, with Hilbert space at its middle.
- **The outer rings** are cut into sectors: one for the rest of Quantum mechanics and one for each other field, as wide as its share of the topics outside the core. The ring order puts the fields that share the most roads side by side. Fields share their borders; there is no sea between them, and the sea beyond the outer rim is uncharted.
- **Subfields** are compact cells among their topics: each is sited near the middle ring of its topics, and ordered across its field's sector so that subfields joined by many roads are neighbours and each faces the fields it trades with.

So distance from the centre counts steps exactly, and distance along a ring separates subjects. Space is never the constraint: if a ring is crowded, a place appears one zoom later (§A5 Placement).

**Learning trees.** The fields named in `layout.json`'s `trees` (computing, communication and technology since the 2026-12-19 survey) keep their sector but lay out their topics as the field's learning tree, so that nearness means learning order. Each topic hangs off its **main prerequisite** in the field: the one latest in learning (the deepest chain of the field's prerequisites), its own subfield's on a tie, then the one listed first. A topic whose only route into the field runs through another field hangs off the nearest topic of the field on that route; a topic with no route at all starts the field.

- Generation `g` of the tree stands on the ring at `start + g × gap` (`layout.json`'s `starts` and `gaps`), the gap chosen so the last generation reaches near the field's rim; a tree field beyond the core starts a little outside the core's edge.
- Every branch gets an angular wedge as wide as the topics it carries, with a subfield's branches side by side, so a topic stands just outward of what it builds on and beside what builds on the same thing. A crowded ring alternates its topics between two lanes a quarter gap either side; a topic still too close to another appears one zoom later.
- Subfields interleave along learning paths, so a tree field's topic owns its cell among all the field's topics, and a subfield owns the union of its topics' cells; its label sits as near the middle of its own topics as spacing allows. Subfield borders are not drawn anywhere on the map: subfields are named, not walled off.

**Landmark topics.** So that topics do not all appear at once, the topics most of their field builds on appear at zoom 3, between the subfields and the rest, as large towns show on a road map before villages (the zoom indicator calls this level *Main topics*). `landmarks` ranks a field's topics by how many topics of the same field need them, directly or not (at least 3), and takes them greedily while each stands a zoom-3 spacing from every place visible at zoom 3 and a topic's usual margin inside its territory. It never moves a place, only lowers `minzoom` from 4 to 3 (or returns it to 4 when a topic no longer qualifies); every survey ends with it, and it can be run alone after a batch of new roads. About 75 topics were landmarks after the 2026-12-19 survey.

A field becomes a tree field when its prerequisites inside the field form chains: where most topics build straight on quantum mechanics (mechanics, information, matter at the 2026-12-19 survey), a tree has little order to show and the onion serves better. `report` measures the result as the share of topics whose nearest topic in their field is a learning neighbour (it needs that topic, is needed by it, or needs the same thing).

**Minimum spacing.** A place that first appears at zoom `m` must be at least `48 × 256 / 2^m` world units from every other place visible at zoom `m`. That is 48 px on screen at the moment it appears.

## A4. Data schema

### Continents (`world.json`)

A continent is a place like any other (the same fields and status ladder), with `kind: "continent"`, `parent: null`, `minzoom: 0`, and two extra fields:

```json
{
  "id": "quantum-information",
  "name": "Quantum information",
  "kind": "continent",
  "parent": null,
  "minzoom": 0,
  "pos": [30500, 14500],
  "colour": "--topic-information",
  "coastline": [[x, y], ...],
  "status": "stub"
}
```

`pos` is the capital, where the continent's label sits (the centre, for Quantum mechanics). Coastlines are drawn by the survey (§A3, §B8) and frozen until the next one: the core disk with Quantum mechanics' sector, and a ring sector for each other field. Neighbouring coastlines share a border, 14 units apart; they must never overlap, and must stay at least 1,500 units from the edge of the world. A new continent is added only by a deliberate decision recorded in `LOG.md`: `add-continent` places it beyond the outer rim, and the next re-survey gives it a sector.

### Places (`places/<continent>.json`, an array)

```json
{
  "id": "surface-code",
  "name": "Surface code",
  "aliases": ["planar code", "toric code (planar version)"],
  "kind": "code",
  "parent": "topological-codes",
  "also_in": ["quantum-hardware/fault-tolerant-architectures"],
  "minzoom": 8,
  "pos": [31744, 18820],
  "summary": "A quantum error-correcting code whose qubits sit on a 2D grid and whose checks touch only neighbours, which makes it the leading candidate for fault-tolerant hardware.",
  "prereqs": ["stabilizer-formalism", "toric-code"],
  "related": ["color-code", "lattice-surgery"],
  "resources": [{"href": "/education/error-correction/…", "label": "Course chapter"}],
  "page": false,
  "sources": ["Fowler et al., PRA 86, 032324 (2012)"],
  "children_complete": false,
  "status": "connected",
  "added": "2026-12-08",
  "updated": "2026-12-08"
}
```

Only `id`, `name`, `kind`, `parent`, `minzoom` and `status` are required, and `type` for topics; leave the other fields out until they have content. Unknown fields fail the check, which catches typos. Files are written one key per line, so a change to a place is a one-line diff; `place` rewrites them in that format.

Field rules:

- **`id`** — kebab-case, globally unique and **permanent**. To rename a place, change `name` and keep `id`. If the id itself must change, keep the old one in `former_ids` so old links still resolve.
- **`name`** — the name used in textbooks and reviews. Map labels are drawn on a canvas and cannot hold MathJax, so names are **plain text, never notation**: "Bell states", not `\(\ket{\Phi^+}\)`.
- **`kind`** — one of `continent, subfield, topic, concept, result, algorithm, protocol, code, experiment, platform, detail`. The kind sets the marker icon and the default `minzoom`:
  - subfield 2
  - topic 4
  - concept 6
  - result, algorithm, protocol, code, experiment and platform 8
  - detail 10
- **`parent`** — the one place it is located in, like a postal address. A topic that belongs to several fields lists the others in `also_in`; those appear on its card and in search, but it has one location.
- **`type`** — topics only, and required for them: what the topic is, as a matter of scope. `area` is a small field of its own, with methods and literature of its own (quantum signal processing, Hamiltonian simulation, topological order); `method` is an algorithm, protocol, technique or approximation (Grover's algorithm, teleportation, laser cooling); `object` is a single thing one can define: a gate, state, channel, quantity, code or model (the T gate, the von Neumann entropy, the Ising model); `principle` is a theorem, law, bound, phenomenon, paradox or interpretation (no-cloning, tunnelling, superconductivity, many-worlds). When a topic could be two, choose by how the literature treats it: a whole research programme is an `area` even if it is named after an effect or a device. The type sets the topic's marker (§A6).
- **`area`** — topics only, optional: the area-type topic whose body of work this topic belongs to, as product formulas belong to Hamiltonian simulation and the surface code to stabilizer codes. Name the narrowest area that contains the topic; an area may itself belong to a broader area (QSVT to quantum signal processing), and the area may lie in another field (topological qubits to topological quantum computing). Membership is a matter of scope, not of learning order, so it is independent of `prereqs`. Building blocks used across many areas, such as qubits, gates or phase estimation, belong to none. The card lists an area's topics and names a member's area, and selecting either draws the area's district (§A6); an area's size, its members counted through nested areas, is the measure of its generality. The check refuses an `area` on a non-topic, one that is not a topic of type `area`, and a chain that returns to the topic.
- **`minzoom`** — normally the kind's default. The builder may raise it to resolve label crowding (§A5); the one lowering is a landmark topic, which `landmarks` sets one zoom early (§A3).
- **`pos`** — assigned by the builder the first time the place appears, then frozen. Leave it out when adding a place. Never edit it except through a recorded relocation (§B8).
- **`summary`** — one or two sentences: what it is, and why it matters or where it is used. Prose may contain `\(...\)`; the card typesets it. Write it in the site voice (§B6). Leave it out rather than write filler.
- **`prereqs`** — what you need to understand first. These become roads and drive directions. They must form a directed acyclic graph.
- **`related`** — closely connected places at the same depth, drawn as minor roads when both ends are visible. A place is either a prerequisite or related, not both. Roads join separate places: never a place's own ancestors or descendants (being inside a subfield is not needing it). List only direct prerequisites; one already needed through another listed prerequisite is clutter, and `report` names it.
- **`effort`** — how much work the place is to learn, relative to a typical place (default 1, so leave it out). Directions add it up. Set it only when a place is clearly much larger or smaller than its neighbours.
- **`resources`** — pages on this site about the place. Only links that resolve (`check_site.py` will tell you).
- **`page`** — `true` once `content/quantum-map/pages/<id>.md` exists.
- **`sources`** — at least one authoritative reference (textbook, review, original paper) for any place with a summary. Wikipedia may help you find a source, but is not one.
- **`children_complete`** — `true` when the place's children at the next level are judged complete enough that its depth is well represented (§B3).
- **`status`** — the place's maturity, which the builder also checks:

| status | requires |
|---|---|
| `stub` | id, name, kind, parent |
| `described` | + summary, sources |
| `connected` | + prereqs/related checked (may be empty for foundational places, with a reason in `notes`) |
| `linked` | + every existing site resource attached |
| `paged` | + a place page |

### Threads (`threads.json`, an array)

A topic card says what one place is. What only the whole map can show is the same idea at work in places that look unrelated: the stabilizer formalism is at once the language of error correction, the reason Clifford circuits are easy to simulate, the cluster state of measurement-based computing and the toric code's topological order. A **thread** records one such idea and every place it shapes, so the map can draw it as a river and a card can say which ideas pass through.

```json
{
  "id": "stabilizer",
  "name": "Stabilizer structure",
  "colour": 1,
  "idea": "A handful of operators, the Pauli group and the Clifford gates that permute it, organise …",
  "stations": [
    ["stabilizer-simulation", "Gottesman–Knill: Clifford circuits on stabilizer inputs … are simulated classically in polynomial time …"],
    ["toric-code", "Stabilizers are local vertex and plaquette operators on a torus; its code space is also the ground space of a physical Hamiltonian."]
  ],
  "gaps": [["Clifford group", "The central object of the whole thread has no place of its own."]]
}
```

- **`idea`** — the claim the thread makes about the field, in two to four sentences: what the idea is, and what it explains across fields. Not a list of where it appears.
- **`stations`** — `[place id, how the idea appears there]`, in reading order. Each line is a specific, checkable statement (a theorem, a construction, a named result with its authors and year where that helps). A place the idea merely touches is not a station; one where it does real work is.
- **`gaps`** — `[name, why the thread needs it]` for ideas the thread depends on that are not yet places. They are track E candidates (§B3): once one is added, `check` fails until it is turned into a station.
- **`colour`** — 1 to 13 (`--qmap-thread-N` in map.css). Threads that meet (share a station) must differ, and `check` enforces it; threads that never meet may share a colour, so the palette does not limit how many threads there are. Prefer a colour unlike, not merely unequal to, those of the threads it meets. The palette is vivid, so a river is not mistaken for a field.

Where two or more threads share a station is a **confluence**; nothing records confluences, as the interface finds them. A good thread crosses at least two fields; one that stays inside a subfield is that subfield's summary, not a thread.

### Arguments (`arguments.json`, an array)

Prerequisites and related links connect terms: to read about the Born rule you need the inner product. They do not say that the Born rule, the inner product and the probability amplitudes are each *proved* the same way. An **argument** records one proof move, the step that does the work in a derivation, and every place where it decides a result. A thread says an object or idea recurs; an argument says a way of reasoning recurs.

```json
{
  "id": "parallel-and-orthogonal-parts",
  "name": "Split into a parallel and an orthogonal part",
  "move": "Write a vector as its component along a chosen direction plus a remainder orthogonal to it; the two parts do not interfere, so lengths add (Pythagoras) …",
  "instance": "Cauchy–Schwarz: write \\(\\ket{\\phi}=c\\ket{\\psi}+\\ket{r}\\) with \\(\\braket{\\psi|r}=0\\) …",
  "yields": "bound",
  "uses": [
    ["inner-product", "A transition probability never exceeds one (Cauchy–Schwarz).", "The remainder orthogonal to ψ only adds length, so |⟨ψ|φ⟩| ≤ ‖φ‖."]
  ],
  "papers": [
    ["2611.03639", 1, "Errors within an isometry's image are learned at Heisenberg scaling; …", "Writing the estimate as zV+Δ with Δ orthogonal to V makes the squared norms add; …"]
  ]
}
```

- **`move`**: the schema, stated so that it could be applied to a problem not on the list. It is not a topic ("orthogonality") but a step ("split off the orthogonal part, which only adds length").
- **`instance`**: the smallest example where the move does all the work, in TeX.
- **`yields`**: what kind of conclusion the move reaches: `impossibility`, `uniqueness`, `bound`, `existence`, `construction` or `equivalence`.
- **`uses`**: `[place id, conclusion, step]`. The conclusion is the result reached at that place, one sentence; the step says where in its derivation the move works. A use with no conclusion, or one where the move appears but decides nothing, does not belong.
- **`papers`** (optional): `[paper id, method number, conclusion, step]` for an approved paper in `content/papers/` whose method, counted from 0 in its `methods` list, makes the same move. The conclusion is the paper's result that the move decides, in the paper's own terms; the step says where in that method the move works, checked against the method's derivation, not its title. A paper's subfields are those of the places `crosswalk.json` puts it on; a paper on no place still counts as a result.

**Finding the key move.** Break a result into five parts: the question it answers, its assumptions, the key move, the type of conclusion, and the obstruction or witness that makes it true. Three tests pick out the key move among the steps of a proof:

1. *Deletion*: without this step the proof fails, not merely gets longer.
2. *Minimal instance*: there is a small example where the step alone does everything, and that becomes `instance`.
3. *Transfer*: the same step, unchanged, proves something at another place.

**Admission.** A move enters only when it decides results at two places or more and at least three results in all, places and papers together, spanning at least two subfields; `check` enforces all three. The two places keep every move on the map, so that a paper is always linked to places that share its step. Candidates below the bar go in `LOG.md` until a page brings them to it. Write uses only for places whose derivation is written out, that is places with pages or a paper's method, so that the step can be checked against the text.

**Shown.** A place card and a place page list, under **Proved the same way**, each move with the step at that place, the other places with their conclusions, and the papers. A paper's page (`scripts/paper_news.py`) shows **Same move on the map** under the method, with the step in the paper and the places and other papers that share it. Choosing a move's name in a card highlights every place it decides (`#move=ID`, below under Strategies). The builder writes `moves.json` from `arguments.json`.

### Theorems (places of kind `result`)

Prerequisite roads connect topics, and threads and moves connect ideas, but the results that make a field non-trivial are what a researcher compares. Every topic that has well-known theorems holds them as places of kind `result` inside it: the statement in the summary, in the site voice and with MathJax where it is clearer, the authors and year, and the original paper or a standard text in `sources`. A topic that is itself a theorem (Gleason's theorem, the Eastin–Knill theorem, the adiabatic theorem) is not duplicated; it stands for the theorem. Only established results go in, never conjectures dressed as theorems; a famous open conjecture (Zauner's) may be a result place if its summary says it is open and what is proved.

### Strategies (`strategies.json`, an array)

A move is one step inside a textbook derivation. A **strategy** is the plan of a whole proof that theorems in different fields share: the Lieb–Robinson light cone proves exponential clustering, the 1D area law, efficient lattice simulation and the stability of topological order; averaging and concentration of measure prove Page's theorem, canonical typicality, barren plateaus and the Hayden–Preskill decoding. A strategy is shown so that its theorems can be read side by side, each filling the same steps.

```json
{
  "id": "light-cone",
  "name": "Light-cone bound",
  "question": "When can distant parts of a quantum many-body system be treated as independent?",
  "idea": "Local Hamiltonians spread influence at a bounded speed …",
  "engine": "lieb-robinson-theorem",
  "steps": ["Bound how fast influence spreads", "Treat what lies outside the cone as independent", "Add the ingredient that reaches the conclusion"],
  "instances": [["exponential-clustering", "The Lieb–Robinson bound for the gapped Hamiltonian.", "A correlation … is written through \\(A(t)\\) …", "The gap \\(\\Delta\\): …"]],
  "breaks": "The bound concerns locality, so it says nothing about interactions that decay slowly …"
}
```

- **`question`**: the kind of question the strategy answers, so a reader can recognise a new problem it fits.
- **`idea`**: why it works, in two or three sentences.
- **`engine`** (optional): the place of the lemma the strategy rests on.
- **`steps`**: two to four steps, stated generally.
- **`instances`**: `[place id, one sentence per step]`. Each sentence says how that theorem fills the step, checked against the derivation in the theorem's sources; the last step names what this case adds that the others lack.
- **`breaks`**: where the analogy breaks: what the strategy does not cover, and how the instances differ.

**Admission.** At least three instances at placed results or topics, spanning at least two subfields; `check` enforces both. Prefer strategies whose instances lie in different fields: the payoff is a pattern only the whole map shows.

**Shown.** Strategies and moves are part of a place's description, not a menu: decided 2026-12-13, after the menu lists made the map read as a jungle. A theorem's card and the card of the topic it sits in show **Proof strategies**: each strategy's name, its question, and a disclosure per theorem with the theorem's sentence for every step. Choosing the name keeps the card open and highlights every topic the strategy reaches (a theorem counts through its topic): they are ringed and labelled at any zoom, and the view frames them. The highlight stays while other places are chosen, so its topics can be visited in turn; a chip above the zoom buttons names it and clears it, and so does choosing the name again or Escape. The address keeps it as `strategy=ID` (or `move=ID`) beside `place=`. Place pages show the same section and link to the card with the highlight on.


## A5. The builder (`quantum-map/build.py`)

Subcommands:

```sh
python3 quantum-map/build.py place     # give every place without pos a position; writes pos back into content
python3 quantum-map/build.py check     # validation gates; non-zero exit on any failure
python3 quantum-map/build.py report    # coverage, frontier, stubs, crowding, broken links (prints a summary)
python3 quantum-map/build.py find TERM # search ids, names, aliases (use before adding anything)
python3 quantum-map/build.py suggest-links   # site pages whose titles name a place they are not linked to (track L)
python3 quantum-map/build.py preview OUT.svg [--zoom Z] [--center ID]   # SVG snapshot for checking by eye
python3 quantum-map/build.py add-continent ID NAME X Y RADIUS --colour TOKEN
python3 quantum-map/build.py landmarks # choose the landmark topics shown at zoom 3; moves nothing (§A3)
python3 quantum-map/build.py resurvey  # redraw the world: coastlines, subfields, every place below (§B8);
                                       # --trees names the learning-tree fields (default: as last surveyed)
python3 quantum-map/build.py           # place-free build: tiles, search, routes, pages, index.html
```

When run with no subcommand (as `scripts/build_all.py` runs it), the builder never assigns positions. It fails if any place lacks `pos`, so placement is always an explicit, reviewed step. Until M1, the step only validates the data and writes nothing.

`check` runs everything the site build step runs, plus the checks that need the built site (resource links, the crosswalk) or git (the never-moves rule).

### Placement (`place`)

A new place goes inside its parent's territory:

1. Draw up to 240 random points inside the parent's territory, from a random generator seeded by the id, so the result is reproducible.
2. Keep a point only if all of these hold:
   - It is at least half a spacing (§A3) inside the territory's border.
   - It is at least the spacing for the deeper of the two zooms from every placed place.
   - It **takes no ground** from places already standing: every existing sibling, and everything inside a sibling's territory, stays at least half its own spacing inside that sibling's territory once the new place's cell is cut out. Without this rule, a new sibling could leave an existing place stranded outside its parent.
3. Score each remaining point. A **topic in a learning-tree field** is sampled anywhere in its field, takes no ground from any topic of the field (their cells divide it), and is scored by `tree_score`: clearance, minus the distance to the point one ring gap outward of its main prerequisite in the field, in that prerequisite's direction (with none, the field's first ring in the middle of its sector). It so extends the branch it belongs to.

   A **topic in an onion field** is scored by the onion (`onion_score`):
   - **Clearance:** the distance to existing siblings, capped at 1.6 × spacing (and at twice the distance to the border).
   - **Its ring** (weight 2): how far the point is from the ring for the topic's steps.
   - **Closeness to already-placed `prereqs` and `related` places**, in any field (weight 0.5).
   - **Facing what builds on it** (weight 1): the distance to the point on its ring in the mean direction of the field sectors of everything that needs it, directly or not. This turns the core toward the fields it feeds: tensor product faces Quantum information.

   Every other place keeps the plain score:
   - **Clearance:** the distance to the parent and to existing siblings, capped at 1.6 × spacing (and at twice the distance to the border). This packs siblings compactly and leaves room for more.
   - **Closeness to the parent** (weight 0.15): children gather around their city.
   - **Closeness to already-placed `prereqs` and `related` places in the same continent** (weight 0.4): connected ideas cluster.
4. Take the best point, then process the next new place. New places are placed in order of `minzoom`, then depth, then steps, then id, so prerequisites stand before what needs them.
5. If no point fits, the parent is full at that zoom. Raise the new place's `minzoom` by one, which halves the spacing, and retry. `place` prints each raise.

**Capacity.** At 48 px spacing, a continent holds about 10–12 subfields at zoom 2, and a subfield about a dozen topics at zoom 4. Beyond that, new children appear one zoom later, just as small towns on a road map appear after the large ones. That is normal, not an error. If raises pile up under one parent, it is usually too broad: track C (§B4) splits it with an intermediate level.

**Territories** are not stored; the builder derives them each time. A place's territory is its cell in a Voronoi diagram of its siblings, clipped to its parent's territory. A continent's territory is its coastline. In a learning-tree field a topic's cell is taken among all the field's topics and a subfield's territory is the union of its topics' cells (its largest piece), which is the outline a selected subfield shows. Borders may shift slightly as siblings are added; positions never do.

**Label collision.** At each zoom, labels are laid out by priority: lower `minzoom` first, then more children, then id. A label that would overlap one with higher priority is hidden at that zoom; its marker stays. Continent and subfield labels show from their `minzoom` to `minzoom + 4`; deeper labels persist once shown. If a place's label is hidden at every zoom up to `minzoom + 2`, `report` flags it as crowded. Until M1, `report` and `preview` estimate label sizes from character counts; the renderer will then measure them.

### Checks (`check`) — all must pass

- ids unique across all continents, including `former_ids`; every `parent`, `also_in`, `prereqs` and `related` id exists
- the parent tree has no cycles; the prerequisite graph is acyclic
- no `prereqs` or `related` entry names the place itself, one of its ancestors or descendants, or the same place twice; no place is both a prerequisite and related; `effort` is a number above 0 and at most 100
- every place has a `pos` inside its parent's territory and respects minimum spacing
- `minzoom` is at least the kind's default and greater than the parent's `minzoom`
- status requirements (§A4) are met; no summary matches the placeholder patterns ("is included under", "is a topic in", "this topic", "various", "etc.")
- every `resources` href and `crosswalk.json` target is an existing page
- `name` contains no TeX delimiters
- positions match the last committed version for every place that existed before. The check compares against `git show HEAD:…`, which enforces "never moves". A moved place passes only if `LOG.md` contains the line ``Relocated `ID` from [x, y]: reason``. A place that disappears passes only if its id is kept in some place's `former_ids`. While a re-survey is uncommitted (`layout.json`'s `surveyed` date differs from the committed one and `LOG.md` contains `Re-surveyed the map on DATE`), every place may have moved.
- neighbouring coastlines do not overlap.
- every thread has a unique id and colour, a name, an idea and at least three stations; each station is a placed place (not a field), appears once and says how the idea appears there; no gap names a place the map now has.
- every argument has a unique kebab-case id, a name, a move, an instance and a valid `yields`; each use is a placed place (not a field), appears once, and gives both the conclusion and the step; each paper use cites an approved paper once, one of its methods, the conclusion and the step; a move has at least two places, three results with its papers, and two subfields.
- every strategy has a unique kebab-case id, a name, a question, an idea, two to four steps and where the analogy breaks; each instance is a placed result or topic, appears once and has one sentence per step; an engine, if given, is a placed place; a strategy has at least three instances across two subfields.

### Report (`report`)

Prints:

- counts by continent × kind × status
- the **frontier**: places with `children_complete: false` at the shallowest unfinished level, ordered by continent
- stubs older than 14 days
- crowded labels
- territories more than 90 % full at their children's zoom, where the next child will appear one zoom later
- places with no roads
- prerequisites already implied by another listed prerequisite (remove them)
- candidates for track P: places without a page, ranked by how many places need them on routes plus twice their site pages
- site pages whose title or headings name a place but that the place does not list (candidates for `resources`). Body text is ignored, because names like "measurement" appear on nearly every page.

Each session starts from this report (§B2).

### Outputs

- **Tiles:** `tiles/{z}/{x}/{y}.json` is written for every non-empty tile, as `{"p": [...], "b": [...]}`:
  - `p`, the places visible at zoom `z` that stand in the tile: `[id, name, kind index, x, y, minzoom, label rank, continent index, depth]`
  - `b`, the borders between subfields that cross the tile: `[segment id, level, from zoom, x1, y1, x2, y2]`. The client deduplicates them by segment id. Since the 2026-12-19 survey none are drawn: subfields interleave along learning paths in the tree fields, and are named, not walled off, everywhere.
  - `r`, the roads that pass through the tile: `[road id, kind, from zoom, x1, y1, x2, y2, from id, to id, cross]`. Kind 0 is a prerequisite road, which runs from the prerequisite to the place that needs it; kind 1 is a related road, between two places in id order. A road appears from the zoom at which both of its ends show. `cross` is 1 when the ends lie in different continents. The road is a quadratic curve bowed sideways by 0.12 of its length (`road_control` in the builder and `control` in map.js must agree), so roads that share an end fan out rather than overlap.

  Tiles are generated for `z = 0…max data zoom` (the deepest `minzoom`); deeper views reuse the deepest tiles. The tile list and a content hash (used to bust caches) go into the page. Coastlines are small, so the page carries them whole rather than in tiles.
- `search.json`, one row per place: `[id, name, aliases, kind index, continent index, minzoom, x, y, parent, former_ids]`. The client builds breadcrumbs from the parent ids. It is loaded when the search box gets focus, or when a place is first selected. At 50,000 places it is about 6 MB, so split it by continent once the real one passes 2 MB.
- `cards/<continent>.json`, keyed by id, holding what the card shows: summary, status, prerequisites, **leads to** (the reverse of prerequisites, computed by the builder), related, also in, children, site pages (`res`: the place's `resources` and the crosswalk's course, chapter, tool and game pages, each `{href, label, k: kind}`), papers and news (`pap`: crosswalk papers and stories, `{href, label, k, d: date}`, newest first), sources, and, for continents, subfields and anything with children, the territory polygon that outlines the selection. Empty fields are left out.
- `layers.json`: `{"site": {id: count}, "papers": {id: count}}`, the counts behind the layer badges. It is loaded when a layer is first turned on.
- `threads.json`: every thread as written, plus its `course`, the pairs of stations its river joins. The course is the shortest tree through the stations (Prim's algorithm from the first station), so a river branches where the idea does instead of zigzagging in list order. It is loaded when a thread is turned on or a place is selected.
- `routes.json`: the prerequisite graph that directions search, `{"pre": {id: [prerequisite ids]}, "effort": {id: effort}}`, listing only places that have prerequisites, and efforts other than 1. It is loaded when directions open.
- `places/<id>.html`: one page per place with `page: true`, in the site's editorial article layout (`news/editorial.css`, plus `quantum-map/place.css`). The builder writes the breadcrumb (Quantum map › field › subfield), the kind, the name as the title, the summary as the standfirst, **See it on the map** and **Directions to here** links, the body from `pages/<id>.md` (§B7), and then lists of what it needs (**Before this**), what needs it (**Where it leads**), related places, site pages, the ten newest papers and stories, and the sources. Places are linked to their own pages where they have one, and to the map otherwise. MathJax is loaded only when the page has math. The folder is rebuilt from scratch, so a page whose place loses `page: true` disappears. Cards get `pg`, the page's address, for their **Read the full page** link, and the map's directory lists every place page, so search engines and readers without JavaScript reach them. Because adding pages changes the site's public pages, run `scripts/build_all.py` and `scripts/check_site.py` after any build that adds one.
- `index.html`: the shell, plus a JavaScript-free list of every continent and subfield ("Browse fields and subfields"), for accessibility and search engines. Its links are `#place=<id>`, so with JavaScript they select and fly.

## A6. The interface

### Rendering

- A custom canvas renderer with no third-party map library. The site has no runtime dependencies, and a map library built around latitude and longitude would fight the custom world.
- Draw in layers: sea, then continent fills and coastlines, then subfield borders, then roads, then markers, then labels. Places fade in over the 0.35 zoom before their `minzoom`, so detail does not pop in.
- Request the tiles covering the viewport (plus one ring around it), cache the most recently used 512, and draw what has arrived. A missing tile shows the scaled-up parent tile until it loads.
- Label sizes and weights follow levels as on a real map:
  - continent names: large serif in the field's colour, fading out between zoom 3 and 4.5
  - subfields: region names, in spaced capitals with no marker, from their `minzoom` to `minzoom + 4`
  - topics: bold, with a marker that shows the topic's `type` by colour and shape, so the type never rests on colour alone: an area is a large rose disc, a method a teal square, an object a small olive disc, a principle or effect a violet diamond. The field is shown by the land the marker stands on. The palette was checked for colour-vision separation in both themes, and the **Layers** menu carries the key (*Topics by type*). Deeper places keep a dot in the field's colour.
  - concepts regular, and anything deeper small and muted
- Labels claim screen space in rank order: a label sits to the right of its dot, or to the left if the right is taken, or is skipped while its dot stays. No label may cover a marker.
- Roads: prerequisite roads solid and related roads dashed, in a quiet grey, wider between larger places. A road with neither end on screen is drawn fainter. A road between two continents is drawn only when one of its ends is selected or it is on a route: foundations feed every field, and drawing all of their roads would cover the map. Roads at the selected place take its field's colour.
- Colours come from site tokens (`--violet`, `--blue`, `--topic-information`, `--warm`, …), so light and dark themes both work.

### Interaction

- Drag to pan; scroll or pinch to zoom around the cursor; double-click to zoom in by one step.
- +/− buttons, a "fit world" button and a scale indicator showing the current level ("Cities", "Streets").
- Keyboard: arrows pan, `+`/`−` zoom, `Home` fits the world, `/` focuses search, `Esc` closes the card.
- **Motion.** The site's style forbids decorative animation. Map motion is functional: a short zoom or pan transition (≤ 300 ms) keeps the reader oriented, and pan momentum makes dragging feel natural. Nothing else animates. Under `prefers-reduced-motion`, every transition is instant.

### Place card

Selecting a place opens a side panel (a bottom sheet on narrow screens) containing:

- the breadcrumb (continent › subfield › topic)
- the name, kind and summary
- **Prerequisites** and **Leads to** lists
- related places and `also_in` places
- **Threads through here**: each thread that has this place as a station, with the line saying how the idea appears here. A thread's name opens the thread (§A6 Threads).
- **Proved the same way**: each argument with this place among its uses, with the step here, the other places it decides, each with its conclusion, and the papers that make the same move
- **On this site** (resources)
- a **Read the full page** link to the place page, if there is one
- **Inside** (its children) and **Sources**, as disclosures
- **Part of the area** (a member's area) and **Topics in this area**, and for an area or a member of one, a button that frames the whole area on the map
- **Directions to here** (a route to it from scratch) and **Directions from here** (it is added to what you know, and the destination field gets focus), for every place but a continent

A stub shows "Not yet described." When a summary contains `\(` or `\[`, the card loads the site's local MathJax bundle and typesets it. Show/hide sections use the site's standard disclosure toggle; every place named in the card is a button that selects and flies to it.

Selecting works by clicking a marker or label on the map (clicking open ground clears the selection), from search, from a card, from the directory, or from the URL. The selected place gets a ring and always keeps its label; a selected continent or subfield gets its territory outlined. Selecting an area, or a topic that belongs to one, draws the area's **district**: the cells of the area and of every topic inside it, nested areas and other fields included, shaded in the area colour, with a dotted link from each topic to its area, and all of them labelled. Districts are drawn on selection only: topics are placed by learning order (§A3), so most areas' topics lie apart, in two to five patches, and permanent districts would read as noise. `build.py` writes them once to `districts.json`, which the map loads on the first selection that needs it; a card names its district by the area's id (`dist`). The map frames the selection in the part of the screen not covered by the panel. Esc closes the card; `/` focuses search.

### Search

- As-you-type matching on name and aliases, ignoring accents and case ("schrodinger" finds "Schrödinger equation"). Results rank exact, then prefix, then word prefix, then substring, then low `minzoom`; at most eight are shown. It follows the ARIA combobox pattern, with ↑/↓, Enter and Esc.
- Each result shows its parent chain.
- Choosing a result flies to the place at `max(minzoom + 1, current zoom)` and opens its card.

### Directions

- The **Directions** button beside the search box opens the directions panel in place of the card (with the selected place as the destination, if there is one). It has a **To** field and a **What you already know** field, which collects any number of places; with none, the route is from scratch. Both fields are search comboboxes.
- The route is the minimal set of places still to learn: the destination and all of its prerequisites, transitively, minus everything you know and everything that needs. It is ordered by a depth-first walk from the destination that visits prerequisites in name order and lists each place after its own prerequisites, so each step comes after everything it needs, and a chain of related steps stays together.
- On the map, the route's roads are drawn in `--blue-strong` and each step is a numbered marker that is labelled at any zoom when there is room; the destination's marker is larger. A road that starts from something you already know is dashed, and that place gets a hollow marker. The map frames the whole route beside the panel.
- The panel lists the numbered steps, each with its subfield, and gives the step count, plus the total effort when efforts other than 1 are on the route. A step's name selects and flies to it, without replacing the panel. Closing the panel (×, or Esc inside it) restores the selected place's card.
- A route can only follow prerequisites that are recorded. While roads are sparse, many routes are a single step; the panel says that the destination "has no prerequisites recorded yet".

### Layers

Layers are overlays that only add markers to existing places. The **Layers** disclosure above the zoom buttons turns them on and off:

- **On this site** (`site`): courses, chapters, tools and games
- **Papers and news** (`papers`): the site's paper summaries and news stories
- **What I have learned** (`progress`): places the reader marked learned with the card's **Mark as learned** button. The list is kept in `localStorage` (`quantum-map-learned`), so it stays in that browser and is never sent anywhere. Directions offer to add these places to what you know.
- Later, when their data is attached to places: open problems, companies, conferences

Each layer draws a count badge, in its own colour (`--blue-strong`, `--warm`, `--topic-information`), above the place, or below it when a name already stands there. Something attached to a place that is not yet shown at the current zoom is counted at its nearest shown ancestor. Zoomed out, the badges sit on subfields and show where the activity is; zoomed in, they sit on the topics themselves. Rolling up never loses or double-counts anything. Clicking a badge selects its place. A card lists the site pages and the papers and news of the place and of everything inside it, each marked with the place it belongs to (the first five, then the rest behind a disclosure).

**Where layer data comes from.** Site pages, papers and news are attached to places in `crosswalk.json` (and site pages also through `resources`). The builder labels them from the content that builds them (`catalogue` in build.py): approved papers in `content/papers/`, published stories in `content/news-articles/`, courses and their `chapters.json`, `content/tools.json` and `content/games.json`. A crosswalk page that the catalogue does not describe takes its label from the built page's `<title>`. The papers' own `topic` field (`computing`, `information`, `foundations`) is too broad to place a paper, so every paper is attached by hand.

**Attaching a page (track L).** Attach a page to the place it is *about*: the most specific place that a reader looking for that page would search for. A paper on entanglement distillation goes on Entanglement distillation, not on the Entanglement subfield. Use two or three places only when the page is genuinely about each, never as a list of everything it mentions. A page about no place on the map stays unattached, and that is a signal for track E, not a reason to stretch. `suggest-links` lists title matches as a starting point; most of its broad matches ("measurement", "qubits", "entanglement") are wrong.

### Threads

The **Layers** menu lists every thread under **Threads**. A thread that is on is drawn as a river along its course in its colour, under the place markers. Each station gets a white marker ringed in the colour of every thread drawn through it, split into arcs where threads meet, and is labelled at any zoom when there is room, as route steps are.

Opening a thread (its name on a place card, or the URL) turns it on, frames its stations, and shows the thread panel in place of the card:
- the name, the number of places, and the idea
- the stations grouped by field, each with its line
- **Where it meets other threads**: its confluences, with the other threads named (each opens that thread)
- **Not yet on the map**: its gaps

Other threads that are on fade back while one is open. Choosing a station shows its card in place of the panel; × or Esc closes the panel and leaves the river drawn.

### URL

`/quantum-map/#@31744,18820,8z&place=surface-code&layers=site,papers&dir=born-rule,tensor-product..surface-code`

`layers=` lists the layers that are on, in the order `site, papers, progress`. `threads=` lists the threads that are drawn, and `thread=` names the open thread panel (`place=` takes precedence).

`dir=` holds what you know (comma-separated) and the destination, either of which may be empty (`dir=..surface-code` is from scratch). It is present while the directions panel is open.

The URL is updated with `history.replaceState` as the view settles, not every frame. A `place=` value that is a former id resolves to the current id.

## A7. Milestones — the foundation build

Each milestone is finished before the daily expansion begins at scale. During milestones M0–M3, daily sessions use track F (§B4) and add places only where a milestone needs test data.

| | Milestone | Done when |
|---|---|---|
| M0 ✓ 2026-12-08 | Data and builder skeleton | `world.json` with continents and frozen coastlines. Seed places imported (§A9) as stubs. `place`, `check`, `report` and `find` work. Unit tests in `tests/` cover placement determinism, spacing, the never-moves check and cycle detection. |
| M1 ✓ 2026-12-08 | Map engine | Tiles generated. The canvas renders sea, continents, territories, markers and labels with collision. Pan and zoom work by mouse, touch and keyboard. Holds 60 fps with a 50,000-place synthetic test world (generated only in tests, never committed as content). |
| M2 ✓ 2026-12-08 | Card, search, URL | The place card, search with fly-to, URL state and the JavaScript-free directory. The page is reachable, and `check_site.py` passes. *Decided 2026-12-08: linked from the homepage (its "Quantum map" links) rather than the site navigation, while places are still undescribed; the old `/map/` is `noindex` from then on.* |
| M3 ✓ 2026-12-09 | Roads and directions | Roads drawn by level, `routes.json`, the directions interface and the route highlight. *Roads between continents are drawn only for the selection or a route (§A6). The first 53 prerequisites run from Hilbert space through measurement and circuits to the surface code, Shor's algorithm and QKD.* |
| M4 ✓ 2026-12-09 | Layers | Site-content layer from `resources` and `crosswalk.json`; papers and news layer; progress layer. *Counts roll up to the nearest shown place. The first crosswalk attaches 320 pages (12 courses, 98 chapters, 4 tools, the game, 22 stories, 183 papers) with 394 links.* |
| M5 ✓ 2026-12-09 | Place pages | `pages/<id>.md` → `places/<id>.html` with the site template and MathJax. **Read more** wired up. *Pages use the editorial article layout and a small markdown subset (§B7); the first page is Quantum teleportation.* |
| M6 ✓ 2026-12-09 | Cutover | `/map/` becomes a redirect to `/quantum-map/`, and the old `map/` sources are removed. Decide whether the site navigation gets a "Map" item (the homepage already links to the new map). *`map/index.html` is now written by `quantum-map/build.py` (`build_redirect`) and forwards topic links; the 24 old ids that the import renamed are `former_ids`. Decided 2026-12-09: no navigation item yet. Add "Map" to the site navigation once all 6 continents and 36 subfields are `described` (track D), and record that in LOG.md. Done the same day: "Map" sits between Research and Tools.* |
| M7 ✓ 2026-12-10 | The onion | Distance from the centre counts prerequisite steps (§A3). Quantum mechanics fills the core; the other fields and advanced quantum mechanics are sectors of the outer rings, sharing borders. `resurvey` redraws the world; topics added later are placed on their ring. *Decided 2026-12-10, after every field's roads were audited: the first re-survey moved every subfield and topic and replaced the coastlines and the sea. 98 % of prerequisite roads point outward (39 % before), and road crossings within fields fell from 1,301 to 709.* |
| M8 ✓ 2026-12-10 | Threads | `threads.json`, its checks, rivers on the map, the card's **Threads through here** and the thread panel (§A4, §A6). *Decided 2026-12-10, after the site owner found the map read as scattered topics: the structure worth seeing lies across topics. The first three threads are Stabilizer structure (26 stations), Entanglement as complexity (23) and Local Hamiltonians (21); all three meet at Topological order. A prototype also tried elevation as classical simulability ("how quantum"); on the onion's geography the ratings scattered instead of forming terrain, so it was not adopted.* |
| M9 ✓ 2026-12-19 | Learning trees | Computing, communication and technology are laid out as learning trees (§A3): each topic one ring outward of its main prerequisite, beside what builds on the same thing; the other fields keep the onion; subfield borders are no longer drawn. *Decided 2026-12-19, after the site owner found topics scattered with no learning to be drawn from nearness (controlled unitaries and controlled-Z stood 5,169 units apart). Five batches of prerequisite edits first wrote each field's learning order into its data; the re-survey raised the learning-neighbour share from about 48 % to 52 % (computing 57 → 66 of 96), at the cost of prerequisite roads pointing outward (95 % → 87 %). A tree for every field was tried and rejected: where topics mostly build straight on quantum mechanics it scored below the onion.* |

## A8. Breadth-first growth policy

The map grows outward one level at a time:

1. **Level gate.** Add places at level `L + 1` under a parent only if that parent is `described` and all its siblings at level `L` exist (as stubs at least). Before adding any concept in a continent, every subfield in that continent must have its topics listed.
2. **`children_complete`.** Set it to `true` once a place's children cover what a standard graduate text or major review treats as its main parts. It may be revisited later; new children can always be added.
3. **Target shape at each stage:**
   - Stage 1: all continents and subfields `described`.
   - Stage 2: all topics at least stubs, and half of them `described`.
   - Stage 3: concepts appear, continent by continent.
   - The `report` frontier always points at the shallowest unfinished level.

## A9. Seeding from the old map

At M0, `map/topics.json` was imported as follows (the old map's sources are gone since M6, and remain in git history up to commit e30a976):

- depth 1 → continent
- depth 2 → subfield
- depth 3 → topic

Review every one before importing: merge duplicates, fix names, and discard any that are not real subdivisions.

Import every place as a **stub with no summary**, because all old descriptions are placeholders. Record the import in `LOG.md`. The old file is not used after M0.

---

# Part B — The daily procedure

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
4. **Write the entries.** Leave out `pos`. Fill in `kind`, `parent`, `aliases` and `sources`. Write a `summary` (§B6) for as many as you can do well. The rest stay stubs: an honest stub is better than a weak summary.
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
| **L — Link** | Start from the report's count of site pages on no place and from `suggest-links`; extend `crosswalk.json` for papers, news, courses, chapters, tools and games added since the last run, following "Attaching a page" (§A6 Layers). | all new content |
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
- Commit generated files (tiles, `index.html`, place pages, `search.json`).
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
