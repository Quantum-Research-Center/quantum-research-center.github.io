# Quantum map log

One entry per session, newest last (content/quantummap-daily.md §B9).

## 2026-12-08 — Milestone M0; seed import
- Built `quantum-map/build.py` (`place`, `check`, `report`, `find`, `preview`, `add-continent`; the site build step validates only) and `tests/test_quantum_map.py`.
- Six continents with frozen coastlines; land covers 28 % of the world, leaving sea for future fields. Quantum computing got the largest coast (radius 9,600) because it holds the most subfields and grows fastest.
- Imported the old `/map/` taxonomy as stubs with no summaries (its descriptions were all placeholders): 6 continents, 36 subfields, 332 topics.
- Review decisions on import:
  - Open quantum systems moved from Quantum technology to Quantum mechanics.
  - Quantum thermodynamics moved from Quantum technology to Quantum information.
  - Quantum error mitigation became its own subfield of Quantum computing, holding zero-noise extrapolation and probabilistic error cancellation; it was a sibling of those topics under Fault tolerance.
  - Renamed subfields: "Error correction" to "Quantum error correction"; "Complexity theory" to "Quantum complexity theory"; "Characterization" to "Characterization and benchmarking". Renamed the topic "Surface codes" to "Surface code".
  - Dropped duplicates, keeping each as an alias instead: Quantum supremacy (now an alias of Quantum advantage), Rydberg atoms (alias of Neutral-atom qubits), and Quantum error-correcting codes (alias of Quantum error correction). Dropped "Entanglement as a resource", which duplicated Entanglement and Resource theories.
  - Added common abbreviations as aliases (QKD, VQE, QAOA, LOCC, …).
- Placement: no subfield needed a raise; Superposition appears from z5 because Quantum states is full at z4.
- Report after: 374 places, all stubs; frontier = the six continents (their subfield lists need review); 0 crowded labels; 10 territories over 90 % full; 110 places named in the titles or headings of site pages that are not yet linked.
- Problems: none. / Relocations: none.
- Next: start M1 (map engine). In parallel, run track D on the continents and subfields, and review each continent's subfield list so `children_complete` can be set.

## 2026-12-08 — Milestone M1 (map engine); track F
- The site build step now writes `quantum-map/tiles/` (435 tiles, zoom 0–5) and `quantum-map/index.html`. The page is `noindex` until M2 links it from the navigation.
- New `quantum-map/map.js`: a canvas renderer with tile loading (LRU cache of 512, a loaded ancestor shown meanwhile), fade-in by zoom, and label collision in which markers are obstacles. Input: drag with momentum, wheel and pinch zoom around the cursor, double-click, +/−/Whole map buttons, and arrow/+/−/Home keys. Reduced motion turns off every transition.
- Design decisions: only subfields get drawn borders (borders around every topic looked like a Voronoi diagram, not a map); subfields are drawn as region names in spaced capitals, with no dot.
- New `tests/js/quantum_map_browser.js`, a headless Chrome harness (screenshots, input checks, benchmark), and 7 more tests (tiles, page, rendering, input in normal and reduced motion).
- Performance on a 52,938-place synthetic world, zooming from the whole world to z9.5: draw 0.4 ms median and 2.5 ms p95; with the CPU slowed 4×, 1.4 ms median, 4.2 ms p95 and 6.2 ms max. The 60 fps budget is 16.7 ms.
- Problems: none. / Relocations: none.
- Next: M2 (place card, search with fly-to, URL state, JavaScript-free directory, navigation link). Track D can run alongside.

## 2026-12-08 — Milestone M2 (card, search, URL); track F
- The build now also writes `search.json` and `cards/<continent>.json`, and the page has a "Browse fields and subfields" directory that works without JavaScript.
- Place card in a left panel (a bottom sheet on phones): breadcrumb, kind and aliases, summary or "Not yet described.", Prerequisites, Leads to, Related, Also in, Inside, On this site, Sources. Summaries with math load MathJax when needed.
- Selecting: click on the map, search, card links, directory links or the URL. The selection gets a ring and keeps its label; a continent or subfield gets its territory outlined.
- Search ignores accents and matches aliases, as an ARIA combobox. The URL is `#@x,y,zz&place=id`, updated as the view settles; former ids resolve.
- Going public, decided by the user: the homepage's "Topic maps" links now point to the new map ("Quantum map"); the site navigation is unchanged. The page is no longer `noindex`, and the old `/map/` is `noindex` until M6 removes it.
- 6 more tests (index and cards, directory, search, address bar and directory links, click to select and Esc).
- Performance, 52,938 places with the CPU slowed 4×: 1.4 ms median and 4.5 ms p95 (4.2 ms at M1). The synthetic search index is 6 MB; split it by continent once the real one passes 2 MB.
- Problems: none. / Relocations: none.
- Next: M3 (roads and directions). Before many people visit the page, track D on the six continents and 36 subfields matters more than new features.

## 2026-12-09 — Milestone M3 (roads and directions); tracks F and R
- The build now writes roads into the tiles (prerequisite roads solid, related roads dashed, appearing once both ends show) and `routes.json`, the prerequisite graph that directions search. New optional field `effort` (default 1).
- New checks: roads may not name a place's own ancestors or descendants, the same place twice, or one place as both prerequisite and related. `report` now lists prerequisites already implied by another one.
- Design decision: a road between two continents is drawn only when one end is selected or it is on a route. Prerequisites from Quantum mechanics feed every field, and drawing all of them netted the sea. A road with neither end on screen is drawn fainter.
- Directions: a Directions button and card actions ("Directions to here", "Directions from here") open a panel with To and What you already know. The route is every missing prerequisite, ordered so each step follows what it needs, drawn on the map with numbered steps and listed in the panel. The URL carries `dir=known,known..destination`.
- Track R (test data for M3): 53 prerequisites and 5 related roads, from Hilbert space through measurement, qubits and circuits to the surface code, the threshold theorem, Shor's and Grover's algorithms, teleportation, entanglement entropy and QKD. `report` caught one implied prerequisite (phase estimation → eigenvalues, already needed via the QFT), which was removed. From scratch, the surface code is 26 steps.
- 6 more tests (road checks, implied prerequisites, roads in tiles, `routes.json`, directions in the browser).
- Performance, 52,938 places and about 50,000 roads with the CPU slowed 4×: 1.5 ms median, 4.0 ms p95, 5.8 ms max.
- Problems: none. / Relocations: none.
- Next: track D (summaries) on the six continents and 36 subfields, then track R across the rest of each continent, before M4 (layers).

## 2026-12-09 — Milestone M4 (layers); tracks F and L
- Three layers: On this site, Papers and news, and What I have learned. A Layers disclosure above the zoom buttons turns them on; the URL carries `layers=`. Each layer draws count badges that roll up to the nearest place shown at the current zoom. Cards now list the site pages and the papers and news of a place and everything inside it.
- Progress: a **Mark as learned** button on each card, saved in `localStorage` only. Directions offer to add learned places to what you know.
- The builder now writes `layers.json` and puts site pages (`res`) and papers and news (`pap`) in the cards, labelled from the content that builds them (the catalogue). New `suggest-links` command; `report` counts site pages that are on no place.
- Track L (test data for M4): the first `crosswalk.json`, with 320 pages and 394 links: 12 courses, 98 chapters, 4 tools, the game, 22 news stories and 183 of the 300 papers. Each page is attached only to the places it is about. `suggest-links` proposed 244 title matches; most broad ones (measurement, qubits, entanglement, dynamics) were rejected in favour of the specific place, or no place.
- Design decisions: the Layers control is a plain disclosure, as the site's disclosure standard asks; M3's pill-shaped buttons and chips now have 6 px corners, under the 8 px limit.
- 4 more tests (layer counts and card lists, suggestions and page keys, the catalogue, rolling up and learned places in the browser).
- Performance, 52,938 places, about 50,000 roads and 11,000 layer pages, with the CPU slowed 4× and both layers on: 2.2 ms median, 4.7 ms p95, 6.7 ms max. Badges are bucketed in a grid per zoom step; without that, p95 was 8.8 ms.
- Problems: none. / Relocations: none.
- Next: track D on the six continents and 36 subfields; track L for the 117 papers not yet attached, many of which need places that do not exist yet (track E). Then M5 (place pages).

## 2026-12-09 — Milestone M5 (place pages); tracks F and P
- The build now writes `quantum-map/places/<id>.html` for each place with `page: true`, in the editorial article layout: breadcrumb, kind, title, the summary as standfirst, map and directions links, the hand-written body, then Before this, Where it leads, Related, On this site, Papers and news, and Sources. MathJax loads only when needed.
- Bodies are written in a small markdown (§B7) with `[[place-id]]` links; `check` reports anything outside the subset, links to places or site pages that do not exist, and pages on places without a summary and sources.
- Cards link to the page ("Read the full page on …"); the map's directory lists every place page, so each is reachable without JavaScript; the page is in the site map.
- `report` now ranks track P candidates by how many places need them on routes plus twice their site pages. The top ten are the foundations at the start of every route (Hilbert space, inner product, linear operators, …), all still stubs.
- Track P (test data for M5): the first page, Quantum teleportation, with a summary and three sources; the Bell-basis identity, the corrections and the worked example were checked numerically. Status `paged`.
- The browser harness gained `--url` for full-height screenshots of any site page.
- 5 more tests (the markdown subset and what it rejects, the summary-and-sources rule, building and linking pages, the page in the browser with its math and the card link).
- Problems: none. / Relocations: none.
- Next: track D on the continents and subfields, then track P down the report's list, starting with Hilbert space. M6 (cutover from the old `/map/`) is the last milestone.

## 2026-12-09 — Milestone M6 (cutover); track F
- The old mind-map is retired. `map/build.py`, `map.js`, `map.css`, `template.html.in` and `README.md` are removed; `map/index.html` is now written by `quantum-map/build.py` and forwards to the quantum map, turning `/map/#topic-id` into `#place=topic-id`. It is `noindex`, with a refresh fallback for browsers without JavaScript.
- Of the old map's 379 topic ids, 354 are place ids already. The 24 that the import renamed or merged are now `former_ids` (for example `shor-s-algorithm` on Shor's algorithm, `quantum-supremacy` on Quantum advantage, `rydberg-atoms` on Neutral-atom qubits), so old links land on the same topic. The old root, `quantum-world`, opens the whole map.
- Decided by the user: no "Map" item in the site navigation yet. Add it once the 6 continents and 36 subfields are described (track D).
- Tests: the redirect forwards renamed, unchanged and root ids in the browser; the build-order test now names `quantum-map/build.py`.
- With M6, the foundation milestones M0–M6 are complete. From here, sessions follow the daily procedure (§B1–B11).
- Problems: none. / Relocations: none.
- Next: track D on the six continents and 36 subfields (which also unlocks the navigation item), then tracks R, L and P from the report.

## 2026-12-09 — Track D: the six continents and 36 subfields
- Described all 42: every continent and subfield now has a summary (what it is, then why it matters, in terms of the places inside it) and one to three sources, chosen from standard textbooks (Sakurai and Napolitano, Griffiths and Schroeter, Nielsen and Chuang, Wilde, Peskin and Schroeder, Altland and Simons) and reviews (Reviews of Modern Physics and Nature reviews for the newer fields). The continents' import-era one-liners were replaced.
- With track D done on the top two levels, "Map" joins the site navigation between Research and Tools, as decided at M6. The phone header's gap formula is now sized for seven links (with an 11 px font below 350 px), and reader pages beside the sidebar use tighter gaps between 801 and 1000 px; measured with no overflow from 320 px up on every header type.
- Site fixes found on the way: the website map still labelled the retired `map` section, and its stale section page `website-map/sections/map.html` survived every build. The build now removes generated section pages for sections that no longer exist (with a test), and the website map labels `quantum-map`.
- Report after: 374 places (42 described, 1 paged, 331 stubs); frontier = every continent's subfields (none judged complete).
- Problems: none. / Relocations: none.
- Next: track R across each continent (the subfields have no roads yet); track D on the topics most often on routes (Hilbert space, inner product, linear operators), then track P down the report's list.

## 2026-12-09 — Quantum mechanics (whole continent); track R
- Roads: +99 prerequisites, −1, +16 related, across all eight subfields; every place but Hilbert space (the start of every route) now has prerequisites. Canonical systems, approximation methods and open quantum systems had none before.
- The one removal: the Hamiltonian now needs Observables, not Hermitian operators directly (it is the energy observable, and Observables already needs Hermitian operators via the spectral theorem).
- Links outward where the prerequisite lives in another field: quantum instruments and the Lindblad equation need completely positive maps, the EPR paradox needs bipartite entanglement, dynamical decoupling needs Pauli gates. Related roads to qubits, thermal states, amplitude damping and the dephasing channel.
- `report`: no implied prerequisites. Routes from scratch read in teaching order: the hydrogen atom in 17 steps, Fermi's golden rule in 18, the Pauli exclusion principle in 16, quantum trajectories in 30.
- Noticed: the continent at topic zoom now draws about 150 roads, because placement scatters a subfield's places without regard to their roads, so many cross the continent. Selected places read clearly; the unselected overview is busy. Also, routes to Bell inequalities and decoherence pass through Qubits, because Bipartite entanglement lists Qubits as a prerequisite; entanglement is not specific to qubits, which is for track R on Quantum information.
- Report after: 374 places (42 described, 1 paged); Quantum mechanics 134 prerequisite roads.
- Problems: none. / Relocations: none.
- Next: track R on Quantum information (starting with the Bipartite entanglement → Qubits road), then the other continents; consider a track F change that fades roads not touching the selection or the view's subfield at topic zoom.

## 2026-12-09 — Quantum information (whole continent); track R
- Roads: +103 prerequisites, −4, +10 related, across all seven subfields; every place now has prerequisites. Channels, resource theories, thermodynamics and characterization had none before.
- Removed as not prerequisites: Bipartite entanglement → Qubits (entanglement is defined for any composite system; it now needs Tensor product and Superposition), and Bell states → Hadamard gate and Controlled-NOT gate (the circuit prepares the states but is not needed to understand them; Bell states now need Bipartite entanglement and Qubits). Entanglement entropy now needs Schmidt decomposition, which itself needs Bipartite entanglement, instead of Bipartite entanglement directly.
- `report` caught one implied prerequisite (randomized benchmarking → quantum circuits, already needed via the depolarizing channel and Pauli gates), removed.
- Routes from scratch: Bell inequalities 16 steps (was 18, no longer through Qubits), entanglement entropy 18, quantum channel capacity 24, bound entanglement 25, fluctuation theorems 22, device-independent certification 22. Magic states is only 3, because T gate and Stabilizer simulation have no roads yet.
- Report after: 374 places (42 described, 1 paged); Quantum information 114 prerequisite roads.
- Problems: none. / Relocations: none.
- Next: track R on Quantum computing (gates, models and complexity first, which also completes the Magic states route); the road-fading track F change remains open.

## 2026-12-09 — Quantum computing (whole continent); track R
- Roads: +96 prerequisites, −1, +7 related, −1 related, across all nine subfields; every place now has prerequisites. Hybrid algorithms, programming and compilation, error mitigation and complexity theory had none before.
- Changed: the threshold theorem now needs Fault-tolerant gates (which need Logical qubits) instead of Logical qubits directly, since the theorem is about fault-tolerant gadgets, not only encoding. Lattice surgery is now a prerequisite road from the Surface code, so their related road was removed.
- Links outward: topological quantum computing needs Anyons, cat codes need Coherent states, bosonic codes the Quantum harmonic oscillator, the variational quantum eigensolver the Variational principle, tensor-network simulation the Schmidt decomposition, magic-state distillation Magic states. Magic states (Quantum information) now has a full route through stabilizer simulation and the T gate.
- `report`: no implied prerequisites. Routes from scratch: Shor's algorithm 24 steps, threshold theorem 27, VQE 26, quantum advantage 28, cat codes 29, resource estimation 42 (it draws on gates, compilation, distillation and the surface code).
- Report after: 374 places (42 described, 1 paged); Quantum computing 124 prerequisite roads.
- Problems: none. / Relocations: none.
- Next: track R on Quantum technology or Quantum matter and fields (Coherent states and Anyons are now on Quantum computing routes but have no prerequisites yet, so those routes stop short); then Quantum communication. The road-fading track F change remains open.

