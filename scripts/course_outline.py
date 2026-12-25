#!/usr/bin/env python3
"""Course outlines: education/<course>/outline.md, the structure every course change starts from.

    python3 scripts/course_outline.py draft COURSE   # write a first outline from the chapter headings
    python3 scripts/course_outline.py check [COURSE] # node ids on the map, outline and chapters in step

An outline lists a course's chapters, sections and subsections, one heading per line:

    # Qubit Mechanics
    ## 4 Eigenvalues and the Spectral Theorem
    ### 4.1 Eigenvalues and eigenvectors {eigenvalues-and-eigenvectors}
    #### 4.1.1 Directions an operator keeps
    #### 4.1.3 The Pauli matrices {pauli-gates}

A heading that teaches a topic on the quantum map ends with that place's id in braces (several, comma-separated,
when it teaches more than one); a heading that is a step in the chapter's story has none. Other lines (notes, plans,
HTML comments) are ignored. The quantum map's courses layer draws each section that names a place as one stop,
numbered by the section, through the places its heading and its subsections name.
"""
import argparse
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEADING = re.compile(r'^(#{1,4})\s+(?:(\d+(?:\.\d+)*)\s+)?(.*?)\s*(?:\{([^}]*)\})?\s*$')


def outline_path(course, root=ROOT):
    return root / 'education' / course / 'outline.md'


def parse(text):
    """{'title', 'chapters': [{'n', 'title', 'ids', 'sections': [{'n', 'title', 'ids', 'subsections': [...]}]}]}."""
    course = {'title': '', 'chapters': []}
    for line in text.splitlines():
        if line.lstrip().startswith('<!--'):
            continue
        match = HEADING.match(line)
        if not match:
            continue
        level, number, title, ids = len(match[1]), match[2] or '', match[3], match[4]
        node = {'n': number, 'title': title, 'ids': [x.strip() for x in (ids or '').split(',') if x.strip()]}
        if level == 1:
            course['title'] = title
        elif level == 2:
            course['chapters'].append({**node, 'sections': []})
        elif level == 3 and course['chapters']:
            course['chapters'][-1]['sections'].append({**node, 'subsections': []})
        elif level == 4 and course['chapters'] and course['chapters'][-1]['sections']:
            course['chapters'][-1]['sections'][-1]['subsections'].append(node)
    return course


def chapter_files(course, root=ROOT):
    """Chapter number → the chapter's built page and its source (content/ when the course keeps one)."""
    folder = root / 'education' / course
    source = folder / 'content' if (folder / 'content').is_dir() else folder
    out = {}
    for path in sorted(source.glob('[0-9][0-9]-*.html')):
        if path.stem.endswith('-slides'):
            continue
        page = folder / path.name
        # Some courses write their headings into the page at build time; read those from the built page.
        out.setdefault(int(path.name[:2]), (page, path if '<h2' in path.read_text(errors='ignore') or not page.is_file() else page))
    return out


def headings(path):
    """[(level, id, number, title)] of the numbered h2 and h3 headings in a chapter page. The number is read from the
    heading's text ("4.1 Eigenvalues") or, where the text has none, from its anchor (id="section-4-1-heading");
    headings with neither, such as "Before you begin", are not part of the outline."""
    text = path.read_text(errors='ignore') if path.is_file() else ''
    found = []
    for tag, attrs, inner in re.findall(r'<(h[23])([^>]*)>(.*?)</\1>', text, re.S):
        plain = ' '.join(html.unescape(re.sub(r'<[^>]+>', '', inner)).split())
        anchor = re.search(r'id="([^"]+)"', attrs)
        match = re.match(r'(\d+(?:\.\d+)+)\.?\s+(.*)', plain, re.S)
        if match:
            number, title = match[1], match[2]
        else:
            numbered = re.match(r'(?:section|topic)-(\d+(?:-\d+)+)', anchor[1] if anchor else '')
            if not numbered or not plain:
                continue
            number, title = numbered[1].replace('-', '.'), plain
        found.append((int(tag[1]), anchor[1] if anchor else '', number, title))
    return found


def stops(course, root=ROOT):
    """The courses layer's stops: [[label, href from /quantum-map/, [place ids]]] for each section that names a place,
    in reading order; a section's places are its own followed by its subsections'. None without an outline."""
    path = outline_path(course, root)
    if not path.is_file():
        return None
    files = chapter_files(course, root)
    out = []
    for chapter in parse(path.read_text())['chapters']:
        number = int(chapter['n']) if chapter['n'].isdigit() else None
        page, source = files.get(number, (None, None))
        anchors = {n: a for level, a, n, _ in headings(source) if level == 2 and a} if source else {}
        covered = {x for sec in chapter['sections'] for x in sec['ids'] + [y for sub in sec['subsections'] for y in sub['ids']]}
        rest = [x for x in chapter['ids'] if x not in covered]
        if rest:  # places named on the chapter heading that no section names yet: one stop for the chapter
            out.append([f'{chapter["n"]} {chapter["title"]}', '../' + page.relative_to(root).as_posix() if page else '', rest])
        for section in chapter['sections']:
            ids = list(dict.fromkeys(section['ids'] + [x for sub in section['subsections'] for x in sub['ids']]))
            if not ids:
                continue
            href = ''
            if page is not None:
                href = '../' + page.relative_to(root).as_posix() + (f'#{anchors[section["n"]]}' if section['n'] in anchors else '')
            out.append([f'{section["n"]} {section["title"]}'.strip(), href, ids])
    return out


