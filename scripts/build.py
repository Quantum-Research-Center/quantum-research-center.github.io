#!/usr/bin/env python3
"""Build the research handbook using only the Python standard library."""
import argparse
import hashlib
import html
import json
import os
import posixpath
import re
import sys
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
from paper_news import load_papers, paper_path, render_news
# Editorial pages and legacy redirects stay out of the public sitemap.
RESEARCH_REDIRECTS = json.loads((Path(__file__).resolve().parents[1]/'content/research-redirects.json').read_text())
UNLISTED = {'news/papers.html', *RESEARCH_REDIRECTS}

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'education'))
from site_navigation import site_navigation, site_crumbs
from news_articles import render_editorial, stream_nav
from course_catalog import education_map
from research_index import research_index
from site_graph import render_site_graph
import components
from site_logo import site_logo  # noqa: E402  (shared with the course builds)
from page_template import fill
TEMPLATES=ROOT/'scripts/templates'
def esc(value): return html.escape(str(value), quote=True)
def path(item): return item['_path']
def relative(target, source): return os.path.relpath(target, Path(source).parent).replace(os.sep, '/')
def records(book):
    """Flatten a recursive topic tree while retaining its URL and ancestors."""
    result=[]
    def walk(nodes, parents=()):
        siblings=set()
        for node in nodes:
            slug=node['id']
            if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',slug):
                raise ValueError('Invalid topic slug: '+slug)
            if slug in siblings: raise ValueError('Duplicate sibling topic: '+slug)
            siblings.add(slug)
            item=dict(node)
            item['_path']='research/'+'/'.join([p['id'] for p in parents]+[slug])+'/index.html'
            item['_parents']=parents
            result.append(item)
            walk(node.get('children',[]), (*parents,item))
    walk(book['categories'])
    return result

