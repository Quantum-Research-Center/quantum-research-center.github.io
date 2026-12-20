#!/usr/bin/env python3
"""Execute the course notebooks in the pinned environment and store their outputs.

Run with the course's virtual environment (see TESTING.md). Each notebook runs top to bottom
in a fresh kernel; a cell that raises an error fails the run. Cells tagged skip-execution
are not run: the Gates animation, and the Runtime cells that need an IBM account. Nothing
is ever submitted to quantum hardware.

    python education/programming/checks/execute_notebooks.py [NAME ...]
"""
from pathlib import Path
import importlib.metadata
import json
import os
import sys

import nbformat
from nbclient import NotebookClient

root = Path(__file__).resolve().parents[1]
# Some Linux Python 3.14 processes exhaust static TLS before Aer loads OpenMP; the kernel
# inherits this preload of the library bundled with the installed Aer distribution.
if sys.platform.startswith('linux'):
    bundled = Path(importlib.metadata.distribution('qiskit-aer').locate_file('qiskit_aer.libs'))
    candidates = sorted(bundled.glob('libgomp*.so*'))
    if candidates:
        os.environ['LD_PRELOAD'] = str(candidates[0])
os.environ.setdefault('MPLBACKEND', 'module://matplotlib_inline.backend_inline')

names = sys.argv[1:]
paths = [p for p in sorted((root / 'notebooks').glob('*.ipynb')) if not names or p.stem in names]
for path in paths:
    nb = nbformat.read(path, as_version=4)
    client = NotebookClient(nb, timeout=900, kernel_name='python3', resources={'metadata': {'path': str(path.parent)}},
                            skip_cells_with_tag='skip-execution')
    client.execute()
    nbformat.write(nb, path)
    print(f'PASS: {path.name}', flush=True)
print(f'Executed {len(paths)} notebooks; no hardware jobs were submitted.')
