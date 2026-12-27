#!/usr/bin/env python3
"""Check the links between the site and its parts: every link in a built page of the site or of a part that is
linked in (python3 scripts/components.py link) reaches a page or file.

Each part checks the links inside itself, and the site checks its own pages; a link from one part into another (a
course page to a map place, a news page to research) is checked only here, where all of them are served together.
Parts that are not linked in are skipped. Exit status 1 when a link is broken.
"""
import os
import posixpath
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import components  # noqa: E402

# Sources and tools inside the parts, which are not served.
SKIP = ('content', 'templates', 'tests', 'checks', 'tools', 'notebooks', '_site', '.git', '.cache', '__pycache__')
LINK = re.compile(r'<a[^>]+href="([^"#?]+)')


def pages():
    """Every built page served here: the site's own, then each linked part's, as site paths."""
    mounts = [c['mount'] for c in components.COMPONENTS.values() if (ROOT / c['mount']).is_symlink()]
    for top in ['.'] + mounts:
        for folder, subfolders, files in os.walk(ROOT / top, followlinks=top != '.'):
            rel = Path(folder).relative_to(ROOT)
            subfolders[:] = [d for d in subfolders if d not in SKIP and not d.startswith('.')
                             and not (top == '.' and rel == Path('.') and (d in mounts or d == '.venv-quantum'))]
            for f in files:
                if f.endswith('.html'):
                    yield (rel / f).as_posix()


def exists(path):
    return (ROOT / path).is_file() or (ROOT / path / 'index.html').is_file()


def main():
    linked = [c['mount'] for c in components.COMPONENTS.values() if (ROOT / c['mount']).is_symlink()]
    broken, count = Counter(), 0
    for page in pages():
        count += 1
        for href in set(LINK.findall((ROOT / page).read_text(errors='ignore'))):
            if re.match(r'[a-z]+:|//', href) or '{' in href:
                continue
            target = href.lstrip('/') if href.startswith('/') else posixpath.normpath(posixpath.join(posixpath.dirname(page), href))
            if target.split('/')[0] in components.COMPONENTS and target.split('/')[0] not in linked:
                continue  # a part that is not linked in here
            if not exists(target):
                broken[(page.split('/')[0], href)] += 1
    for (part, href), n in broken.most_common():
        print(f'{part}: {href} ({n} page{"s" if n > 1 else ""})')
    print(f'{count} pages of the site and {len(linked)} linked parts: '
          + (f'{sum(broken.values())} broken links.' if broken else 'every link reaches a page or file.'))
    sys.exit(1 if broken else 0)


if __name__ == '__main__':
    main()
