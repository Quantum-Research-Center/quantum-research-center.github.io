"""Primary site navigation shared by the site, editorial, and course templates.

"Map" opens the quantum map, at /map/; each section opens the front page of its repository (FRONTS). The logo leads to
the site's landing page. A page inside a section marks that section.
"""
from html import escape
import posixpath

# (layer, label, the folders whose pages belong to it); the first entry is the map itself.
SECTIONS = (('', 'Map', ('map', 'quantum-map')), ('courses', 'Courses', ('education',)), ('news', 'News', ('news', 'ai-problem-claims')),
            ('research', 'Research', ('research', 'references', 'companies', 'conferences')), ('tools', 'Tools', ('tools', 'games', 'software')))
# Sections served from their own repository: the section's link opens the repository's front page (see MAINTAINING.md).
FRONTS = {'': 'map/index.html', 'courses': 'education/index.html', 'news': 'news/index.html', 'research': 'research/index.html', 'tools': 'software/index.html'}


def site_navigation(source, cls='site-nav', extra=''):
    """Render the map link and the four section links, with paths relative to this page."""
    folder = source.split('/')[0] if '/' in source else ''
    links = []
    for layer, label, folders in SECTIONS:
        href = posixpath.relpath(FRONTS[layer], posixpath.dirname(source) or '.')
        current = ' aria-current="location"' if folder in folders else ''
        attrs = f' data-section="{layer}"' if layer else ''
        links.append(f'<a href="{escape(href, quote=True)}"{attrs}{current}>{label}</a>')
    return f'<nav class="primary-nav {escape(cls, quote=True)}" aria-label="Site navigation">'+''.join(links)+extra+'</nav>'



def section_of(source):
    """The (layer, label) of the section a page belongs to, or None for the map and its own pages."""
    folder = source.split('/')[0] if '/' in source else ''
    return next(((layer, label) for layer, label, folders in SECTIONS if layer and folder in folders), None)


def site_crumbs(source, title, middle=()):
    """The breadcrumb every page starts with: Map, its section (which opens the map at that section's layer), any
    further steps given as (site path, label), and the page itself."""
    rel = lambda target: posixpath.relpath(target, posixpath.dirname(source) or '.')
    items = [(rel(FRONTS['']), 'Map')]
    section = section_of(source)
    if section:
        items.append((rel(FRONTS[section[0]]), section[1]))
    items += [(rel(path), label) for path, label in middle]
    links = ''.join(f'<li><a href="{escape(href, quote=True)}">{escape(label)}</a></li>' for href, label in items)
    return f'<nav class="breadcrumbs site-crumbs" aria-label="Breadcrumb"><ol>{links}<li><span aria-current="page">{escape(title)}</span></li></ol></nav>'
