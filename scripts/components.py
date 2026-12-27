#!/usr/bin/env python3
"""The site's components that live in their own repositories (see qrc.md), and their manifests.

A component repository is served by GitHub Pages under the site, at <site>/<mount>/. It builds its pages inside the
site's frame (assets/shell.json, written by scripts/news_articles.py) and publishes qrc.json, its manifest: every page
it serves, and for each tool, game, article or course page the places of the quantum map it is about. The site keeps
a copy of each manifest in content/components/<name>.json and reads only that copy, so its build never needs the
network or the other repository: the map places the component's pages, place pages list them, and check_site.py
accepts links into the component exactly when the manifest lists the page.

    python3 scripts/components.py fetch [NAME]   refresh the copies, from a checkout beside this one, else the live site
    python3 scripts/components.py link [NAME]    link each checkout in as <mount>/ (git-ignored), for a local preview
    python3 scripts/components.py check          every manifest is well formed and names only places on the map
"""
import argparse
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COPIES = ROOT / 'content/components'
SITE = 'https://quantumresearch.center'
# name: the repository (a checkout beside this one has the same name) and the folder the site serves it under.
# 'moved': the site's old folders whose pages now live in the component, each with the component folder that holds
# them now; 'fronts': the site's old list pages, which now forward to the component's front page.
COMPONENTS = {'software': {'mount': 'software', 'moved': {'tools/': 'tools/', 'games/': 'games/'},
                           'fronts': ('tools/index.html', 'tools/list.html', 'games/index.html')},
              'education': {'mount': 'education'},  # served at the address the courses always had
              'research': {'mount': 'research', 'moved': {'references/': 'references/'}},  # the bibliography moved under research/
              'news': {'mount': 'news', 'moved': {'ai-problem-claims/': 'ai-problem-claims/'}}}  # the AI claims register moved under news/
CONTRACT = 1
KINDS = {'list', 'tool', 'game', 'course', 'chapter', 'page', 'category', 'question', 'theorem', 'news', 'paper'}


def manifests(root=ROOT):
    """name -> the site's copy of that component's manifest."""
    found = {}
    for name in COMPONENTS:
        path = root / 'content/components' / f'{name}.json'
        if path.is_file():
            found[name] = json.loads(path.read_text())
    return found


def pages(root=ROOT):
    """Every page the components serve, as site paths (software/tools/x.html), with its manifest entry."""
    return {f'{m["mount"]}/{p["href"]}': p for m in manifests(root).values() for p in m['pages']}


def served(root=ROOT):
    """Every site path the components serve that a page may link: their pages, and the files their manifests list
    (feeds, data) under 'files'."""
    out = set(pages(root))
    for m in manifests(root).values():
        out |= {f'{m["mount"]}/{f}' for f in m.get('files', [])}
    return out


def fronts(root=ROOT):
    """name -> the site path of the component's front page."""
    return {name: f'{m["mount"]}/{m["front"]}' for name, m in manifests(root).items()}


def forwards(root=ROOT):
    """old site path -> the component page it moved to, for every page that left the site for a component."""
    found = {}
    for name, m in manifests(root).items():
        spec = COMPONENTS[name]
        for p in m['pages']:
            for old, new in spec.get('moved', {}).items():
                if p['href'].startswith(new):
                    found[old + p['href'][len(new):]] = f'{m["mount"]}/{p["href"]}'
        found.update({old: f'{m["mount"]}/{m["front"]}' for old in spec.get('fronts', ())})
    return found


def problems(manifest, name, places):
    found = []
    if manifest.get('contract') != CONTRACT: found.append(f'{name}: contract {manifest.get("contract")}, expected {CONTRACT}')
    if manifest.get('mount') != COMPONENTS[name]['mount']: found.append(f'{name}: mount {manifest.get("mount")!r}')
    hrefs = [p.get('href', '') for p in manifest.get('pages', [])]
    if manifest.get('front') not in hrefs: found.append(f'{name}: the front page is not among its pages')
    for p in manifest.get('pages', []):
        if not p.get('href', '').endswith('.html') or p['href'].startswith(('/', '.')) or '..' in p['href']:
            found.append(f'{name}: page {p.get("href")!r} is not a page inside the component')
        if p.get('kind') not in KINDS: found.append(f'{name}: {p.get("href")}: kind {p.get("kind")!r}')
        if not p.get('title'): found.append(f'{name}: {p.get("href")}: no title')
        found += [f'{name}: {p["href"]}: place {pid} is not on the map' for pid in p.get('places', []) if pid not in places]
    return found


def map_places(root=ROOT):
    """The ids of the map's places, the six fields (content/quantum-map/world.json) included."""
    ids = {w['id'] for w in json.loads((root / 'content/quantum-map/world.json').read_text())}
    for path in (root / 'content/quantum-map/places').glob('*.json'):
        data = json.loads(path.read_text())
        ids |= {p['id'] for p in (data if isinstance(data, list) else data.get('places', []))}
    return ids


def fetch(name):
    checkout = ROOT.parent / name / 'qrc.json'
    if checkout.is_file():
        text, source = checkout.read_text(), checkout
    else:
        source = f'{SITE}/{COMPONENTS[name]["mount"]}/qrc.json'
        request = urllib.request.Request(source, headers={'User-Agent': 'qrc-component-build/1.0'})
        with urllib.request.urlopen(request, timeout=30) as reply:
            text = reply.read().decode()
    manifest = json.loads(text)
    found = problems(manifest, name, map_places())
    if found:
        sys.exit('\n'.join(found))
    COPIES.mkdir(exist_ok=True)
    (COPIES / f'{name}.json').write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + '\n')
    print(f'content/components/{name}.json: {len(manifest["pages"])} pages, from {source}')


def link(name):
    mount, checkout = ROOT / COMPONENTS[name]['mount'], ROOT.parent / name
    if not checkout.is_dir():
        sys.exit(f'no checkout of {name} at {checkout}')
    if mount.is_symlink():
        mount.unlink()
    elif mount.exists():
        sys.exit(f'{mount.relative_to(ROOT)} exists and is not a link; the site must not hold a folder of that name')
    mount.symlink_to(Path('..') / name)
    print(f'{mount.relative_to(ROOT)}/ -> ../{name} (build it in that checkout)')


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('command', choices=('fetch', 'link', 'check'))
    parser.add_argument('name', nargs='?', choices=sorted(COMPONENTS))
    args = parser.parse_args()
    names = [args.name] if args.name else sorted(COMPONENTS)
    if args.command == 'check':
        places, found = map_places(), []
        for name, manifest in manifests().items():
            found += problems(manifest, name, places)
        found += [f'{name}: no copy of its manifest; run python3 scripts/components.py fetch {name}' for name in COMPONENTS if name not in manifests()]
        print('\n'.join(found) or 'Every component manifest is well formed and names only places on the map.')
        sys.exit(1 if found else 0)
    failed = []
    for name in names:
        if args.command == 'link':
            link(name)
            continue
        try:  # each component on its own: one that fails keeps its committed copy, and the others are still read
            fetch(name)
        except (SystemExit, OSError, ValueError) as problem:
            failed.append(name)
            print(f'{name}: kept the committed copy ({problem})', file=sys.stderr)
    if failed:
        sys.exit(1)


if __name__ == '__main__':
    main()