def tree(course, root=ROOT):
    """The outline as the map shows it: [[number, title, href, ids, children]] for chapters, their sections and
    subsections, each linked to its place in the chapter page (from /quantum-map/). None without an outline."""
    path = outline_path(course, root)
    if not path.is_file():
        return None
    files, out = chapter_files(course, root), []
    for chapter in parse(path.read_text())['chapters']:
        number = int(chapter['n']) if chapter['n'].isdigit() else None
        page, source = files.get(number, (None, None))
        href = '../' + page.relative_to(root).as_posix() if page else ''
        anchors = {n: a for _, a, n, _ in headings(source) if a} if source else {}
        def link(n):
            return href + (f'#{anchors[n]}' if n in anchors else '') if href else ''
        out.append([chapter['n'], chapter['title'], href, chapter['ids'],
                    [[s['n'], s['title'], link(s['n']), s['ids'],
                      [[t['n'], t['title'], link(t['n']), t['ids'], []] for t in s['subsections']]] for s in chapter['sections']]])
    return out


def places(root=ROOT):
    found = {}
    for path in (root / 'content/quantum-map/places').glob('*.json'):
        data = json.loads(path.read_text())
        for p in data if isinstance(data, list) else []:
            found[p['id']] = p
    for c in json.loads((root / 'content/quantum-map/world.json').read_text()):
        found[c['id']] = c
    return found


def norm(text):
    return re.sub(r'[^a-z0-9]', '', html.unescape(text).lower().replace('’', "'"))


def draft(course, root=ROOT):
    """A first outline from the chapter pages: every heading, with a place id where its words name a place exactly
    (by name or alias) or name one of the places the crosswalk already attaches to that chapter."""
    target = outline_path(course, root)
    if target.exists():
        sys.exit(f'{target.relative_to(root)} exists; edit it instead')
    files = chapter_files(course, root)
    if not files:
        sys.exit(f'no chapters found for {course}')
    known = places(root)
    by_name = {}
    for pid, p in known.items():
        for name in [p.get('name', '')] + p.get('aliases', []):
            by_name.setdefault(norm(name), pid)
    walk = json.loads((root / 'content/quantum-map/crosswalk.json').read_text())
    catalogue = {c['path']: c['title'] for c in json.loads((root / 'content/courses.json').read_text())}
    title = catalogue.get(f'education/{course}/index.html', course)
    lines = [f'# {title}', '', '<!-- Drafted by scripts/course_outline.py from the chapter headings. A {place-id} on a section was matched',
             '     by name; ids on a chapter heading are the places the crosswalk gave the chapter that no heading names yet.',
             '     Check each, move chapter ids onto the sections that teach them, and remove ids from narrative steps. -->', '']
    matched = total = 0
    for number, (page, source) in sorted(files.items()):
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', page.read_text(errors='ignore') if page.is_file() else '', re.S)
        chapter_title = ' '.join(html.unescape(re.sub(r'<[^>]+>', '', h1[1])).split()) if h1 else source.stem[3:].replace('-', ' ').capitalize()
        attached = [pid for pid in walk.get(page.relative_to(root).as_posix(), []) if pid in known]
        body, used = [], set()
        for level, _, n, text in headings(source):
            total += 1
            pid = by_name.get(norm(text)) or next((p for p in attached if norm(known[p]['name']) and
                                                   (norm(known[p]['name']) in norm(text) or norm(text) in norm(known[p]['name']))), None)
            matched += bool(pid)
            used.add(pid)
            body.append(f'{"#" * (level + 1)} {n} {text}' + (f' {{{pid}}}' if pid else ''))
        rest = [p for p in attached if p not in used]  # the crosswalk's places for the chapter that no heading names
        lines.append(f'## {number} {chapter_title}' + (f' {{{", ".join(rest)}}}' if rest else ''))
        lines += body + ['']
    target.write_text('\n'.join(lines))
    print(f'{target.relative_to(root)}: {total} headings, {matched} with a place id to review')


def check(course=None, root=ROOT):
    """Problems: ids not on the map, and headings that differ between the outline and the chapter pages.
    course is one course name, a list of them, or None for every course with an outline."""
    known, problems = places(root), []
    courses = [course] if isinstance(course, str) else list(course) if course else sorted(p.parent.name for p in (root / 'education').glob('*/outline.md'))
    for name in courses:
        path = outline_path(name, root)
        if not path.is_file():
            problems.append(f'{name}: no outline.md')
            continue
        outline, files = parse(path.read_text()), chapter_files(name, root)
        for chapter in outline['chapters']:
            nodes = [chapter] + chapter['sections'] + [s for sec in chapter['sections'] for s in sec['subsections']]
            problems += [f'{name} {n["n"]}: unknown place {x}' for n in nodes for x in n['ids'] if x not in known]
            number = int(chapter['n']) if chapter['n'].isdigit() else None
            if number not in files:
                problems.append(f'{name} {chapter["n"]}: no chapter file')
                continue
            written = [(n, t) for level, _, n, t in headings(files[number][1])]
            planned = [(s['n'], s['title']) for sec in chapter['sections'] for s in [sec] + sec['subsections']]
            for n, t in planned:
                if (n, t) not in written:
                    problems.append(f'{name} {n}: "{t}" is in the outline but not the chapter')
            for n, t in written:
                if (n, t) not in planned:
                    problems.append(f'{name} {n}: "{t}" is in the chapter but not the outline')
        missing = sorted(set(files) - {int(c['n']) for c in outline['chapters'] if c['n'].isdigit()})
        problems += [f'{name}: chapter {n} is not in the outline' for n in missing]
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('draft').add_argument('course')
    sub.add_parser('check').add_argument('course', nargs='*')
    args = parser.parse_args()
    if args.command == 'draft':
        draft(args.course)
    else:
        problems = check(args.course)
        print('\n'.join(problems) or 'Outlines match their chapters and every place id is on the map.')
        sys.exit(1 if problems else 0)


if __name__ == '__main__':
    main()
