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
