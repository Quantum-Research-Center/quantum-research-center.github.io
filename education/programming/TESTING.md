# Tested notebooks

The course's chapters are generated from the lecture notebooks in `notebooks/`. All 18
notebooks were executed top to bottom in fresh kernels with Python 3.14.4 on Linux x86_64,
using Qiskit 2.6.0, Aer 0.17.2, IBM Runtime 0.50.0, and qiskit-algorithms 0.4.0. Direct
dependencies are pinned in `requirements.txt`; the full environment is in `requirements-lock.txt`.

From the repository root:

```sh
python3 -m venv .venv-quantum
source .venv-quantum/bin/activate
python -m pip install -r education/programming/requirements.txt
python education/programming/checks/execute_notebooks.py   # run every notebook, store outputs
python education/programming/notebook_pages.py             # notebooks -> content/*.html, chapters.json
python3 education/programming/build.py                     # render the course pages
```

`execute_notebooks.py` fails if any cell raises an error. Outputs are stored in the
notebooks, so the pages show what the code actually produced. Random results (oracles chosen
at random, sampled counts) differ between runs.

## Not executed

- In Chapter 3, the `visualize_transition` animation (Jupyter only).
- In Chapter 17, the cells that need an IBM Quantum account: saving credentials, opening the
  service, transpiling for a real backend, submitting, and reading results. They were
  reviewed against the Runtime 0.50 API but **not run**, and no hardware results are shown.
  No credentials are included.

## Corrections to the lecture notebooks

Clear errors were corrected and deprecated code updated so that every cell runs: the
teleportation Z correction acts on Bob's qubit; Grover's cos(θ/2) = √((N − M)/N);
Rz and the phase gate are distinguished; β₁₁ = (|01⟩ − |10⟩)/√2;
the phase-estimation target phase and `UCRXGate` qubit order; the order-finding unitarity
argument and exponent; the depolarizing and thermal-relaxation formulas; the FRQI
probability; several history dates; and Runtime's deprecated `SamplerV2`/`EstimatorV2`,
`QFT`, `configuration()` and `properties()` replaced by current interfaces.

## Environment notes

- Linux Aer loading: the tested process reported `cannot allocate memory in static TLS
  block` when importing Aer. The runner preloads the OpenMP library bundled with the installed
  Aer distribution into the kernel's process only.
- Qiskit's device maps (`plot_gate_map`, `plot_circuit_layout`, `plot_coupling_map`) call
  Graphviz's `neato`. On Ubuntu it is in the package `libgvplugin-neato-layout8`.
