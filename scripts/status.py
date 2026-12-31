#!/usr/bin/env python3
"""The state of the site and its parts, one line each: the last deploy, and what this machine has not yet pushed.

A failed deploy is silent on the site, which keeps serving the last good version, so the daily routine (qrc.md) starts
here. It reads GitHub's public record of runs, so it needs the network and no login.

    python3 scripts/status.py             exits 1 when a deploy failed or could not be read
    python3 scripts/status.py --wait      waits until this checkout's last commit is deployed (scripts/push_all.sh)
"""
import json
import subprocess
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from components import COMPONENTS

ROOT = Path(__file__).resolve().parents[1]
ORG = 'Quantum-Research-Center'
# checkout beside this one -> (repository, the workflow that publishes it)
REPOSITORIES = {'quantumresearchcenter': ('quantum-research-center.github.io', 'checks.yml'),
                **{name: (name, 'pages.yml') for name in COMPONENTS}}


def deploy(name):
    """(is it well, what to say) about the newest run of the workflow on main."""
    repository, workflow = REPOSITORIES[name]
    url = f'https://api.github.com/repos/{ORG}/{repository}/actions/workflows/{workflow}/runs?branch=main&per_page=1'
    try:
        request = urllib.request.Request(url, headers={'User-Agent': 'qrc-status/1.0'})
        with urllib.request.urlopen(request, timeout=20) as reply:
            run = json.load(reply)['workflow_runs'][0]
    except (OSError, ValueError, KeyError, IndexError) as problem:
        return False, f'deploy unknown ({problem})'
    state = run['conclusion'] or run['status']
    text = f'{state} {run["head_sha"][:7]} {run["created_at"][:16].replace("T", " ")} UTC'
    well = state in ('success', 'queued', 'in_progress', 'waiting', 'pending')
    return well, text if well else f'{text}  {run["html_url"]}'


def local(name):
    """What the checkout holds that GitHub does not, as far as the last fetch knows."""
    folder = ROOT if name == ROOT.name else ROOT.parent / name
    done = subprocess.run(['git', '-C', str(folder), 'status', '--porcelain', '--branch'], capture_output=True, text=True)
    if done.returncode:
        return 'no checkout'
    branch, *files = done.stdout.splitlines()
    ahead = branch.partition('[')[2].rstrip(']')
    return ', '.join(filter(None, [ahead, f'{len(files)} uncommitted' if files else ''])) or 'in step'


def wait(minutes=15, pause=20):
    """Wait for the site's deploy of the commit checked out here; whether it succeeded. A poll every 20 seconds stays
    within what GitHub allows without a login."""
    commit = subprocess.run(['git', '-C', str(ROOT), 'rev-parse', '--short=7', 'main'], capture_output=True, text=True).stdout.strip()
    print(f'Waiting for the site to deploy {commit}', flush=True)
    end = time.monotonic() + minutes * 60
    while True:
        well, text = deploy(ROOT.name)
        if f' {commit} ' in f'{text} ':
            if text.startswith('success') or not well:
                print(text)
                return well
        if time.monotonic() >= end:
            print(f'Not deployed after {minutes} minutes; the newest run: {text}')
            return False
        time.sleep(pause)


def main():
    if sys.argv[1:] == ['--wait']:
        sys.exit(0 if wait() else 1)
    with ThreadPoolExecutor() as pool:
        deploys = list(pool.map(deploy, REPOSITORIES))
    for name, (_, text) in zip(REPOSITORIES, deploys):
        print(f'{name:22} {local(name):28} {text}')
    sys.exit(0 if all(well for well, _ in deploys) else 1)


if __name__ == '__main__':
    main()