## 2026-12-09 — Quantum matter and fields (whole continent); track R
- Roads: +77 prerequisites, +15 related, across all five subfields; every topic in the continent now has prerequisites (it had no roads before). No expansion batch this session.
- Links outward where the prerequisite lives on another continent: Fock space needs Identical particles; creation and annihilation operators and quantum fields need the Quantum harmonic oscillator; Fermi gases and band theory need the Pauli exclusion principle; the quantum Hall effect and topological insulators need the Berry phase; topological order and the black-hole information problem need Entanglement entropy; eigenstate thermalization needs Thermalization; Hartree–Fock and density functional theory need the Variational principle; the Born–Oppenheimer approximation needs the Adiabatic theorem.
- Related roads across continents: Topological order ↔ Toric code, Majorana zero modes ↔ Topological qubits, Variational quantum eigensolver ↔ Electronic structure.
- `report` caught one implied prerequisite (eigenstate thermalization → Hamiltonian, already needed via Thermalization), removed.
- Routes from scratch: Anyons 36 steps (through band theory, the Berry phase, the quantum Hall effect and entanglement entropy), so the Topological quantum computing route, which stopped at Anyons, now runs 48 steps; BCS theory 33, Majorana zero modes 35, AdS/CFT 29, Standard Model 32, coupled cluster 35, many-body localization 29, Casimir effect 22.
- Noticed: at topic zoom the continent draws about 76 roads, again busy in the unselected view; one label near Fock space is hidden by collision (track C).
- Report after: 374 places (42 described, 1 paged); 56 topics without roads, all in Quantum technology and Quantum communication.
- Problems: none. / Relocations: none.
- Next: track R on Quantum technology (Coherent states is on the cat-code route and still has no prerequisites), then Quantum communication; the road-fading track F change remains open; track L is due (123 papers and 13 news items unattached).

## 2026-12-10 — Quantum technology and Quantum communication (whole continents); track R
- Roads: +100 prerequisites across Quantum technology (36 topics) and Quantum communication (22 topics; QKD, BB84 and E91 already had roads), +12 related, −1 related. Every topic on the map except Hilbert space now has prerequisites.
- Links inward: photons need the Quantum harmonic oscillator; superconducting qubits the Josephson effect; quantum dots Band theory; topological qubits Majorana zero modes (so their related road was removed); the Heisenberg limit GHZ states; device-independent QKD Device-independent certification; quantum repeaters Entanglement swapping and Entanglement distillation; blind quantum computing Measurement-based computation.
- `report` caught four implied prerequisites (distributed quantum computing → quantum circuits, quantum internet → quantum teleportation, semiconductor spin qubits → spin, sideband cooling → quantum harmonic oscillator), removed.
- Routes from scratch: coherent states 19 steps (cat codes 31), superconducting qubits 34, circuit QED 44, atomic clocks 27, Heisenberg limit 32, topological qubits 38, device-independent QKD 30, satellite quantum communication 26, quantum repeaters 45, quantum internet 47.
- Layout study (not applied): with every field audited, a prototype "onion" layout places each topic at a distance from the centre equal to its prerequisite steps from Hilbert space: Quantum mechanics fills the core (steps 1–3), and the outer rings are sectors for advanced quantum mechanics and the other five fields, sharing borders. Prerequisite roads pointing outward 97 % (39 % now), road crossings 730 (1,301 now). Applying it needs a decision recorded here, because it moves every subfield and topic and replaces the coastlines and the sea rule (§A1, Continents).
- Report after: 374 places (42 described, 1 paged).
- Problems: none. / Relocations: none.
- Next: decide on the onion layout (M7); track L is due (123 papers and 13 news items unattached); the road-fading track F change remains open.