def render(book):
    ASSET_DIGESTS.clear()
    papers_by_path={paper_path(paper):paper for paper in load_papers(ROOT)['papers']}
    courses=json.loads((ROOT/'content/courses.json').read_text())
    course_levels=(('basics','Basics'),('advanced','Advanced'))
    entries = records(book)
    ids = [path(i) for i in entries]
    if len(ids) != len(set(ids)): raise ValueError('Duplicate topic ID')
    for item in entries:
        if not item['paragraphs']: raise ValueError('Empty topic: ' + item['id'])
        for ref in item['papers']:
            if ref not in book['papers']: raise ValueError('Unknown paper: ' + ref)
    outputs = {}
    def link(item, source):
        return f'<a href="{relative(path(item), source)}">{esc(item["title"])}</a>'
    def bibliography(refs):
        out = '<ol class="references">'
        for ref in refs:
            paper = book['papers'][ref]
            out += f'<li><a href="{esc(paper["url"])}">{esc(paper["title"])}</a><p>{esc(paper["authors"])}. {paper["year"]}. <span class="reference-type">{esc(paper["kind"])}</span></p><p class="annotation">{esc(paper["note"])}</p></li>'
        return out + '</ol>'
    children={None:[]}
    for item in entries:
        parent=path(item['_parents'][-1]) if item['_parents'] else None
        children.setdefault(parent,[]).append(item)
    def toc(source, current='', full=False):
        def branch(parent=None):
            out='<ul class="contents-list">' if parent is None else '<ul>'
            for item in children.get(parent,[]):
                anchor=link(item,source)
                if current and path(item)==path(current):
                    anchor=anchor.replace('<a ', '<a aria-current="page" ',1)
                out+='<li class="chapter research-node">'+anchor
                if path(item) in children:out+=branch(path(item))
                out+='</li>'
            return out+'</ul>'
        return branch()
    def keywords(items,source):
        return '<ol class="research-question-list">'+''.join(
            '<li><a href="'+relative(path(item),source)+'">'+esc(item['title'])+'<span aria-hidden="true"> ↗</span></a><p>'+esc(item['summary'])+'</p></li>'
            for item in items)+'</ol>'
    def breadcrumbs(item):
        return site_crumbs(path(item),item['title'],[(path(parent),parent['title']) for parent in item['_parents']])
    def page(source,title,body,sections,current=None,previous=None,next_item=None,description=None):
        if source.startswith('news/'):
            # News sections are (href, label) links; a None href starts a labelled group.
            up='../'*source.count('/')
            navigation=''.join(f'<p class="kicker">{esc(label)}</p>' if href is None else f'<a href="{esc(href)}">{esc(label)}</a>' for href,label in sections)
            mathjax=f'<script defer src="{up}assets/mathjax-config.js"></script><script defer src="{up}assets/vendor/mathjax/tex-svg.js"></script>' if '\\(' in body or '\\[' in body else ''
            description=description or 'Selected quantum research papers: problems, results, and transferable methods.'
            canonical=book['url']+'/'+source.removesuffix('index.html')
            kind='article' if re.fullmatch(r'news/papers/(?:[0-9]{4}\.[0-9]+|quant-ph-[0-9]+)/index\.html',source) else 'website'
            review='<a href="papers.html" aria-current="page">Review &amp; approve</a>' if source=='news/papers.html' else ''
            stream='papers' if source=='news/papers/index.html' or source.startswith('news/papers/archive/') else ''
            if 'class="breadcrumbs' not in body:body=site_crumbs(source,title)+body
            outputs[source]=fill(TEMPLATES/'news-reader.html.in',dict(TITLE=esc(title),DESCRIPTION=esc(description),CANONICAL=canonical,
                SOCIAL=social_meta(title,description,canonical,kind),ARTICLE_DATA=article_data(book['url'],papers_by_path.get(source),source,title,description),
                ROBOTS='<meta name="robots" content="noindex">' if source in UNLISTED else '',UP=up,MATHJAX=mathjax,LOGO=site_logo('news-brand',up+'index.html'),
                NAVIGATION=site_navigation(source,extra=review),SECTIONS=navigation,STREAM_NAV=stream_nav(source,stream),BODY=body,EMAIL=book['email']))
            return
        prefix=relative('index.html',source).removesuffix('index.html')
        if 'class="breadcrumbs' not in body:body=site_crumbs(source,title)+body  # every page starts from the map
        pager='<nav class="page-navigation" aria-label="Reading navigation">'
        if previous: pager+=f'<a rel="prev" href="{relative(path(previous),source)}"><small>← Previous</small>{esc(previous["title"])}</a>'
        elif current: pager+=f'<a rel="prev" href="{prefix}research/index.html"><small>← Previous</small>Introduction</a>'
        else: pager+='<span></span>'
        if next_item:pager+=f'<a rel="next" href="{relative(path(next_item),source)}"><small>Next →</small>{esc(next_item["title"])}</a>'
        pager+='</nav>'
        if not current and not next_item: pager=''
        local='<nav class="on-page" aria-label="On this page"><p>On this page</p>'+''.join(f'<a href="#{anchor}">{esc(label)}</a>' for anchor,label in sections)+'</nav>'
        description = description or ('Courses in quantum science and computing, with interactive lessons and structured reading.' if source=='education/index.html' else (current['summary'] if current else book['subtitle']))
        if source=='index.html': description='Explore quantum science through courses, interactive lessons, research overviews, and selected literature.'
        canonical=book['url']+'/'+source.removesuffix('index.html')
        site_nav=site_navigation(source)
        sidebar_contents = ('<ul class="contents-list">'+''.join(f'<li class="part-label">{label}</li>'+''.join(f'<li class="chapter"><a href="{esc(relative(course["path"], source))}">{esc(course["title"])}</a></li>' for course in courses if course['level']==level) for level,label in course_levels)+'</ul>' if source=='education/index.html' else toc(source,current))
        if source=='index.html':
            sidebar_contents='<ul class="contents-list"><li class="part-label">Explore the site</li><li class="chapter"><a href="education/index.html">Education</a></li><li class="chapter"><a href="research/index.html">Research</a></li></ul>'
        intro_target='index.html'  if source=='index.html' else ('education/index.html' if source=='education/index.html' else 'research/index.html')
        intro_label='Home' if source=='index.html' else ('Course catalog' if source=='education/index.html' else 'Research introduction')
        section_home = source in {'education/index.html', 'research/index.html'}
        toolbar_title='Quantum Research Center' if source=='index.html' else ('Education' if source=='education/index.html' else 'Quantum Research')
        toolbar_link=site_logo('editorial-brand',prefix+'index.html')  # every page: the logo, which leads to the map
        landing_nav=site_navigation(source, 'editorial-nav') if section_home else site_nav  # Home / Education / Research sit in the top bar on every page
        font_toggle = '' if section_home else '<button id="font-toggle" type="button" aria-label="Increase text size" aria-pressed="false" hidden>Aa</button>'
        mathjax=(f'<script defer src="{prefix}assets/mathjax-config.js"></script><script defer src="{prefix}assets/vendor/mathjax/tex-svg.js"></script>' if '\\(' in body or '\\[' in body else '')
        outputs[source]=fill(TEMPLATES/'reader.html.in',dict(
            TITLE='Quantum Research Center: quantum science courses, research questions and papers' if source=='index.html' else esc(title)+' | Quantum Research Center',
            DESCRIPTION=esc(description),CANONICAL=canonical,SOCIAL=social_meta(title,description,canonical,'website'),SITE_DATA=site_data(book['url']) if source=='index.html' else '',
            PREFIX=prefix,MATHJAX=mathjax,EMAIL=book['email'],
            BODY_CLASS=('landing' if source=='index.html' else 'reader')+(' section-home' if section_home else '')+(' research-question' if current and current.get('manuscript') or source.startswith('research/theorem-of-the-day/') and source!=THEOREM_HOME else ''),
            INTRO_CURRENT='aria-current="page"' if source==intro_target else '',INTRO_TARGET=intro_target,INTRO_LABEL=intro_label,SIDEBAR=sidebar_contents,
            OUTER_BODY='' if section_home else '<div class="book-body">',INNER_BODY='<div class="book-body">' if section_home else '',
            TOOLBAR_CLASS=' editorial-header' if section_home else '',TOOLBAR_LINK=toolbar_link,NAVIGATION=landing_nav,FONT_TOGGLE=font_toggle,BODY=body,PAGER=pager,LOCAL=local))
    theorem_book=json.loads((ROOT/'content/theorems.json').read_text())
    theorem_list=theorem_entries(theorem_book)
    latest=theorem_list[0]
    research_body=research_index(ROOT,book['categories'],(latest['title'],relative(latest['_path'],'research/index.html')))
    page('research/index.html','Quantum Research',research_body,[('research-map','Questions'),('method','Method'),('more','Also in research')],
         description='Research questions in quantum science, each pinned to the part of the map it concerns and developed as a model, a worked calculation, and an account of what is established and what is not.')
    render_news(ROOT, page, outputs, book['url'])
    article_dates = render_editorial(ROOT, outputs, book, site_logo, social_meta, json_ld)
    education=education_map(ROOT,courses)
    page('education/index.html','Education',education,[('course-map','Course map'),('course-panels','Selected course'),('all-courses','All courses')])
    for index,item in enumerate(entries):
        source=path(item)
        is_question=bool(item.get('manuscript'))
        body=breadcrumbs(item)+f'<header class="research-heading"><p class="kicker">{"Research question" if is_question else "Research category"}</p><h1>{esc(item["title"])}</h1><p class="lead">{esc(item["summary"])}</p></header>'
        sections=[]
        descendants=children.get(source,[])
        if is_question:
            manuscript=ROOT/item['manuscript']
            if not manuscript.resolve().is_relative_to((ROOT/'content/research').resolve()):
                raise ValueError('Research manuscript outside content/research')
            body+='<p class="research-reading-note">A worked entry into an open research direction · Sources checked '+item.get('reviewed','20 October 2026')+'</p>'+manuscript.read_text()
            sections=[('perspective','The question'),('mathematics','The mathematics'),('known','Known results'),('frontier','The frontier'),('investigation','Next investigation')]
        else:
            body+='<section id="overview"><h2>The field in perspective</h2>'+''.join('<p>'+esc(p)+'</p>' for p in item['paragraphs'])+'</section>'
            sections.append(('overview','Perspective'))
            if descendants:
                body+='<section id="topics"><h2>Fundamental questions</h2>'+keywords(descendants,source)+'</section>'
                sections.append(('topics','Research questions'))
            if item['questions']:
                body+='<section id="questions"><h2>Open problems</h2><ul>'+''.join('<li>'+esc(q)+'</li>' for q in item['questions'])+'</ul></section>'
                sections.append(('questions','Open problems'))
        if item['papers']:
            body+='<section id="references"><h2>Selected references</h2>'+bibliography(item['papers'])+'<p class="reference-note">Years refer to first arXiv submission. Publication details are available in the linked records.</p></section>'
            sections.append(('references','Selected references'))
        page(source,item['title'],body,sections,item,entries[index-1] if index else None,entries[index+1] if index+1<len(entries) else None)
    student_source='research/students/index.html'
    student_body=site_crumbs(student_source,'Students and contributions')+'<header class="title-page"><p class="kicker">Research community</p><h1>Students and contributions</h1><p class="subtitle">Student projects and documented contributions across our research areas.</p></header><section id="contributions"><h2>Student contributions</h2>'
    students=json.loads((ROOT/'content/student.json').read_text())['students']
    if not students:
        student_body+='<p>Student profiles and contributions will be added here as projects are documented.</p>'
    def student_url(value):
        url=urlsplit(value)
        if url.scheme not in ('','https','http') or url.netloc and not url.scheme:
            raise ValueError('Unsupported student link: '+value)
        if url.scheme:return esc(value)
        return esc(relative(value,student_source))
    for student in students:
        student_body+='<section class="student-profile"><h3>'+esc(student['name'])+'</h3>'
        if student.get('affiliation'):student_body+='<p class="student-affiliation">'+esc(student['affiliation'])+'</p>'
        student_body+='<ul class="student-contributions">'
        for contribution in student['contributions']:
            title=esc(contribution['title'])
            if contribution.get('topic'):title='<a href="'+student_url(contribution['topic'])+'">'+title+'</a>'
            student_body+='<li><h4>'+title+'</h4>'
            if contribution.get('problem'):
                student_body+='<p><strong>Problem:</strong> '+esc(contribution['problem'])+'</p>'
            student_body+='<p>'+('<strong>Contribution:</strong> ' if contribution.get('problem') else '')+esc(contribution['description'])+'</p>'
            metadata=[contribution.get('period'),contribution.get('status')]
            if any(metadata):student_body+='<p class="contribution-meta">'+esc(' · '.join(x for x in metadata if x))+'</p>'
            if contribution.get('outputs'):
                student_body+='<ul class="contribution-outputs">'+''.join('<li><a href="'+student_url(output['url'])+'">'+esc(output['label'])+'</a></li>' for output in contribution['outputs'])+'</ul>'
            student_body+='</li>'
        student_body+='</ul></section>'
    student_body+='</section>'
    page(student_source,'Students and contributions',student_body,[('contributions','Student contributions')],
         description='Student projects, papers, and documented contributions to work at the Center.')
    render_projects(json.loads((ROOT/'content/projects.json').read_text()),page)
    render_theorems(theorem_book,theorem_list,page)
    used=list(dict.fromkeys(ref for item in entries for ref in item['papers']))
    page('references/index.html','Bibliography','<p class="kicker">Reference material</p><h1>Bibliography</h1><p class="lead">Papers cited across the research questions, with links to the sources.</p><section id="papers"><h2>Research papers and reviews</h2>'+bibliography(used)+'</section>',[('papers','Papers and reviews')],
         description='Papers cited across the research questions, with links to journals and preprint servers.')
    move_section_fronts(outputs, book['url'])
    forward_to_components(outputs, book['url'])
    # One public-page inventory drives both maps, including standalone and nested pages.
    graph = render_site_graph(ROOT, outputs, book['url'], site_logo, site_navigation)
    listed = [node['id'] for node in graph['nodes'] if node['id'] not in UNLISTED and node['id'] not in components.forwards()]
    listed += list(components.pages())  # the component repositories' pages are part of the site
    approved={name:paper['approved_on'] for name,paper in papers_by_path.items() if paper.get('approved_on')}
    approved.update(article_dates)
    outputs['sitemap.xml']='<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+book['url']+'/'+p.removesuffix('index.html')+'</loc>'+(f'<lastmod>{approved[p]}</lastmod>' if p in approved else '')+'</url>' for p in dict.fromkeys(listed))+'</urlset>\n'
    # Chapter fragments under content/ are build inputs, not pages.
    outputs['robots.txt']='User-agent: *\nAllow: /\nDisallow: /content/\nDisallow: /education/*/content/\nSitemap: '+book['url']+'/sitemap.xml\n'
    for old,target in RESEARCH_REDIRECTS.items():
        if old in outputs or target not in outputs:
            raise ValueError('Invalid research redirect: '+old+' → '+target)
        href=esc(relative(target,old))
        canonical=esc(book['url']+'/'+target.removesuffix('index.html'))
        outputs[old]=f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Research page moved | Quantum Research Center</title><meta name="robots" content="noindex"><link rel="canonical" href="{canonical}"><meta http-equiv="refresh" content="0;url={href}"></head><body><main><h1>Research has been reorganized</h1><p>This overview now leads to a related research question. <a href="{href}">Continue to the research page →</a></p></main></body></html>'
    return {name:(mark_generated(version_assets(name,source)) if name.endswith('.html') else source) for name,source in outputs.items()}

