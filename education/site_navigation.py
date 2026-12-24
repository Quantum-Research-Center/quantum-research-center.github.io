"""Primary site navigation shared by the site, editorial, and course templates.

The quantum map is the site's interface, so every page leads back to it: "Map" opens it, and each section opens it
with that section's layer on, as the map's own section buttons do. A page inside a section marks that section.
"""
from html import escape
import posixpath

# (layer, label, the folders whose pages belong to it); the first entry is the map itself.
SECTIONS = (('', 'Map', ('quantum-map',)), ('courses', 'Courses', ('education',)), ('news', 'News', ('news',)),
            ('research', 'Research', ('research', 'references')), ('tools', 'Tools', ('tools', 'games')))


def site_navigation(source, cls='site-nav', extra=''):
    """Render the map link and the four section links, with paths relative to this page."""
    home = posixpath.relpath('index.html', posixpath.dirname(source) or '.')
    folder = source.split('/')[0] if '/' in source else ''
    links = []
    for layer, label, folders in SECTIONS:
        href = home + (f'#layers={layer}' if layer else '')
        current = ''
        if (source == 'index.html' and not layer) or folder in folders:
            current = ' aria-current="' + ('page' if source == 'index.html' and not layer else 'location') + '"'
        attrs = f' data-section="{layer}"' if layer else ''
        links.append(f'<a href="{escape(href, quote=True)}"{attrs}{current}>{label}</a>')
    return f'<nav class="primary-nav {escape(cls, quote=True)}" aria-label="Site navigation">'+''.join(links)+extra+'</nav>'


COURSE_NAV = site_navigation('education/course/index.html')
