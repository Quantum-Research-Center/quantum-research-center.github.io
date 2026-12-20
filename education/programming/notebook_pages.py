#!/usr/bin/env python3
"""Turn the executed course notebooks into chapter manuscripts.

The notebooks in notebooks/ are the source of the course. This script, run in the course's
virtual environment (it needs the markdown package), writes content/<stem>.html for each
notebook, chapters.json, and the images of the notebooks' outputs in assets/notebooks/.
build.py then renders the pages with the shared course reader.

    python education/programming/notebook_pages.py
"""
from html import escape
from pathlib import Path
import base64
import json
import re

import markdown

ROOT = Path(__file__).resolve().parent
NOTEBOOKS = ROOT / 'notebooks'
IMAGES = ROOT / 'assets' / 'notebooks'
TITLES = {
    '01-introduction': 'Introduction', '02-statevector': 'Statevectors', '03-gates': 'Gates',
    '04-circuits': 'Circuits', '05-no-cloning': 'No-Cloning', '06-quantum-teleportation': 'Quantum Teleportation',
    '07-deutsch': "Deutsch's Algorithm", '08-deutsch-jozsa': 'The Deutsch–Jozsa Algorithm', '09-grover': "Grover's Search",
    '10-qft': 'Quantum Fourier Transform', '11-phase-estimation': 'Phase Estimation', '12-order-finding': 'Order Finding',
    '13-hidden-subgroup': 'Hidden Subgroup Problem', '14-transpilation': 'Transpilation', '15-primitives': 'Primitives',
    '16-aer': 'Qiskit Aer', '17-runtime': 'IBM Runtime', '18-end-term-projects': 'End-Term Projects',
}
NOT_RUN = {
    'site-animation': 'Not run on this page: in Jupyter this cell shows an animation of the state on the Bloch sphere.',
    'site-needs-account': 'Not run on this page: this cell needs an IBM Quantum account.',
}

# The notebooks' LaTeX macros (macros.tex), expanded into standard TeX for the site's MathJax.
MACROS = [
    (r'\\outpro\{([^{}]*)\}\{([^{}]*)\}', r'\\vert \1\\rangle\\langle \2\\vert '),
    (r'\\inpro\{([^{}]*)\}\{([^{}]*)\}', r'\\langle \1\\vert \2\\rangle '),
    (r'\\hpro\{([^{}]*)\}\{([^{}]*)\}', r'\\langle \1, \2\\rangle '),
    (r'\\dotpro\{([^{}]*)\}\{([^{}]*)\}', r'\\vec{\1}\\cdot\\vec{\2}'),
    (r'\\expect\{([^{}]*)\}\{([^{}]*)\}\{([^{}]*)\}', r'\\langle \1\\vert \2\\vert \3\\rangle '),
    (r'\\modulus\{([^{}]*)\}', r'\\vert \1\\vert '),
    (r'\\norm\{([^{}]*)\}', r'\\lVert \1\\rVert '),
    (r'\\prob\{([^{}]*)\}', r'\\mathsf{P}(\1)'),
    (r'\\ptr\{([^{}]*)\}\{([^{}]*)\}', r'\\mathsf{Tr}_{\1}(\2)'),
    (r'\\tr\{([^{}]*)\}', r'\\mathsf{Tr}(\1)'),
    (r'\\kernel\{([^{}]*)\}', r'\\mathsf{Ker}(\1)'),
    (r'\\rank\{([^{}]*)\}', r'\\mathsf{rank}(\1)'),
    (r'\\im\{([^{}]*)\}', r'\\mathsf{im}(\1)'),
    (r'\\ketc\{([^{}]*)\}\{([^{}]*)\}', r'\\begin{bmatrix}\1\\\\ \2\\end{bmatrix}'),
    (r'\\brar\{([^{}]*)\}\{([^{}]*)\}', r'\\begin{bmatrix}\1 & \2\\end{bmatrix}'),
    (r'\\Had\b', r'\\frac{1}{\\sqrt{2}}\\begin{bmatrix}1 & 1\\\\ 1 & -1 \\end{bmatrix}'),
    (r'\\providecommand\{\\[a-zA-Z]+\}(\[\d\])?\{(?:[^{}]|\{[^{}]*\})*\}', ''),
]
MATH = re.compile(r'\$\$(.+?)\$\$|\$(.+?)\$', re.S)


def expand(tex):
    for pattern, replacement in MACROS:
        tex = re.sub(pattern, replacement, tex)
    return tex