# The quantum map is the site's interface: a section's front address opens the map with that section's layer on, and
# the page that used to stand there moves beside it, in the same folder, as the section's plain list.
SECTION_FRONTS={'education/index.html':('education/list.html','courses','Courses'),
                'research/index.html':('research/list.html','research','Research'),
                'news/index.html':('news/list.html','news','News')}
UNLISTED|=set(SECTION_FRONTS)  # the old front addresses only forward to the map
def move_section_fronts(outputs,url):
    for front,(moved,layer,label) in SECTION_FRONTS.items():
        page=outputs.pop(front,None)
        if page is None:raise ValueError('Missing section front: '+front)
        if moved:
            old=url+'/'+front.removesuffix('index.html')
            outputs[moved]=page.replace(f'href="{old}"',f'href="{url}/{moved}"').replace(f'content="{old}"',f'content="{url}/{moved}"')
        target='../index.html#layers='+layer
        outputs[front]=('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{label} | Quantum Research Center</title><meta name="robots" content="noindex"><link rel="canonical" href="{url}/">'
            f'<meta http-equiv="refresh" content="0;url={target}"></head><body><main><h1>{label}</h1>'
            +f'<p>This section is shown on the quantum map. <a href="{target}">Open the map at {label} →</a></p>'
              f'<p><a href="{posixpath.basename(moved)}">{label} as a list</a></p></main></body></html>')

