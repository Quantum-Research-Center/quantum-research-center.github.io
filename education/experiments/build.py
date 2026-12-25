#!/usr/bin/env python3
"""Render Quantum Experiments from canonical chapter fragments and lab specifications."""
from pathlib import Path
from html import escape as esc
import json,sys
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from types import SimpleNamespace
from site_navigation import COURSE_NAV, course_bits
from course_landing_map import render_course_landing_map
from asset_versions import version_pages
from concept_asides import inject_concept_asides
import chapter_summary
from diagrams import svg, scene_svg
CHAPTERS=json.loads((ROOT/'chapters.json').read_text())
LABS=json.loads((ROOT/'labs.json').read_text())
SUMMARIES=chapter_summary.load(ROOT,{c['stem'] for c in CHAPTERS})

def nav(current):
 out='<a class="book-home" href="index.html">Quantum Experiments<span>Apparatus, arguments, and evidence</span></a><a class="nav-introduction" href="index.html">About this course</a>'
 part=''
 for i,c in enumerate(CHAPTERS,1):
  if part!=c['part']:part=c['part'];out+=f'<p class="nav-group">{esc(part)}</p>'
  out+=f'<details class="nav-chapter"'+(' open' if c['stem']==current else '')+f'><summary><span>{i:02}</span> {esc(c["title"])}</summary><a href="{c["stem"]}.html"'+(' aria-current="page"' if current==c['stem'] else '')+'>Chapter overview</a>'
  for sec in c['sections']+[dict(id='explore',title='Interactive experiment'),dict(id='practice',title='Problems and solutions')]:out+=f'<a href="{c["stem"]}.html#{sec["id"]}" data-topic="{sec["id"]}">{esc(sec["title"])}</a>'
  out+='</details>'
 return out+'<nav aria-label="Related courses"><a href="../foundations/index.html">Quantum Foundations</a><a href="../hardware/index.html">Quantum Hardware</a><a href="../interpretations/index.html">Interpretations of Quantum Mechanics</a></nav>'

def shell(stem,title,body):
 _logo,_crumbs=course_bits('experiments','Quantum Experiments',stem,title)
 styles=['../shared/book.css','../../styles.css','../shared/learning.css','../course.css','assets/experiments.css']
 scripts=['../../assets/mathjax-config.js','../../assets/vendor/mathjax/tex-svg.js','assets/models.js','assets/experiments.js','assets/search-index.js','../computing/assets/book.js']
 description=next((c['question'] for c in CHAPTERS if c['stem']==stem),'Laboratory and thought experiments in 24 lessons, with interactive models, worked examples, and solved problems.')
 return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} · Quantum Experiments</title><meta name="description" content="{esc(description)}"><link rel="canonical" href="https://quantumresearch.center/education/experiments/{'' if stem=='index' else stem+'.html'}"><link rel="icon" href="../../icons/icon.svg"><script src="../../assets/theme.js"></script><script src="../../navigation.js"></script>{''.join(f'<link rel="stylesheet" href="{s}">' for s in styles)}{''.join(f'<script defer src="{s}"></script>' for s in scripts)}</head>