ITEM = re.compile(r'^\s*([*+-]|\d+\.)\s')


def blank_before_lists(text):
    """Jupyter starts a list right after a paragraph line; Python-Markdown needs a blank line first."""
    out = []
    for line in text.split('\n'):
        if ITEM.match(line) and out and out[-1].strip() and not ITEM.match(out[-1]) and not out[-1][:1].isspace():
            out.append('')
        out.append(line)
    return '\n'.join(out)


def markdown_html(text):
    """Markdown to HTML with math protected from the Markdown parser and set as \\( \\) and \\[ \\]."""
    store = []

    def keep(m):
        display = m.group(1) is not None
        tex = expand(m.group(1) if display else m.group(2)).strip()
        store.append(('\\[' + tex + '\\]') if display else ('\\(' + tex + '\\)'))
        return f'\x00{len(store) - 1}\x00'
    text = blank_before_lists(MATH.sub(keep, text))
    html = markdown.markdown(text, extensions=['tables', 'fenced_code', 'sane_lists'])
    html = re.sub(r'src="([^"/]+\.(?:avif|png|jpg))"', r'src="assets/notebooks/\1"', html)
    return re.sub('\x00(\\d+)\x00', lambda m: escape(store[int(m.group(1))], quote=False), html)


def latex_output(text):
    """A text/latex output: replace $..$ by MathJax delimiters, leaving prose as it is."""
    text = expand(text.strip())
    if '$' not in text:
        return '\\[' + escape(text, quote=False) + '\\]'
    return MATH.sub(lambda m: escape('\\[' + m.group(1).strip() + '\\]' if m.group(1) is not None else '\\(' + m.group(2).strip() + '\\)', quote=False),
                    escape(text, quote=False).replace('&#x27;', "'"))


def alt_for(code):
    if 'plot_histogram' in code: return 'Histogram produced by the code above'
    if 'bloch' in code.lower(): return 'Bloch sphere drawn by the code above'
    if 'qsphere' in code: return 'Q-sphere drawn by the code above'
    if 'plot_gate_map' in code or 'plot_circuit_layout' in code or 'plot_coupling_map' in code: return 'Device map drawn by the code above'
    if '.draw(' in code: return 'Circuit drawn by the code above'
    return 'Figure produced by the code above'


def outputs_html(stem, index, cell):
    out = []
    for k, o in enumerate(cell.get('outputs', [])):
        kind = o['output_type']
        if kind == 'stream':
            if o.get('name') == 'stderr': continue  # warnings stay in the notebook, not on the page
            text = ''.join(o['text']).rstrip()
            if text: out.append(f'<pre class="nb-output"><code>{escape(text)}</code></pre>')
        elif kind in ('display_data', 'execute_result'):
            data = o.get('data', {})
            if 'image/png' in data:
                name = f'{stem}-{index:03d}-{k}.png'
                (IMAGES / name).write_bytes(base64.b64decode(data['image/png']))
                out.append(f'<figure class="nb-figure"><img src="assets/notebooks/{name}" alt="{alt_for(cell["source"])}" loading="lazy"></figure>')
            elif 'text/latex' in data:
                out.append(f'<div class="nb-output nb-math">{latex_output("".join(data["text/latex"]))}</div>')
            elif 'text/plain' in data:
                text = ''.join(data['text/plain']).rstrip()
                if text and not text.startswith('<IPython.core.display') and not text.startswith('<Figure'):
                    out.append(f'<pre class="nb-output"><code>{escape(text)}</code></pre>')
    return ''.join(out)


def heading_levels(cells):
    levels = [len(m.group(1)) for c in cells if c['cell_type'] == 'markdown'
              for m in re.finditer(r'^(#{1,6})\s', c['source'], re.M)]
    return min(levels) if levels else 1