def forward_to_components(outputs,url):
    # Pages that moved to a component repository (scripts/components.py): the old address forwards to the new one.
    for old,new in components.forwards().items():
        if old in outputs:raise ValueError('A page that moved to a component is still built here: '+old)
        href=esc(relative(new,old))
        outputs[old]=('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>Page moved | Quantum Research Center</title><meta name="robots" content="noindex"><link rel="canonical" href="{esc(url+"/"+new.removesuffix("index.html"))}">'
            f'<meta http-equiv="refresh" content="0;url={href}"></head><body><main><h1>This page has moved</h1>'
            f'<p><a href="{href}">Continue to its new address →</a></p></main></body></html>')

THEOREM_HOME='research/theorem-of-the-day/index.html'
THEOREM_SECTIONS=[('statement','The theorem'),('proof','The proof'),('discovery','New result'),('check','Worked check')]
def render_projects(book,page):
    """research/projects/index.html: the organization's project repositories. The page leads with where the projects
    work on the quantum map (quantum-map/build.py, projects_figure), then each project with the places it works on,
    its website and its repository; projects on no place of the map follow under their own heading."""
    import importlib.util
    spec=importlib.util.spec_from_file_location('quantum_map_build',ROOT/'quantum-map/build.py')
    qmap=importlib.util.module_from_spec(spec);spec.loader.exec_module(qmap)
    m=qmap.load()
    place_page=lambda pid:f'../../quantum-map/places/{pid}.html'
    figure=qmap.projects_figure(m,place_page)
    on_map=qmap.projects_on_map(m)
    def entry(project):
        repo=project['repo']
        if not re.fullmatch(r'[A-Za-z0-9._-]+',repo):raise ValueError('Unsupported repository name: '+repo)
        out=f'<section class="research-project" id="{esc(repo)}"><h3>'+esc(project['title'])+'</h3>'
        if project.get('question'):out+='<p class="project-question">'+esc(project['question'])+'</p>'
        if project.get('description'):out+='<p>'+esc(project['description'])+'</p>'
        if repo in on_map:
            out+=('<p class="project-places"><span class="project-places-head">Works on</span> '+''.join(
                f'<a href="{place_page(pid)}"><span class="dot" style="background:{qmap.field_colour(m,pid)}"></span>{esc(m.places[pid]["name"])}</a>'
                for pid in on_map[repo]['s'])+'</p>')
        if project.get('status'):out+='<p class="contribution-meta">'+esc(project['status'])+'</p>'
        links=([('Open the project',f"{book['site']}/{repo}/")] if project.get('website') else [])+[('Repository on GitHub',f"{book['org']}/{repo}")]
        return out+'<ul class="contribution-outputs">'+''.join(f'<li><a href="{esc(url)}">{label}</a></li>' for label,url in links)+'</ul></section>'
    mapped=[p for p in book['projects'] if p['repo'] in on_map]
    other=[p for p in book['projects'] if p['repo'] not in on_map]
    body=(site_crumbs('research/projects/index.html','Projects')+
          '<header class="title-page"><p class="kicker">Research projects</p><h1>Projects</h1><p class="subtitle">Interactive maps and guides developed at the Center, each in its own open repository and published on this site under its name.</p></header>'
          +figure+'<section id="projects"><h2>On the quantum map</h2>'+''.join(entry(p) for p in mapped)+'</section>')
    sections=[('projects','On the quantum map')]
    if other:
        body+=('<section id="other-projects"><h2>Outside the map</h2><p>Projects that work on no place of the quantum map yet, '
               'or on subjects outside it.</p>'+''.join(entry(p) for p in other)+'</section>')
        sections.append(('other-projects','Outside the map'))
    page('research/projects/index.html','Projects',body,sections,
         description='Interactive maps and guides developed at the Quantum Research Center, shown at the places of the quantum map they work on, each with its website and open repository.')


