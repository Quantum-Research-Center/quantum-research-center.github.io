#!/usr/bin/env python3
"""Run every test module in tests/ at once, one process per module, longest first.

The modules are independent, so the run takes about as long as the slowest one (the map's browser tests)
instead of the sum of all of them. Prints one line per module, then the output of any that failed.
Usage: python3 scripts/run_tests.py [MODULE ...]   (quantum_map or tests.test_quantum_map; default: every tests/test_*.py)
"""
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Slowest first, so they start at once and the short ones fill the gaps.
SLOW = ['quantum_map', 'map_budgets', 'news_articles', 'build']


def run(module):
    start = time.time()
    result = subprocess.run([sys.executable, '-m', 'unittest', f'tests.test_{module}'], cwd=ROOT,
                            capture_output=True, text=True)
    return module, result.returncode, time.time() - start, result.stdout + result.stderr


def main():
    modules = [a.removeprefix('tests.').removeprefix('test_') for a in sys.argv[1:]] or sorted(p.stem[5:] for p in (ROOT / 'tests').glob('test_*.py'))
    modules.sort(key=lambda m: SLOW.index(m) if m in SLOW else len(SLOW))
    failed = []
    with ThreadPoolExecutor(max_workers=min(len(modules), os.cpu_count() or 4)) as pool:
        for module, code, seconds, output in pool.map(run, modules):
            print(f'{"ok    " if code == 0 else "FAILED"} {seconds:5.0f} s  test_{module}', flush=True)
            if code:
                failed.append((module, output))
    for module, output in failed:
        print(f'\n=== test_{module} ===\n' + '\n'.join(output.splitlines()[-40:]))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
