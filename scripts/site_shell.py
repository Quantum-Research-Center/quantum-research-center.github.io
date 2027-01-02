"""The site's page frame: the head, bar and footer of every page, the pages the site still builds in it (the landing
page, companies and conferences), and assets/shell.json, the same frame published for the component repositories.

A component repository (scripts/components.py) builds its pages inside the frame it reads from assets/shell.json
(contract 1): {root} stands where a page puts the path up to the site's root, and every shared script and stylesheet
carries its content version.
"""
import hashlib
import html
import json
from pathlib import Path

from companies import render_companies
from conferences import render_conferences
from site_navigation import SECTIONS, site_crumbs, site_navigation
import components
import project_bar

RSS_NEWS = ('<svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.8" '
            'stroke-linecap="round" stroke-linejoin="round"><circle cx="5" cy="19" r="1.5" fill="currentColor" stroke="none"/><path d="M4 11a9 9 0 0 1 9 9M4 4a16 16 0 0 1 16 16"/></svg>')
RSS_PAPERS = ('<svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.75" '
              'stroke-linecap="round" stroke-linejoin="round"><path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h4M14 3l4 4v4M14 3v4h4"/>'
              '<circle cx="14.5" cy="19.5" r="1.2" fill="currentColor" stroke="none"/><path d="M14 15.5a4.5 4.5 0 0 1 4.5 4.5M14 12a8 8 0 0 1 8 8"/></svg>')


def esc(value):
    return html.escape(str(value), quote=True)


def shared_versions(root):
    """path -> content hash of every shared script and stylesheet a component may link: the root ones and assets/."""
    root = Path(root)
    files = [root / n for n in ('styles.css', 'navigation.js', 'figure-panels.js', 'diagrams.js')]
    files += sorted(p for p in (root / 'assets').rglob('*') if p.suffix in ('.css', '.js'))
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()[:10] for p in files if p.is_file()}


def stamp_assets(root, text):
    """Add ?v=<content hash> to each {root}-relative script and stylesheet, as scripts/build.py does for pages."""
    import re

    def stamp(m):
        target = Path(root) / m.group(2)
        return f'{m.group(1)}="{{root}}{m.group(2)}?v={hashlib.sha256(target.read_bytes()).hexdigest()[:10]}"' if target.is_file() else m.group(0)
    return re.sub(r'(href|src)="\{root\}([^"?#]+\.(?:css|js))"', stamp, text)


def head_tags(up):
    """What every page loads before its own assets."""
    return (f'<link rel="icon" href="{up}icons/icon.svg"><link rel="alternate" type="application/rss+xml" title="Quantum News" href="{up}news/articles/feed.xml">'
            f'<link rel="alternate" type="application/rss+xml" title="Research Papers" href="{up}research/papers/feed.xml"><script src="{up}assets/theme.js"></script>'
            f'<script src="{up}navigation.js"></script><link rel="stylesheet" href="{up}styles.css"><link rel="stylesheet" href="{up}assets/editorial.css">'
            f'<script defer src="{up}assets/articles.js"></script>')


def mathjax_tags(up):
    return f'<script defer src="{up}assets/mathjax-config.js"></script><script defer src="{up}assets/vendor/mathjax/tex-svg.js"></script>'


def refinements(up):
    return f'<link rel="stylesheet" href="{up}assets/refinements.css">'


def bar(up, nav, site_logo):
    return f'<a class="skip-link" href="#main">Skip to content</a><header class="site-bar toolbar editorial-header">{site_logo("editorial-brand", up + "index.html")}{nav}</header>'


def footer(up, email):
    return (f'<footer class="editorial-footer"><div><strong>Quantum Research Center</strong><p>Helping humanity navigate the quantum world.</p></div><nav aria-label="Footer">'
            f'<a href="{up}conferences/index.html">Conferences</a><a href="{up}companies/index.html">Companies</a>'
            f'<a href="mailto:{email}">Contact</a><a class="footer-icon" href="{up}news/articles/feed.xml" aria-label="Quantum News RSS" title="Quantum News RSS">{RSS_NEWS}</a>'
            f'<a class="footer-icon" href="{up}research/papers/feed.xml" aria-label="Research Papers RSS" title="Research Papers RSS">{RSS_PAPERS}</a></nav></footer>')


