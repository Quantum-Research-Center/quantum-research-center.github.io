/* The landing page (scripts/landing.py), drawn in the reader's browser from the files the site's parts publish when
   they deploy (<mount>/part.json, read through navigation.js): first the sky, every place of the quantum map where the
   map draws it, with what the site holds there; then a figure for each of the four other parts. Nothing of the parts
   is built into the page, so a part's deploy reaches it without a build of the site.

   Point at a place to read, beside the sky, what the site holds there and the places it belongs to; a click opens the
   place (on a touch screen the first tap reads it, the second opens it); a part's button shows only the places it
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
  const monthOf = d => new Date(d * DAY).toLocaleDateString('en-GB', {month: 'long', timeZone: 'UTC'});

  // Titles may hold TeX (\( … \)): MathJax is loaded the first time one is inserted, and typesets what is inserted later.
  let mathjax = null;
  function typeset(node) {
    if (!node || !/\\[([]/.test(node.textContent)) return;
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
      return `<a href="map/places/${esc(id)}.html" tabindex="-1" class="l1 f${f}"><circle cx="${cx}" cy="${cy}" r="${radius(z)}"/><title>${esc(title)}</title></a>`;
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

  // What the site holds at each place: course sections, articles and papers (newest first), questions, tools.
  function holdings(F, got) {
    const items = {};
    const keep = {c: k => k === 'Course section', n: k => k === 'Article' || k === 'Paper', r: k => k === 'Research question', t: k => k === 'Tool' || k === 'Game'};
    const note = {c: (k, c) => c, n: (k, c) => `${k} · ${c}`, r: () => 'Research question', t: k => k === 'Game' ? 'Game' : 'Interactive model'};
    for (const [k, data] of Object.entries(got)) {
      for (const [title, path, kind, context, ids] of (data && data.pages) || []) {
        if (!keep[k](kind)) continue;
        for (const id of ids || []) if (F.places[id] || id in F.at) (items[id] = items[id] || []).push([k, title, path, note[k](kind, context)]);
      }
    }
    const newest = new Set(((got.n && got.n.pages) || []).filter(p => keep.n(p[2])).slice(0, RINGS).flatMap(p => p[4] || []));
    return {items, newest};
  }

  function interact(F, svg, held) {
    const reading = document.querySelector('.sky-reading');
    const partsBar = document.querySelector('.sky-parts');
    const info = id => F.places[id] || (id in F.at ? [F.list[F.at[id]][1], F.at[id], null] : null);
    const points = [...svg.querySelectorAll('.sky-places a')].map(a => {
      const c = a.querySelector('circle:not(.sky-new)');
      return {a, id: a.getAttribute('href').replace(/^.*\/|\.html$/g, ''), x: +c.getAttribute('cx'), y: +c.getAttribute('cy')};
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
        const more = mine.length > SHOWN ? [el('p', {className: 'sky-count', textContent: `and ${mine.length - SHOWN} more on the place's page`})] : [];
        return el('section', {}, el('h3', {textContent: name}), list, ...more);
      }).filter(Boolean);
      const up = chain.slice(1).reverse().map(id => info(id)[0]);
      reading.replaceChildren(
        el('p', {className: 'sky-where'}, el('i', {className: 'dot', style: `background:var(${colour})`}), [fieldName, ...up].join(' › ')),
        el('h2', {}, el('a', {href: target.a.getAttribute('href'), textContent: place[0]})),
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
  const WEEKS = 13, DAY_W = 7, DOT = 6.2, NEWEST = 6;
  const slot = name => document.querySelector(`.lp-slot[data-part="${name}"]`);
  const show = (name, html) => {
    const s = slot(name);
    if (!s || !html) return;
    s.innerHTML = html;
    s.closest('.landing-part').querySelector('.landing-sentence').hidden = false;
    typeset(s);
  };

  // The weeks the news figure covers: the last WEEKS weeks, or from the first item if the news is younger than that.
  function newsWindow(news) {
    const dated = ((news && news.pages) || []).filter(p => (p[2] === 'Article' || p[2] === 'Paper') && /^\d{4}-\d\d-\d\d/.test(p[3]))
      .map(p => ({p, d: dayOf(p[3])})).sort((a, b) => a.d - b.d || (a.p[1] < b.p[1] ? -1 : 1));
    if (!dated.length) return null;
    const last = dated[dated.length - 1].d;
    return {dated, last, first: Math.max(last - WEEKS * 7 + 1, dated[0].d)};
  }

  // One point per article or paper: its day across, stacked up from the axis; articles as rings, papers as dots; each
  // in the field of its first topic.
  function newsFigure(F, win) {
    const {dated, first, last} = win, span = last - first + 1;
    const days = new Map();
    for (const it of dated) if (it.d >= first) days.set(it.d, [...(days.get(it.d) || []), it.p]);
    const tallest = Math.max(...[...days.values()].map(v => v.length));
    const width = span * DAY_W + 8, height = Math.round(tallest * DOT + 34), base = tallest * DOT + 10;
    let marks = '';
    for (const [d, items] of [...days].sort((a, b) => a[0] - b[0])) {
      const x = (d - first) * DAY_W + DAY_W / 2 + 4;
      items.sort((a, b) => (a[2] !== 'Article') - (b[2] !== 'Article') || (a[1] < b[1] ? -1 : 1)).forEach((p, i) => {
        const y = base - DOT / 2 - i * DOT, colour = F.colour(F.first(p[4]));
        const shape = p[2] === 'Article'
          ? `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="2.3" fill="none" stroke="${colour}" stroke-width="1.4"/>`
          : `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="2.5" fill="${colour}"/>`;
        marks += `<a href="${esc(p[1])}">${shape}<title>${esc(p[0])} (${p[2]}, ${longDate(d)})</title></a>`;
      });
    }
    let ticks = '';
    for (let n = 0; n < span; n++) {
      const date = new Date((first + n) * DAY);
      if (date.getUTCDate() === 1 || (n === 0 && date.getUTCDate() < 20)) {   // a month where it starts, or at the start if there is room
        const x = n * DAY_W + 4;
        ticks += `<line class="lp-tick" x1="${x}" x2="${x}" y1="${base}" y2="${base + 5}"/><text class="lp-axis" x="${x + 2}" y="${base + 17}">${monthOf(first + n)}</text>`;
      }
    }
    const svg = `<svg class="lp-news" viewBox="0 0 ${width} ${height}" role="img" aria-labelledby="lp-news-title">`
      + `<title id="lp-news-title">Articles and papers from ${longDate(first)} to ${longDate(last)}, one point each by day, in the field of the topic each concerns</title>`
      + `<line class="lp-base" x1="0" x2="${width}" y1="${base}" y2="${base}"/>${ticks}${marks}</svg>`;
    const newest = dated.slice(-NEWEST).reverse().map(({p, d}) =>
      `<li><a href="${esc(p[1])}">${esc(p[0])}</a><span>${p[2]} · ${longDate(d)}</span></li>`).join('');
    document.querySelectorAll('[data-since]').forEach(s => { s.textContent = longDate(first); });
    return `<div class="lp-news-grid"><figure class="lp-figure">${svg}</figure><div><h3>Newest</h3><ul class="landing-items">${newest}</ul></div></div>`;
  }

  // Each course as its chapters in order, a block per chapter in the field most of its topics belong to.
  function courseFigure(F, education) {
    const courses = (education && education.courses) || [];
    if (!courses.length) return '';
    const row = ([title, path, , chapters]) => `<li><a class="lp-course" href="${esc(path)}">${esc(title)}</a><span class="lp-chapters">`
      + chapters.map(([n, name, href, ids]) => `<a class="lp-chapter" href="${esc(href)}" style="--c:${F.colour(F.most(ids))}" title="${esc(n)}. ${esc(name)}">`
        + `<span class="visually-hidden">${esc(n)}. ${esc(name)}</span></a>`).join('') + '</span></li>';
    const entry = courses.filter(c => c[2] === 'basics'), rest = courses.filter(c => c[2] !== 'basics');
    return `<div class="lp-courses"><h3>Entry courses</h3><ol>${entry.map(row).join('')}</ol><h3>Advanced courses</h3><ol>${rest.map(row).join('')}</ol></div>`;
  }

  // Each open question with the papers and articles on its topics, week by week over the news figure's weeks.
  function researchFigure(F, research, win) {
    const questions = ((research && research.pages) || []).filter(p => p[2] === 'Research question');
    if (!questions.length) return '';
    const weeks = win ? Math.floor((win.last - win.first) / 7) + 1 : 0;
    const counts = questions.map(q => {
      const mine = new Set(q[4] || []), weekly = new Array(weeks).fill(0);
      if (win) for (const {p, d} of win.dated) if (d >= win.first && (p[4] || []).some(id => mine.has(id))) weekly[Math.floor((d - win.first) / 7)]++;
      return weekly;
    });
    const top = Math.max(1, ...counts.flat());
    return '<ol class="lp-questions">' + questions.map((q, j) => {
      const weekly = counts[j], total = weekly.reduce((a, b) => a + b, 0);
      const bars = weekly.map((n, i) => { const hgt = Math.max(1.2, 22 * n / top).toFixed(1);
        return `<rect x="${i * 8}" y="${(24 - hgt).toFixed(1)}" width="6" height="${hgt}"${n ? '' : ' class="lp-zero"'}/>`; }).join('');
      const chart = weeks ? `<svg class="lp-weeks" viewBox="0 0 ${weeks * 8 - 2} 24" role="img" aria-label="${total} papers and articles on its topics in the last ${weeks} weeks">${bars}</svg><span class="lp-total">${total}</span>` : '';
      return `<li style="--c:${F.colour(F.most(q[4]))}"><a href="${esc(q[1])}">${esc(q[0])}</a>${chart}</li>`;
    }).join('') + '</ol>';
  }

  // Each tool by its own drawing, as the Tools page shows it (styled by the software part's stylesheet); a game by name.
  function toolFigure(software) {
    if (!software || !software.pages) return '';
    if (software.css && !document.querySelector('link[data-part-css="software"]')) {
      const link = el('link', {rel: 'stylesheet', href: software.css});
      link.dataset.partCss = 'software';
      document.head.append(link);
    }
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
    // The page holds the map's shape, built in still from the site's copy of the map (scripts/sky.py); it is redrawn
    // only when the live map has other places than that copy.
    const still = [...frame.querySelectorAll('.sky-places a')].map(a => a.getAttribute('href').replace(/^.*\/|\.html$/g, ''));
    const live = Object.keys(F.places);
    const current = still.length === live.length && still.every(id => id in F.places);
    const sky = current || drawSky(F) ? interact(F, frame.querySelector('svg.sky'), null) : null;
    const [education, news, research, software] = await Promise.all(['education', 'news', 'research', 'software'].map(get));
    const win = newsWindow(news);
    if (win) show('news', newsFigure(F, win));
    show('courses', courseFigure(F, education));
    show('research', researchFigure(F, research, win));
    show('tools', toolFigure(software));
    if (sky) sky.hold(holdings(F, {c: education, n: news, r: research, t: software}));
  });
})();
