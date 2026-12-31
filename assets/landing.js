/* The landing page (scripts/landing.py), drawn in the reader's browser from the files the site's parts publish when
   they deploy (<mount>/part.json, read through navigation.js): first the sky, every place of the quantum map where the
   map draws it, with what the site holds there; then a figure for each of the four other parts: the newest articles by their banners, the
   courses' map of learning paths, the projects by the figures of their central ideas, and the tools by their drawings. Nothing of the parts
   is built into the page, so a part's deploy reaches it without a build of the site.

   Point at a place to read, beside the sky, what the site holds there and the places it belongs to; a click opens the
   course section that teaches it, else the research question on it, else the place on the map (on a touch screen the
   first tap reads it, the second opens it); a part's button shows only the places it
   concerns. A place is brighter the more of the site concerns it; the places of the newest articles and papers carry
   a ring. Every mark is a link. */
(() => {
  'use strict';
  const frame = document.querySelector('[data-sky]');
  if (!frame) return;
  const NS = 'http://www.w3.org/2000/svg';
  const get = name => (window.qrcPart ? window.qrcPart(name)
    : fetch(`${name}/part.json`, {cache: 'no-cache'}).then(r => r.ok ? r.json() : null).catch(() => null));
  const esc = s => String(s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#x27;'}[c]));
  const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
  const DAY = 864e5;
  const dayOf = s => Math.round(Date.parse(String(s).slice(0, 10) + 'T00:00:00Z') / DAY);
  const longDate = d => new Date(d * DAY).toLocaleDateString('en-GB', {day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC'});

  // Titles may hold TeX (\( … \)), and figures TeX labels (data-tex, data-math): MathJax is loaded the first time one is inserted, and typesets what is inserted later.
  let mathjax = null;
  function typeset(node) {
    if (!node || !(/\\[([]/.test(node.textContent) || node.querySelector('svg text[data-tex], svg text[data-math]'))) return;
    if (window.MathJax && MathJax.typesetPromise && MathJax.startup && MathJax.startup.promise) {
      MathJax.startup.promise.then(() => MathJax.typesetPromise([node])).catch(() => {});
      return;
    }
    if (mathjax) return;   // loading: its first typeset covers the whole page
    const template = document.querySelector('template[data-mathjax]');
    if (!template) return;
    mathjax = [...template.content.querySelectorAll('script')].map(s => {
      const script = el('script', {src: s.getAttribute('src')});
      script.async = false;   // the configuration before the bundle
      document.head.append(script);
      return script;
    });
  }

  // The six fields and the field of any place, from the map's file. ----------------------------------------------
  function Fields(map) {
    const list = (map && map.fields) || [], places = (map && map.places) || {};
    const at = Object.fromEntries(list.map((f, i) => [f[0], i]));
    const of = id => id in at ? at[id] : places[id] ? places[id][1] : -1;
    return {
      list, at, places,
      first: ids => { for (const id of ids || []) { const f = of(id); if (f >= 0) return f; } return -1; },
      // The field most of these places belong to; on a tie, the one met first.
      most: ids => {
        const tally = new Map();
        for (const id of ids || []) { const f = of(id); if (f >= 0) tally.set(f, (tally.get(f) || 0) + 1); }
        let best = -1, most = 0;
        for (const [f, n] of tally) if (n > most) { most = n; best = f; }
        return best;
      },
      colour: f => f >= 0 && list[f] ? `var(${list[f][2]})` : 'var(--muted)',
    };
  }

  // The sky ------------------------------------------------------------------------------------------------------
  const SCALE = 50, PAD = 30, RINGS = 8, SHOWN = 4;     // world units per figure unit; margin; ringed news; items read
  const PARTS = {c: 'Courses', n: 'News', r: 'Research', t: 'Tools'};
  const radius = z => z <= 2 ? 4.6 : z <= 4 ? 3.2 : z <= 6 ? 2.4 : 1.8;   // the map's broadest places, largest
  const level = n => !n ? 0 : n <= 2 ? 1 : n <= 7 ? 2 : 3;

  const onMap = id => `map/index.html#place=${esc(id)}`;

  function drawSky(F) {
    const P = F.places, ids = Object.keys(P);
    if (!ids.length || !F.list.length) return false;
    const xs = ids.map(id => P[id][3] / SCALE), ys = ids.map(id => P[id][4] / SCALE);
    const x0 = Math.min(...xs) - PAD, y0 = Math.min(...ys) - PAD;
    const w = Math.round(Math.max(...xs) - x0 + PAD), h = Math.round(Math.max(...ys) - y0 + PAD);
    const xy = (x, y) => [Math.round(x / SCALE - x0), Math.round(y / SCALE - y0)];
    // The map's tree: each place joined to the place it belongs to, one path per field.
    const lines = F.list.map((f, i) => {
      let d = '';
      for (const id of ids) {
        const p = P[id], q = P[p[2]];
        if (p[1] !== i || !q) continue;
        const [ax, ay] = xy(p[3], p[4]), [bx, by] = xy(q[3], q[4]);
        d += `M${ax} ${ay}L${bx} ${by}`;
      }
      return d ? `<path class="sky-tree f${i}" d="${d}"/>` : '';
    }).join('');
    // Broad places last, so they sit above the narrow ones.
    const order = ids.slice().sort((a, b) => P[b][5] - P[a][5] || (a < b ? -1 : 1));
    const marks = order.map(id => {
      const [title, f, , x, y, z] = P[id], [cx, cy] = xy(x, y);
      return `<a href="${onMap(id)}" tabindex="-1" class="l1 f${f}"><circle cx="${cx}" cy="${cy}" r="${radius(z)}"/><title>${esc(title)}</title></a>`;
    }).join('');
    const labels = F.list.map(([id, name, , x, y], i) => {
      let [cx, cy] = xy(x, y);
      const half = name.length * 22 * 0.8 / 2;   // half the name at the largest size the page sets it, kept inside
      cx = Math.round(Math.min(Math.max(cx, half + 4), w - half - 4));
      return `<a href="map/index.html#place=${esc(id)}" data-id="${esc(id)}" tabindex="-1" class="sky-field f${i}"><text x="${cx}" y="${cy}">${esc(name)}</text></a>`;
    }).join('');
    frame.innerHTML = `<svg class="sky" viewBox="0 0 ${w} ${h}" role="img" aria-labelledby="sky-title sky-desc">`
      + '<title id="sky-title">The quantum map, every place at once</title>'
      + `<desc id="sky-desc">${ids.length} places in ${F.list.length} fields, drawn where the quantum map draws them and joined to the places `
      + 'they belong to. A place is brighter the more courses, articles, papers, research questions and tools concern it; '
      + 'the places of the newest articles and papers carry a ring.</desc>'
      + `<g class="sky-lines">${lines}</g><g class="sky-places">${marks}</g><g class="sky-labels">${labels}</g></svg>`;
    return true;
  }

  // Where a place's mark leads: the course page that teaches it, else the research question on it, else (null) the map.
  // Of several course pages, the one whose title is the place's name, then one whose title holds the name, then a
  // section before a chapter before a whole course, then an introductory course before an advanced one, in the order the
  // courses are published.
  const COURSE = ['Course section', 'Chapter', 'Course'];
  const words = s => ` ${String(s).normalize('NFKD').toLowerCase().replace(/[\u0300-\u036f'’]/g, '').replace(/[^a-z0-9]+/g, ' ').trim().split(' ').map(w => w.replace(/s$/, '')).join(' ')} `;
  function destinations(F, got) {
    const best = {};
    const folder = path => path.split('/').slice(0, 2).join('/');
    const listed = ((got.c && got.c.courses) || []).map((c, i) => [folder(c[1]), (c[2] === 'basics' ? 0 : 0.5) + i / 1000]);
    const order = new Map(listed);
    const offer = (id, rank, page) => { if (F.places[id] && (!best[id] || rank < best[id].rank)) best[id] = {rank, page}; };
    for (const page of (got.c && got.c.pages) || []) {
      const kind = COURSE.indexOf(page[2]);
      if (kind < 0) continue;
      const title = words(page[0]);
      for (const id of page[4] || []) {
        if (!F.places[id]) continue;
        const name = words(F.places[id][0]);
        offer(id, (title === name ? 0 : title.includes(name) ? 10 : 20) + kind + (order.get(folder(page[1])) ?? 0.9), page);
      }
    }
    for (const page of (got.r && got.r.pages) || []) if (page[2] === 'Research question') for (const id of page[4] || []) offer(id, 100, page);
    return Object.fromEntries(Object.entries(best).map(([id, b]) => [id, b.page]));
  }

  // What the site holds at each place: course sections (a chapter or course where none of its sections names the place),
  // articles (newest first), questions and papers (newest first), tools.
  function holdings(F, got) {
    const items = {};
    const keep = {c: k => COURSE.includes(k), n: k => k === 'Article', r: k => k === 'Research question' || k === 'Paper', t: k => k === 'Tool' || k === 'Game'};
    const note = {c: (k, c) => k === 'Course section' ? c : [k, c].filter(Boolean).join(' · '), n: (k, c) => `${k} · ${c}`, r: (k, c) => k === 'Paper' ? `${k} · ${c}` : k, t: k => k === 'Game' ? 'Game' : 'Interactive model'};
    for (const [k, data] of Object.entries(got)) {
      const pages = ((data && data.pages) || []).filter(p => keep[k](p[2]));
      // A chapter or course comes after its sections, and is left out where one of them already names the place.
      const course = path => path.split('/').slice(0, 2).join('/'), named = new Set();
      if (k === 'c') pages.sort((a, b) => COURSE.indexOf(a[2]) - COURSE.indexOf(b[2]));
      for (const [title, path, kind, context, ids] of pages) {
        const fresh = (ids || []).filter(id => k !== 'c' || kind === 'Course section' || !named.has(`${id} ${course(path)}`));
        if (k === 'c') for (const id of ids || []) named.add(`${id} ${course(path)}`);
        for (const id of fresh) if (F.places[id] || id in F.at) (items[id] = items[id] || []).push([k, title, path, note[k](kind, context)]);
      }
    }
    const dated = [got.n, got.r].flatMap(data => (data && data.pages) || []).filter(p => p[2] === 'Article' || p[2] === 'Paper');
    const newest = new Set(dated.sort((a, b) => b[3].localeCompare(a[3])).slice(0, RINGS).flatMap(p => p[4] || []));
    return {items, newest, opens: destinations(F, got)};
  }

  function interact(F, svg, held) {
    const reading = document.querySelector('.sky-reading');
    const partsBar = document.querySelector('.sky-parts');
    const info = id => F.places[id] || (id in F.at ? [F.list[F.at[id]][1], F.at[id], null] : null);
    const points = [...svg.querySelectorAll('.sky-places a')].map(a => {
      const c = a.querySelector('circle:not(.sky-new)');
      return {a, id: a.getAttribute('href').replace(/^.*#place=/, ''), x: +c.getAttribute('cx'), y: +c.getAttribute('cy')};
    });
    const byId = Object.fromEntries(points.map(p => [p.id, p]));
    const trail = document.createElementNS(NS, 'path');
    trail.setAttribute('class', 'sky-trail');
    svg.querySelector('.sky-places').before(trail);
    const local = e => { const pt = svg.createSVGPoint(); pt.x = e.clientX; pt.y = e.clientY; return pt.matrixTransform(svg.getScreenCTM().inverse()); };
    function nearest(e) {
      const field = e.target.closest && e.target.closest('.sky-field');
      if (field) return {a: field, id: field.dataset.id};
      const p = local(e), r = 16 / svg.getScreenCTM().a;   // 16 screen pixels, in the figure's units
      let best = null, d2 = r * r;
      for (const q of points) { const d = (q.x - p.x) ** 2 + (q.y - p.y) ** 2; if (d < d2) { d2 = d; best = q; } }
      return best;
    }
    let current = null;
    function read(target) {
      if (!target || (current && current.id === target.id)) return;
      if (current) current.a.classList.remove('is-on');
      current = target;
      target.a.classList.add('is-on');
      const place = info(target.id);
      if (!place) return;
      const chain = [];
      for (let at = target.id, guard = 0; at && info(at) && guard < 20; guard++) { chain.push(at); at = info(at)[2]; }
      const pts = chain.map(id => byId[id]).filter(Boolean);
      trail.setAttribute('d', pts.length > 1 ? 'M' + pts.map(p => `${p.x} ${p.y}`).join('L') : '');
      const [fieldName, colour] = F.list[place[1]].slice(1, 3);
      const items = (held && held.items[target.id]) || [];
      const groups = Object.entries(PARTS).map(([k, name]) => {
        const mine = items.filter(i => i[0] === k);
        if (!mine.length) return null;
        const list = el('ul', {}, ...mine.slice(0, SHOWN).map(([, title, href, note]) =>
          el('li', {}, el('a', {href, textContent: title}), el('small', {textContent: note}))));
        const more = mine.length > SHOWN ? [el('p', {className: 'sky-count', textContent: `and ${mine.length - SHOWN} more`})] : [];
        return el('section', {}, el('h3', {textContent: name}), list, ...more);
      }).filter(Boolean);
      // Where a click leads, said before it is made.
      const page = held && held.opens[target.id];
      const opens = page ? [el('p', {className: 'sky-count sky-opens'}, 'Opens ', el('a', {href: page[1], textContent: page[0]}),
        ` (${page[2] === 'Research question' ? 'research question' : page[2] === 'Course section' ? page[3] : page[2].toLowerCase()}) · `,
        el('a', {href: `map/index.html#place=${target.id}`, textContent: 'See it on the map'}))]
        : held ? [el('p', {className: 'sky-count sky-opens', textContent: 'Opens on the map'})] : [];
      const up = chain.slice(1).reverse().map(id => info(id)[0]);
      reading.replaceChildren(
        el('p', {className: 'sky-where'}, el('i', {className: 'dot', style: `background:var(${colour})`}), [fieldName, ...up].join(' › ')),
        el('h2', {}, el('a', {href: target.a.getAttribute('href'), textContent: place[0]})),
        ...opens,
        ...(groups.length ? groups : held ? [el('p', {className: 'sky-none', textContent: 'No course, article, research question or tool concerns this place yet.'})] : []));
      typeset(reading);
    }
    svg.addEventListener('pointermove', e => { if (e.pointerType === 'mouse') read(nearest(e)); });
    svg.addEventListener('click', e => {
      const target = nearest(e);
      if (!target) return;
      e.preventDefault();
      if (e.pointerType && e.pointerType !== 'mouse' && (!current || current.id !== target.id)) { read(target); return; }
      location.href = target.a.getAttribute('href');
    });
    return {
      // Once the parts' files are in: brightness, rings, the part buttons, and the reading of the place already shown.
      hold(next) {
        held = next;
        for (const p of points) {
          const mine = held.items[p.id] || [];
          p.a.setAttribute('class', `l${level(mine.length)} ${p.a.getAttribute('class').split(' ').find(c => /^f\d+$/.test(c))}${p === current ? ' is-on' : ''}`);
          if (held.opens[p.id]) p.a.setAttribute('href', held.opens[p.id][1]);
          p.a.dataset.k = [...new Set(mine.map(i => i[0]))].sort().join('');
          if (held.newest.has(p.id)) {
            const c = p.a.querySelector('circle'), ring = document.createElementNS(NS, 'circle');
            ring.setAttribute('class', 'sky-new');
            ring.setAttribute('cx', p.x); ring.setAttribute('cy', p.y); ring.setAttribute('r', (+c.getAttribute('r') + 3).toFixed(1));
            p.a.prepend(ring);
          }
        }
        if (current) { const t = current; current = null; read(t); }
        if (partsBar) {
          partsBar.hidden = false;
          const buttons = [...partsBar.querySelectorAll('button')];
          partsBar.addEventListener('click', e => {
            const b = e.target.closest('button');
            if (!b) return;
            const on = b.getAttribute('aria-pressed') !== 'true';
            buttons.forEach(x => x.setAttribute('aria-pressed', String(on && x === b)));
            if (on) svg.dataset.only = b.dataset.k; else delete svg.dataset.only;
          });
        }
      },
    };
  }

  // The four parts' figures ----------------------------------------------------------------------------------------
  const ARTICLES = 3, PAPERS = 6;
  const slot = name => document.querySelector(`.lp-slot[data-part="${name}"]`);
  const show = (name, html) => {
    const s = slot(name);
    if (!s || !html) return null;
    s.innerHTML = html;
    s.closest('.landing-part').querySelector('.landing-sentence').hidden = false;
    typeset(s);
    return s;
  };
  // A part's own stylesheet, for a drawing the part publishes (its address carries the part's content stamp).
  const partCss = (name, href) => {
    if (!href || document.querySelector(`link[data-part-css="${name}"]`)) return;
    const link = el('link', {rel: 'stylesheet', href});
    link.dataset.partCss = name;
    document.head.append(link);
  };

  const dated = (data, kind) => ((data && data.pages) || []).filter(p => p[2] === kind && /^\d{4}-\d\d-\d\d/.test(p[3]));

  // The newest articles, each led by its banner, taken from the article's own page.
  function newsFigure(news) {
    const articles = dated(news, 'Article').slice(0, ARTICLES);
    if (!articles.length) return '';
    const cards = articles.map(p => `<li><a href="${esc(p[1])}"><span class="lp-banner article-figure" data-page="${esc(p[1])}"></span>`
      + `<span class="lp-date">${longDate(dayOf(p[3]))}</span><span class="lp-title">${esc(p[0])}</span></a></li>`).join('');
    return `<ol class="lp-articles">${cards}</ol>`;
  }

  // The papers of the newest day, each marked with the field of its topics.
  function paperList(F, research) {
    const papers = dated(research, 'Paper'), day = papers.length ? papers[0][3].slice(0, 10) : '';
    const list = papers.filter(p => p[3].slice(0, 10) === day).slice(0, PAPERS).map(p =>
      `<li class="with-dot"><span class="dot" style="background:${F.colour(F.most(p[4]))}"></span><a href="${esc(p[1])}">${esc(p[0])}</a></li>`).join('');
    return list ? `<section class="lp-papers"><h3><a href="research/papers/index.html">Papers read on ${longDate(dayOf(day))}</a></h3><ul class="landing-items">${list}</ul></section>` : '';
  }

  // Each banner is drawn in its article's page (news/scripts/draw_banners.py); the figure borrows it from there.
  function banners(root) {
    for (const span of (root ? root.querySelectorAll('.lp-banner[data-page]') : [])) {
      fetch(span.dataset.page).then(r => r.ok ? r.text() : '').then(text => {
        const svg = text && new DOMParser().parseFromString(text, 'text/html').querySelector('.article-banner svg');
        if (svg) span.replaceChildren(document.importNode(svg, true)); else span.remove();
      }).catch(() => span.remove());
    }
  }

  // The courses as the courses' front page maps them: each course after the courses it builds on.
  function courseFigure(education) {
    if (!education || !education.figure) return '';
    partCss('education', education.css);
    return `<div class="lp-course-map">${education.figure}</div>`;
  }

  // The Center's projects, theme by theme, each by the figure of its central idea and its objective; then the latest papers.
  function researchFigure(F, research) {
    const themes = (research && research.projects) || [];
    if (!themes.length) return paperList(F, research);
    partCss('research', research.css);
    return themes.map(([theme, projects]) => `<section class="lp-theme"><h3>${esc(theme)}</h3><ol class="lp-projects">`
      + projects.map(([title, href, objective, figure]) => `<li><a href="${esc(href)}">${figure}<span class="lp-project">${esc(title)}</span></a>`
        + `<p>${esc(objective)}</p></li>`).join('') + '</ol></section>').join('') + paperList(F, research);
  }

  // Each tool by its own drawing, as the Tools page shows it (styled by the software part's stylesheet); a game by name.
  function toolFigure(software) {
    if (!software || !software.pages) return '';
    partCss('software', software.css);
    const figures = software.figures || {};
    const items = software.pages.filter(p => p[2] === 'Tool' || p[2] === 'Game');
    const tiles = items.filter(p => figures[p[1]]).map(p => `<li><a href="${esc(p[1])}"><span class="tool-preview">${figures[p[1]][1]}</span>`
      + `<span class="lp-scale">${esc(figures[p[1]][0])}</span><span class="lp-tool">${esc(p[0])}</span></a></li>`).join('');
    const others = items.filter(p => !figures[p[1]]).map(p => `<li><a href="${esc(p[1])}">${esc(p[0])}</a> <span>${p[2]}</span></li>`).join('');
    return `<ul class="lp-tools">${tiles}</ul>` + (others ? `<ul class="lp-others">${others}</ul>` : '');
  }

  // The order of work: the sky and the field key as soon as the map's file is in; each figure as its file is in; the
  // sky's brightness and readings once all four parts' files are in.
  get('map').then(async map => {
    const F = Fields(map);
    if (F.list.length) {
      document.head.append(el('style', {textContent: F.list.map((f, i) => `.sky .f${i}{--c:var(${f[2]})}`).join('')}));  // as the page's, if the fields changed
      const key = document.querySelector('.lp-key');
      key.replaceChildren(...F.list.map(f => el('li', {}, el('span', {className: 'dot', style: `background:var(${f[2]})`}), f[1])),
        el('li', {}, el('span', {className: 'dot', style: 'background:var(--muted)'}), 'No topic on the map yet'));
      key.hidden = false;
    }
    // The page holds the map's shape, built in still from the site's copy of the map (scripts/sky.py), so it shows at
    // once; the live map always replaces it, so a place added, renamed, moved or put elsewhere is never shown as it was.
    const sky = drawSky(F) ? interact(F, frame.querySelector('svg.sky'), null) : null;
    const [education, news, research, software] = await Promise.all(['education', 'news', 'research', 'software'].map(get));
    banners(show('news', newsFigure(news)));
    show('courses', courseFigure(education));
    show('research', researchFigure(F, research));
    show('tools', toolFigure(software));
    if (sky) sky.hold(holdings(F, {c: education, n: news, r: research, t: software}));
  });
})();
