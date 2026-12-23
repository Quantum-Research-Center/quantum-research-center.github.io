#!/usr/bin/env python3
"""Fetch an arXiv review inbox, read papers as plain text, or approve explicitly selected curated papers.

  fetch            the latest quant-ph announcement (arxiv.org/list/quant-ph/new), minus covered papers
  fetch --recent   the last five announcements (no abstracts)
  fetch --api      the export.arxiv.org API (refused with HTTP 403 since December 2026)
  text ID ...      full text of each paper in .cache/arxiv/<id>.txt, from the HTML or else the PDF,
                   with its version, submission date and any AI-use statement
  approve ID ...   mark candidate entries in content/papers/ approved
"""
import argparse
from html.parser import HTMLParser
import html as htmllib
import shutil
import subprocess
import time
from datetime import date, datetime, timedelta, timezone
import json
from pathlib import Path
import re
import sys
import urllib.error
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET
from paper_news import load_papers, save_papers, validate

ROOT = Path(__file__).resolve().parents[1]
ATOM = '{http://www.w3.org/2005/Atom}'
HEADERS = {'User-Agent': 'QRC-LiteratureDesk/1.0 (mailto:mail.qrc@gmail.com)'}
CACHE = ROOT/'.cache/arxiv'
AI_WORDS = re.compile(r'\b(?:AI|LLMs?|ChatGPT|GPT-\d\S*|Claude|Gemini|Codex|AlphaProof|AlphaEvolve|language models?|'
                      r'neural[- ]network assistant|generative (?:AI|model)|machine assistance)\b')

def get(url, timeout=120):
    with urlopen(Request(url, headers=HEADERS), timeout=timeout) as response: return response.read()

def clean(fragment): return ' '.join(htmllib.unescape(re.sub(r'<[^>]+>', ' ', fragment)).split())

def listing_date(text):
    m = re.search(r'(\d{1,2}) ([A-Z][a-z]+) (\d{4})', text)
    return datetime.strptime(f'{m[1]} {m[2][:3]} {m[3]}', '%d %b %Y').date().isoformat() if m else None

def parse_listing(page):
    """New submissions and cross-lists of an arXiv listing page (/new or /recent); replacements are left out."""
    papers, day, skip = {}, None, False
    for m in re.finditer(r'<h3>(.*?)</h3>|<dt>(.*?)</dt>\s*<dd>(.*?)</dd>', page, re.S):
        if m[1] is not None:
            head = clean(m[1])
            if head.startswith('Replacement'): skip = True
            else:
                skip = False
                day = listing_date(head) or day
            continue
        if skip: continue
        ident = re.search(r'/abs/([^"\s]+)"', m[2])
        if not ident: continue
        pid = re.sub(r'v\d+$', '', ident[1])
        version = re.search(r'/html/'+re.escape(pid)+r'(v\d+)', m[2])
        field = lambda name: re.search(r"<div class='list-"+name+r"[^']*'>(.*?)</div>", m[3], re.S)
        title, authors, subjects = field('title'), field('authors'), field('subjects')
        abstract = re.search(r"<p class='mathjax'>(.*?)</p>", m[3], re.S)
        papers.setdefault(pid, {'id': pid, 'version': version[1] if version else 'v1',
            'title': clean(title[1]).removeprefix('Title:').strip() if title else '',
            'authors': '; '.join(clean(a) for a in re.findall(r'<a [^>]*>(.*?)</a>', authors[1])) if authors else '',
            'announced': day, 'abstract': clean(abstract[1]) if abstract else '',
            'url': 'https://arxiv.org/abs/'+pid,
            'categories': re.findall(r'\(([a-z-]+(?:\.[A-Za-z-]+)?)\)', clean(subjects[1])) if subjects else [],
            'status': 'unreviewed'})
    return list(papers.values())

def covered_ids(): return {f.stem for f in (ROOT/'content/papers').glob('*.json') if not f.name.startswith('_')}

class Text(HTMLParser):
    """Plain text of an arXiv HTML paper; formulas become $alttext$."""
    BLOCK = {'p','div','h1','h2','h3','h4','h5','h6','li','tr','br','figcaption','section','table','blockquote'}
    def __init__(self): super().__init__(); self.out, self.skip = [], 0
    def handle_starttag(self, tag, attrs):
        if tag in ('script','style','svg','nav','header','footer'): self.skip += 1
        elif tag == 'math' and not self.skip:
            self.out.append(' $'+(dict(attrs).get('alttext') or '')+'$ '); self.skip += 1
        elif tag in self.BLOCK: self.out.append('\n')
    def handle_endtag(self, tag):
        if tag in ('script','style','svg','nav','header','footer','math') and self.skip: self.skip -= 1
    def handle_data(self, data):
        if not self.skip: self.out.append(data)