def theorem_date(value):
    import datetime
    day=datetime.date.fromisoformat(value)
    return f'{day.day} {day:%B %Y}'
def theorem_entries(theorem_book):
    """Theorems newest first, each with its page path; ids and dates must be unique."""
    entries=[]
    for item in theorem_book['theorems']:
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',item['id']):raise ValueError('Invalid theorem slug: '+item['id'])
        theorem_date(item['date'])
        entries.append(dict(item,_path=f'research/theorem-of-the-day/{item["id"]}/index.html'))
    for key in ('id','date'):
        if len({item[key] for item in entries})!=len(entries):raise ValueError('Duplicate theorem '+key)
    if not entries:raise ValueError('Theorem of the Day needs at least one theorem')
    return sorted(entries,key=lambda item:item['date'],reverse=True)
def render_theorems(theorem_book,entries,page):
    def card(item,source):
        return ('<li><a href="'+relative(item['_path'],source)+'">'+esc(item['title'])+'<span aria-hidden="true"> ↗</span></a>'
            '<p class="theorem-meta">'+esc(theorem_date(item['date']))+' · '+esc(item['field'])+'</p><p>'+esc(item['summary'])+'</p>'
            '<p class="theorem-meta">New result: '+esc(item['new_result'])+'</p></li>')
    crumbs=lambda source,current:site_crumbs(source,current or 'Theorem of the Day')
    latest,earlier=entries[0],entries[1:]
    body=(crumbs(THEOREM_HOME,None)+'<header class="title-page"><p class="kicker">Research</p><h1>Theorem of the Day</h1><p class="subtitle">'+esc(theorem_book['summary'])+'</p></header>'
        '<section id="today"><h2>Today’s theorem</h2><ol class="research-question-list">'+card(latest,THEOREM_HOME)+'</ol></section>'
        '<section id="format"><h2>How each entry works</h2><p>Each entry states a theorem from quantum mechanics, quantum computing, or quantum information theory precisely, with its assumptions, and gives a complete proof. It then derives a new result from the same idea and proves it in full. A worked numerical check follows.</p>'
        '<p>A new result is our own contribution and has not been peer reviewed. Each entry says which parts are already known, cites the closest prior work, and invites corrections.</p></section>')
    sections=[('today','Today’s theorem'),('format','How entries work')]
    if earlier:
        body+='<section id="archive"><h2>Earlier theorems</h2><ol class="research-question-list">'+''.join(card(item,THEOREM_HOME) for item in earlier)+'</ol></section>'
        sections.append(('archive','Earlier theorems'))
    page(THEOREM_HOME,'Theorem of the Day',body,sections,description=theorem_book['summary'])
    for index,item in enumerate(entries):
        source=item['_path'];manuscript=ROOT/item['manuscript']
        if not manuscript.resolve().is_relative_to((ROOT/'content/theorems').resolve()):raise ValueError('Theorem manuscript outside content/theorems')
        body=(crumbs(source,item['title'])+'<header class="research-heading"><p class="kicker">Theorem of the Day · '+esc(theorem_date(item['date']))+'</p><h1>'+esc(item['title'])+'</h1><p class="lead">'+esc(item['summary'])+'</p></header>'
            '<p class="research-reading-note">'+esc(item['field'])+' · Statement, complete proof, and a new result: '+esc(item['new_result'])+'</p>'+manuscript.read_text())
        refs=''.join('<li>'+(f'<a href="{esc(r["url"])}">{esc(r["title"])}</a>' if r.get('url') else '<cite>'+esc(r['title'])+'</cite>')+f'<p>{esc(r["authors"])}. {r["year"]}.</p><p class="annotation">{esc(r["note"])}</p></li>' for r in item['references'])
        body+='<section id="references"><h2>References</h2><ol class="references">'+refs+'</ol></section>'
        pager='<nav class="page-navigation" aria-label="Theorem navigation">'
        pager+=(f'<a rel="prev" href="{relative(entries[index+1]["_path"],source)}"><small>← Earlier</small>{esc(entries[index+1]["title"])}</a>' if index+1<len(entries) else '<span></span>')
        pager+=(f'<a rel="next" href="{relative(entries[index-1]["_path"],source)}"><small>Later →</small>{esc(entries[index-1]["title"])}</a>' if index else '')
        body+=pager+'</nav>'
        page(source,item['title'],body,THEOREM_SECTIONS+[('references','References')],description=item['summary'])

