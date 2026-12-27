#!/usr/bin/env python3
"""Build the site's own generated pages (news, forwarding pages, section fronts, sitemap) with the standard library."""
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
# Editorial pages stay out of the public sitemap.
UNLISTED = {'news/papers.html'}

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from site_navigation import site_navigation, site_crumbs
from news_articles import render_editorial, stream_nav
from site_graph import render_site_graph
import components
from site_logo import site_logo  # noqa: E402  (shared with the course builds)
from page_template import fill
TEMPLATES=ROOT/'scripts/templates'
def esc(value): return html.escape(str(value), quote=True)
def path(item): return item['_path']
def relative(target, source): return os.path.relpath(target, Path(source).parent).replace(os.sep, '/')
def render(book):
    """The site's own generated pages: the news pages, the forwarding pages, the section fronts and the sitemap. The
    courses, research, tools and games are built by their own repositories (scripts/components.py)."""
    ASSET_DIGESTS.clear()
    papers_by_path={paper_path(paper):paper for paper in load_papers(ROOT)['papers']}
    outputs = {}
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
        raise ValueError('Only news pages are built with this template: '+source)
    render_news(ROOT, page, outputs, book['url'])
    article_dates = render_editorial(ROOT, outputs, book, site_logo, social_meta, json_ld)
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
    outputs['robots.txt']='User-agent: *\nAllow: /\nDisallow: /content/\nSitemap: '+book['url']+'/sitemap.xml\n'
    return {name:(mark_generated(version_assets(name,source)) if name.endswith('.html') else source) for name,source in outputs.items()}

# The quantum map is the site's interface: a section's front address opens the map with that section's layer on, and
# the page that used to stand there moves beside it, in the same folder, as the section's plain list.
SECTION_FRONTS={'news/index.html':('news/list.html','news','News')}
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
    output=render(json.loads((ROOT/'content/site.json').read_text()));check_output(output)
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