def html_text(raw):
    parser = Text(); parser.feed(raw.decode('utf-8', 'replace'))
    text = re.sub(r'[ \t]+', ' ', ''.join(parser.out))
    return re.sub(r'\n\s*\n+', '\n\n', text).strip()

def read_paper(pid, cache):
    """Download one paper, write its text to the cache and return a one-paragraph report."""
    abstract = get('https://arxiv.org/abs/'+pid).decode('utf-8', 'replace')
    versions = [int(v) for v in re.findall(r'\[v(\d+)\]', abstract)] or [1]
    version = f'v{max(versions)}'
    submitted = listing_date(re.search(r'Submitted on ([^)\]]*)', abstract)[1]) if 'Submitted on' in abstract else '?'
    source, text = None, ''
    try:
        raw = get(f'https://arxiv.org/html/{pid}{version}')
        if b'</html>' in raw[-2000:]: source, text = 'html', html_text(raw)
        else: source = 'html truncated'
    except urllib.error.HTTPError as exc: source = f'html {exc.code}'
    if source != 'html':
        if not shutil.which('pdftotext'): raise SystemExit(f'{pid}: {source}, and pdftotext is not installed for the PDF')
        pdf = cache/(pid+'.pdf'); pdf.write_bytes(get(f'https://arxiv.org/pdf/{pid}{version}'))
        text = subprocess.run(['pdftotext', str(pdf), '-'], capture_output=True, text=True, check=True).stdout
        pdf.unlink(); source = f'pdf ({source})'
    path = cache/(pid+'.txt')
    path.write_text(f'arXiv:{pid}{version}, submitted {submitted}, read from {source}\n\n{text}\n')
    lines = [f'{pid} {version} submitted {submitted} · {len(text.split())} words from {source} · {path.relative_to(ROOT)}']
    hits = [' '.join(par.split())[:240] for par in re.split(r'\n\s*\n', text)
            if AI_WORDS.search(par) and re.search(r'acknowledg|assist|used|generat|contribut|use of', par, re.I)]
    ack = (re.findall(r'\n\s*(?:\d+\s*)?Acknowledge?ments?\.?:?[ \t]*\n+\s*(.+?)(?:\n\s*\n|$)', text, re.I | re.S) or [None])[-1]
    lines += ['  AI: '+h for h in hits[:3]] or ['  AI: no statement found; check the acknowledgements below.']
    if ack: lines.append('  Acknowledgements: '+' '.join(ack.split())[:300])
    return '\n'.join(lines)

