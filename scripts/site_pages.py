"""The inventory of the site's own public pages, which the sitemap lists. Standalone and nested pages are found by
themselves; redirects, noindex pages and build inputs are left out."""
import json
from html.parser import HTMLParser

EXCLUDED = {'.git', '_site', '_video', 'content', 'source', 'vendor', 'templates', 'tests', 'node_modules', '.venv-quantum', '.codex', '.agents'}


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.public = False
        self.excluded = False
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'html': self.public = True
        if tag == 'meta' and (a.get('http-equiv', '').lower() == 'refresh' or
                             (a.get('name', '').lower() == 'robots' and 'noindex' in a.get('content', '').lower())):
            self.excluded = True


def public_pages(root, outputs):
    """Site paths of the public pages under root, with `outputs` (path -> text) standing for what this build writes.
    A page an earlier build wrote and this one does not is withdrawn, even if its file is still there."""
    manifest = root / 'scripts/.generated-manifest.json'
    managed = set(json.loads(manifest.read_text())) if manifest.exists() else set()
    sources = {}
    for path in sorted(root.rglob('*.html')):
        name = path.relative_to(root)
        if EXCLUDED.intersection(name.parts) or any(part.startswith('.') for part in name.parts):  # .cache and other local folders
            continue
        if name.as_posix() not in managed or name.as_posix() in outputs:
            sources[name.as_posix()] = path.read_text()
    sources.update({name: text for name, text in outputs.items() if name.endswith('.html')})
    pages = {name: Page(text) for name, text in sorted(sources.items())}
    return [name for name, page in pages.items() if page.public and not page.excluded]