def interference_hero(phi=0.4):
    # The landing figure: two-path interference drawn as a transition diagram, as in the book.
    # 0 --H--> (0,1) --phase on 1--> --H--> outputs. hero.js redraws the dynamic parts as phi moves;
    # this static drawing (phi in units of pi) is what readers without JavaScript see.
    import math
    X,Y,R=(44,102,160,218),(96,204),13
    a=math.pi*phi
    def arrow(x1,y1,x2,y2,cls,amp):
        dx,dy=x2-x1,y2-y1;n=math.hypot(dx,dy);ux,uy=dx/n,dy/n
        return f'<line class="{cls}" x1="{x1+ux*(R+3):.1f}" y1="{y1+uy*(R+3):.1f}" x2="{x2-ux*(R+5):.1f}" y2="{y2-uy*(R+5):.1f}" stroke-width="{1+3.2*amp:.2f}" marker-end="url(#hx-head-{cls[3:]})"/>'
    def node(x,y,prob,ident=''):
        return f'<circle class="hx-node" cx="{x}" cy="{y}" r="{R}"/><circle class="hx-fill"{ident} cx="{x}" cy="{y}" r="{R*math.sqrt(prob):.2f}"/>'
    def dial(k):
        cx,cy=304,Y[k];theta=a+math.pi*k
        bx,by=cx+19,cy;vx,vy=bx+19*math.cos(theta),by-19*math.sin(theta);prob=((vx-cx)**2+(vy-cy)**2)/1444
        return (f'<circle class="hx-unit" cx="{cx}" cy="{cy}" r="38"/><line class="hx-blue" id="hx-b{k}" x1="{cx}" y1="{cy}" x2="{bx}" y2="{by}"/>'
                f'<line class="hx-violet" id="hx-v{k}" x1="{bx}" y1="{by}" x2="{vx:.2f}" y2="{vy:.2f}"/><line class="hx-sum" id="hx-r{k}" x1="{cx}" y1="{cy}" x2="{vx:.2f}" y2="{vy:.2f}"/>'
                f'<circle class="hx-tip" id="hx-t{k}" cx="{vx:.2f}" cy="{vy:.2f}" r="3"/><text class="hx-prob" id="hx-p{k}" x="{cx}" y="{cy+54}">P = {prob:.2f}</text>')
    p0=math.cos(a/2)**2
    s=1/math.sqrt(2)
    svg=('<svg viewBox="0 0 360 276" role="img" aria-labelledby="hx-title hx-desc"><title id="hx-title">Two paths interfering</title>'
         f'<desc id="hx-desc">The computation starts in configuration 0. A Hadamard step splits it into 0 and 1, the path through 1 gains a phase, and a second Hadamard step recombines them. Each outcome receives one arrow from each path; its probability is the squared length of their sum. At phase {phi:.2f} pi the probability of 0 is {p0:.2f}.</desc>'
         '<defs>'+''.join(f'<marker id="hx-head-{c}" viewBox="0 0 8 8" refX="6" refY="4" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto"><path class="hx-{c}-head" d="M0 0L8 4L0 8z"/></marker>' for c in ('blue','violet'))+'</defs>'
         '<g class="hx-labels"><text x="8" y="'+str(Y[0]+5)+'">|0⟩</text><text x="8" y="'+str(Y[1]+5)+'">|1⟩</text>'
         f'<text class="hx-step" x="{(X[0]+X[1])/2:.0f}" y="262">H</text><text class="hx-step" x="{(X[1]+X[2])/2:.0f}" y="262">phase φ</text><text class="hx-step" x="{(X[2]+X[3])/2:.0f}" y="262">H</text><text class="hx-step" x="304" y="44">sum of paths</text></g>'
         +arrow(X[0],Y[0],X[1],Y[0],'hx-blue',s)+arrow(X[0],Y[0],X[1],Y[1],'hx-violet',s)
         +arrow(X[1],Y[0],X[2],Y[0],'hx-blue',s)+arrow(X[1],Y[1],X[2],Y[1],'hx-violet',s)
         +arrow(X[2],Y[0],X[3],Y[0],'hx-blue',.5)+arrow(X[2],Y[0],X[3],Y[1],'hx-blue',.5)+arrow(X[2],Y[1],X[3],Y[0],'hx-violet',.5)+arrow(X[2],Y[1],X[3],Y[1],'hx-violet',.5)
         +f'<g class="hx-phase"><circle cx="{(X[1]+X[2])/2}" cy="{Y[1]-22}" r="9"/><line id="hx-hand" x1="{(X[1]+X[2])/2}" y1="{Y[1]-22}" x2="{(X[1]+X[2])/2+8*math.cos(a):.2f}" y2="{Y[1]-22-8*math.sin(a):.2f}"/></g>'
         +node(X[0],Y[0],1)+node(X[0],Y[1],0)+node(X[1],Y[0],.5)+node(X[1],Y[1],.5)+node(X[2],Y[0],.5)+node(X[2],Y[1],.5)
         +node(X[3],Y[0],p0,' id="hx-o0"')+node(X[3],Y[1],1-p0,' id="hx-o1"')+dial(0)+dial(1)+'</svg>')
    return (f'<figure class="hero-visual interference-hero">{svg}<div class="hx-control"><label for="hx-phase">Phase φ</label>'
            f'<input id="hx-phase" type="range" min="0" max="200" step="1" value="{round(phi*100)}"><output id="hx-value" for="hx-phase">{phi:.2f}π</output></div>'
            '<figcaption>Two paths, one outcome</figcaption><button type="button" data-motion hidden>Pause motion</button></figure><script defer src="hero.js"></script>')

