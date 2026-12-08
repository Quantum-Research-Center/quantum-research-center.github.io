# Quantum map log

One entry per session, newest last (content/quantummap.md §B9).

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