def chapter(number, path):
    stem = path.stem
    nb = json.loads(path.read_text())
    cells = nb['cells']
    for c in cells:
        if isinstance(c['source'], list): c['source'] = ''.join(c['source'])
    top = heading_levels(cells)
    seen_top = False
    blocks = []  # (kind, payload): ('h', (level, title)) or ('html', text)
    for index, cell in enumerate(cells):
        tags = cell.get('metadata', {}).get('tags', [])
        if 'site-hidden' in tags:
            continue
        if cell['cell_type'] == 'markdown':
            parts = re.split(r'^(#{1,6})\s+(.*)$', cell['source'], flags=re.M)
            if parts[0].strip(): blocks.append(('html', markdown_html(parts[0])))
            for i in range(1, len(parts), 3):
                raw = len(parts[i])
                if raw == top: seen_top = True
                # Headings before the notebook's first top-level heading act one level higher.
                level = raw - top + 2 - (1 if not seen_top and raw > top else 0)
                blocks.append(('h', (min(max(level, 2), 5), parts[i + 1].strip().replace('`', ''))))
                if parts[i + 2].strip(): blocks.append(('html', markdown_html(parts[i + 2])))
        elif cell['cell_type'] == 'code':
            html = f'<pre><code class="language-python">{escape(cell["source"])}</code></pre>'
            note = next((NOT_RUN[t] for t in tags if t in NOT_RUN), None)
            html += f'<p class="nb-note">{note}</p>' if note else outputs_html(stem, index, cell)
            blocks.append(('html', f'<div class="nb-cell">{html}</div>'))
    sections, opening, current = [], [], None
    for kind, payload in blocks:
        if kind == 'h' and payload[0] == 2:
            current = {'title': payload[1], 'subsections': [], 'body': []}
            sections.append(current)
        elif current is None:
            opening.append(payload if kind == 'html' else f'<h4>{escape(payload[1])}</h4>')
        elif kind == 'h':
            level, title = payload
            if level == 3:
                current['subsections'].append(title)
            current['body'].append(('h', level, title))
        else:
            current['body'].append(('html', payload))
    if not sections:  # a notebook with no headings: one section titled after the chapter
        sections = [{'title': TITLES[stem], 'subsections': [], 'body': [('html', h) for h in opening]}]
        opening = []
    out = [f'<div class="chapter-opening"><p class="source-note">Notebook: <a href="notebooks/{stem}.ipynb" download>{stem}.ipynb</a>. Every code cell on this page was run with the pinned versions in <a href="TESTING.md">TESTING.md</a>, and its output is shown below it.</p>{"".join(opening)}</div>']
    meta = []
    for m, sec in enumerate(sections, 1):
        sid = f'section-{number}-{m}'
        out.append(f'<section class="book-section" id="{sid}" aria-labelledby="{sid}-heading"><h2 id="{sid}-heading">{number}.{m} {escape(sec["title"])}</h2>')
        k = 0
        for item in sec['body']:
            if item[0] == 'h':
                level, title = item[1], item[2]
                if level == 3:
                    k += 1
                    out.append(f'<h3>{number}.{m}.{k} {escape(title)}</h3>')
                else:
                    out.append(f'<h{level}>{escape(title)}</h{level}>')
            else:
                out.append(item[1])
        out.append('</section>')
        meta.append({'id': sid, 'title': sec['title'], 'number': f'{number}.{m}', 'subsections': sec['subsections']})
    # Headings may contain TeX in $...$: show it with MathJax delimiters.
    html = '\n'.join(out)
    html = re.sub(r'(<h[2-5][^>]*>)(.*?)(</h[2-5]>)', lambda m: m.group(1) + MATH.sub(lambda x: '\\(' + expand(x.group(2) or x.group(1)) + '\\)', m.group(2)) + m.group(3), html)
    for sec in meta:
        sec['title'] = MATH.sub(lambda x: '\\(' + expand(x.group(2) or x.group(1)) + '\\)', sec['title'])
        sec['subsections'] = [MATH.sub(lambda x: '\\(' + expand(x.group(2) or x.group(1)) + '\\)', t) for t in sec['subsections']]
    (ROOT / 'content' / f'{stem}.html').write_text(html + '\n')
    return {'stem': stem, 'title': TITLES[stem], 'question': '', 'notebook': f'notebooks/{stem}.ipynb',
            'sections': meta, 'status': 'draft'}


def main():
    IMAGES.mkdir(parents=True, exist_ok=True)
    for old in IMAGES.glob('*'): old.unlink()
    for img in NOTEBOOKS.glob('*.avif'):
        (IMAGES / img.name).write_bytes(img.read_bytes())
    for old in (ROOT / 'content').glob('[0-9][0-9]-*.html'): old.unlink()
    chapters = [chapter(n, p) for n, p in enumerate(sorted(NOTEBOOKS.glob('*.ipynb')), 1)]
    (ROOT / 'chapters.json').write_text(json.dumps(chapters, indent=1, ensure_ascii=False) + '\n')
    print(f'Wrote {len(chapters)} chapters from notebooks.')


if __name__ == '__main__':
    main()
