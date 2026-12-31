"""Publish every public repository of the organization under quantumresearch.center/<repository>/.

The deploy workflow runs this after building the main site into _site. A repository that publishes
its own GitHub Pages site (impossibilities, asteroid) is left to do so: GitHub already serves it at
the same address. Every other public repository is copied into _site/<repository>/: its files as they
are when it has an index.html at the top, otherwise a page made from its README with a link to the
repository. A name that clashes with a section of the main site (education, research, ...) is skipped,
so a project can never replace one of the site's own pages.
"""
import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

from project_bar import add_to  # noqa: E402

ORG = 'Quantum-Research-Center'
MAIN = 'quantum-research-center.github.io'


def repositories(org=ORG):
    """Every repository of the organization, as the GitHub API lists it."""
    found, page = [], 1
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'quantum-research-center-build'}
    if os.environ.get('GITHUB_TOKEN'):
        headers['Authorization'] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    while True:
        url = f'https://api.github.com/orgs/{org}/repos?type=public&per_page=100&page={page}'
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as reply:
            batch = json.load(reply)
        found += batch
        if len(batch) < 100:
            return found
        page += 1


def plan(repos, site):
    """Split the repositories into those to copy and those skipped, each with the reason."""
    copy, skipped = [], []
    for repo in sorted(repos, key=lambda r: r['name'].lower()):
        name = repo['name']
        if name == MAIN:
            continue
        if repo.get('private') or repo.get('archived') or repo.get('fork'):
            skipped.append((name, 'private, archived or a fork'))
        elif repo.get('has_pages'):
            skipped.append((name, 'publishes its own GitHub Pages site'))
        elif (Path(site) / name).exists():
            skipped.append((name, 'the main site already has a page or folder of that name'))
        else:
            copy.append(repo)
    return copy, skipped


def readme_page(name, readme, url):
    """A plain page from a README, for a repository with no index.html of its own."""
    blocks, html_blocks = re.split(r'\n\s*\n', readme.strip()) if readme.strip() else [], []
    for block in blocks:
        heading = re.match(r'(#{1,6})\s+(.*)', block)
        if heading and '\n' not in block:
            level = min(len(heading.group(1)) + 1, 6)
            if heading.group(2).strip().lower() == name.lower():
                continue  # the page title already names the repository
            html_blocks.append(f'<h{level}>{html.escape(heading.group(2))}</h{level}>')
        else:
            html_blocks.append(f'<p>{html.escape(block)}</p>')
    body = '\n'.join(html_blocks) or '<p>This project has no description yet.</p>'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(name)} · Quantum Research Center</title>
<link rel="stylesheet" href="/styles.css">
</head>
<body>
<main style="max-width:42rem;margin:3rem auto;padding:0 1.25rem">
<p><a href="/">Quantum Research Center</a></p>
<h1>{html.escape(name)}</h1>
{body}
<p><a href="{html.escape(url, quote=True)}">The project on GitHub</a></p>
</main>
</body>
</html>
'''


def publish(repo, site):
    """Copy one repository into site/<name>/, skipping dot files (.git, .github, editor settings)."""
    target = Path(site) / repo['name']
    with tempfile.TemporaryDirectory() as work:
        clone = Path(work) / 'repo'
        subprocess.run(['git', 'clone', '--quiet', '--depth', '1', repo['clone_url'], str(clone)], check=True)
        if (clone / 'index.html').is_file():
            shutil.copytree(clone, target, ignore=lambda folder, names: [n for n in names if n.startswith('.')])
            add_to(target, project_title(target / 'index.html', repo['name']))
            return 'its own index.html'
        readme = next((clone / n for n in ('README.md', 'README', 'readme.md') if (clone / n).is_file()), None)
        target.mkdir(parents=True)
        text = readme.read_text(encoding='utf-8', errors='replace') if readme else ''
        (target / 'index.html').write_text(readme_page(repo['name'], text, repo['html_url']), encoding='utf-8')
        add_to(target, repo['name'])
        return 'a page made from its README'


def project_title(page, name):
    """The project's name in its breadcrumb: its front page's title without what follows a dash, bar or dot."""
    found = re.search(r'<title>(.*?)</title>', page.read_text(encoding='utf-8', errors='replace'), re.S | re.I)
    return re.split(r'\s+[—–|·-]\s+', html.unescape(found.group(1)).strip())[0] if found else name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('site', type=Path, help='the published copy of the main site, e.g. _site')
    args = parser.parse_args()
    if not (args.site / 'index.html').is_file():
        sys.exit(f'{args.site} is not a built site; run scripts/build_all.py --publish {args.site} first')
    copy, skipped = plan(repositories(), args.site)
    for repo in copy:
        print(f"/{repo['name']}/: {publish(repo, args.site)}")
    for name, reason in skipped:
        print(f'/{name}/ skipped: {reason}')


if __name__ == '__main__':
    main()
