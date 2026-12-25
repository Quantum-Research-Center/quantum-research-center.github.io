#!/usr/bin/env python3
"""Check only what the uncommitted changes can affect, with one line of output per step.

The site is always rebuilt and its links checked, since every page is build output. Course checks run for
the courses that changed, and unit tests for the modules whose sources changed (see TESTS); a change to the
shared build machinery runs every test. Use it while working; `sh scripts/check_all.sh` stays the full gate
before a push.

  python3 scripts/check_changed.py               uncommitted changes, including new files
  python3 scripts/check_changed.py --since main  everything since a commit or branch
  python3 scripts/check_changed.py --dry-run     list the steps without running them
"""
import argparse
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Each pattern (matched against a repository path) selects the test modules that exercise it.
# Pages anywhere also run PAGE_TESTS, which scan every built HTML file and take a few seconds.
TESTS = [
    (r'quantum-map/|content/quantum-map/|content/quantummap(-daily)?\.md', 'quantum_map'),
    (r'scripts/news_(articles|chronicle|editor)\.py|content/news-articles/|content/news\.json|scripts/templates/news', 'news_articles'),
    (r'content/papers/|scripts/(paper_news|arxiv_papers)\.py', 'news_articles build ai_claims'),
    (r'content/ai-claims\.json|scripts/ai_claims\.py', 'ai_claims news_articles'),
    (r'content/ai-lab-watch\.json|scripts/ai_lab_watch\.py', 'ai_lab_watch'),
    (r'content/ai-problem-claims\.json|scripts/ai_problem_claims\.py', 'ai_problem_claims'),
    (r'companies/|content/companies\.json|scripts/companies\.py', 'companies'),
    (r'conferences/|content/conferences\.json|scripts/conference', 'conferences companies'),
    (r'scripts/editorial', 'editorial_pipeline'),
    (r'frontiers/', 'frontiers'),
    (r'games/|content/games\.json|scripts/games\.py', 'games'),
    (r'navigation\.js|scripts/site_navigation\.py', 'navigation'),
    (r'content/projects\.json|scripts/project_sites\.py', 'project_sites'),
    (r'research/|content/research\.json|scripts/research_', 'research build'),
    (r'content/theorems\.json', 'theorems'),
    (r'scripts/schmidt\.py', 'schmidt tools'),
    (r'tools/|content/tools\.json|scripts/tools\.py', 'tools'),
    (r'scripts/videos\.py|scripts/templates/video', 'videos'),
    (r'scripts/site_graph\.py|website-map/', 'site_graph'),
    (r'\.css$|scripts/asset_versions\.py', 'theme palette_contrast'),
    (r'scripts/(arxiv_papers|check_changed|paper_news)\.py', 'workflow'),
    (r'^tests/test_(\w+)\.py$', None),  # a changed test runs itself
]
# Shared machinery: a change here can break any page, so every test runs.
EVERYTHING = r'^assets/|^scripts/(build|build_all|check_site|homepage|course_catalog)\.py$|^scripts/templates/|^education/course_builder\.py$|^styles\.css$|^tests/(__init__|helpers)'
PAGE_TESTS = 'accessibility navigation theme'
PAGES = r'\.(html|html\.in|js|css|json|py)$'
COURSE_CHECKS = ROOT/'education/checks/check_courses.py'


def changed(since):
    if since:
        out = subprocess.run(['git', 'diff', '--name-only', since], cwd=ROOT, capture_output=True, text=True, check=True).stdout
        paths = out.split()
    else:
        paths = []
    status = subprocess.run(['git', 'status', '--porcelain', '--untracked-files=all'], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    paths += [line[3:].split(' -> ')[-1].strip('"') for line in status.splitlines()]
    return sorted(set(paths))


def plan(paths):
    courses_known = re.findall(r"'([a-z-]+)'", re.search(r'COURSES=\(([^)]*)\)', COURSE_CHECKS.read_text())[1])
    tests, courses, all_courses, everything = set(), set(), False, False
    for path in paths:
        if re.search(EVERYTHING, path): everything = True
        for pattern, modules in TESTS:
            m = re.search(pattern, path)
            if m: tests.update((modules or m[1]).split())
        if re.search(PAGES, path) and not path.startswith('tests/'): tests.update(PAGE_TESTS.split())
        m = re.match(r'education/([^/]+)/', path)
        if m and m[1] in courses_known: courses.add(m[1])
        if re.match(r'education/(checks/|shared/|computing/assets/|course_builder\.py|course\.css)', path): all_courses = True
    steps = [('Build the site', ['python3', 'scripts/build_all.py']),
             ('Links resolve and every page is reachable', ['python3', 'scripts/check_site.py'])]
    if all_courses or courses:
        args = [] if all_courses else [a for c in sorted(courses) for a in ('--course', c)]
        steps.append(('Course checks ' + ('(all)' if all_courses else ', '.join(sorted(courses))), ['python3', str(COURSE_CHECKS.relative_to(ROOT)), *args]))
        # A chapter rewrite that changes its headings must change the course's outline.md with it.
        outlined = sorted(c for c in courses if (ROOT/f'education/{c}/outline.md').exists())
        if all_courses or outlined:
            steps.append(('Outlines match their chapters', ['python3', 'scripts/course_outline.py', 'check', *([] if all_courses else outlined)]))
    if everything:
        steps.append(('Tests (all: shared build code changed)', ['python3', '-m', 'unittest', 'discover', '-s', 'tests']))
    elif tests:
        existing = sorted(t for t in tests if (ROOT/f'tests/test_{t}.py').exists())
        steps.append(('Tests ' + ' '.join(existing), ['python3', '-m', 'unittest', *(f'tests.test_{t}' for t in existing)]))
    return steps


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--since', help='also include changes since this commit or branch')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    paths = changed(args.since)
    if not paths:
        print('No changes.'); return
    steps = plan(paths)
    print(f'{len(paths)} changed files.')
    for name, command in steps:
        if args.dry_run:
            print(f'{name}: {" ".join(command)}'); continue
        start = time.time()
        print(f'{name} ... ', end='', flush=True)
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
        if result.returncode:
            print('FAILED')
            print('\n'.join((result.stdout + result.stderr).splitlines()[-40:]))
            sys.exit(1)
        print(f'ok ({time.time() - start:.0f} s)')
    if not args.dry_run:
        print('Passed. Run sh scripts/check_all.sh before pushing.')


if __name__ == '__main__':
    main()