def render_site(root, outputs, book, site_logo, social_meta, json_ld):
    """The site's own framed pages (companies, conferences) and assets/shell.json."""
    site_url = book['url']

    def shell(source, title, description, body, article=None, assets=''):
        if 'class="breadcrumbs' not in body:
            body = site_crumbs(source, title) + body  # every page starts from its section
        up = '../' * source.count('/')
        canonical = site_url + '/' + source.removesuffix('index.html')
        structured = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': title, 'url': canonical, 'description': description}
        mathjax = mathjax_tags(up) if '\\(' in body or '\\[' in body else ''
        outputs[source] = (
            '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{esc(title)} | Quantum Research Center</title><meta name="description" content="{esc(description)}"><link rel="canonical" href="{canonical}">'
            f'{social_meta(title, description, canonical, "website")}{json_ld(structured)}{head_tags(up)}{mathjax}{assets}{refinements(up)}</head>\n'
            f'<body class="editorial">{bar(up, site_navigation(source, "editorial-nav"), site_logo)}<main id="main" tabindex="-1" class="editorial-main">{body}</main>'
            f'{footer(up, book["email"])}</body></html>')

    render_conferences(root, shell)
    render_companies(root, shell)
    # The landing page: a shell that assets/landing.js fills from the parts' own files in the reader's browser (scripts/landing.py).
    from landing import landing_body
    shell('index.html', 'Quantum Research Center', 'Helping humanity navigate the quantum world, with a map, courses, news, research questions and interactive models.',
          '<nav class="breadcrumbs" hidden></nav>' + landing_body(root), assets='<link rel="stylesheet" href="assets/editorial.css"><link rel="stylesheet" href="assets/landing.css">'
                 '<script defer src="assets/landing.js"></script>')

    # The bar for the projects' own sites, which add it to their pages when they deploy.
    research_nav = site_navigation('research/index.html', 'editorial-nav').replace('href="../', 'href="{root}').replace('href="index.html"', 'href="{root}research/index.html"')
    outputs['assets/project-bar.js'] = project_bar.script(root, f'<header class="site-bar toolbar">{site_logo("editorial-brand", "{root}index.html")}{research_nav}</header>')
    outputs['assets/project-bar.css'] = project_bar.stylesheet(root)

    # The frame a component repository puts round its pages, with {root} where a page puts the path up to the site's root.
    root_nav = site_navigation('component/index.html', 'editorial-nav').replace('href="../', 'href="{root}')
    outputs['assets/shell.json'] = json.dumps({
        'contract': 1, 'site': {'name': 'Quantum Research Center', 'url': site_url, 'email': book['email']},
        'head': stamp_assets(root, head_tags('{root}')), 'refinements': stamp_assets(root, refinements('{root}')),
        'mathjax': stamp_assets(root, mathjax_tags('{root}')), 'bar': bar('{root}', root_nav, site_logo), 'footer': footer('{root}', book['email']),
        'map': '{root}map/index.html',
        # The pieces for pages with a bar of their own (a course's toolbar has its menu button between logo and links).
        'logo': site_logo('{cls}', '{root}index.html'), 'nav': root_nav,
        'sections': [[layer, label] for layer, label, _ in SECTIONS],
        # The six fields of the quantum map, the site's shared frame for colour: id, name and the colour's CSS variable
        # (from the map repository's manifest).
        'fields': [{k: f[k] for k in ('id', 'name', 'colour')} for f in components.fields(root)],
        # Content versions of the site's shared scripts and stylesheets, for pages that link them by path.
        'versions': shared_versions(root)}, indent=1, ensure_ascii=False) + '\n'