def json_ld(data):
    # Structured data for search engines; '</' is escaped so the JSON cannot close the script element.
    return '<script type="application/ld+json">'+json.dumps(data,ensure_ascii=False).replace('</','<\\/')+'</script>'

def site_data(url):
    return json_ld({'@context':'https://schema.org','@type':'WebSite','name':'Quantum Research Center','url':url+'/',
        'description':'Courses, research questions and selected papers in quantum science and quantum computing.',
        'publisher':{'@type':'Organization','name':'Quantum Research Center','url':url+'/','logo':url+'/icons/icon.svg'}})

def article_data(url,paper,source,title,description):
    # A news page summarizes one arXiv paper; the paper itself is cited, not claimed.
    if not paper: return ''
    data={'@context':'https://schema.org','@type':'Article','headline':title[:110],'description':re.sub(r'\\[()\[\]]','',description or ''),
        'url':url+'/'+source.removesuffix('index.html'),'datePublished':paper.get('approved_on'),'inLanguage':'en',
        'publisher':{'@type':'Organization','name':'Quantum Research Center','url':url+'/'},
        'citation':{'@type':'ScholarlyArticle','name':paper['title'],'url':'https://arxiv.org/abs/'+paper['id'],
            'author':[{'@type':'Person','name':name.strip()} for name in paper['authors'].split(';')]}}
    return json_ld({k:v for k,v in data.items() if v})

def social_meta(title,description,url,kind):
    # Link previews (Open Graph / Twitter); TeX delimiters read badly in a preview card.
    text=re.sub(r'\\[()\[\]]','',description)
    return (f'<meta property="og:type" content="{kind}"><meta property="og:site_name" content="Quantum Research Center">'
        f'<meta property="og:title" content="{esc('Quantum Research Center' if title=='Home' else title+' | Quantum Research Center')}"><meta property="og:description" content="{esc(text)}">'
        f'<meta property="og:url" content="{esc(url)}"><meta name="twitter:card" content="summary">')

GENERATED_NOTE='<!-- Generated by scripts/build.py from content/*.json. Edit those sources and rebuild; changes made here are overwritten. -->'
def mark_generated(source):
    head,sep,rest=source.partition('>')
    return head+sep+GENERATED_NOTE+rest if head.lower().startswith('<!doctype') else GENERATED_NOTE+source

ASSET_DIGESTS={}
def asset_digest(target):
    if target not in ASSET_DIGESTS:ASSET_DIGESTS[target]=hashlib.sha256(target.read_bytes()).hexdigest()[:10]
    return ASSET_DIGESTS[target]

def version_assets(name,source):
    # Stylesheets and scripts are cached for hours by the CDN and browsers; a content
    # hash in the URL makes each deploy fetch exactly the files its HTML expects.
    def stamp(match):
        attribute,url=match.group(1),match.group(2)
        target=ROOT/os.path.normpath(str(Path(name).parent/url))
        if not target.is_file():return match.group(0)
        return f'{attribute}="{url}?v={asset_digest(target)}"'
    return re.sub(r'(href|src)="((?![a-z]+:)[^"?#]+\.(?:css|js))"',stamp,source)

