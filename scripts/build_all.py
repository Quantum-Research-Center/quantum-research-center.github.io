#!/usr/bin/env python3
"""Build the whole site in dependency order: section builders first, then the shared pages and maps."""
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FINAL = 'scripts/build.py'  # Reads the pages the other builders wrote to refresh both site maps.
# Files that build the site but are not part of it.
PRIVATE_ROOT = {'.git', '.github', '.vscode', '_site', '_video', 'requirements-video.txt', 'content', 'scripts', 'tests', '.gitignore', 'AGENTS.md', 'README.md', 'MAINTAINING.md', 'requirements.txt'}
PRIVATE_ANYWHERE = {'__pycache__', 'content', 'templates', 'build.py'}


def builders(root):
    # A component repository linked in for a preview (scripts/components.py link) builds itself, in its own checkout.
    found = {path.relative_to(root).as_posix() for path in root.glob('*/build.py')
             if not (root / path.relative_to(root).parts[0]).is_symlink()}
    return sorted(found - {FINAL}) + [FINAL]


def build(root):
    for builder in builders(root):
        result = subprocess.run([sys.executable, builder], cwd=root, capture_output=True, text=True)
        if result.returncode:
            sys.exit(f'{builder} failed:\n{result.stdout}{result.stderr}')


def private(path):
    parts = path.parts
    return parts[0] in PRIVATE_ROOT or bool(PRIVATE_ANYWHERE.intersection(parts)) or path.suffix == '.in'


def publish(root, target):
    """Copy the built site without its sources, ready for hosting."""
    target = Path(target)
    if target.exists(): shutil.rmtree(target)
    for folder, subfolders, files in os.walk(root):
        folder = Path(folder)
        # Never walk into hidden folders (.git, editor settings) or local Python environments.
        subfolders[:] = sorted(d for d in subfolders
                               if not d.startswith('.') and not (folder / d / 'pyvenv.cfg').exists())
        for file in sorted(files):
            name = (folder / file).relative_to(root)
            if not private(name):
                (target / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(folder / file, target / name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--publish', type=Path, metavar='DIR', help='after building, copy the public site to DIR')
    args = parser.parse_args()
    build(ROOT)
    print(f'Built the site with {len(builders(ROOT))} builders.')
    if args.publish:
        publish(ROOT, args.publish)
        print(f'Published to {args.publish}.')


if __name__ == '__main__':
    main()