def parse_feed(payload):
    feed = ET.fromstring(payload)
    if feed.tag != ATOM+'feed': raise ValueError('Expected an arXiv Atom feed')
    papers = []
    for entry in feed.findall(ATOM+'entry'):
        def text(name): return ' '.join(entry.findtext(ATOM+name, '').split())
        raw_id = text('id').split('/abs/')[-1]
        if not re.fullmatch(r'(?:\d{4}\.\d{4,5}|[a-z-]+/\d{7})v\d+', raw_id):
            raise ValueError('Unexpected arXiv entry: '+text('title'))
        papers.append({'id': re.sub(r'v\d+$', '', raw_id), 'version': 'v'+raw_id.rsplit('v',1)[1],
            'title':text('title'), 'authors':'; '.join(a.findtext(ATOM+'name','') for a in entry.findall(ATOM+'author')),
            'submitted':text('published')[:10], 'updated':text('updated')[:10],
            'abstract':text('summary'), 'url':'https://arxiv.org/abs/'+raw_id,
            'categories':[c.attrib['term'] for c in entry.findall(ATOM+'category')], 'status':'unreviewed'})
    return papers

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    fetch=sub.add_parser('fetch',help='Fetch recent quant-ph metadata into a separate review inbox')
    fetch.add_argument('--recent',action='store_true',help='the last five announcements instead of the latest one')
    fetch.add_argument('--api',action='store_true',help='query the export API by submission date (--days, --limit)')
    fetch.add_argument('--days',type=int,default=30)
    fetch.add_argument('--limit',type=int,default=50)
    fetch.add_argument('--as-of',type=date.fromisoformat,default=date.today())
    fetch.add_argument('--output',type=Path,default=ROOT/'content/arxiv-inbox.json')
    text=sub.add_parser('text',help='Write each paper\'s full text to .cache/arxiv/ and report version, date and AI use')
    text.add_argument('ids',nargs='+')
    approve=sub.add_parser('approve',help='Approve IDs explicitly chosen by the editor; rebuild afterward')
    approve.add_argument('ids',nargs='+')
    approve.add_argument('--date',type=date.fromisoformat,required=True,help='Editorial approval date, YYYY-MM-DD')
    args=parser.parse_args()
    if args.command=='approve':
        data=load_papers(ROOT); validate(data)
        missing=set(args.ids)-{p['id'] for p in data['papers']}
        if missing: parser.error('Unknown IDs: '+', '.join(sorted(missing)))
        for p in data['papers']:
            if p['id'] in args.ids and p['status']!='approved':
                p.update(status='approved',approved_on=args.date.isoformat())
        validate(data)
        save_papers(ROOT,data)
        print('Approval saved. Run python3 scripts/build_all.py to generate news articles.')
        return
    if args.command=='text':
        CACHE.mkdir(parents=True,exist_ok=True)
        for n,pid in enumerate(args.ids):
            if n: time.sleep(3)
            try: print(read_paper(re.sub(r'v\d+$','',pid),CACHE))
            except (urllib.error.URLError,TimeoutError) as exc: print(f'{pid}: download failed: {exc}')
        return
    if args.output.resolve().parent==(ROOT/'content/papers').resolve(): parser.error('The inbox must not overwrite curated papers')
    if not args.api:
        url='https://arxiv.org/list/quant-ph/'+('recent?skip=0&show=2000' if args.recent else 'new')
        try: papers=parse_listing(get(url).decode('utf-8','replace'))
        except (urllib.error.URLError,TimeoutError) as exc: sys.exit(f'arXiv listing failed; existing files were not changed: {exc}')
        covered=covered_ids();fresh=[p for p in papers if p['id'] not in covered]
        if not fresh: sys.exit(f'No uncovered papers in {url}; the inbox was not changed.')
        data={'fetched_at':datetime.now(timezone.utc).isoformat(),'query':{'listing':url},'papers':fresh}
        temporary=args.output.with_suffix(args.output.suffix+'.tmp')
        temporary.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n');temporary.replace(args.output)
        days=sorted({p['announced'] for p in fresh if p['announced']})
        print(f'{len(fresh)} uncovered of {len(papers)} papers announced {", ".join(days)}; written to {args.output}.')
        for p in fresh:
            cross='' if not p['categories'] or p['categories'][0]=='quant-ph' else f' [{p["categories"][0]}]'
            print(f'{p["id"]}  {(p["announced"] or "")[5:]}  {p["title"][:110]}{cross}')
        return
    if not 1<=args.days<=366 or not 1<=args.limit<=200: parser.error('Use 1–366 days and 1–200 results')
    start=(args.as_of-timedelta(days=args.days-1)).strftime('%Y%m%d')+'0000'
    end=args.as_of.strftime('%Y%m%d')+'2359'
    params={'search_query':f'cat:quant-ph AND submittedDate:[{start} TO {end}]', 'start':0,
        'max_results':args.limit,'sortBy':'submittedDate','sortOrder':'descending'}
    req=Request('https://export.arxiv.org/api/query?'+urlencode(params),headers=HEADERS)
    try:
        with urlopen(req,timeout=45) as response: papers=parse_feed(response.read())
    except (urllib.error.URLError,TimeoutError,ET.ParseError,ValueError) as exc:
        sys.exit(f'arXiv fetch failed; existing files were not changed: {exc}')
    if not papers: sys.exit('arXiv returned no papers; the inbox was not changed.')
    data={'fetched_at':datetime.now(timezone.utc).isoformat(),'query':params,'papers':papers}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    temporary=args.output.with_suffix(args.output.suffix+'.tmp')
    temporary.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n');temporary.replace(args.output)
    print(f'{len(papers)} unreviewed papers written to {args.output}. Curated summaries and approvals were preserved.')
    if len(papers)==args.limit: print('Result limit reached; narrow the date range or raise --limit for wider coverage.')
if __name__=='__main__': main()