class Page(HTMLParser):
    def __init__(self,source):
        super().__init__();self.ids=[];self.refs=[];self.headings=0;self.feed(source)
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if 'id' in attrs:self.ids.append(attrs['id'])
        if tag=='h1':self.headings+=1
        for key in ['href','src']:
            if key in attrs:self.refs.append(attrs[key])
        for key in ['aria-controls','aria-labelledby']:
            self.refs.extend('#'+v for v in attrs.get(key,'').split())
def check_output(output):
    pages={p:Page(s) for p,s in output.items() if p.endswith('.html')}
    served=components.pages()  # pages of the component repositories, as their manifests list them
    for name,page in pages.items():
        if page.headings!=1 or len(page.ids)!=len(set(page.ids)):raise ValueError('Invalid headings or IDs: '+name)
        for ref in page.refs:
            url=urlsplit(ref)
            if url.scheme or url.netloc:continue
            target=os.path.normpath(str(Path(name).parent/url.path)) if url.path else name
            if target not in output and target not in served and not (ROOT/target).is_file():raise ValueError(f'Broken link: {name} → {ref}')
            if url.fragment and target in pages and url.fragment not in pages[target].ids:raise ValueError('Broken anchor: '+ref)
    # The landing page is the quantum map (quantum-map/build.py writes it), so the walk starts from what it links to.
    landing=ROOT/'index.html'
    pending=['index.html'] if 'index.html' in pages else [os.path.normpath(urlsplit(r).path) for r in (Page(landing.read_text()).refs if landing.is_file() else []) if urlsplit(r).path and not urlsplit(r).scheme and os.path.normpath(urlsplit(r).path) in pages]
    reached=set()
    while pending:
        p=pending.pop()
        if p in reached:continue
        reached.add(p)
        for ref in pages[p].refs:
            u=urlsplit(ref)
            if u.scheme or u.netloc:continue
            target=os.path.normpath(str(Path(p).parent/u.path)) if u.path else p
            if target in pages:pending.append(target)
    unreached=set(pages)-reached-UNLISTED-set(components.forwards())  # an old address that forwards is not linked
    if unreached:raise ValueError('Unreachable pages: '+', '.join(sorted(unreached)[:12]))

# Fingerprints of the files this build last wrote, so hand edits to generated pages are noticed
# instead of silently overwritten. Local only (gitignored); a missing manifest disables the guard once.
MANIFEST=ROOT/'scripts/.generated-manifest.json'
def fingerprint(text):return hashlib.sha256(text.encode()).hexdigest()
def hand_edited(output):
    known=json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    edited=[]
    for name,source in output.items():
        target=ROOT/name
        if name in known and target.exists():
            current=target.read_text()
            if current!=source and fingerprint(current)!=known[name]:edited.append(name)
    return edited
def record_generated(output,names=None):
    known=json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    known.update({name:fingerprint(output[name]) for name in (names or output)})
    known={name:value for name,value in known.items() if name in output}
    MANIFEST.write_text(json.dumps(known,indent=0,sort_keys=True)+'\n')

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true')
    parser.add_argument('--force',action='store_true',help='overwrite generated pages even if they were edited by hand')
    args=parser.parse_args()
    output=render(json.loads((ROOT/'content/research.json').read_text()));check_output(output)
    if not args.check and not args.force:
        edited=hand_edited(output)
        if edited:
            raise SystemExit('These generated pages were edited by hand since the last build:\n  '+'\n  '.join(edited)+
                '\nMove the changes into content/*.json (or scripts/build.py), then rebuild; or rerun with --force to discard them.')
    for name,source in output.items():
        target=ROOT/name
        if args.check:
            if not target.exists() or target.read_text()!=source:raise ValueError('Stale output: '+name)
        else:target.parent.mkdir(parents=True,exist_ok=True);target.write_text(source)
    if not args.check:record_generated(output)
    for target in orphaned_news_pages(output):
        if args.check:raise ValueError('Withdrawn page still present: '+str(target.relative_to(ROOT)))
        remove_page(target)
    print(f"{sum(name.endswith('.html') for name in output)} HTML pages validated; all local links and page reachability pass.")

def orphaned_news_pages(output):
    # Only managed article/paper pages can be withdrawn; never remove hand-authored sections.
    candidates = [p for pattern in ('*/index.html', 'papers/*/index.html') for p in (ROOT/'news').glob(pattern)
                  if re.fullmatch(r'(?:[0-9]{4}\.[0-9]{4,5}|quant-ph-[0-9]{7})', p.parent.name)]
    candidates.extend((ROOT/'news/articles').glob('*/index.html'))
    candidates.extend((ROOT/'news/papers/archive').glob('*/index.html'))
    candidates.extend((ROOT/'website-map/sections').glob('*.html'))  # one per site section; a retired section leaves one behind
    return [p for p in candidates if str(p.relative_to(ROOT)) not in output
            and GENERATED_NOTE in p.read_text()]

def remove_page(target):
    target.unlink()
    if not any(target.parent.iterdir()):target.parent.rmdir()
if __name__=='__main__':main()
