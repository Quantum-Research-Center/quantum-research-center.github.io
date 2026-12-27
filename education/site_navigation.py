"""Primary site navigation shared by the site, editorial, and course templates.

"Map" opens the quantum map. A section still shown on the map opens it with that section's layer on, as the map's
own section buttons do; a section that has moved to its own repository (FRONTS) opens that repository's front page.
A page inside a section marks that section.
"""
from html import escape
import posixpath

# (layer, label, the folders whose pages belong to it); the first entry is the map itself.
SECTIONS = (('', 'Map', ('quantum-map',)), ('courses', 'Courses', ('education',)), ('news', 'News', ('news', 'ai-problem-claims')),
            ('research', 'Research', ('research', 'references', 'companies', 'conferences', 'frontiers')), ('tools', 'Tools', ('tools', 'games', 'software')))
# Sections served from their own repository: the section's link opens the repository's front page (see qrc.md).
FRONTS = {'tools': 'software/index.html'}


def site_navigation(source, cls='site-nav', extra=''):
    """Render the map link and the four section links, with paths relative to this page."""
    home = posixpath.relpath('index.html', posixpath.dirname(source) or '.')
    folder = source.split('/')[0] if '/' in source else ''
    links = []
    for layer, label, folders in SECTIONS:
        href = posixpath.relpath(FRONTS[layer], posixpath.dirname(source) or '.') if layer in FRONTS else home + (f'#layers={layer}' if layer else '')
        current = ''
        if (source == 'index.html' and not layer) or folder in folders:
            current = ' aria-current="' + ('page' if source == 'index.html' and not layer else 'location') + '"'
        attrs = f' data-section="{layer}"' if layer else ''
        links.append(f'<a href="{escape(href, quote=True)}"{attrs}{current}>{label}</a>')
    return f'<nav class="primary-nav {escape(cls, quote=True)}" aria-label="Site navigation">'+''.join(links)+extra+'</nav>'


COURSE_NAV = site_navigation('education/course/index.html')

# Lists a page can sit under inside its section, named in the breadcrumb on the way down to it.
LISTS = {'education/list.html': 'All courses', 'news/list.html': 'All news', 'news/articles/index.html': 'Articles',
         'news/papers/index.html': 'Papers', 'news/ai-claims/index.html': 'AI claims',
         'research/list.html': 'Research questions', 'research/theorem-of-the-day/index.html': 'Theorem of the day',
         'research/projects/index.html': 'Projects', 'research/students/index.html': 'Students',
         'frontiers/entanglement/index.html': 'Entanglement frontier'}


def section_of(source):
    """The (layer, label) of the section a page belongs to, or None for the map and its own pages."""
    folder = source.split('/')[0] if '/' in source else ''
    return next(((layer, label) for layer, label, folders in SECTIONS if layer and folder in folders), None)


def site_crumbs(source, title, middle=()):
    """The breadcrumb every page starts with: Map, its section (which opens the map at that section's layer), the
    lists it sits under, any further steps given as (site path, label), and the page itself."""
    rel = lambda target: posixpath.relpath(target, posixpath.dirname(source) or '.')
    home = rel('index.html')
    items = [(home, 'Map')]
    section = section_of(source)
    if section:
        items.append((rel(FRONTS[section[0]]) if section[0] in FRONTS else f'{home}#layers={section[0]}', section[1]))
    # The lists the page sits under; the section's general list (education/list.html, …) only when no more specific
    # list holds the page and the page is not a list itself.
    parts, found = source.split('/'), []
    for i in range(1, len(parts)):
        for index in ('/'.join(parts[:i]) + '/index.html', '/'.join(parts[:i]) + '/list.html'):
            if index in LISTS and index != source and index not in found:
                found.append(index)
    general = [x for x in found if x.count('/') == 1 and x.endswith('/list.html')]
    if source in LISTS or len(found) > len(general):
        found = [x for x in found if x not in general]
    items += [(rel(index), LISTS[index]) for index in found]
    items += [(rel(path), label) for path, label in middle]
    links = ''.join(f'<li><a href="{escape(href, quote=True)}">{escape(label)}</a></li>' for href, label in items)
    return f'<nav class="breadcrumbs site-crumbs" aria-label="Breadcrumb"><ol>{links}<li><span aria-current="page">{escape(title)}</span></li></ol></nav>'


def course_bits(slug, course_title, stem, title):
    """A course page's header logo and its breadcrumb: Map › Courses › All courses › the course › the chapter."""
    from site_logo import site_logo
    source = f'education/{slug}/{stem}.html' if stem != 'index' else f'education/{slug}/index.html'
    middle = [] if stem == 'index' else [(f'education/{slug}/index.html', course_title)]
    return site_logo('editorial-brand', '../../index.html'), site_crumbs(source, course_title if stem == 'index' else title, middle)
