#!/usr/bin/env python3
"""Build the site's own pages (the landing page, companies, conferences, the not-found page that forwards old addresses),
the frame for the component repositories, and the website map and sitemap, with the standard library."""
import argparse
import hashlib
import html
import json
import os
import re
import sys
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
# Pages kept out of the public sitemap.
UNLISTED = {'404.html'}  # the not-found page, which also forwards old addresses

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from site_navigation import site_navigation
from site_shell import render_site
from site_graph import render_site_graph
import components
from site_logo import site_logo  # noqa: E402  (shared with the course builds)
def esc(value): return html.escape(str(value), quote=True)
def relative(target, source): return os.path.relpath(target, Path(source).parent).replace(os.sep, '/')
def render(book):
    """The site's own generated pages: companies and conferences in the site's frame, the frame for the component
    repositories (assets/shell.json), the not-found page that forwards old addresses (404.html) and the sitemap. The news, courses, research, tools and
    games are built by their own repositories (scripts/components.py)."""
    ASSET_DIGESTS.clear()
    outputs = {}
    render_site(ROOT, outputs, book, site_logo, social_meta, json_ld)
    import site_index; site_index.write(ROOT, outputs)  # the site's own pages for the bar's search; the parts publish theirs
    forward_to_components(outputs, book['email'])
    # One public-page inventory drives both maps, including standalone and nested pages.
    graph = render_site_graph(ROOT, outputs, book['url'], site_logo, site_navigation)
    mounts = tuple(c['mount']+'/' for c in components.COMPONENTS.values())
    listed = [node['id'] for node in graph['nodes'] if node['id'] not in UNLISTED and not node['id'].startswith(mounts)]
    # The site's own pages; each part publishes the sitemap of its pages at <mount>/sitemap.xml when it deploys, and the
    # site's sitemap.xml is the index of them all, so a part's new pages are listed without a build of the site.
    outputs['sitemap-site.xml']='<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+book['url']+'/'+p.removesuffix('index.html')+'</loc></url>' for p in dict.fromkeys(listed))+'</urlset>\n'
    outputs['sitemap.xml']=('<?xml version="1.0" encoding="UTF-8"?><sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        +''.join(f'<sitemap><loc>{book["url"]}/{name}</loc></sitemap>' for name in ['sitemap-site.xml']+[f'{c["mount"]}/sitemap.xml' for c in components.COMPONENTS.values()])
        +'</sitemapindex>\n')
    # Chapter fragments under content/ are build inputs, not pages.
    outputs['robots.txt']='User-agent: *\nAllow: /\nDisallow: /content/\nSitemap: '+book['url']+'/sitemap.xml\n'
    return {name:(mark_generated(version_assets(name,source)) if name.endswith('.html') else source) for name,source in outputs.items()}

def forward_to_components(outputs,email):
    # Pages that moved to a component repository (scripts/components.py) keep their old addresses through one page:
    # GitHub Pages serves 404.html for any address the site does not have, and it sends an old address on to the
    # new one, keeping a map view or an anchor. An address that never existed gets the plain not-found page.
    exact,prefixes=components.moves()
    sections=''.join(f'<li><a href="/{esc(href)}">{esc(label)}</a></li>' for href,label in
        [('index.html','Home'),('map/index.html','Map'),('education/index.html','Courses'),('news/index.html','News'),('research/index.html','Research'),('software/index.html','Tools')])
    script=('<script>(()=>{const exact='+json.dumps(exact)+',moved='+json.dumps(prefixes)+';'
        "let p=location.pathname.replace(/^\\/+/,'');if(p===''||p.endsWith('/'))p+='index.html';"
        'let to=exact[p];if(!to){const m=moved.find(([o])=>p.startsWith(o));if(m)to=m[1]+p.slice(m[0].length);}'
        "if(to)location.replace('/'+to+location.hash);})();</script>")
    # The site's own frame, with every link starting at the site's root, since the page is served at any address.
    from site_shell import head_tags,refinements,bar,footer,stamp_assets
    stamped=lambda text:stamp_assets(ROOT,text).replace('{root}','/')  # versioned, then from the site's root
    nav=site_navigation('component/index.html','editorial-nav').replace('href="../','href="/')
    outputs['404.html']=('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<title>Page not found | Quantum Research Center</title><meta name="robots" content="noindex">{script}{stamped(head_tags("{root}"))}{stamped(refinements("{root}"))}</head>'
        f'<body class="editorial">{bar("/",nav,site_logo)}<main id="main" tabindex="-1" class="editorial-main"><header class="editorial-intro compact"><h1>Page not found</h1>'
        '<p>This address has no page. A page that moved to a new address is sent on automatically; if nothing happened, '
        f'start from one of these:</p></header><ul>{sections}</ul></main>{footer("/",email)}</body></html>')

def json_ld(data):
    # Structured data for search engines; '</' is escaped so the JSON cannot close the script element.
    return '<script type="application/ld+json">'+json.dumps(data,ensure_ascii=False).replace('</','<\\/')+'</script>'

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
    served=components.served()  # pages and files of the component repositories, as their manifests list them
    for name,page in pages.items():
        if page.headings!=1 or len(page.ids)!=len(set(page.ids)):raise ValueError('Invalid headings or IDs: '+name)
        for ref in page.refs:
            url=urlsplit(ref)
            if url.scheme or url.netloc:continue
            # A root-relative link (/styles.css, in the not-found page served at any address) starts at the site's root.
            target=(os.path.normpath(url.path.lstrip('/')) if url.path.startswith('/') else os.path.normpath(str(Path(name).parent/url.path))) if url.path else name
            if target not in output and target not in served and not (ROOT/target).is_file():raise ValueError(f'Broken link: {name} → {ref}')
            if url.fragment and target in pages and url.fragment not in pages[target].ids:raise ValueError('Broken anchor: '+ref)
    # Every page is reached from the landing page (scripts/landing.py).
    pending=['index.html']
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
    unreached=set(pages)-reached-UNLISTED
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
    for target in orphaned_pages(output):
        if args.check:raise ValueError('Withdrawn page still present: '+str(target.relative_to(ROOT)))
        remove_page(target)
    print(f"{sum(name.endswith('.html') for name in output)} HTML pages validated; all local links and page reachability pass.")

def orphaned_pages(output):
    # The site's own generated pages that a build no longer writes: one website-map page per site section, left behind
    # when a section is retired. Component repositories remove their own withdrawn pages.
    candidates = list((ROOT/'website-map/sections').glob('*.html'))
    return [p for p in candidates if str(p.relative_to(ROOT)) not in output and GENERATED_NOTE in p.read_text()]

def remove_page(target):
    target.unlink()
    if not any(target.parent.iterdir()):target.parent.rmdir()
if __name__=='__main__':main()