## 2026-12-10 — The onion (M7); track F
- Re-surveyed the map on 2026-12-10: distance from the centre now counts prerequisite steps from Hilbert space (decided with the site owner after every field's roads were audited). Quantum mechanics fills the core (steps 1–3, the steps that hold nothing else) and continues outward as its own sector; information, computing, technology, communication, and matter and fields follow round the ring, ordered so neighbours share the most roads. Fields share borders; the sea between them is gone. Every subfield and topic moved, and every coastline was redrawn; place ids are unchanged.
- Step 1,894.7 units; Quantum computing's sector centred at −60° (north-east), as before. Sectors are as wide as each field's share of topics outside the core; crowding is left to zoom.
- Before → after: prerequisite roads pointing outward 39 % → 98 %; road crossings within fields 1,301 → 709; topics sit 0.3 steps from their ring on average; the correlation between map distance and prerequisite steps apart rose from 0.35 to 0.51.
- Builder: `resurvey` command, `layout.json`, the onion score for topics placed from now on (their ring, their links, facing what builds on them), `report` shows how far topics have drifted from their rings, and `check` accepts the moves only while a logged re-survey is uncommitted. Five tests cover the survey, determinism, shared borders, later placement and the waiver.
- Problems: none. / Relocations: all, by this re-survey.
- Next: watch the ring gap in `report` (re-survey about once a year, or past 1 step); track L is due (123 papers and 13 news items unattached); the road-fading track F change remains open.

## 2026-12-10 — Threads (M8); track F
- Why: the site owner found the map read as scattered topics, with nothing that is visible only when the field is seen as a whole. Decided to record the deep ideas that run across fields as threads and draw them as rivers (§A4 Threads, §A6 Threads).
- Data: `threads.json` with three threads, each station a checkable line on how the idea appears there: Stabilizer structure (26 stations, 4 fields), Entanglement as complexity (23, 3 fields), Local Hamiltonians (21, 5 fields).
- Confluences: Topological order carries all three. Two threads meet at the toric code, measurement-based computation, stabilizer simulation, the Hubbard model, electronic structure, the variational quantum eigensolver, quantum phase transitions and eigenstate thermalization.
- Gaps the threads expose (track E candidates, the central concept of several threads among them): Clifford group, graph states, Eastin–Knill theorem, Wigner negativity; area law, matrix product states, Ryu–Takayanagi formula, Page curve; Lieb–Robinson bounds, quantum PCP conjecture, spectral gap, Feynman–Kitaev clock.
- Tried and not adopted: elevation as classical simulability (37 topics rated sea, shore, high or peak from simulability theorems). On the onion's geography the ratings scattered rather than forming terrain.
- Builder and interface: thread checks in `check`, `threads.json` output with each river's course (shortest tree through its stations), Threads in the Layers menu, rivers and ringed stations, **Threads through here** on cards, the thread panel, `threads=` and `thread=` in the URL. Track T added to §B4. Six tests.
- Problems: none. / Relocations: none.
- Next: track E for the twelve gaps (each then becomes a station); track T for the next threads: Fourier transform and hidden structure, monogamy, randomness and unitary designs, noise as channels, error correction as geometry.

## 2026-12-10 — The threads' gaps (12 topics across four subfield groups); tracks E and T
- Added the twelve concepts the threads exposed, all as `described` topics with summaries and sources: Clifford group (Quantum gates), Eastin–Knill theorem (Fault tolerance), Feynman–Kitaev clock and Quantum PCP conjecture (Quantum complexity theory), Graph states (Entanglement), Wigner negativity (Resource theories), Spectral gap, Area law, Matrix product states and Lieb–Robinson bounds (Many-body physics), Ryu–Takayanagi formula and Page curve (Quantum gravity).
- Roads: each new topic has prerequisites; existing places now need them where they do: stabilizer simulation needs the Clifford group (in place of the phase gate, which it implies), measurement-based computation needs graph states (in place of multipartite entanglement and the controlled-Z gate), tensor-network simulation needs matrix product states (in place of the Schmidt decomposition), quantum phase transitions need the spectral gap. `report` caught three implied prerequisites in the new entries, removed.
- Threads: every gap became a station with its line; the area law also joined Local Hamiltonians (Hastings' proof runs on Lieb–Robinson bounds and the gap). Stations 30, 27 and 26; no gaps remain. New confluence: Area law (entanglement + local Hamiltonians), making ten in all.
- Checked by eye at zooms 3–5: the new labels show; Wigner negativity sits far out in Quantum information because its chain runs through magic states. The two crowded labels (quantum query complexity, quantum teleportation) predate this session.
- Report after: 386 places (54 described, 1 paged).
- Problems: none. / Relocations: none.
- Next: track T for the next threads (Fourier transform and hidden structure, monogamy, randomness and unitary designs, noise as channels, error correction as geometry); track L is due (123 papers and 13 news items unattached).

## 2026-12-10 — Five more threads; track T
- Threads added, each station a checkable line with its source: Fourier structure (17 stations, 4 fields), Monogamy of correlations (17, 5), Randomness and typicality (13, 3), Noise as channels (21, 5), Error correction as geometry (17, 2). Eight threads in all; colours 7 and 8 added to the palette (indigo, brown) so each keeps its own.
- Confluences: 10 → 37. The Page curve now carries four threads (entanglement, monogamy, typicality, error correction as geometry), as many as Topological order: the black-hole information problem is where entanglement, its limits, randomness and coding meet. Three meet at the toric code, the Ryu–Takayanagi formula, eigenstate thermalization and the black-hole information problem. New two-way meetings include phase estimation and Hamiltonian simulation (Fourier + local Hamiltonians), GKP codes (Fourier + geometry), decoherence (monogamy + channels), the Clifford group, randomized benchmarking and classical shadows (stabilizer + typicality), the quantum PCP conjecture (local Hamiltonians + monogamy).
- Gaps exposed (track E candidates): Hidden subgroup problem; Quantum de Finetti theorem, Firewall paradox; Unitary designs, Scrambling; Diamond norm; Holographic codes, Self-correcting quantum memory.
- Checked by eye: all eight rivers together at the whole-map zoom, and the Error correction as geometry panel.
- Problems: none. / Relocations: none.
- Next: track E for the eight gaps (each then becomes a station); track L is due (123 papers and 13 news items unattached).

## 2026-12-10 — The five threads' gaps (8 topics); tracks E and T
- Added the eight concepts the new threads exposed, all `described` with summaries and sources: Hidden subgroup problem (Quantum algorithms), Quantum de Finetti theorem (Entanglement), Firewall paradox and Holographic codes (Quantum gravity), Unitary designs (Characterization and benchmarking), Scrambling (Many-body physics), Diamond norm (Quantum channels), Self-correcting quantum memory (Quantum error correction).
- Roads: each new topic has prerequisites; randomized benchmarking and classical shadows now also need unitary designs. `report` found no implied prerequisites.
- Threads: every gap became a station, and Scrambling also joined Local Hamiltonians (Lieb–Robinson bounds limit how fast local dynamics scrambles). No thread has gaps left. New confluence: Scrambling (local Hamiltonians + typicality).
- Checked by eye: the Scrambling and Hidden subgroup problem cards, and the Randomness and typicality thread panel; a stray backslash in one summary was fixed.
- Report after: 394 places (62 described, 1 paged).
- Problems: none. / Relocations: none.
- Next: track L is due (123 papers and 13 news items unattached); track T for further threads.

## 2026-12-10 — Five more threads (13 in all); track T
- Threads added: Geometric phase and adiabatic paths (15 stations, 4 fields), Exchange statistics (17, 4), Information is physical (15, 4), Information and disturbance (16, 5), Nonclassicality as a resource (14, 4). The palette grows to 13 colours (pink, green, slate, black, lime); each new thread's colour differs clearly from those of the threads it meets, now a rule in §A4.
- Confluences: 38 → 62. Four threads now meet at Quantum advantage (entanglement, typicality, statistics, nonclassicality), Measurement-based computation (stabilizer, entanglement, information and disturbance, nonclassicality) and Anyons (stabilizer, error correction as geometry, geometric phase, statistics), joining Topological order and the Page curve. Three meet at topological quantum computing, the quantum Hall effect, quantum phase transitions, quantum error correction and decoherence.
- Gaps exposed (track E candidates): Aharonov–Bohm effect, Holonomic quantum computation; Jordan–Wigner transformation; Maxwell's demon, Algorithmic cooling; Quantum Zeno effect, Quantum non-demolition measurement; Nonlocal games.
- Checked by eye: the five rivers together in light and dark themes, and the Nonclassicality panel.
- Problems: none. / Relocations: none.
- Next: track E for the eight gaps; track L is due (123 papers and 13 news items unattached).

## 2026-12-10 — The latest threads' gaps (8 topics); tracks E and T
- Added the eight concepts the last five threads exposed, all `described` with summaries and sources: Aharonov–Bohm effect (Dynamics), Holonomic quantum computation (Computational models), Jordan–Wigner transformation (Many-body physics), Maxwell's demon and Algorithmic cooling (Quantum thermodynamics), Quantum Zeno effect and Quantum non-demolition measurement (Measurement), Nonlocal games (Quantum complexity theory).
- Roads: each new topic has prerequisites; no existing place needed a new one. `report` found no implied prerequisites.
- Threads: every gap became a station; all thirteen threads are now without gaps.
- Checked by eye: the Jordan–Wigner transformation and Nonlocal games cards.
- Report after: 402 places (70 described, 1 paged).
- Problems: none. / Relocations: none.
- Next: track L is due (123 papers and 13 news items unattached; `suggest-links` has 151 title matches to review).

## 2026-12-10 — Five more threads (18 in all); track T
- Threads added: Symmetry and conservation (15 stations, 5 fields), Interference of amplitudes (15, 4), The harmonic oscillator (16, 4), The variational principle (15, 4), Separation of scales (17, 4).
- Colours: with 18 threads the 13-colour palette cannot give each its own, so the rule changed: threads that meet must differ (`check` names the clash), threads that never meet may share. The new threads' colours were chosen to be as far as possible (CIE ΔE, light and dark palettes) from those of the threads they meet; each is at least ΔE 43 away. The closest existing meeting pair is Fourier structure and Stabilizer structure (red and orange, ΔE 25). One test added.
- Confluences: 62 → 84. Four threads now also meet at Quantum phase transitions (entanglement, local Hamiltonians, geometric phase, symmetry) and Decoherence (monogamy, channels, information and disturbance, interference). New three-way meetings: Eastin–Knill theorem, the Hubbard model, Hartree–Fock, the variational quantum eigensolver, barren plateaus, the adiabatic theorem and QAOA.
- Gaps exposed (track E candidates): Noether's theorem, Spontaneous symmetry breaking; Double-slit experiment; Jaynes–Cummings model, Phonons; Neural-network quantum states; Effective field theory, Schrieffer–Wolff transformation.
- Checked by eye: the five rivers together and the Separation of scales panel.
- Problems: none. / Relocations: none.
- Next: track E for the eight gaps; track L is due (123 papers and 13 news items unattached).

## 2026-12-10 — The latest threads' gaps (8 topics); tracks E and T
- Added the eight concepts the last five threads exposed, all `described` with summaries and sources: Noether's theorem (Dynamics), Spontaneous symmetry breaking and Neural-network quantum states (Many-body physics), Double-slit experiment (Quantum states), Jaynes–Cummings model (Quantum optics), Phonons (Condensed matter), Effective field theory (Quantum field theory), Schrieffer–Wolff transformation (Approximation methods).
- Roads: each new topic has prerequisites; cavity QED now needs the Jaynes–Cummings model (in place of Fock states and the interaction picture, which it implies), and Cooper pairs now need phonons. `report` caught one implied prerequisite in the new entries (double-slit: superposition), removed.
- Threads: every gap became a station; all eighteen threads are without gaps.
- Checked by eye: the Jaynes–Cummings model and Spontaneous symmetry breaking cards.
- Report after: 410 places (78 described, 1 paged).
- Problems: none. / Relocations: none.
- Next: track L is due (123 papers and 13 news items unattached; `suggest-links` has title matches to review).

## 2026-12-10 — Five more threads (23 in all); track T
- Threads added: How the classical world emerges (16 stations, 3 fields), Locality and light cones (15, 5), Resource theories (15, 2), Limits of precision (15, 4), Trust and verification (12, 3).
- Colours: chosen by ΔE as before; each new thread is at least ΔE 36 from the threads it meets. Threads that never meet now share colours (classicality and resources brown, locality and verification green), so drawing such a pair together is ambiguous; the Layers list and the thread panel still name them.
- Confluences: 84 → 113. Five threads now meet at Quantum advantage (entanglement, typicality, statistics, nonclassicality, verification) and Decoherence (monogamy, channels, information and disturbance, interference, classicality). Four meet at the toric code (adding locality) and quantum error correction (adding precision), joining topological order, quantum phase transitions, the Page curve, measurement-based computation and anyons.
- Gaps exposed (track E candidates): Quantum Darwinism, Leggett–Garg inequalities; Indefinite causal order; Majorization, Catalysis; Quantum illumination; Proofs of quantumness.
- Checked by eye: the five rivers together and the Locality panel.
- Problems: none. / Relocations: none.
- Next: track E for the seven gaps; track L is due (123 papers and 13 news items unattached).

## 2026-12-10 — Seven missing concepts; track E
- Added as described topics: Quantum Darwinism and Leggett–Garg inequalities (foundations), Indefinite causal order (foundations), Majorization and Catalysis (under Resource theories), Quantum illumination (under Quantum sensing), Proofs of quantumness (quantum complexity theory). Each has a summary, prerequisites, related places and sources.
- Roads: each new topic has prerequisites; `report` caught one implied prerequisite (indefinite causal order: superposition, implied by Kraus operators), removed.
- Threads: every gap became a station; all twenty-three threads are without gaps.
- Checked by eye: the Majorization card (math and thread panel).
- Report after: 417 places.
- Problems: none. / Relocations: none.
- Next: track L is due (papers and news unattached; `suggest-links` has title matches to review).

## 2026-12-10 — A new subfield: Interpretations (with quantum consciousness); tracks C and E
- Split Foundations and interpretations (renamed Foundations; id kept, old name kept as an alias). The new subfield Interpretations is sited at [15900, 47800], the spot nearest the old interpretations that keeps subfield spacing and takes no ground from under any other place.
- Relocated `copenhagen-interpretation` from [16968, 40838]: moved into the new Interpretations subfield.
- Relocated `many-worlds-interpretation` from [16731, 41585]: moved into the new Interpretations subfield.
- Relocated `bohmian-mechanics` from [17158, 42433]: moved into the new Interpretations subfield.
- Relocated `objective-collapse` from [18394, 42083]: moved into the new Interpretations subfield.
- Relocated `quantum-bayesianism` from [17231, 43219]: moved into the new Interpretations subfield.
- The five moved topics are now described. New described topics: Relational quantum mechanics, Consistent histories, PBR theorem, Superdeterminism, Wigner's friend, Consciousness causes collapse (von Neumann–Wigner), Quantum mind (alias Quantum consciousness), Orchestrated objective reduction. The consciousness entries state the decoherence objection and the absence of experimental support.
- Crosswalk: the Interpretations course and the Consciousness course now attach to the new places (index pages, chapters 4, 8, 9, 10 of Interpretations; chapters 6 and 8 and the index of Consciousness).
- Checked by eye: the Interpretations territory and the Quantum mind card.
- Report after: 426 places; 37 subfields.
- Problems: none.

## 2026-12-10 — Five more threads (28 in all); track T
- Threads added: Dualities (16 stations, 4 fields), The energy gap (16, 5), Measurement as an engine (15, 4), Dissipation as a tool (13, 5), Quantum interfaces (14, 2).
- Colours: chosen by ΔE; each new thread is at least ΔE 31 from the threads it meets (dualities–statistics and gap–entanglement are the closest new pairs). As before, threads that never meet share colours.
- Confluences: 113 → 137. Measurement-based computation now carries six threads (stabilizer, entanglement, information and disturbance, nonclassicality, dualities, measurement as an engine), the most of any place; the toric code, topological order and quantum phase transitions now carry five.
- Gaps exposed (track E candidates): Bosonization, Purification; Landau–Zener transitions; Measurement-induced phase transitions, Linear optical quantum computing; Optical pumping, Autonomous quantum error correction; Electromagnetically induced transparency.
- Checked by eye: the five rivers together and the energy-gap panel.
- Problems: none. / Relocations: none.
- Test fix: the shared-colour test borrowed a colour from a thread that the first thread does not meet, without checking that no thread it does meet already used it; it now picks a free colour.

## 2026-12-10 — The latest threads' eight missing concepts; track E
- Added as described topics: Bosonization and Measurement-induced phase transitions (many-body physics), Purification (entanglement), Landau–Zener transitions (dynamics), Linear optical quantum computing (computational models), Optical pumping (quantum control), Autonomous quantum error correction (quantum error correction), Electromagnetically induced transparency (quantum optics). Each has a summary, prerequisites, related places and sources.
- Roads: `report` found no implied prerequisites.
- Threads: every gap became a station; all twenty-eight threads are without gaps.
- Checked by eye: the Purification and Landau–Zener cards (math and thread panel).
- Report after: 434 places.
- Problems: none. / Relocations: none.
- Next: track L is due (papers and news unattached; `suggest-links` has title matches to review).

## 2026-12-10 — Five more threads (33 in all); track T
- Threads added: Spectra (15 stations, 4 fields), Time (14, 6), The classical simulation frontier (13, 4), The quantum stack (14, 3), Quasiparticles (16, 3).
- Colours: chosen by ΔE, then Time moved from green to indigo so that the five new threads, which are likely to be viewed together, have distinct colours (Time and the classical frontier do not meet, so both could have been green). Each new thread is at least ΔE 31 from the threads it meets.
- Confluences: 137 → 159. Quantum advantage now carries six threads (adding the classical frontier), level with measurement-based computation; anyons, eigenstate thermalization and band theory now carry five.
- Gaps exposed (track E candidates): Random matrix theory, Nuclear magnetic resonance; Time crystals, Floquet engineering; Quantum Monte Carlo, Dequantization; Solovay–Kitaev theorem, Leakage; Fermi liquid theory, Polaritons.
- Checked by eye: the five rivers together and the Quasiparticles panel.
- Problems: none. / Relocations: none.

## 2026-12-10 — The latest threads' ten missing concepts; track E
- Added as described topics: Random matrix theory, Time crystals and Quantum Monte Carlo (many-body physics), Nuclear magnetic resonance (quantum sensing), Floquet engineering (quantum control), Dequantization (quantum complexity theory), Solovay–Kitaev theorem (quantum gates), Leakage (quantum error correction), Fermi liquid theory (condensed matter), Polaritons (quantum optics). Each has a summary, prerequisites, related places and sources.
- Roads: `report` caught three implied prerequisites in the new entries (leakage: qubits; polaritons: photons; random matrix theory: eigenvalues and eigenvectors), removed.
- Threads: every gap became a station; all thirty-three threads are without gaps.
- Checked by eye: the Solovay–Kitaev card (math and thread panel).
- Report after: 444 places.
- Problems: none. / Relocations: none.
- Next: track L is due (papers and news unattached; `suggest-links` has title matches to review).

## 2026-12-10 — Five more threads (38 in all); track T
- Threads added: Tunnelling (12 stations, 4 fields), The quantum vacuum (13, 3), Mean fields and where they fail (16, 4), Quantum at large scales (13, 4), Coherent light as a tool (12, 2).
- Mean fields first stayed inside one field; three stations outside it (the variational principle, the quantum de Finetti theorem, the quantum PCP conjecture) were added because they carry the argument (why mean field is an upper bound, when it becomes exact, and what it implies for quantum PCP), not to meet the two-field rule.
- Colours: chosen by ΔE. Quantum at large scales meets seventeen threads and could do no better than ΔE 23 from Dissipation as a tool, so Dissipation as a tool moved from red to brown (ΔE 39 from everything it meets). The closest meeting pair on the map is still fourier–stabilizer at ΔE 25.
- Confluences: 159 → 177. Hubbard model and quantum Hall effect now carry six threads, level with measurement-based computation and quantum advantage.
- Gaps exposed (track E candidates): Scanning tunnelling microscope, Coulomb blockade; Unruh effect, Cosmological constant problem; Dynamical mean-field theory, Landau theory of phase transitions; Superfluidity, Gravitationally mediated entanglement; Laser, Optical tweezers, Optical frequency combs.
- Checked by eye: the five rivers together and the quantum vacuum panel.
- Problems: none. / Relocations: none.

## 2026-12-10 — The latest threads' eleven missing concepts; track E
- Added as described topics: Scanning tunnelling microscope and Optical frequency combs (quantum sensing), Coulomb blockade and Superfluidity (condensed matter), Unruh effect (quantum field theory), Cosmological constant problem and Gravitationally mediated entanglement (quantum gravity), Dynamical mean-field theory and Landau theory of phase transitions (many-body physics), Laser and Optical tweezers (quantum optics). Each has a summary, prerequisites, related places and sources.
- Roads: `report` found no implied prerequisites.
- Threads: every gap became a station; the Laser now opens the Coherent light thread. All thirty-eight threads are without gaps. No meeting colour pair got closer (fourier–stabilizer, ΔE 25, is still the closest).
- Checked by eye: the Unruh effect card (math and thread panel).
- Report after: 455 places.
- Problems: none. / Relocations: none.
- Next: track L is due (papers and news unattached; `suggest-links` has title matches to review).

## 2026-12-10 — Five more threads (43 in all); track T
- Threads added: Linearity (15 stations, 5 fields), The observer (13, 2), Universality (12, 2), Gauge structure (12, 4), Thresholds (12, 4).
- Considered and not written, because their stations would largely repeat existing threads: quantum chaos (Randomness and typicality, Time), quantum simulation (Local Hamiltonians), distinguishability (Information and disturbance, Noise as channels, Limits of precision).
- Colours: chosen by ΔE, all five distinct; each new thread is at least ΔE 31 from the threads it meets.
- Confluences: 177 → 202. The quantum Hall effect now carries eight threads, the most of any place; the toric code, eigenstate thermalization and the Hubbard model carry six.
- Gaps exposed (track E candidates): Nonlinear quantum mechanics, Photon blockade; Quantum reference frames; Conformal field theory, Extended Church–Turing thesis; Lattice gauge theory; Percolation.
- Checked by eye: the five rivers together.
- Problems: none. / Relocations: none.

## 2026-12-10 — The latest threads' seven missing concepts; track E
- Added as described topics: Nonlinear quantum mechanics and Quantum reference frames (foundations), Photon blockade (quantum optics), Conformal field theory and Lattice gauge theory (quantum field theory), Extended Church–Turing thesis (quantum complexity theory), Percolation (many-body physics). Each has a summary, prerequisites, related places and sources.
- Roads: `report` caught one implied prerequisite (quantum reference frames: superposition, implied by bipartite entanglement), removed.
- Threads: every gap became a station; all forty-three threads are without gaps.
- Checked by eye: the Conformal field theory card.
- Report after: 462 places.
- Problems: none. / Relocations: none.

## 2026-12-10 — Five more threads (48 in all); track T
- Threads added: How big is Hilbert space? (12 stations, 4 fields), What quantum theory forbids (13, 4), Sampling (12, 6), Security: physics or hardness (12, 3), Spin, the first qubit (13, 4).
- Colours: chosen by ΔE, all five distinct; Security is ΔE 25 from Fourier structure, equal to the closest existing pair (fourier–stabilizer).
- Confluences: 202 → 225. Quantum advantage and the quantum Hall effect now carry eight threads each.
- Gaps exposed (track E candidates): Holevo bound, Quantum random access codes; Gleason's theorem, Tsirelson's bound; Boson sampling, Random circuit sampling, Quantum Gibbs sampling; Post-quantum cryptography, Quantum money; Stern–Gerlach experiment, Spin–orbit coupling.
- Checked by eye: the five rivers together.
- Problems: none. / Relocations: none.

## 2026-12-10 — The latest threads' eleven missing concepts; track E
- Added as described topics: Holevo bound (information measures), Quantum random access codes (information protocols), Gleason's theorem and Tsirelson's bound (foundations), Boson sampling and Random circuit sampling (quantum complexity theory), Quantum Gibbs sampling (quantum algorithms), Post-quantum cryptography and Quantum money (quantum cryptography), Stern–Gerlach experiment (measurement), Spin–orbit coupling (canonical systems). Each has a summary, prerequisites, related places and sources.
- Roads: `report` found no implied prerequisites.
- Threads: every gap became a station; the Stern–Gerlach experiment now opens the Spin thread. All forty-eight threads are without gaps.
- Checked by eye: the Holevo bound card (math and thread panel).
- Report after: 473 places.
- Problems: none. / Relocations: none.

## 2026-12-10 — Five more threads (53 in all); track T
- Threads added: Analog and digital (15 stations, 4 fields), Noncommutativity (13, 4), Quantum effects in living matter (11, 4), Quantum meets gravity (14, 3), Why quantum theory? (12, 2).
- Colours: the palette is saturated. Quantum meets gravity meets nineteen threads, and no free colour stayed above ΔE 23. A search over single recolourings found the best fix: Interference of amplitudes moved from gold to purple, and gravity and why-quantum both took gold (they never meet). The closest meeting pair is again ΔE 25. A larger palette was not added: thirteen colours already crowd what stays distinct in both themes.
- Confluences: 225 → 245. Decoherence now carries seven threads, behind quantum advantage and the quantum Hall effect (eight each).
- Gaps exposed (track E candidates): Homodyne detection, Continuous-variable quantum computing; Product formulas; Radical pair mechanism, Photosynthetic energy transfer; Bekenstein–Hawking entropy, Neutron interferometry; Generalized probabilistic theories, Reconstructions of quantum theory.
- Checked by eye: the five rivers together and the gravity panel.
- Problems: none. / Relocations: none.

## 2026-12-10 — The latest threads' nine missing concepts; track E
- Added as described topics: Homodyne detection (quantum optics), Continuous-variable quantum computing (computational models), Product formulas (quantum algorithms), Radical pair mechanism and Photosynthetic energy transfer (quantum chemistry), Bekenstein–Hawking entropy (quantum gravity), Neutron interferometry (quantum sensing), Generalized probabilistic theories and Reconstructions of quantum theory (foundations). Each has a summary, prerequisites, related places and sources.
- Roads: `report` caught two implied prerequisites (photosynthetic energy transfer: coherence; radical pair mechanism: spin), removed.
- Threads: every gap became a station; all fifty-three threads are without gaps.
- Checked by eye: the Product formulas card.
- Report after: 482 places.
- Problems: none. / Relocations: none.

## 2026-12-10 — Track T paused: the thread series is complete for now
- Fifty-three threads, meeting at 245 places, every one without gaps. The remaining candidate ideas (quantum chaos, quantum simulation, distinguishability, entropy, reversibility, black holes, hybrid quantum–classical computing, optimisation) would mostly repeat the stations and claims of existing threads, so writing them would dilute the map rather than deepen it.
- The thirteen-colour palette is saturated: the last batch needed a recolouring search to keep the closest meeting pair at ΔE 25. More threads would need a different way to tell rivers apart (for example a dash pattern per thread), not more hues.
- Resume track T when a new idea joins places that no thread yet connects, or when new places (track E) open one.
- Next: track L is due (papers and news unattached; `suggest-links` has title matches to review).

## 2026-12-11 — Track L, and the thirteen concepts it exposed; track E
- Attached 169 site pages that were on no place: 35 chapters, 4 news stories and 130 papers, each to the most specific place it is about (two or three only where the page is about each).
- Gaps exposed by the pages, added as described topics with summaries, prerequisites, related places and sources: Mutually unbiased bases, SIC-POVMs and Interaction-free measurement (measurement), Complementarity (foundations), Knill–Laflamme conditions (quantum error correction), Quantum arithmetic and Block encoding (quantum algorithms), Shallow quantum circuits (quantum complexity theory), Quantum hypothesis testing (information protocols), Entropy inequalities (information measures), Quantum steering (entanglement), Pseudorandom quantum states and Quantum position verification (quantum cryptography). Each has at least one attached page; shallow circuits carry five papers, mutually unbiased bases four, entropy inequalities four.
- Roads: Quantum singular value transformation now needs Block encoding (in place of controlled unitaries, which block encoding needs). `report` caught one implied prerequisite (quantum steering: bipartite entanglement, implied by the EPR paradox), removed. Device-independent certification gained the alias "self-testing".
- Left unattached, because they are about no place: policy and funding news (EU Quantum Act, India's mission, New York, the US $350 million, UK ProQure, IBM's investor day, the IBM–Fermilab–NVIDIA platform), non-quantum mathematics claims (matrix multiplication, ETH, Riemann hypothesis, VP ≠ VNP), and course chapters on method rather than a concept (experimental evidence, audits, control infrastructure, processor architecture, programming workflow, practicum, defining intelligence).
- Track E candidates from unattached papers: Petz recovery map (quantum Bayes rule), Quantum cellular automata, Quantum marginal problem, Conservation laws in measurement, Quantum learning theory (learning with quantum memory).
- Threads: none of the new places is a station yet. Complementarity fits Information and disturbance, mutually unbiased bases Fourier structure, and shallow circuits Analog and digital or Thresholds; add them when track T resumes.
- Checked by eye: the Complementarity card (math, aliases, the three experiment chapters).
- Report after: 495 places; site pages on no place 196 → 27.
- Problems: none. / Relocations: none.
- Next: track D (all 326+ stubs are topics; the foundations that start every route, Hilbert space first, are still stubs), or track T to add the new places as stations.

## 2026-12-11 — The thirteen new places as stations; track T
- 20 stations added to 14 existing threads, each a checkable line with its source, in reading order: Information and disturbance (mutually unbiased bases: Maassen–Uffink; complementarity: Englert's \(D^2+V^2\le1\)), Interference (complementarity, interaction-free measurement), Fourier structure (quantum arithmetic: Draper's adder; mutually unbiased bases: Wootters–Fields), Why quantum theory? (SIC-POVMs: the Fuchs–Schack form of the Born rule), Error correction as geometry and Analog and digital (Knill–Laflamme conditions), Local Hamiltonians (block encoding: LCU normalisation \(\alpha=\sum|c_j|\)), Locality (shallow circuits' light cones; position verification), Nonclassicality (steering; the shallow-circuit separation), Noncommutativity (steering ⇔ incompatibility), Resource theories (hypothesis testing: generalised Stein's lemma), Monogamy (entropy inequalities: squashed entanglement, monogamy of mutual information), Randomness and typicality and Security (pseudorandom states; Security also gains position verification).
- Not threaded: none of the thirteen was left out, but six are on one thread only (SIC-POVMs, interaction-free measurement, quantum arithmetic, block encoding, hypothesis testing, entropy inequalities); no other thread's idea does real work there.
- Colours: two thread pairs meet for the first time, Locality–Security (ΔE 103) and Security–Typicality (ΔE 106); the closest meeting pair is still fourier–security at ΔE 25. No recolouring needed.
- Confluences: 245 → 252, at mutually unbiased bases, complementarity, the Knill–Laflamme conditions, shallow quantum circuits, quantum steering, pseudorandom quantum states and quantum position verification.
- Checked by eye: the Quantum steering card with the Nonclassicality and Noncommutativity rivers.
- Problems: none. / Relocations: none.
- Next: track D (the foundations that start every route, Hilbert space first, are still stubs).

## 2026-12-11 — The foundations every route starts from; track D
- Described 28 stubs, with summaries and sources (standard texts where the content is textbook, original papers for named results): all twelve of Mathematical foundations (Hilbert space, state vectors, Dirac notation, inner product, tensor product, linear operators, eigenvalues and eigenvectors, spectral theorem, commutators, unitary operators, Hermitian operators, projectors); the ten stubs of Quantum states (superposition, probability amplitudes, Born rule, wavefunction, pure states, mixed states, density operator, Bloch sphere, coherence, state preparation); and six of Measurement (observables, projective measurement, POVMs, measurement back-action, uncertainty relations, compatible observables).
- Aliases added where the literature uses other names (self-adjoint operators, spectral decomposition, uncertainty principle, joint measurability, …), so search finds them.
- Roads unchanged; each summary names other places only along existing roads.
- Checked by eye: the Hilbert space card (dark theme) and the Spectral theorem card; one Hilbert space sentence reworded for clarity and precision.
- Report after: 495 places, 153 topics described, 298 stubs. Quantum mechanics now has more described places (73) than stubs (49).
- Problems: none. / Relocations: none.
- Next: track D for the rest of the core: Dynamics (Schrödinger equation, time evolution, Hamiltonian, the three pictures, propagators, path integrals, adiabatic theorem, Berry phase, speed limits) and the remaining Measurement stubs (weak and continuous measurement, quantum instruments). Then track P: Hilbert space now has the summary and sources a page needs.

## 2026-12-11 — Dynamics; track D
- Described all eleven Dynamics stubs, with summaries and sources (original papers for named results, Sakurai and Napolitano for textbook material): Schrödinger equation, time evolution, Hamiltonian, Heisenberg, Schrödinger and interaction pictures, propagators, path integrals, adiabatic theorem (Born and Fock; Kato), Berry phase, quantum speed limits (Mandelstam–Tamm; Margolus–Levitin). Dynamics now has no stubs.
- Aliases added for search (Dirac picture, sum over histories, geometric phase, Margolus–Levitin theorem, …); two that only repeated a place's own name were removed.
- Roads unchanged.
- Checked by eye: the Berry phase card and, in the dark theme, the Propagators card.
- Report after: 495 places, 164 topics described, 287 stubs; Quantum mechanics 84 described, 38 stubs.
- Problems: none. / Relocations: none.
- Next: track D for the last Measurement stubs (weak measurement, continuous measurement, quantum instruments), then Canonical systems and Approximation methods; or track P, a page for Hilbert space.

## 2026-12-11 — The last Measurement stubs; track D
- Described weak measurement (weak values: Aharonov, Albert and Vaidman; direct wavefunction measurement; average photon trajectories), continuous measurement (stochastic master equations: Belavkin, Wiseman and Milburn; catching a quantum jump, Minev et al.) and quantum instruments (Davies and Lewis; Ozawa's realisation theorem), with sources. Measurement now has no stubs, and neither do Mathematical foundations, Quantum states or Dynamics.
- Roads unchanged.
- Checked by eye: the Quantum instruments card, beside its Information and disturbance station.
- Report after: 495 places; Quantum mechanics 87 described, 35 stubs.
- Problems: none. / Relocations: none.
- Next: track D for Canonical systems and Approximation methods, or track P, a page for Hilbert space.

## 2026-12-11 — Canonical systems; track D
- Described the twelve Canonical systems stubs, with sources (original papers for named results, Griffiths and Schroeter and Sakurai and Napolitano for textbook material): particle in a box, quantum harmonic oscillator, hydrogen atom, potential barriers, quantum tunneling (Gamow; Gurney and Condon), angular momentum, spin (Gerlach and Stern; Uhlenbeck and Goudsmit), addition of angular momenta, identical particles (spin–statistics, Pauli 1940; parastatistics and anyons noted as the exceptions), bosons, fermions and the Pauli exclusion principle (with the stability of matter: Dyson and Lenard; Lieb and Thirring). Canonical systems now has no stubs.
- Aliases added for search (infinite square well, ladder operators, Clebsch–Gordan coefficients, spin–statistics theorem, …).
- Roads unchanged.
- Checked by eye: the Identical particles card beside its Exchange statistics and Symmetry stations.
- Report after: 495 places; Quantum mechanics 99 described, 23 stubs.
- Problems: none. / Relocations: none.
- Next: track D for Approximation methods, then Foundations and Open quantum systems; or track P, a page for Hilbert space.

## 2026-12-11 — Approximation methods; track D
- Described the six Approximation methods stubs, with sources: perturbation theory (including its asymptotic character, Dyson 1952), variational principle (Ritz 1909), WKB approximation (Wentzel, Kramers and Brillouin 1926), scattering theory (partial waves, scattering length), Born approximation (Born 1926) and Fermi's golden rule (Dirac 1927; named by Fermi 1950). Approximation methods now has no stubs.
- Aliases added for search, including the straight-apostrophe spelling "Fermi's golden rule".
- Roads unchanged.
- Checked by eye: the WKB approximation card beside its three thread stations.
- Test: the search test expected exactly two results for "schrodinger"; the new alias "Rayleigh–Schrödinger perturbation theory" rightly adds a third, so the test now checks that both accented names are found (tests/test_quantum_map.py).
- Report after: 495 places; Quantum mechanics 105 described, 17 stubs.
- Problems: none. / Relocations: none.
- Next: track D for the last Quantum mechanics stubs (Foundations, Open quantum systems), or track P, a page for Hilbert space.

## 2026-12-11 — Foundations and Open quantum systems; track D
- Described the last seventeen Quantum mechanics stubs, with sources. Foundations: measurement problem, EPR paradox, Bell inequalities (CHSH, the 2015 loophole-free tests), contextuality, Kochen–Specker theorem, decoherence, classical limit. Open quantum systems: system–environment coupling (Caldeira–Leggett, spin–boson), master equations (Nakajima–Zwanzig, Redfield), Lindblad equation (GKS; Lindblad), Markovian and non-Markovian dynamics (Breuer–Laine–Piilo; Rivas–Huelga–Plenio), quantum trajectories, dissipation, dephasing, relaxation and dynamical decoupling.
- Quantum mechanics is now fully described: 122 places, no stubs. It is the first continent with none.
- Aliases added for search (Bell's theorem, CHSH inequality, Schrödinger's cat, Ehrenfest's theorem, quantum jumps, spin echo, …). A proposed alias for Dissipation, "amplitude damping", was dropped because it is the name of another place; a check across the map found no other alias that names a different place.
- Roads unchanged.
- Checked by eye: the Lindblad equation card, its equation fitting the card's width.
- Report after: 495 places; topics 202 described, 1 paged, 249 stubs, all stubs in the other five continents.
- Problems: none. / Relocations: none.
- Next: track P, a page for Hilbert space, the top candidate, now that it has a summary and sources; or track D in Quantum information, whose stubs include the entanglement and channel basics many routes pass through.

## 2026-12-12 — Quantum information; track D
- Described all sixty-one Quantum information stubs, with sources (original papers for named results; Nielsen and Chuang, Watrous and Wilde for textbook material): ten information measures, thirteen entanglement topics, eleven channel topics, eight protocols, five resource theories, seven thermodynamics topics and seven characterization methods. Quantum information now has no stubs, the second continent after Quantum mechanics.
- Site reports reflected in the summaries: the NPT bound entangled Werner state (arXiv:2611.34921, checked in exact arithmetic by arXiv:2611.37775, peer review pending); the claimed small explicit channel with superadditive classical capacity (arXiv:2612.06131) and the claimed proof that the squared negativity is monogamous (arXiv:2611.40361), both called claims because the site lists them as unverified; bound magic (arXiv:2611.34872), improved amplitude-damping capacity bounds (arXiv:2611.29650) and the magic-rectangle self-test (arXiv:2612.01489).
- Aliases added for search (Bell basis, PPT criterion, concurrence, Choi matrix, Helstrom bound, Schumacher compression, Jarzynski equality, ergotropy, GST, …). Two proposed aliases named existing places, "Page curve" and "quantum reference frames"; they were dropped and the places linked as related instead.
- Roads: related added from Entanglement entropy to Area law and Page curve, and from Asymmetry to Quantum reference frames. No pos or minzoom changed.
- Checked by eye: the Quantum relative entropy card with its two thread stations.
- Report after: 495 places; Quantum information 83 described, 1 paged, no stubs; topics 263 described, 1 paged, 188 stubs (computing 78, matter and fields 49, technology 36, communication 25).
- Problems: none. / Relocations: none.
- Next: track P, a page for Hilbert space; or track D in Quantum communication, the smallest remaining set (25), whose key distribution and repeater stubs build directly on the entanglement and channel places just described.

## 2026-12-12 — Quantum communication; track D
- Described all twenty-five Quantum communication stubs, with sources (original papers for protocols and experiments; reviews by Scarani et al., Gisin et al., Pirandola et al., Sangouard et al. and Azuma et al.): eleven cryptography topics (QKD, BB84, E91, decoy states, DI-, MDI- and CV-QKD, randomness, signatures, secret sharing, blind computing), eight network topics and six platforms. Quantum communication now has no stubs, the third continent after Quantum mechanics and Quantum information.
- Site reports reflected in the summaries: BB84's 20 percent limit for classical post-processing (arXiv:2612.06566) and its finite-key proof checked in Rocq (arXiv:2610.30645); one-sided DI-QKD with critical efficiency 1/2 (arXiv:2610.32923); certified randomness from statistically hiding commitments (arXiv:2610.25518); the Innsbruck trapped-ion repeater node over 17 km (arXiv:2610.27854); the pump-free microwave–optical Bell-pair proposal (arXiv:2609.16364); and the SC26 8,000 km demonstration, with QKD only on the short links.
- Aliases added for search (BB84, Ekert protocol, twin-field QKD, QRNG, certified randomness, delegated quantum computing, DLCZ protocol, SNSPD, Micius, gate teleportation, …); none names another place.
- Roads: related added from QKD to Post-quantum cryptography, DI-QKD to Bell inequalities, MDI-QKD and Single-photon detectors to each other, Quantum secret sharing to No-cloning theorem, Entanglement distribution and Network routing to Entanglement swapping, and Quantum frequency conversion to Quantum transduction. Proposed links that duplicated prerequisites (repeaters to swapping, distillation and memories; satellite to free-space links; distributed computing to teleportation; blind computing to measurement-based computation; E91 to Bell inequalities) were dropped. No pos or minzoom changed.
- Checked by eye: the Quantum repeaters card with its two thread stations.
- Report after: 495 places; Quantum communication 33 described, no stubs; topics 288 described, 1 paged, 163 stubs (computing 78, matter and fields 49, technology 36).
- Problems: none. / Relocations: none.
- Next: track P, a page for Hilbert space; or track D in Quantum technology (36 stubs), whose photonics and hardware stubs (single-photon sources' neighbours: SPDC, quantum dots, Hong–Ou–Mandel effect, trapped ions) the communication places now point to.

## 2026-12-12 — Quantum technology; track D
- Described all thirty-six Quantum technology stubs, with sources (original papers for named results and experiments; reviews by Blais et al., Aspelmeyer et al., Degen et al., Pezzè et al., Ludlow et al., Burkard et al. and Glaser et al.): eight hardware platforms, eleven quantum-optics topics, ten sensing topics and seven control topics. Quantum technology now has no stubs, the fourth continent without any.
- Site reports reflected in the summaries: Google's below-threshold surface code and IBM's two-chip Nighthawk plan (superconducting qubits); Quantinuum's logical-error and real-time decoding results (trapped ions, feedback control); Atom Computing's round (neutral atoms); Q-CTRL's round (pulse shaping); Alice & Bob's cat-qubit estimate (reservoir engineering); mechanical tests of gravitational decoherence (optomechanics); near-optimal multiparameter metrology with few bases (arXiv:2611.17281, quantum Cramér–Rao bound). Topological qubits are described as not yet demonstrated, with Nature's editorial note on Microsoft's 2025 parity measurements.
- Aliases added for search (transmon, Rydberg blockade, NV centres, artificial atoms, Glauber states, number states, HOM dip, SPDC's photon-pair sources, QFI, shot-noise limit, NOON states, optical clocks, atom interferometry, GRAPE, DRAG pulses, MOT, …). Two proposed aliases were dropped as misleading ("cat qubits" on Reservoir engineering, "Helstrom bound for estimation" beside the existing Helstrom bound); no alias names another place.
- Roads: related added among the new places and to existing ones (Superconducting qubits–Circuit QED, Neutral-atom qubits–Optical tweezers, Photonic qubits–Linear optical quantum computing and Boson sampling, Quantum dots and Hong–Ou–Mandel effect–Single-photon sources, NV centres–Quantum magnetometry, Coherent states–Laser, Squeezed states–Continuous-variable quantum computing, Circuit QED–Bosonic codes, Optomechanics–Quantum transduction and Gravitationally mediated entanglement, Atomic clocks–Optical frequency combs, Gravimetry–Neutron interferometry, Quantum imaging–Quantum illumination, Optimal control–Quantum speed limits, Pulse shaping–NMR, Reservoir engineering–Autonomous quantum error correction). No pos or minzoom changed.
- Checked by eye: the Coherent states card, its two inline formulas typeset, beside its two thread stations.
- Report after: 495 places; Quantum technology 55 described, no stubs; topics 324 described, 1 paged, 127 stubs (computing 78, matter and fields 49).
- Problems: none. / Relocations: none.
- Next: track P, a page for Hilbert space; or track D in Quantum matter and fields (49 stubs), whose Josephson effect and Majorana zero modes stubs are now prerequisites of described hardware places.

## 2026-12-12 — Quantum matter and fields; track D
- Described all forty-nine Quantum matter and fields stubs, with sources (original papers for named results; Fetter and Walecka, Altland and Simons, Ashcroft and Mermin, Sachdev, Tinkham, Peskin and Schroeder, Weinberg, Birrell and Davies, Szabo and Ostlund, and reviews): twelve many-body topics, twelve condensed-matter topics, eleven field-theory topics, seven quantum-gravity topics and seven quantum-chemistry topics. Quantum matter and fields now has no stubs; only Quantum computing still has any.
- Site reports reflected in the summaries: the Haldane-gap proof for even spin-1 rings, independently checked and formalised (Heisenberg model); OpenAI's claimed existence proof for four-dimensional Yang–Mills theory, under review (Gauge symmetry); Anthropic's unverified Hawking–Page and modular-bootstrap claims (AdS/CFT); the 2026 Gordon Bell FeMoco calculation (Electronic structure); Nature's editorial note on Microsoft's 2025 parity measurements and the retracted 2018 report (Majorana zero modes).
- Aliases added for search (BEC, Mott insulator, transverse-field Ising model, Haldane gap, QPT, Bloch waves, Meissner effect, Josephson junction, Chern number, quantum spin Hall effect, non-Abelian anyons, Kitaev chain, Yang–Mills theory, asymptotic freedom, Higgs boson, renormalization group, entanglement islands, gauge/gravity duality, SCF, Kohn–Sham equations, CCSD(T), …). "Ladder operators" was dropped from Creation and annihilation operators because the Quantum harmonic oscillator already uses it; no alias names another place.
- Roads: related added within the continent and outward (Second quantization–Jordan–Wigner, Fock space–Fock states, BEC–Superfluidity and Laser cooling, Hubbard model–QMC and DMFT, ETH–Random matrix theory, Superconductivity and Josephson effect–Superconducting qubits, Quantum Hall effect–Anyons, Topological order–Area law, Anyons–Topological quantum computing, Majorana zero modes–Topological qubits, Spin liquids–Neutral-atom qubits, Path integrals, Gauge symmetry and QCD–Lattice gauge theory, Renormalization–EFT, Vacuum fluctuations–Squeezed states and the cosmological constant problem, Semiclassical gravity–Gravitationally mediated entanglement, Hawking radiation–Unruh effect and Bekenstein–Hawking entropy, Information problem–Page curve and Firewall paradox, AdS/CFT–Ryu–Takayanagi and CFT, String theory–Bekenstein–Hawking entropy, Quantum criticality–CFT). No pos or minzoom changed.
- Checked by eye: the Josephson effect card, its formulas typeset, beside its two thread stations.
- Report after: 495 places; Quantum matter and fields 88 described, no stubs; topics 373 described, 1 paged, 78 stubs, all in Quantum computing.
- Problems: none. / Relocations: none.
- Next: track D in Quantum computing (78 stubs), the last continent with stubs; or track P, a page for Hilbert space.

## 2026-12-12 — Quantum computing; track D
- Described all seventy-eight Quantum computing stubs, with sources (original papers for named results; Nielsen and Chuang, Kaye, Laflamme and Mosca, Gottesman's thesis, Terhal's review, Kitaev, Shen and Vyalyi, and reviews): nine computational models, ten gates, thirteen algorithms, eight hybrid-algorithm topics, six fault-tolerance topics, nine programming-and-compilation topics, thirteen error-correction topics, two error-mitigation topics and eight complexity topics. The whole map is now described: 495 places, topics 451 described and 1 paged, no stubs.
- Site reports reflected in the summaries, each worded to its status: Google's Willow below-threshold surface code and Quantinuum's unrefereed color-code record (Threshold theorem, Surface code, Color codes, Logical qubits); Quantinuum's real-time GPU decoding on Helios and Riverlane's $140M round (Decoding, Fault-tolerant gates); RSA-2048 estimates below a billion Toffolis and Alice & Bob's 22,593 cat qubits (Shor's algorithm, Toffoli gate, Resource estimation, Cat codes); the Gordon Bell FeMoco run (Resource estimation); Intel's agreement to buy Classiq (Quantum programming languages); Google's Lean-verified AI-designed programs (Quantum verification); the unverified QAOA depth hierarchy and ring-of-disagrees result (QAOA), S_n QFT (Quantum Fourier transform), QMA vs QCMA hierarchy (QMA), quartic query separation and four-cycle bound (Quantum query complexity), unitary synthesis with an oracle and NP-completeness of CNOT synthesis (Circuit synthesis), conditional stabilizer-rank bound (Stabilizer simulation), magic-state cultivation and lattice-surgery experiments, and thermal-state reproductions of advantage experiments (Quantum advantage).
- Aliases added for search (quantum bit, qutrits, Clifford+T, MBQC, quantum annealing, CX gate, CZ gate, Fredkin gate, QPE, Grover search, QSP/QSVT already present, VQE/QAOA already present, ZNE, PEC, OpenQASM, QIR, Qiskit, Steane code, Bacon–Shor code, bivariate bicycle codes, cat qubits, grid states, syndrome extraction, Gottesman–Knill theorem, local Hamiltonian problem, QCMA, …). "Braiding" was dropped from Topological quantum computing because Anyons uses it, and "fault tolerance" from Fault-tolerant gates because it names another place; only the known "QFT" clash remains.
- Roads: related added within the continent and outward (Qubits–hardware platforms, Universal gate sets–Solovay–Kitaev and Clifford group, Reversible computation and Toffoli–Quantum arithmetic, Topological quantum computing–Majorana zero modes and Topological qubits, CZ–Graph states and Neutral-atom qubits, SWAP–Semiconductor spin qubits, QFT and Simon–Hidden subgroup problem, Phase estimation–Electronic structure, Shor–Post-quantum cryptography, Hamiltonian simulation–Product formulas, Block encoding and QSP, QSVT, HHL and QML–Dequantization, Toric code–Topological order and Anyons, Bosonic codes–CV computing and Autonomous QEC, QMA–Feynman–Kitaev clock and Quantum PCP, Quantum advantage–Random circuit sampling, Boson sampling and Proofs of quantumness). No pos or minzoom changed.
- Formatting: `build.py place` also put quantum-matter-and-fields.json into house format, which the previous commit had left expanded; content unchanged.
- Checked by eye: the Surface code card, its formulas typeset, beside its two thread stations.
- Problems: none. / Relocations: none.
- Next: track P, a page for Hilbert space, the top candidate; track D is complete.

## 2026-12-12 — Mathematical foundations › Hilbert space; track P
- Wrote the place page for Hilbert space, the top track-P candidate (455). It builds the space from three demands on states: combining them (vector space, rays), comparing them (inner product, Born rule, dimension as the number of perfectly distinguishable states), and the step to infinite dimensions (completeness, \(\ell^2\)). A determinant argument shows why a "half swap" forces complex numbers. Worked example: \(\ket\psi=(\sqrt6/\pi)\sum_n n^{-1}\ket n\), with lowest-level probability \(6/\pi^2\approx0.608\), first ten levels \(\approx0.942\), and truncation distance \(\approx0.24\) at \(N=10\), all checked numerically; \(c_n=1/\sqrt n\) is the counterexample. Links Larger Systems and Infinite Dimensions in Quantum Foundations rather than repeating them.
- Place: page true, status paged, with notes explaining why it has no roads in (the starting point of the foundations).
- Checked by eye: the built page, with its formulas, matrices and display equations typeset.
- Report after: place pages 2. Problems: none. / Relocations: none.
- Next: track P for Inner product (438), or another track per §B4.

## 2026-12-12 — Mathematical foundations › Inner product; track P
- Wrote the place page for Inner product, the top track-P candidate (438). It motivates each axiom by its job (linearity gives interference, conjugate symmetry gives symmetric transition probabilities and real lengths, positivity gives normalisation; the vector \((1,i)\) shows why the first slot is conjugated). It then covers amplitudes as inner products with an orthonormal basis and the projection proof of Cauchy–Schwarz (probabilities never exceed one). The section on overlap and distinguishability covers the Helstrom bound, \(\approx0.854\) for \(\ket0\) against \(\ket+\), and the Hong–Ou–Mandel coincidence \(\tfrac12(1-|\braket{\psi_a}{\psi_b}|^2)\). Worked example: \(\tfrac15(3\ket0+4i\ket1)\) in the \(\ket{\pm i}\), \(\ket\pm\) and computational bases (49/50 and 1/50; 1/2 and 1/2; 9/25 and 16/25), showing the error from a missing conjugation. All values checked by hand.
- Place: page true, status paged; Helstrom (1976) added to sources. Links the Two-Photon Interference chapter (Quantum Experiments) and Quantum States and Measurement (Quantum Computing).
- Checked by eye: the built page, with its formulas typeset.
- Report after: place pages 3. Problems: none. / Relocations: none.
- Next: track P for Linear operators (427), or another track per §B4.

## 2026-12-12 — Mathematical foundations › Linear operators; track P
- Wrote the place page for Linear operators, the top track-P candidate (427). It covers why maps on states are linear: a device acts on each branch without sensing the weights; linearity is a postulate; Weinberg's nonlinear corrections would allow signalling (Gisin 1990; Polchinski 1991). No-cloning follows as a consequence. The page then treats matrices \(A_{ij}=\bra iA\ket j\), order of products (\(ZX=-XZ\)), outer products, and the adjoint as conjugate transpose, with unitary, Hermitian and projector defined by it. Worked example: a balanced beam splitter \(B\), checked unitary but not Hermitian, with \(B^2=iX\), so a Mach–Zehnder sends every photon to one port; this ties back to the Hilbert space page's half-swap. Matrix products checked numerically.
- Place: page true, status paged; Weinberg (1989), Gisin (1990), Polchinski (1991) and Wootters–Zurek (1982) added to sources. Links Infinite Dimensions (Quantum Foundations) and States and Operators (Quantum Programming).
- Checked by eye: the built page, with its matrices and formulas typeset.
- Report after: place pages 4. Problems: none. / Relocations: none.
- Next: track P for State vectors (424), or another track per §B4.

## 2026-12-12 — Mathematical foundations › State vectors; track P
- Wrote the place page for State vectors, the top track-P candidate (424). It treats a state vector as a record of every test's probabilities. It counts parameters: two for a qubit (the Bloch-sphere angles), \(2d-2\) in general, and \(2^{n+1}-2\) for \(n\) qubits. It separates the invisible global phase from the physical relative phase (\(\ket\pm\)). A superposition is contrasted with a coin-flip mixture, which a test in the \(\ket\pm\) basis tells apart. Worked example: \(\tfrac{\sqrt3}{2}\ket0+\tfrac i2\ket1\) in three bases (3/4 and 1/4; 1/2 and 1/2; ≈0.933 and 0.067), whose averages \((1/2,0,\sqrt3/2)\) reconstruct the Bloch angles; the global phase leaves them unchanged and a shift of \(\varphi\) by \(\pi\) reverses the last. It closes on reading the state back (tomography and \(1/\epsilon^2\) copies; Holevo bound of \(n\) bits). Probabilities checked numerically.
- Place: page true, status paged; Holevo (1973) added to sources. Links Quantum States and Measurement (Quantum Computing) and States as Predictions (Quantum Foundations).
- Checked by eye: the built page, with its formulas typeset.
- Report after: place pages 5. Problems: none. / Relocations: none.
- Next: track P for Superposition (403), or another track per §B4.

## 2026-12-12 — Quantum states › Superposition; track P
- Wrote the place page for Superposition, the top track-P candidate (403). It opens with the silent detector of a balanced interferometer, which no one-arm-or-the-other story explains. Amplitudes add before squaring, which gives the interference term \(2\,\mathrm{Re}(\overline{\alpha A_a}\beta A_b)\). Which-path traces multiply that term by \(\braket{m_a}{m_b}\), which makes complementarity quantitative and leads to decoherence. Worked example: \(P_{0,1}=\tfrac12(1\mp c\cos\varphi)\), giving the silent detector, \(1/4\) at \(\varphi=\pi/3\), 0.35 and visibility 0.6 for \(c=0.6\), and \(1/2\) for a full record; derived by hand, consistent with the Linear operators beam splitter. Further sections: basis relativity, and the size of superpositions (Schrödinger 1935; C60, Arndt et al. 1999; >25 kDa, Fein et al. 2019; SQUID, Friedman et al. 2000). Avoids repeating the mixture comparison on the State vectors page.
- Place: page true, status paged; the four papers above added to sources. Links Ramsey, Decoherence, and Echo and Schrödinger's Cat and the Measurement Problem (Quantum Experiments).
- Checked by eye: the built page, with its formulas typeset.
- Report after: place pages 6. Problems: none. / Relocations: none.
- Next: track P for Hermitian operators (396), or another track per §B4.

## 2026-12-12 — Mathematical foundations › Hermitian operators; track P
- Wrote the place page for Hermitian operators, the top track-P candidate (396). It builds \(A=\sum_k a_kP_k\) from a measurement with real outcomes and orthogonal outcome states, so that \(\bra\psi A\ket\psi\) is the average, and shows the result is Hermitian. Going back, it proves real eigenvalues and orthogonal eigenvectors and points to the spectral theorem to close the equivalence. A counterexample shows real eigenvalues alone are not enough (\(B\) with non-orthogonal eigenvectors, overlap squared 1/5). Hermitian operators as generators: \(e^{-iHt}\) is unitary, and Stone's theorem gives the converse; energy, momentum and angular momentum generate time, translations and rotations. Worked example: \(A=(X+Z)/\sqrt2\), with eigenvalues \(\pm1\), average 0.707 in \(\ket0\) (0.854 − 0.146), spread 1/2, and \(e^{-iAt}=\cos t\,I-i\sin t\,A\); \(A\) is the Hadamard gate. Checked numerically.
- Place: page true, status paged; von Neumann (1932) added to sources. Links Observables and Uncertainty and Infinite Dimensions (Quantum Foundations).
- Checked by eye: the built page, with its formulas typeset.
- Report after: place pages 7. Problems: none. / Relocations: none.
- Next: track P for Eigenvalues and eigenvectors (396), or another track per §B4.

## 2026-12-12 — Mathematical foundations › Eigenvalues and eigenvectors; track P
- Wrote the place page for Eigenvalues and eigenvectors, the top track-P candidate (396). It explains why the eigenbasis makes operators simple: powers and functions act coefficient by coefficient, and \(e^{-iHt/\hbar}\) gives stationary states and phases. It covers finding eigenvalues from \(\det(A-\lambda I)=0\) (the \(2\times2\) trace–determinant form), degeneracy and a non-diagonalisable example, with the spectral theorem as the guarantee for Hermitian and unitary operators. It proves that unitary eigenvalues are phases, which leads to phase estimation. It does not repeat the Hermitian operators page. Worked example: a double well, \(H\) with tunnelling \(\Delta\), eigenstates \((\ket L\pm\ket R)/\sqrt2\) at \(E_0\mp\Delta\), \(P_R(t)=\sin^2(\Delta t/\hbar)\); ammonia's 23.87 GHz splitting gives a crossing in about 21 ps. Derived by hand.
- Place: page true, status paged; Feynman Lectures vol. III and Gordon, Zeiger and Townes (1955) added to sources. Links Rabi Oscillations and Coherent Control (Quantum Experiments).
- Checked by eye: the built page; one wide display was split so it fits the column.
- Report after: place pages 8. Problems: none. / Relocations: none.
- Next: track P for Spectral theorem (395), or another track per §B4.

## 2026-12-12 — Mathematical foundations › Spectral theorem; track P
- Wrote the place page for Spectral theorem, the top track-P candidate (395). It proves the finite-dimensional theorem by induction: an eigenvector exists over \(\mathbb C\) (a \(90^\circ\) rotation shows why real numbers fail), and Hermiticity keeps the orthogonal complement invariant. It shows the projectors are unique even under degeneracy. Normality is the exact condition: the induction breaks for \(\begin{pmatrix}1&1\\0&1\end{pmatrix}\), and unitaries are covered; commuting observables share an eigenbasis. It defines functions of operators, with entropy and trace distance as uses. Worked example: \(\rho=\tfrac12(I+A/\sqrt2)\), with \(A\) from the Hermitian operators page, decomposed as \(0.854P_++0.146P_-\); entropy ≈ 0.601 bits and trace distance ≈ 0.354 from \(I/2\), checked numerically. For infinite dimensions: position has no eigenvectors, so the theorem uses a projection-valued measure \(P(\Delta)\) and Dirac's \(\ket x\) is shorthand for it.
- Place: page true, status paged; Axler (2015) and Reed–Simon I (1980) added to sources. Links Observables and Uncertainty and Infinite Dimensions (Quantum Foundations).
- Checked by eye: the built page, with its formulas typeset.
- Report after: place pages 9. Problems: none. / Relocations: none.
- Next: track P for Probability amplitudes (383), or another track per §B4. Eight track-P pages in a row today: rotate soon (§B4).

## 2026-12-12 — Quantum states › Probability amplitudes; track P
- Wrote the place page for Probability amplitudes, the top track-P candidate (383). It frames amplitudes as chaining uncertain steps: the product and sum rules apply to amplitudes, and squaring comes last. The sum over intermediate states is derived from expanding in a basis, with the record case left to the Superposition page. It contrasts the classical rule \(p(f|i)=\sum_k p(f|k)p(k|i)\) (a new route can only help) and explains that conserving probability makes steps unitary, as stochastic matrices are classically. Worked example: two Hadamards return \(\ket0\) with certainty because the routes to \(\ket1\) cancel; with \(n\) qubits, \(2^{-n}\sum_x(-1)^{x\cdot y}=\delta_{y,0}\), leading to Deutsch–Jozsa. A section covers Feynman's sum over paths and the classical limit by stationary phase.
- Place: page true, status paged; Feynman (1948) and Gleason (1957) added to sources. Links Probability Amplitudes and Interference (Quantum Computing).
- Checked by eye: the built page, with its formulas typeset.
- Report after: place pages 10. Problems: none. / Relocations: none.
- Next: rotate tracks (nine track-P pages today); then track P for the Born rule (381).

## 2026-12-12 — Quantum states › Born rule; track P
- Wrote the place page for the Born rule, the top track-P candidate (381). It covers:
  - Born's 1926 note added in proof.
  - The rule's forms for pure states, projectors, density operators and POVMs.
  - Frequency meaning and statistical checking (\(\sqrt{p(1-p)/N}\approx0.0043\) for \(p=1/4\), \(N=10^4\)).
  - Why the square: with \(|c|^q\), \(\ket+\) sums to \(2\cdot2^{-q/2}\), so \(q=2\); unitaries preserve only the 2-norm.
  - Gleason's theorem and Busch's qubit extension, and the many-worlds derivations, described as debated.
- Worked example: Sorkin's \(I_3=0\) at amplitudes \(a=b=1\), \(c=-1\) (two-slit term 2, three-slit term 0). Experiments put \(I_3\) below about 1% of the two-slit term (Sinha et al. 2010). The page notes the site-reviewed paper 2612.17141 on models with every pair of paths quantum but \(I_3\ne0\).
- Place: page true, status paged; Gleason, Busch, Sorkin, Sinha et al., Deutsch, Zurek, Wallace and arXiv:2612.17141 added to sources. Links The Qubit (Quantum Foundations).
- Checked by eye: the built page, including TeX in a source title.
- Report after: place pages 11. Problems: none. / Relocations: none.
- Next: rotate tracks (ten track-P pages today); then track P for Observables (372).

## 2026-12-12 — Measurement › Observables; track P
- Wrote the place page for Observables, the top track-P candidate (372). It builds on the Hermitian operators and Spectral theorem pages without repeating them:
  - Which operator is which quantity: momentum derived as the generator of translations, \(p=-i\hbar\,d/dx\), through Stone's theorem; likewise rotations, energy and spin.
  - Sequential Stern–Gerlach measurements: z, then x, then z gives half down, the erased value as the mark of non-commuting observables.
  - Whether values exist beforehand: Kochen–Specker, shown with the Mermin–Peres square as the worked example. Row products are \(+I\); the columns give \(+I,+I,-I\), checked numerically; counting the values by row and by column gives opposite signs.
  - Links the site's article on Google's 98.3% magic-square result (classical limit 8/9).
- Place: page true, status paged; Gerlach–Stern (1922), Kochen–Specker (1967), Mermin (1990) and Peres (1990) added to sources. Links Observables and Uncertainty (Quantum Foundations) and the Google contextuality article.
- Checked by eye: the built page; a notation clash between two-qubit labels and a single-qubit product was reworded.
- Report after: place pages 12. Problems: none. / Relocations: none.
- Next: rotate tracks (eleven track-P pages today); then track P for Tensor product (286).

## 2026-12-12 — Mathematical foundations › Tensor product; track P
- Wrote the place page for Tensor product, the top track-P candidate (286). It starts from counting joint outcomes: four distinguishable outcomes, so dimensions multiply rather than add. It then covers the construction (product components \(a_ib_j\), the basis \(\ket{ij}\), inner products that multiply), local tomography as the physical reason (linked to Composite Systems), and the factorisation test \(c_{00}c_{11}=c_{01}c_{10}\) for two qubits (the Bell state fails). Parameter counts are \(2n\) for products against \(2^{n+1}-2\) in general. Operators on parts \(S\otimes T\) (Kronecker product) keep products as products. Worked example: CZ on \(\ket{++}\) gives an entangled state, \(c_{00}c_{11}=-\tfrac14\ne\tfrac14\), regrouped as \((\ket0\ket++\ket1\ket-)/\sqrt2\) to show the correlation.
- Place: page true, status paged; Schrödinger (1935) and Hardy (2001) added to sources. Links Composite Systems (Quantum Foundations) and Multi-Qubit Computation (Quantum Computing).
- Checked by eye: the built page, with its formulas typeset.
- Report after: place pages 13. Problems: none. / Relocations: none.
- Next: rotate tracks (twelve track-P pages today); then track P for Projectors (286).

## 2026-12-12 — Arguments pilot on the 13 paged places
- New layer: `arguments.json` records proof moves, each with `move` (the schema), `instance` (the smallest case where it does all the work), `yields` and `uses` `[place, conclusion, step]` (§A4 Arguments). Roads link terms; an argument links places whose results are proved the same way. The key move of each result was found by splitting the result into question, assumptions, key move, conclusion type and obstruction or witness, then testing candidate steps by deletion, minimal instance and transfer.
- Six moves admitted (at least three places in at least two subfields), covering all 13 paged places:
  - Invariance fixes the form (uniqueness): Born rule, Probability amplitudes, Inner product.
  - Split into a parallel and an orthogonal part (bound): Inner product, Spectral theorem, Born rule.
  - Two computations disagree in sign (impossibility): Hilbert space, Observables, Spectral theorem.
  - Linearity applied to a superposition (impossibility): Linear operators, Quantum teleportation, Superposition.
  - Expand in the basis of what acts (construction): Eigenvalues and eigenvectors, Spectral theorem, Hermitian operators, Observables, State vectors, Tensor product.
  - Cancelling routes (impossibility): Probability amplitudes, Linear operators, Superposition, Born rule.
- They join 29 place pairs, 23 of them with no direct road between them (for example Spectral theorem with Born rule, Linear operators with Quantum teleportation, Hilbert space with Observables).
- Held back, below the bar: the generator move (Stone's theorem), at Hermitian operators and Observables only; and counting parameters or dimensions, at Tensor product, State vectors and Hilbert space, all in Mathematical foundations.
- Builder: `argument_errors` in `check`; `argument_links` feeds a card field `arg` and a **Proved the same way** section on place pages, before "Before this". The card shows it under the same heading, with TeX typeset. Tests in `ArgumentTests`.
- Checked by eye: the Born rule card and the Spectral theorem page.
- Report after: place pages 13. Problems: none. / Relocations: none.
- Next: add the place's moves with each new page (§B7); consider extending `uses` to papers' methods, so that a paper's proof can be linked to the places that share its move.

## 2026-12-12 — Arguments extended to paper methods
- `arguments.json` moves now take `papers`: `[arXiv id, method number, conclusion, step]` (§A4 Arguments). Admission is now at least two places, three results with papers, and two subfields; a paper's subfields come from its places in `crosswalk.json`.
- Read the full methods of about 40 of the 648 paper methods, picked by title and keyword, and kept those whose derivation makes the move. Sixteen paper uses:
  - Two computations disagree in sign: 2610.26465 (row and column signs in every doily grid), 2611.21840 (an all-versus-nothing parity contradiction against shallow classical circuits).
  - Signed routes cancel: 2612.17141 (Sorkin's sum by Möbius inversion), 2611.40785 (exclusion by destructive interference).
  - Apply linearity to a superposition: 2611.23165 (lattice-surgery teleportation), 2612.13839 (phase kickback from a catalyst's eigenstates), 2612.17325 (oblivious amplitude amplification).
  - Split into a parallel and an orthogonal part: 2611.03639 (channel tomography error inside and outside the image), 2611.16398 (Grover's plane and its frozen complement).
  - Expand in the basis of what acts: 2610.36936 (shared eigenbasis as classical dephasing), 2611.09540 (Liouvillian eigenoperators under detailed balance).
- Two moves held back in the pilot are admitted with papers:
  - Read a quantity as the generator of a motion: Hermitian operators, Observables; 2611.13428 (Mandelstam–Tamm for fermionic rotations), 2610.31230 (a conserved quantity changes only through dissipators).
  - Count dimensions on both sides: Tensor product, State vectors; 2611.05317 (Schmidt rank from counting product terms), 2611.21349 (rank counting for unitary orbits), 2612.14414 (a quaternionic dimension count).
- Rejected after reading the derivation: a determinant phase (2611.10481), fermionic reordering signs (2611.25074), a zero-versus-nonzero product (2611.29626), trace-zero orbits (2611.16921), a coherence cycle (2610.35253), and Schur's lemma for "A requirement on every state fixes the form" (2611.08233: symmetry, not a rule tested on one state). That move has no paper yet.
- Shown on place cards and pages after the places, and on each paper's page as **Same move on the map** under the method (`scripts/paper_news.py`). `content/PAPERS.md` asks new papers to be matched against the moves.
- Checked by eye: the Observables card, the Tensor product page, the 2612.13839 paper page. One conclusion that repeated its paper's title was rewritten from the paper's result.
- Report after: place pages 13; 8 moves, 15 places, 16 papers. Problems: none. / Relocations: none.
- Next: match the remaining methods by reading, not by title; new pages bring new moves.

## 2026-12-13 — Remaining paper methods matched against the moves
- Listed all 658 methods of approved papers, today's five included. About 60 were shortlisted by what their technique does, and I read the explanation and maths of each. Kept twelve uses where the derivation itself makes the move:
  - A requirement on every state fixes the form (its first papers): 2611.24603 (fidelity non-decrease near the Bell state pins Kraus operators to \(M\otimes M^{-T}\)), 2611.08233 method 0 (tensor powers fix the only effect proportional to \(|D|^2\); its Schur's-lemma method stays rejected), 2610.31500 (gauge invariance forces the coherent-error form onto gauge-invariant coordinates).
  - Apply linearity to a superposition: 2612.17255 (masking conditions are linear, so they hold on \(\rho-\Phi(\rho)\)), 2611.02819 (acceptance on a superposition must be flat).
  - Expand in the basis of what acts: 2611.03908 (path-Hamiltonian eigenmodes return a particle exactly).
  - Read a quantity as the generator of a motion: 2611.09540 method 0 (\([H,S^\pm]=\mp\Omega S^\pm\)), 2611.09814 (Zeno bound from \(\|[H,P]\|\)).
  - Count dimensions on both sides: 2611.25025 (rank of \(V-\lambda\) across the Clifford hierarchy), 2610.36156 (quadrature nodes against distinct eigenvalue magnitudes).
  - Split into a parallel and an orthogonal part: 2610.28162 (peeling off one Schmidt term), 2610.35838 (perpendicular measurement directions add squared projections).
- Rejected after reading: 2611.25074 method 1 (its sign contradiction is an editorial toy model, not the paper's proof), 2611.29626, 2611.34872 (vanishing or irrational, not a sign), 2611.16456 (a character sum, not routes), 2611.37887, 2612.00315 (algebraic cancellation, not signed routes), 2611.17216, 2610.35253, 2612.04039, 2612.04827, 2611.03639 method 0, 2612.03046, 2611.28361, 2611.19017, 2610.31632, 2610.40158.
- Test fixture `few` in `ArgumentTests` now also clears `papers`, since the first move has papers.
- Checked by eye: the 2611.09814 paper page and the Observables place page (no MathJax errors, no overflow at 390 px).
- Report after: place pages 13; 8 moves, 15 places, 28 papers. Problems: none. / Relocations: none.

## 2026-12-13 — Theorems as places; strategies across fields
- The site owner found the proof moves opaque: they linked textbook facts in the core of the map, not the non-trivial theories that make each topic. Decided: first put each topic's well-known theorems on the map, then connect theorems by the strategies of their proofs.
- Added 461 places of kind `result` inside 342 topics (§A4 Theorems), each with its statement, authors and year, and the original paper or a standard text. Topics that are themselves theorems stand for the theorem and were not duplicated; topics with no well-known theorem (most engineering topics) got none rather than a filler.
- Added `strategies.json` (§A4 Strategies): ten strategies with 59 instances. Light-cone bound (7), Average then concentrate (6), Average over a symmetry group (7), Iterate a map with the threshold at its fixed point (5), Bound the degree of a polynomial (6), Optimize then certify with the dual (6), Positive weights can be sampled (7), Bound the rate then integrate (5), Decouple from the reference (6), Map to a classical statistical-mechanics model (4). Each instance fills every step from its own derivation; each strategy says where the analogy breaks.
- The Layers menu lists Strategies in place of the Proof moves; moves stay on cards and pages, where they explain derivations. Strategy panel at `#strategy=ID`, with the theorems by theorem or step by step; cards and pages show **Strategies used here**.
- Report after: 956 places (461 results); 10 strategies; 8 moves. Problems: none. / Relocations: none.
- Next: theorems for topics added later; strategies whose instances so far lie in one field (polynomial degree) should gain a physics instance before more are added.

## 2026-12-13 — Strategies and moves move into the place card
- The site owner: the menu lists were turning the map into a jungle; strategies and moves should be part of a topic's description, and choosing one should highlight all related topics.
- Removed both lists and the move and strategy panels. A theorem's strategies now appear on its own card and on its topic's card (**Proof strategies**: question, and per theorem a disclosure with its sentence for each step). Choosing a strategy or a move highlights its topics without leaving the card; a chip above the zoom buttons clears it. `#strategy=ID` and `#move=ID` now mean a highlight and combine with `#place=`.
- Report after: 956 places; 10 strategies; 8 moves. Problems: none. / Relocations: none.

## 2026-12-16 — Track L (papers, news, chapters); new papers matched against the moves
- Attached 27 site pages in `crosswalk.json`, each to the most specific place it is about: 22 papers (for example 2612.20522 on Quantum channel capacity and Depolarizing channel, 2612.22763 on Stabilizer simulation and Magic states, 2612.22818 on Reconstructions of quantum theory, 2612.17141 on Born rule, 2612.17294 on Self-correcting quantum memory), three news stories (Google–MIT and IBM investor day on Superconducting qubits, Quantum Echoes on Classical simulation) and two chapters (hardware 16 on Quantum control, tensor-geometry 09 on Multipartite entanglement).
- Left unattached because the map has no place for them (gaps for track E): Petz recovery map (2610.40158), quantum cellular automata (2610.40235), quantum marginal problem (2611.18503), learning time-ordered correlators (2611.30876), masking of quantum information (2612.17255), higher-order maps on unknown unitaries (2612.18264). Policy and funding news (EU Quantum Act, India, New York, Pentagon, UK ProQure, New Mexico), the maths stories (OpenAI abc/Schanuel/ERH, ETH, VP vs VNP, matrix multiplication, Riemann), IBM–Fermilab–NVIDIA scheduling, and the tensor-geometry course apart from chapter 9 have no place either; the course points to a missing "tensor rank and asymptotic spectrum" place.
- Matched the twelve papers approved on 14 and 16 December against the moves, reading each method's derivation. Six uses:
  - Count dimensions on both sides: 2612.18264 method 0 (phase frequencies reach \(\ell\) in at most \(1+\lfloor k/\ell\rfloor\) coordinates), 2612.17690 method 0 (full operator-Schmidt rank leaves a local dissipator nothing to act on).
  - A requirement on every state fixes the form: 2612.22818 method 1 (composition and involution leave only the Petz map).
  - Expand in the basis of what acts: 2612.22763 method 0 (partial swaps diagonal in the Bell basis), 2612.21106 method 0 (Walsh–Hadamard readout of a hidden word).
  - Split into a parallel and an orthogonal part: 2612.22763 method 1 (Clifford averaging kills the component orthogonal to the target).
- Rejected after reading: 2612.17726 (atomic-norm convexity; crossed vectorisation), 2612.18586 (overlap bookkeeping), 2612.18407 (pure-state verification, union bound), 2612.17727 (Fock map to oscillator states is a change of representation, not the move), 2612.21109, 2612.20522, 2612.21033 method 0 (rank one from a vanishing determinant). Twirl-type arguments in 2612.18264 method 1 and 2612.20522 method 1 belong to the strategy "Average over a symmetry group", which takes full step-by-step instances; not added today.
- Checked by eye: the 2612.22763 and 2612.17690 paper pages at 390 px (Same move on the map present, no MathJax errors).
- Report after: 956 places; site pages on no place: chapter 18, course 1, news 12, paper 6. Problems: none. / Relocations: none.
- Next: track E for the six gaps above (Petz recovery map, quantum cellular automata, quantum marginal problem, masking, higher-order maps, tensor rank and asymptotic spectrum); give "Bound the degree of a polynomial" a physics instance; review `suggest-links` (250 title matches).

## 2026-12-18 — Track E for the six gaps; track L (papers, news, tensor-geometry course)
- Added 19 places, all described with sources: six topics and thirteen of their theorems.
  - Quantum channels: Petz recovery map (Petz's sufficiency theorem; universal recovery maps of Junge, Renner, Sutter, Wilde and Winter) and Quantum supermaps (every supermap is a circuit with a memory; conjugating an unknown unitary from \(d-1\) uses).
  - Information protocols: Masking of quantum information (no-masking theorem; no-hiding theorem).
  - Entanglement: Quantum marginal problem (polygon inequalities; generalised Pauli constraints; N-representability is QMA-complete) and Asymptotic tensor rank (Strassen's spectral theorem; quantum functionals).
  - Many-body physics: Quantum cellular automata (index of one-dimensional QCA; classification in two and three dimensions).
- Roads: +7 prereqs, +10 related. No implied prerequisites and no new crowded labels.
- Crosswalk: +27 pages.
  - The six gap papers now sit on their new places (2610.40158, 2610.40235, 2611.18503, 2612.17255, 2612.18264).
  - Ten papers approved on 17 and 18 December are attached: MUBs, Bell inequalities, entanglement distillation, query complexity, channel capacity, entanglement dilution, proofs of quantumness, multipartite entanglement, QMA and entanglement-breaking channels.
  - The D-Wave gate-model sale is on Superconducting qubits, and the matrix-multiplication news on Asymptotic tensor rank.
  - The tensor-geometry course and its chapters 1–8 are on Asymptotic tensor rank.
- Still on no place:
  - 2611.30876 (learning time-ordered correlators).
  - 2612.27196 (unclonable encryption; the map has no unclonable-cryptography place).
  - Policy news (including the BIS export controls) and the maths stories.
  - Ten older course chapters (programming, experiments, consciousness, hardware 17).
- Interface: the card's "On this site" and "Papers and news" lists are now typeset, because 14 paper titles contain TeX and showed raw `\(`.
- Checked by eye: the new regions at z4 and z5, and the twelve new cards at 390 px (no MathJax errors and no overflow after the universal-recovery statement was split).
- Report after: 975 places (474 results); site pages on no place: chapter 10, news 12, paper 2. Problems: none. / Relocations: none.
- Next: match the papers of 17–18 December against the moves; a place for unclonable cryptography (2612.27196); give "Bound the degree of a polynomial" a physics instance; review `suggest-links` (259).

## 2026-12-19 — Field summaries in one form
- Rewrote the six continent summaries to one pattern (§A4 `summary`): what the field is, then how it relates to the others, 31–37 words each. They are also the field descriptions on the homepage. Dropped "on this map" from Quantum mechanics, so the text reads the same wherever it appears.

## 2026-12-19 — Quantum computing learning spine, batch 1
- Rewrote 11 prerequisite lists in Quantum computing so the gates follow the order they are learned in, in preparation for a learning-trajectory layout (positions unchanged; no re-survey). The one-qubit gates Hadamard and phase and the CNOT now need the Pauli gates. Controlled-Z needs CNOT and Hadamard (it is CNOT with Hadamards on the target), and SWAP needs CNOT (three CNOTs). The Clifford group drops the Pauli gates, now implied. Universal gate sets need the Clifford group in place of CNOT (Clifford+T). Product formulas need Hamiltonian simulation. Shor's algorithm also needs quantum arithmetic. Quantum Gibbs sampling also needs phase estimation (quantum Metropolis). Stabilizer codes also need the Knill–Laflamme conditions. Four related links became prerequisites and were dropped from `related`.
- check passes; no redundant prerequisites; report: topics sit 0.58 steps from their rings.

## 2026-12-19 — Quantum computing learning spine, batch 2
- Seven more prerequisite lists in Quantum computing, so its branches follow learning order (positions unchanged). Grover's algorithm needs Deutsch–Jozsa, which introduces the phase oracle between Hadamard layers; query complexity drops Deutsch–Jozsa, now implied through it. Measurement-based computation also needs quantum teleportation (gate teleportation through a cluster state). Code switching also needs color codes, circuit synthesis also needs the Solovay–Kitaev theorem, and the quantum PCP conjecture also needs the Feynman–Kitaev clock; each of these three moved from `related`. Barren plateaus also need unitary designs (McClean et al. 2018).
- Not added: quantum circuits as a prerequisite of the two error-mitigation methods, already implied through the depolarizing channel.

## 2026-12-19 — Learning order in the other fields, batch 3
- Six prerequisite lists outside Quantum computing, where a summary states an order its prerequisites did not record (positions unchanged). Matrix product states need the area law (they describe area-law states efficiently); eigenstate thermalization needs random matrix theory (random off-diagonal elements). Both moved from `related`. The Hubbard model needs band theory, whose prediction of a metal its Mott insulator contradicts. Topological order needs spontaneous symmetry breaking, the order it is defined against. Laser cooling needs the laser, and the laser's related link to it is dropped. Addition of angular momenta needs spin (two spin one-halves), with angular momentum implied. Prerequisites that became implied were removed.
- Reviewed every topic in the five fields that has nothing earlier in its own field; the rest are genuine entry points from quantum mechanics (fidelity, trace distance, photons, the Ising model and so on) and were left as they are.

## 2026-12-19 — Learning order in mechanics, information and matter, batch 4
- Seven prerequisite lists where a summary states an order its prerequisites did not record (positions unchanged). The quantum marginal problem needs multipartite entanglement, and Bell inequalities need the EPR paradox, which they answer; both moved from `related`. Gleason's theorem needs the density operator, its conclusion. Decoherence needs coherence, whose off-diagonal terms it removes. The Bloch sphere needs the density operator (the ball of qubit states). Quantum fields need creation and annihilation operators. Superfluidity needs phonons (Landau's explanation). Prerequisites now implied were removed.
- These fields' prerequisites already followed learning order; the review found few gaps.

## 2026-12-19 — Learning order in communication and technology, batch 5
- Four prerequisite lists in the two other learning-tree fields (positions unchanged). Measurement-device-independent QKD needs single-photon detectors, whose attacks it closes, and neutral-atom qubits need optical tweezers, which hold them; both moved from `related`. Electromagnetically induced transparency needs the laser that drives it, with photons implied. Quantum memories need EIT, the standard memory for photons; EIT's related link to them is dropped.

## 2026-12-19 — Re-survey: learning trees for computing, communication and technology
- Re-surveyed the map on 2026-12-19: to make nearness mean learning order. Quantum computing, Quantum communication and Quantum technology are now laid out as learning trees (§A3): each topic hangs off its main prerequisite in the field and stands one ring outward of it, in its direction, beside the topics that build on the same thing. Mechanics, information and matter keep the onion, where their topics mostly build straight on quantum mechanics and a tree has little order to show.
- Measured as the share of topics whose nearest topic in their field is a learning neighbour (needs it, is needed by it, or needs the same thing): 52 %, from about 48 %. Computing 57 → 66 of 96, communication 5 → 10 of 17, technology 19 → 23 of 42. Prerequisite roads pointing outward fall from 95 % to 87 %: a tree field measures distance by its own learning generations, so a road from a deep quantum-mechanics topic into it can point inward.
- Subfield borders are no longer drawn: in a tree field subfields interleave along learning paths, so they are named by their labels, not walled off. The field order around the circle changed with the new prerequisites (communication and technology now sit between information and computing).
- Every place moved; links by id are unaffected, saved coordinate links land elsewhere. Builder: `resurvey --trees`, `learning_tree`, `tree_positions`, `place_trees`; territories in tree fields are cells among a field's topics.

## 2026-12-19 — Landmark topics: a level between subfields and topics
- The site owner found that every topic appears suddenly at zoom 4. Added a level: the topics most of their field builds on (at least 3 topics of the field need them) now appear at zoom 3, kept a zoom-3 spacing apart; the zoom indicator calls it *Main topics* (§A3). `build.py landmarks` chose 75: 23 in computing, 21 in mechanics, 19 in matter, 7 in information, 4 in technology, 1 in communication. No place moved; only `minzoom` changed from 4 to 3. The check now lets a topic sit one zoom below its kind's default and keeps a topic's usual territory margin for a landmark.


## 2026-12-20 — Topic types: marker colour and shape by what a topic is
- The site owner asked for topics to be told apart by type: quantum signal processing is a small field of its own, the T gate a single gate. Every topic now has a `type` (§A4): 80 areas, 120 methods, 145 objects and 113 principles or effects, assigned by hand from the names and summaries. The check requires it for topics and refuses it elsewhere.
- The marker shows the type by colour and shape (§A6), with a key under *Topics by type* in the Layers menu, and the place card names it ("Topic · area"). Four types rather than five: separate colours for effects and principles could not be told apart under colour-blindness, so they share one. No place moved.

## 2026-12-20 — Areas: which topics belong to which area
- Checked whether generality could be computed from the learning graph: it cannot. The count of topics that depend on a topic measures how foundational it is (Hilbert space 457, the T gate 20, quantum signal processing 1), and 45 of the 80 areas have no dependents. A 3D or relief map built on that count was therefore not adopted.
- New optional topic field `area` (§A4): the area-type topic whose body of work a topic belongs to; areas may nest and may cross fields. Checked; the card shows *Part of the area* and *Topics in this area*.
- Batch 1, areas of quantum computing: 34 memberships, 6 of them from other fields (topological qubits, blind quantum computing, quantum random access codes, Tsirelson's bound, neural-network quantum states, holographic codes). Stabilizer codes has 8 members; 9 of the 24 computing areas still have none, so an area's size reflects the map's coverage until it gains topics inside those areas.
- Batches 2–6 (committed 140ea7e): 56 memberships in the other five fields, as drafted.
- Survey of the 42 areas left without member topics. 33 of them already held 1–3 results (the glued-trees speed-up under quantum walks, the KLM theorem under linear optics), so candidates that exist as results were left out. Added 95 topics, each `described` with a summary and sources: 4 in mechanics, 14 in information, 12 in communication, 22 in computing, 19 in technology, 24 in matter and fields. 92 belong to an area; atom interferometry, fractionalization and quasiparticles reach beyond any one area and belong to none. Effective field theory, quantum dots and quantum illumination were given an area. Every area now has at least one member topic; 185 topics belong to an area.
- The new topic for Rydberg atoms is `rydberg-states`, because `rydberg-atoms` is a former id of Neutral-atom qubits. Minimum-error discrimination starts at zoom 5, where its label is not crowded. `landmarks` now picks 84 landmark topics (75 before). No existing place moved. The learning-neighbour share is 46 % (52 % at the 2026-12-19 survey), within the 10-point margin before a re-survey is due.
- Verified the 168 sources of the 95 new topics: journal references against Crossref (title, journal, volume, page, year), the LIPIcs paper against DataCite, and the six arXiv identifiers against arXiv; all were correct. Checked the numbers and current-state claims against the papers and the site's AI-claims feed, and corrected four summaries: QAC0 (the parity question it called open was settled in 2026, `openai-parity-qac0`), topological gap protocol (Legg's reanalysis, arXiv 2025 and Nature 2026), Kitaev honeycomb model (its gapped abelian phase was missing), ZX-calculus (completeness came from rules added after 2011).

## 2026-12-20 — Districts: an area drawn on the map
- The site owner asked for the areas to be drawn as districts. Topics are placed by learning order, so an area's topics mostly lie apart: of the 68 areas with members in their own field, 16 form one connected region, and members typically sit 2 to 11 topic spacings from their area. Always-on districts or outlines would read as noise or misstate membership, and clustering them would need a re-survey; the site owner chose districts drawn on selection.
- Selecting an area, or a member, shades the cells of the area and every topic inside it (nested areas and other fields included) in the area colour, draws a dotted link from each topic to its area, and labels them all; the card gains a button that frames the whole area. Built into `districts.json` (63 KB), loaded on the first selection that needs it, so the card files grow by under 1 %. Checked at desktop and phone widths, in light and dark.

## 2026-12-20 — Quantum programming languages and SDKs
- The site owner asked for more detail on quantum programming languages and SDKs. Added 19 places in Programming and compilation, every source checked against Crossref, arXiv or DataCite before writing: a topic, Quantum software development kits (object, in the area of quantum programming languages); six concepts under Quantum programming languages, the first concepts on the map (QRAM model, linear types for qubits, quantum lambda calculus, uncomputation, quantum control flow, circuit description languages); five languages as platforms under it (QCL, Quipper, Q#, QWIRE, Silq); five SDKs under the new topic (Qiskit, Cirq, PennyLane, tket, CUDA-Q); and OpenQASM and Quil under Quantum intermediate representations. The names that were aliases of the language and representation topics are now places of their own, so the aliases were removed. No existing place moved.

## 2026-12-20 — Quantum error correction in detail
- The site owner asked for more detail on quantum error correction. Added 24 places in Quantum error correction, every source checked against Crossref or arXiv before writing. Three topics: Concatenated codes, Floquet codes (in the area of stabilizer codes) and Approximate quantum error correction. Seven concepts: code distance and logical operators under Logical qubits, degenerate codes under the Knill–Laflamme conditions, flag qubits and noise models under Syndrome measurement, erasure conversion under Leakage, break-even under Bosonic codes. Ten named codes: repetition, Shor and five-qubit codes under Stabilizer codes; Steane and quantum Reed–Muller codes under CSS codes; the XZZX surface code; the heavy-hexagon code; lifted product codes; binomial codes; the honeycomb code under Floquet codes. Four decoders under Decoding: union-find, BP+OSD, tensor-network and neural-network decoders.
- Names that were aliases of broader places and are now places of their own were removed from those aliases (Shor code, Steane code, heavy-hexagon code, flag qubits, code distance, erasure conversion, binomial codes, break-even, and the two LDPC code families added earlier). A place's prerequisites may not name its own parent, so those were dropped. No existing place moved.

## 2026-12-22 — Unclonable cryptography; implied prerequisites; papers of 18–21 December
- Expansion, Quantum cryptography: 14 places on cryptography from no-cloning, every source checked against Crossref, DataCite or arXiv before writing. An area, Unclonable cryptography, to which Quantum money now belongs; topics Quantum copy protection, Unclonable encryption, Certified deletion, Quantum lightning and One-shot signatures in that area, and Monogamy-of-entanglement games (in no area, since QKD and position verification use it too; position verification now names it as related). Concepts: public-key quantum money under Quantum money, secure software leasing under copy protection, coset states under the area. Results: the BB84 monogamy game value \((\tfrac12+\tfrac1{2\sqrt2})^n\) (Tomamichel et al. 2013), no copy protection for every unlearnable class (Ananth and La Placa 2021), certified deletion for any encryption (Bartusek and Khurana 2023), one-shot signatures from iO and LWE (Shmueli and Zhandry 2025). No existing place moved.
- Not written: a result for the anticommuting unclonable-bit attack (2612.27196), a week-old preprint; the paper is attached to Unclonable encryption instead. Quantum lightning's summary does not say whether Zhandry's degree-2 polynomial candidate has been broken: Roberts (EUROCRYPT 2021) analysed it, but its abstract could not be read.
- Improvement: removed the 14 prerequisites the report listed as implied by another one (now 0).
- Track L: attached 13 papers (2611.30876, 2612.27196, and the eleven approved on 20 and 22 December other than 2612.31200) and two stories (IBM silicon spin error correction → semiconductor spin qubits; Microsoft PQC transition → post-quantum cryptography). Left unattached: 2612.31200 (simultaneous state extensions on quantum logics; the map has no place for quantum logic), and twelve policy, funding and mathematics stories.
- Checked by eye: the region at z4 and z5 at 1400 px, and four new cards at 390 px (no MathJax errors, no overflow).
- Next: a place for quantum logic (orthomodular lattices, Birkhoff–von Neumann) so 2612.31200 has a home; give "Bound the degree of a polynomial" a physics instance; review `suggest-links` (275).

## 2026-12-24 — Mathematical foundations › elementary linear algebra; courses layer
- Asked by the site owner after the Qubit Mechanics outline showed chapters 1 and 3 had no places. Added 12 topics under Mathematical foundations, each `described` with a summary and sources (Axler, Linear Algebra Done Right; Halmos; Nielsen and Chuang §2.1): complex numbers, vector spaces, bases and dimension, orthonormal bases, Gram–Schmidt process, outer product, matrix representation of operators, change of basis, adjoint, kernel and range, trace, determinant. `place` gave positions to the 12 only; no existing place moved.
- Roads run among the new topics and into them from existing ones (linear operators, inner product, Dirac notation); none were added to existing places. Hilbert space stays the centre with no roads in: making it need vector spaces would raise every topic's step count by two. Whether the core should start from complex numbers is a question for the next re-survey.
- The crosswalk attaches Qubit Mechanics chapters 1–3 to the new topics. The courses layer now reads `education/<course>/outline.md` (first: Qubit Mechanics, 28 section stops) and shows a chosen course's page and sections in the Layers panel and on its stops' cards.

## 2026-12-24 — A page for every place; addresses without coordinates
- Every place on the map (1139, the six fields included) now has a page, generated from the map data; the 13 written pages add their bodies as before. Each page leads with a figure: the place's roads read downwards, or, with no roads, the place among the places of its region at their map positions. `places/index.html` lists every place by field and subfield, linked from the map's directory.
- Formatting only: seven summaries had inline formulas wider than a phone (Araki–Lieb inequality, Bell inequalities, Fawzi–Renner recovery, GKLS theorem, hypothesis-testing relative entropy, Lindblad equation, Petz recovery map); each formula is now display math. The entropy line of the spectral theorem page likewise. No wording changed; no place moved.
- The map's address names what is shown (`#place=…`, `#layers=…`) and keeps the position in the history entry; old `#@x,y,zz` addresses still work.

## 2026-12-25 — Field figures; the place registry split by field; the dataset's licence
- The six field pages lead with the field as the map draws it: the coastline, every place in the field at its position, and the subfields named, each a link.
- `search.json` is now `search/<continent>.json`, one file per field, each named in the page with its own hash so that an unchanged field stays cached; the map fetches all six together and merges them, so search, selection and layers behave as before. The budget now limits each file (200 KB gzip) and their sum, what the first search loads (320 KB). No place moved.
- The dataset in `quantum-map/data/` is released under CC BY 4.0; each file names the licence and a credit line.

## 2026-12-25 — Foundations › Quantum logic; track L (papers of 22–25 December)
- Expansion, Foundations: an area, Quantum logic (Birkhoff and von Neumann 1936), with two concepts, Orthomodular lattices and Effect algebras (Foulis and Bennett 1994), and two results, Piron's representation theorem and Solèr's theorem (1995). Five places rather than a full batch: the region is small and the previous log asked for exactly this home for 2612.31200. Sources checked against Crossref, except Piron's 1964 paper and his 1976 book, which Crossref does not hold; Holland's 1995 review, which does, states Piron's theorem and is cited with the book. `place` gave positions to the five only; no existing place moved. Foundations is 98 % full, so the new places appear a zoom later than their kind suggests.
- Track L: attached the thirteen papers approved on 23 and 25 December, among them 2612.31200 → Quantum logic, the two Bell papers → Bell inequalities (and POVMs for the Werner-state bound), and the two entanglement-measure papers → Entanglement measures; and the Quantum Hardware chapter on processor architecture → Photonic interconnects. Left unattached: five chapters that are introductions, capstones or practicums, and thirteen policy, funding and mathematics stories, as before.
- Checked by eye: the region at z4, z5, z6 (both themes) and z8 at 1400 px; the five place pages render at 1300 and 390 px with no problems.
- Next: give "Bound the degree of a polynomial" a physics instance; review `suggest-links` (316); a place for decoded quantum interferometry (2612.37077 sits on Hamiltonian simulation for now).

## 2026-12-25 — Quantum computing › Quantum algorithms, second batch; Classical linear codes
- Expansion, Quantum algorithms: five topics and seven results. Topics: Decoded quantum interferometry (Jordan et al. 2025), with Optimal polynomial intersection as its result; Qubitization (Low and Chuang 2019); Hidden shift problem (van Dam, Hallgren and Ip 2006), with the Shifted Legendre symbol problem; Quantum algorithms for differential equations (Berry 2014), with the linear case to polylogarithmic precision (Berry, Childs, Ostrander and Wang 2017) and Carleman linearisation of dissipative equations (Liu et al. 2021); Approximating the Jones polynomial (Aharonov, Jones and Landau 2009; BQP-hardness, Aharonov and Arad 2011). Results under existing topics: Hallgren's algorithm for Pell's equation (Hidden subgroup problem), Ambainis's element distinctness algorithm (Quantum walks), NAND-tree evaluation (Continuous-time quantum walks).
- Expansion, Quantum error correction: Classical linear codes, the prerequisite that decoded quantum interferometry and CSS codes share; CSS codes now need it. Every source checked against Crossref (the NAND-tree paper by DOI); a quantum-counting result was left out because its source could not be confirmed. `place` gave positions to the 13 only; no existing place moved. In the onion, Classical linear codes and Approximating the Jones polynomial sit among Computational models, the ring their prerequisites (vector spaces, quantum circuits) give them.
- Track L: 2612.37077 and 2611.12718 → Decoded quantum interferometry (each keeping its earlier place), 2610.32693 → also Ambainis's element distinctness algorithm, 2610.39541 → also Quantum algorithms for differential equations. The Quantum Algorithms outline names Ambainis's algorithm at 6.4.2 and Qubitization at 8.2.2.
- Place pages: labels in the locator and field figures were sized as a flat 0.55–0.56 em per character, so a long or semibold name could leave the frame (Optimal polynomial intersection; Quantum Cramér–Rao bound on the Braginsky page). `text_width` now sums per-character widths measured from the figures' system-ui face, regular and semibold, with 4 % to spare. All 533 pages with a locator figure and the six field pages render with no problems at 1300 and 390 px in both themes.
- Strategy "Bound the degree of a polynomial" gains its first instance outside Quantum computing: the Heisenberg limit, where after \(N\) uses of a phase shift every amplitude is a trigonometric polynomial of degree \(N\) and Bernstein's inequality bounds how fast the state can change (van Dam et al. 2007, added to the Heisenberg limit's sources). Its `breaks` now says the count sees only noiseless uses.
- Track L, `suggest-links` reviewed (316 before, 274 after): 41 pages moved to a more specific place or gained one. Among them four information-causality papers (on Bell inequalities only), MIP* = RE (paper and article) → the MIP* = RE result, the two monogamy-game papers → Monogamy-of-entanglement games, the four-dimensional toric code and lifted-product papers → those codes, the PQC statements article → Post-quantum cryptography (was Shor's algorithm), three transversal-T papers → also T gate, and the course chapters Logical Operators and Code Distance, Purification and Open Systems, Quantum Functionals and Qiskit Aer. What remains are matches on a course's own name in every chapter title and broad words (entanglement, measurement, dimension), which §A6 says not to follow.
- Gaps seen while linking (track E): magic-state cultivation (2611.22035 sits on Magic states for now) and lattice problems (the ML-KEM attack article sits on ML-KEM).
- Seen, not changed: at z6 the label of Phase estimation runs into the subfield name Quantum algorithms (both existing).
- Next: `suggest-links` could skip a course's own name in its chapter titles, which is most of what remains.

## 2026-12-25 — Quantum computing › Fault tolerance; Quantum communication › Post-quantum cryptography
- Expansion, Fault tolerance: three topics, Magic-state cultivation (Gidney, Shutty and Jones 2024), Single-shot error correction (Bombín 2015) and Code deformation (Bombín and Martin-Delgado 2009), and five results: Knill's postselected threshold (2005), Distillation is cheaper than assumed (Litinski 2019), Universality by gauge fixing (Paetznick and Reichardt 2013, under Code switching), Topological fault tolerance in cluster states (Raussendorf, Harrington and Goyal 2007, under Measurement-based computation) and RSA-2048 resource estimates (Gidney and Ekerå 2021; Gidney 2025, under Resource estimation).
- Expansion, Quantum cryptography: Lattice problems, ML-DSA (FIPS 204), Code-based cryptography (McEliece 1978; HQC, selected 2025), Isogeny-based cryptography, and the Castryck–Decru attack on SIDH. ML-KEM now needs Lattice problems; Code-based cryptography needs Classical linear codes, added this morning; Isogeny-based cryptography is related to Kuperberg's algorithm and the hidden shift problem, through which a quantum computer attacks CSIDH. Lattice problems records that Chen's 2024 claim of a polynomial-time quantum algorithm for learning with errors was withdrawn (IACR ePrint 2024/555, note of 18 April 2024).
- Sources checked against Crossref; the three that are not there were checked at their own archives (arXiv 2409.17595 and 2505.15917; ePrint 2024/555). The two December cultivation papers are cited with their authors from the site's paper records. `place` gave positions to the 13 only; no existing place moved.
- Track L: 2611.22035 → Magic-state cultivation (was Magic states) and 2611.24852 → Magic-state cultivation (was Magic-state distillation); the two RSA-2048 Toffoli-count papers → RSA-2048 resource estimates (was Resource estimation); the ML-KEM attack article → also Lattice problems.
- Checked by eye: both regions at z4, and Quantum cryptography at z5 in the dark theme; the 13 place pages render at 1300 and 390 px with no problems.
- `suggest-links` no longer matches a course's own name, which every chapter label carries in brackets: 274 suggestions become 217, all of them broad title words left for review.

## 2026-12-25 — Quantum communication › Quantum networks; two QKD methods
- Expansion, Quantum networks (19 places, the smallest subfield): four topics, Quantum network stack (Dahlberg et al. 2019), Distributed quantum sensing (Proctor, Knott and Dunningham 2018; Guo et al. 2020), Network nonlocality (Branciard, Gisin and Pironio 2010; Tavakoli et al. 2022) and Spin–photon interfaces (Atatüre et al. 2018); and eight results: A quantum network of clocks (Kómár et al. 2014), Real quantum theory can be falsified (Renou et al. 2021), Entanglement percolation (Acín, Cirac and Lewenstein 2007), Single-photon heralding (Cabrillo et al. 1999; Humphreys et al. 2018), Memory entanglement over deployed fibre (Knaut et al. 2024; Liu et al. 2024), A three-node quantum network (Pompili et al. 2021; Hermans et al. 2022), Three generations of quantum repeaters (Muralidharan et al. 2016) and Memory-enhanced quantum communication (Bhaskar et al. 2020).
- Expansion, Quantum cryptography: Quantum conference key agreement (Murta et al. 2020) and Twin-field QKD (Lucamarini et al. 2018; 1,000 km, Liu et al. 2023). Network nonlocality sits in Quantum networks because Foundations, where Bell inequalities is, is full.
- Every source checked against Crossref; author lists confirmed there. `place` gave positions to the 14 only; no existing place moved. Twin-field QKD lies on the outer ring of Quantum communication, five prerequisite steps out.
- Track L: 2610.35838 (tripartite sources) → Network nonlocality (was Bell inequalities); 2611.20866 (randomized routing) → also Network nonlocality.
- Checked by eye: the region at z4 around Quantum networks and around Twin-field QKD; the 14 place pages render at 1300 and 390 px with no problems.

## 2026-12-25 — Quantum matter and fields › Quantum chemistry; DMRG
- Expansion, Quantum chemistry (18 places before): six topics, Basis sets (Boys 1950; Dunning 1989), Møller–Plesset perturbation theory (1934), Multireference methods (CASSCF, Roos, Taylor and Siegbahn 1980), Hückel method (1931), Fermion-to-qubit mappings (Bravyi and Kitaev 2002; Seeley, Richard and Love 2012) and Quantum algorithms for chemistry (Aspuru-Guzik et al. 2005; McArdle et al. 2020; Bauer et al. 2020); two concepts, Electron correlation and Chemical accuracy; and five results: Kohn–Sham equations (1965), Molecular energies by phase estimation, FeMoco resource estimates (Reiher et al. 2017; Lee et al. 2021), No evidence yet of exponential advantage for ground states (Lee et al. 2023) and Vibronic spectra by boson sampling (Huh et al. 2015).
- Expansion, Many-body physics: Density-matrix renormalization group (White 1992; Chan and Sharma 2011), missing until now although Matrix product states named it.
- Sources checked against Crossref, the 1931, 1989 and 2015 papers by DOI; the two concepts cite Szabo and Ostlund and Helgaker, Jørgensen and Olsen. `place` gave positions to the 14 only; no existing place moved.
- Track L: no paper or article is about these places yet.
- Checked by eye: the region at z4; the 14 place pages render at 1300 and 390 px with no problems.

## 2026-12-25 — Quantum information › Characterization and benchmarking
- Expansion (16 places before): five topics, Hamiltonian learning, Pauli noise learning (Flammia and Wallman 2020), Randomized compiling (Wallman and Emerson 2016), Cross-entropy benchmarking (Boixo et al. 2018; Arute et al. 2019) and Randomized measurements (Elben et al. 2023); one concept, Quantum volume (Cross et al. 2019); and eight results: Learning a Hamiltonian from its thermal state (Anshu et al. 2021), Heisenberg-limited Hamiltonian learning (Huang, Tong, Fang and Su 2023), Cycle benchmarking (Erhard et al. 2019), The learnability of Pauli noise (Chen et al. 2023), Interleaved randomized benchmarking (Magesan et al. 2012), Rényi entropy from randomized measurements (Brydges et al. 2019), Gates below a rigorous threshold (Blume-Kohout et al. 2017, under Gate set tomography) and Volumetric benchmarks (Proctor et al. 2022, under Quantum volume).
- Every source checked against Crossref. `place` gave positions to the 14 only; no existing place moved.
- Track L: 2610.31500, on how Markovian errors enter benchmarking decays, → Randomized benchmarking (was Random circuit sampling).
- Checked by eye: the region at z4; the 14 place pages render at 1300 and 390 px in both themes with no problems.

## 2026-12-25 — Quantum communication › Communication platforms
- Expansion (10 places before): five topics, Quantum hacking (Xu et al. 2020), Entangled photon sources, Superconducting nanowire single-photon detectors (Gol'tsman et al. 2001), Integrated quantum photonics (Wang et al. 2020) and QKD networks (trusted nodes; Peev et al. 2009); and nine results: Photon-number-splitting attack (Brassard et al. 2000), Trojan-horse attack (Gisin et al. 2006), Polarisation-entangled pairs from crossed cones (Kwiat et al. 1995), 98 % detection efficiency at 1550 nm (Reddy et al. 2020), Near-optimal quantum-dot photon sources (Somaschi et al. 2016), A space-to-ground QKD network (Chen et al. 2021), QKD over 421 km of fibre (Boaron et al. 2018), and the Micius results Entanglement over 1,200 km (Yin et al. 2017) and Satellite-to-ground QKD (Liao et al. 2017), the first results under the satellite topics.
- Every source checked against Crossref, four by DOI. `place` gave positions to the 14 only; no existing place moved.
- Track L: 2610.37296 (a bound on information leakage, side channels included) → also Quantum hacking; the SC26 quantum-safe network article → QKD networks and Post-quantum cryptography (was QKD and Optical fiber links).
- Checked by eye: the region at z4; the 14 place pages render at 1300 and 390 px in both themes with no problems.

## 2026-12-25 — Roadmap R1: a standing for every result
- Decided by the site owner: six standings, for results only (§A4 Places, `standing`): proved, conditional (with `assumes`), demonstrated, announced, conjectured, refuted. `check` requires one on every result and refuses it elsewhere; cards, place pages and the dataset show it, and a conditional result says what it assumes.
- All 523 results labelled from their summaries and sources: 486 proved, 23 demonstrated (experiments such as the Micius results, the below-threshold memory and flux quantization, and published numerical studies such as the FeMoco and RSA-2048 estimates and Knill's threshold), 7 conditional (boson-sampling hardness, Mahadev's verification, Imbrie's MBL proof, one-shot signatures, the copy-protection no-go, the challenge to the extended Church–Turing thesis, bulk reconstruction in AdS/CFT), 6 conjectured (Zauner, Maldacena, Bohigas–Giannoni–Schmit, the ETH ansatz, the Haldane gap, GRW collapse as a proposal awaiting test), 1 announced (the Chen–Kastoryano–Gilyén Gibbs sampler, preprint only). Theorems later confirmed by experiment stay proved; the premises of no-go arguments are not conditions.
- Sources: three classics that cited only a preprint gained a refereed one (Coppersmith's QFT circuit → Nielsen and Chuang ch. 5; QAOA's adiabatic limit → Zhou et al. 2020; Gottesman–Chuang signatures → Pirandola et al. 2020); the barren-plateau simulability paper now cites its Nature Communications version (2025). No place moved.