<body class="ebook revised-book" data-chapter="{stem}"><a class="skip-link" href="#main">Skip to content</a><header class="site-bar book-toolbar"><button id="menu-toggle" aria-controls="book-navigation" aria-expanded="false" aria-label="Toggle table of contents">☰ <span>Contents</span></button>{_logo}{COURSE_NAV}<div class="reading-tools"><button id="print-chapter" hidden>Print chapter</button><button id="search-open" aria-label="Search the book">Search <kbd>/</kbd></button><button id="text-smaller" aria-label="Decrease reading text size">A−</button><button id="text-larger" aria-label="Increase reading text size">A+</button></div></header><aside id="book-navigation" aria-label="Book navigation">{nav(stem)}<p class="nav-credit">Quantum Research Center</p></aside><button id="nav-scrim" aria-label="Close contents" hidden></button><main id="main" tabindex="-1">{_crumbs}{body}<footer class="book-footer">Quantum Experiments · Quantum Research Center <a href="#chapter-top">Back to top ↑</a></footer></main><dialog id="search-dialog" aria-labelledby="search-title"><div class="search-heading"><h2 id="search-title">Search Quantum Experiments</h2><button id="search-close" aria-label="Close search">Close ×</button></div><label for="book-search">Find an experiment or concept</label><input id="book-search" type="search" placeholder="Try Wigner, interference, or tomography"><p id="search-status" role="status">Search all 24 chapters.</p><ol id="search-results"></ol></dialog></body></html>'''

def lab(c):
 kind=c['kind'];s=LABS[kind]
 opts='<label for="lab-mode">Configuration<select id="lab-mode">'+''.join(f'<option value="{v}">{esc(t)}</option>' for v,t in s['options'])+'</select></label>' if s['options'] else ''
 return f'''<figure class="qe-lab" data-kind="{kind}"><header><p class="qe-eyebrow">Interactive model · {"Synthetic observations" if kind in ('counts','slits','capstone') else "Idealized predictions"}</p><h3>{esc(s['title'])}</h3></header><div class="qe-scroll" role="region" tabindex="0" aria-label="Apparatus diagram; scroll horizontally on small screens">{svg(kind,s['title'])}</div><p class="qe-scroll-hint">On a small screen, swipe the diagram to inspect its components. Moving marks illustrate the model; they are not measured trajectories.</p><div class="qe-controls" hidden><label for="lab-value">{esc(s['label'])} <output id="lab-value-label" for="lab-value">{s['value']}</output><input id="lab-value" type="range" min="{s['min']}" max="{s['max']}" step="{s['step']}" value="{s['value']}"></label>{opts}<div class="qe-actions"><button type="button" data-action="play" aria-pressed="false">Play</button><button type="button" data-action="step">Step</button><button type="button" data-action="reset">Reset</button>{'<button type="button" data-action="export">Download CSV</button>' if kind=='capstone' else ''}</div></div><p class="qe-live" role="status" aria-live="polite"></p><div class="qe-results" hidden><div class="qe-scroll qe-chart-wrap" role="region" tabindex="0" aria-label="Prediction plot; scroll horizontally on small screens"><svg class="qe-chart" viewBox="0 0 640 310" role="img" aria-label="Model predictions"></svg></div><div class="qe-readout"></div><p class="qe-model-note"></p><details class="qe-data"><summary>Read the values as a table</summary><div class="qe-table-wrap"></div></details></div><figcaption>{esc(c['question'])} The text and worked examples remain available without JavaScript. Animation starts only when requested; Step gives a motion-free way to follow the model.</figcaption><noscript><p>Enable JavaScript for adjustable controls. The static apparatus, derivation, and worked values above and below provide the same conceptual explanation.</p></noscript></figure>'''

def scene_block(name,c=None,sec=None):
 if name=='section-1-1':
  return rf'''<figure class="qe-scene" data-scene="section-1-1"><header><p class="qe-eyebrow">Visual experiment · Section 1.1</p><p class="qe-scene-heading">Two-Outcome Trial Cycle: Preparation, Transformation, and Measurement</p></header><div class="qe-scroll" role="region" tabindex="0" aria-label="Animated two-outcome apparatus; scroll horizontally on small screens">{scene_svg('section-1-1',c)}</div><div class="qe-controls qe-scene-controls" hidden><label for="scene-1-1-p">Source channel-\(A\) probability \(p\) <output id="scene-1-1-p-out" for="scene-1-1-p">0.50</output><input id="scene-1-1-p" type="range" min="0.05" max="0.95" step="0.05" value="0.50" data-scene-p></label><label for="scene-1-1-eta-a">Detector \(D_A\) efficiency \(\eta_A\) <output id="scene-1-1-eta-a-out" for="scene-1-1-eta-a">1.00</output><input id="scene-1-1-eta-a" type="range" min="0.20" max="1.00" step="0.05" value="1.00" data-scene-eta-a></label><label for="scene-1-1-eta-b">Detector \(D_B\) efficiency \(\eta_B\) <output id="scene-1-1-eta-b-out" for="scene-1-1-eta-b">1.00</output><input id="scene-1-1-eta-b" type="range" min="0.20" max="1.00" step="0.05" value="1.00" data-scene-eta-b></label><div class="qe-actions"><button type="button" data-scene-action="play" aria-pressed="false">Run trials</button><button type="button" data-scene-action="step">Step 1 trial</button><button type="button" data-scene-action="batch">+25 trials</button><button type="button" data-scene-action="reset">Reset (replay seed)</button><button type="button" data-scene-action="reseed">New seed</button></div></div><p class="qe-live qe-scene-live" role="status" aria-live="polite"></p><figcaption>Each triggered trial progresses through three stages: (1) <strong>Preparation</strong> emits one heralded pulse during clock window \(t_n\), (2) <strong>Transformation</strong> splits the pulse at the two-channel analyzer with probabilities \(p\) and \(1-p\), and (3) <strong>Measurement</strong> records a discrete click at \(D_A\) (efficiency \(\eta_A\)) or \(D_B\) (efficiency \(\eta_B\)) in the digital counter ledger. Pressing <strong>Reset (replay seed)</strong> replays the exact same pseudorandom sequence of outcomes, whereas <strong>New seed</strong> draws a fresh sample sequence.</figcaption><noscript><p>Enable JavaScript to animate individual trigger windows, adjust \(p\), \(\eta_A\), and \(\eta_B\), and watch clicks accumulate on the trial log.</p></noscript></figure>'''
 if name=='section-1-2':
  return rf'''<figure class="qe-scene" data-scene="section-1-2"><header><p class="qe-eyebrow">Visual experiment · Section 1.2</p><p class="qe-scene-heading">Binomial Fluctuations, \(1/\sqrt{{N}}\) Convergence, and Efficiency Bias</p></header><div class="qe-scroll" role="region" tabindex="0" aria-label="Animated binomial distribution and convergence funnel; scroll horizontally on small screens">{scene_svg('section-1-2',c)}</div><div class="qe-controls qe-scene-controls" hidden><label for="scene-1-2-p">True probability \(p\) <output id="scene-1-2-p-out" for="scene-1-2-p">0.50</output><input id="scene-1-2-p" type="range" min="0.10" max="0.90" step="0.05" value="0.50" data-s12-p></label><label for="scene-1-2-n">Sample size \(N\) <output id="scene-1-2-n-out" for="scene-1-2-n">100</output><input id="scene-1-2-n" type="range" min="20" max="400" step="20" value="100" data-s12-n></label><label for="scene-1-2-eta">Efficiency ratio \(\eta_A / \eta_B\) <output id="scene-1-2-eta-out" for="scene-1-2-eta">1.00</output><input id="scene-1-2-eta" type="range" min="0.40" max="2.00" step="0.10" value="1.00" data-s12-eta></label><div class="qe-actions"><button type="button" data-s12-action="play" aria-pressed="false">Animate draws</button><button type="button" data-s12-action="step">Draw 1 sample</button><button type="button" data-s12-action="reset">Reset</button></div></div><p class="qe-live qe-scene-live" role="status" aria-live="polite"></p><figcaption>Left: theoretical binomial distribution \(P(k_A\mid N, p)\) with mean \(\langle k_A\rangle = Np\), \(\pm 1\sigma_k\) interval, and repeated synthetic draws \(k_A\). Right: sample frequency trajectory \(\hat{{p}}(n)\) narrowing inside the \(\pm\sqrt{{p(1-p)/n}}\) standard-error funnel while unbalanced efficiencies (\(\eta_A \neq \eta_B\)) shift the postselected asymptote to \(f_A\).</figcaption><noscript><p>Enable JavaScript to animate binomial draws, vary \(N\), and compare \(1/\sqrt{{N}}\) statistical convergence against systematic efficiency bias.</p></noscript></figure>'''
 if name=='section-1-3':
  return rf'''<figure class="qe-scene" data-scene="section-1-3"><header><p class="qe-eyebrow">Visual experiment · Section 1.3</p><p class="qe-scene-heading">Port-Swap Calibration Protocol and Explicit Assumption Ledger</p></header><div class="qe-scroll" role="region" tabindex="0" aria-label="Animated detector swap calibration and assumption ledger; scroll horizontally on small screens">{scene_svg('section-1-3',c)}</div><div class="qe-controls qe-scene-controls" hidden><label for="scene-1-3-p">True source \(p\) <output id="scene-1-3-p-out" for="scene-1-3-p">0.50</output><input id="scene-1-3-p" type="range" min="0.15" max="0.85" step="0.05" value="0.50" data-s13-p></label><label for="scene-1-3-eta2">Detector \(D_2\) efficiency \(\eta_2\) (\(\eta_1 = 1\)) <output id="scene-1-3-eta2-out" for="scene-1-3-eta2">0.60</output><input id="scene-1-3-eta2" type="range" min="0.25" max="1.00" step="0.05" value="0.60" data-s13-eta2></label><div class="qe-actions"><button type="button" data-s13-action="play" aria-pressed="false">Run swap cycle</button><button type="button" data-s13-action="swap">Swap \(D_1 \leftrightarrow D_2\)</button><button type="button" data-s13-action="reset">Reset</button></div></div><p class="qe-live qe-scene-live" role="status" aria-live="polite"></p><figcaption>Swapping physical detectors \(D_1\) (\(\eta_1\)) and \(D_2\) (\(\eta_2\)) between output channels \(A\) and \(B\) reverses the instrumental asymmetry (\(f_A^{{(1)}}\) vs. \(f_A^{{(2)}}\)), allowing the geometric-mean estimator \(\hat{{p}}_{{\mathrm{{cal}}}}\) to cancel \(\eta_1/\eta_2\) and recover the true source parameter \(p\).</figcaption><noscript><p>Enable JavaScript to animate the detector-swap calibration cycle and inspect the assumption ledger.</p></noscript></figure>'''
 kind=c['kind'];s=LABS[kind];sec_idx=int(name.split('-')[2])
 sub_list=' · '.join(esc(x) for x in sec.get('subsections',[]))
 extra_slider=''
 if sec_idx==3:
  extra_slider=rf'<label for="{name}-eta">Apparatus fidelity / efficiency \(\eta\) <output id="{name}-eta-out" for="{name}-eta">0.85</output><input id="{name}-eta" type="range" min="0.20" max="1.00" step="0.05" value="0.85" data-scene-eta></label>'
 elif s['options']:
  extra_slider=f'<label for="{name}-mode">Configuration<select id="{name}-mode" data-scene-mode>'+''.join(f'<option value="{v}">{esc(t)}</option>' for v,t in s['options'])+'</select></label>'
 return rf'''<figure class="qe-scene" data-scene="{name}" data-kind="{kind}" data-sec="{sec_idx}" data-sub1="{esc(sec['subsections'][0])}" data-sub2="{esc(sec['subsections'][1])}" data-sub3="{esc(sec['subsections'][2])}"><header><p class="qe-eyebrow">Visual animation · Section {esc(sec['number'])}</p><p class="qe-scene-heading">{esc(sec['title'])}</p></header><div class="qe-scroll" role="region" tabindex="0" aria-label="Animated visualization for Section {esc(sec['number'])}; scroll horizontally on small screens">{scene_svg(name,c)}</div><div class="qe-controls qe-scene-controls" hidden><label for="{name}-val">{esc(s['label'])} <output id="{name}-val-out" for="{name}-val">{s['value']}</output><input id="{name}-val" type="range" min="{s['min']}" max="{s['max']}" step="{s['step']}" value="{s['value']}" data-scene-val></label>{extra_slider}<div class="qe-actions"><button type="button" data-gen-action="play" aria-pressed="false">Animate</button><button type="button" data-gen-action="step">Step</button><button type="button" data-gen-action="reset">Reset</button></div></div><p class="qe-live qe-scene-live" role="status" aria-live="polite"></p><figcaption>Interactive visual model for <strong>{esc(sec['number'])} {esc(sec['title'])}</strong> ({sub_list}). Use <strong>Animate</strong> or <strong>Step</strong> to follow the physical state evolution and quantitative predictions.</figcaption><noscript><p>Enable JavaScript to animate this section’s visual model and adjust its physical parameters.</p></noscript></figure>'''

def main():
 search=[]
 for i,c in enumerate(CHAPTERS):
  source=(ROOT/'content'/f'{c["stem"]}.html').read_text()
  for sec in c['sections']:
   sid=sec['id']
   tag=f'<div data-scene="{sid}"></div>'
   if tag in source:
    source=source.replace(tag,scene_block(sid,c,sec))
  source=source.replace(f'<div data-lab="{c["kind"]}"></div>',lab(c))
  summary_html=chapter_summary.render(SUMMARIES.get(c['stem']))
  if summary_html and '<section class="book-section" id="practice">' in source:
   source=source.replace('<section class="book-section" id="practice">',summary_html+'<section class="book-section" id="practice">',1)
  soup=BeautifulSoup(source,'html.parser')
  for section in soup.select('section[id]'):search.append(dict(title=section.h2.get_text(),chapter=c['title'],url=c['stem']+'.html#'+section['id'],text=section.get_text(' ',strip=True)))
  inject_concept_asides(soup)
  toc=''.join(f'<li><a href="#{s["id"]}">{esc(s["title"])}</a></li>' for s in c['sections'])+'<li><a href="#explore">Interactive experiment</a></li><li><a href="#practice">Problems and solutions</a></li>'
  body=f'<header class="chapter-header" id="chapter-top"><p class="book-kicker">Quantum Experiments · {esc(c["part"])} · Chapter {i+1:02}</p><h1>{esc(c["title"])}</h1><p class="chapter-subtitle">{esc(c["question"])}</p><details class="chapter-contents"><summary>In this chapter</summary><ol>{toc}</ol></details></header>'+str(soup)
  prev=CHAPTERS[i-1] if i else None;nxt=CHAPTERS[i+1] if i+1<len(CHAPTERS) else None
  links=(f'<a rel="prev" href="{prev["stem"]}.html">← {esc(prev["title"])}</a>' if prev else '<a href="index.html">← Course overview</a>')+(f'<a rel="next" href="{nxt["stem"]}.html">{esc(nxt["title"])} →</a>' if nxt else '<a href="index.html">Course overview →</a>')
  body+='<nav class="chapter-pagination" aria-label="Chapter navigation">'+links+'</nav>'
  (ROOT/f'{c["stem"]}.html').write_text(shell(c['stem'],c['title'],body))
 landing_course=SimpleNamespace(
  root=ROOT,
  title='Quantum Experiments',
  subtitle='See the apparatus. Follow the argument. Question the evidence.',
  about='From individual detector clicks to Wigner’s friend, learn how laboratory experiments and thought experiments constrain our explanations of the quantum world across 24 interactive models, 72 solved problems, and 1 reproducible capstone.',
  prerequisites='Begin with basic algebra, waves, and probability. Chapters 1–12 introduce amplitudes and experimental reasoning in context; the later chapters use two-component vectors, simple matrices, and tensor products, explained through examples. <a href="../foundations/index.html">Quantum Foundations</a> and <a href="../interpretations/index.html">Interpretations of Quantum Mechanics</a> offer deeper mathematical and philosophical treatments.',
  extra='<p>Every chapter develops a question, an apparatus or thought scenario, a quantitative prediction, and the limits of the inference. Each includes an interactive visualization, a worked example, three problems with hints and solutions, and sources.</p><p>The visualizations are idealized teaching models. Detector clicks and the downloadable capstone scan are labelled synthetic; they are not laboratory measurements. Thought scenarios explicitly separate controlled quantum memories from human observers. No interpretation is presented as experimentally selected by the animation.</p>',
  description='Laboratory and thought experiments in 24 lessons, with interactive models, worked examples, and solved problems.',
  credit='Quantum Research Center',
  book_key='qe',
  landing_map=dict(),
 )
 (ROOT/'index.html').write_text(render_course_landing_map(landing_course,CHAPTERS,len(CHAPTERS)))
 (ROOT/'assets/search-index.js').write_text('window.BOOK_SEARCH = '+json.dumps(search,ensure_ascii=False)+';\n')
 version_pages(ROOT)
 print(f'Built Quantum Experiments: {len(CHAPTERS)} developed chapters, 24 interactive models, 72 solved problems.')
if __name__=='__main__':main()
