/* The landing page's sky (scripts/sky.py): point at a place to read, beside the figure, what the site holds there and
   the places it belongs to; select a part of the site to see only the places it concerns. Without this script every
   point is still a link to its place page. A tap on a touch screen reads a place; a second tap opens it. */
(() => {
  'use strict';
  const svg = document.querySelector('svg.sky');
  const reading = document.querySelector('.sky-reading');
  const partsBar = document.querySelector('.sky-parts');
  if (!svg || !reading) return;
  const NS = 'http://www.w3.org/2000/svg';
  const PARTS = {c: 'Courses', n: 'News', r: 'Research', t: 'Tools'};
  const SHOWN = 4;
  let data, loading;
  const load = () => loading || (loading = fetch('assets/sky.json').then(r => r.ok ? r.json() : null).catch(() => null).then(d => (data = d)));
  const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };

  // Every point, with its centre in the figure's units, for finding the place nearest the pointer.
  const points = [...svg.querySelectorAll('.sky-places a')].map(a => {
    const c = a.querySelector('circle:not(.sky-new)');
    return {a, id: a.getAttribute('href').replace(/^.*\/|\.html$/g, ''), x: +c.getAttribute('cx'), y: +c.getAttribute('cy')};
  });
  const byId = Object.fromEntries(points.map(p => [p.id, p]));
  const trail = document.createElementNS(NS, 'path');
  trail.setAttribute('class', 'sky-trail');
  svg.querySelector('.sky-places').before(trail);

  const local = e => { const pt = svg.createSVGPoint(); pt.x = e.clientX; pt.y = e.clientY; return pt.matrixTransform(svg.getScreenCTM().inverse()); };
  const reach = () => 16 / svg.getScreenCTM().a;  // 16 screen pixels, in the figure's units
  function nearest(e) {
    const field = e.target.closest && e.target.closest('.sky-field');
    if (field) return {a: field, id: field.dataset.id};
    const p = local(e), r = reach();
    let best = null, d2 = r * r;
    for (const q of points) { const d = (q.x - p.x) ** 2 + (q.y - p.y) ** 2; if (d < d2) { d2 = d; best = q; } }
    return best;
  }

  let current = null;
  function lineage(id) {
    const chain = [];
    for (let at = id, guard = 0; at && data.places[at] && guard < 20; guard++) { chain.push(at); at = data.places[at][2]; }
    return chain;
  }
  async function read(target) {
    if (!target || (current && current.id === target.id)) return;
    if (current) current.a.classList.remove('is-on');
    current = target;
    target.a.classList.add('is-on');
    svg.classList.add('has-on');
    await load();
    if (!data || current !== target) return;
    const place = data.places[target.id];
    if (!place) return;
    const chain = lineage(target.id);
    const pts = chain.map(id => byId[id]).filter(Boolean);
    trail.setAttribute('d', pts.length > 1 ? 'M' + pts.map(p => `${p.x} ${p.y}`).join('L') : '');
    const [fieldName, colour] = data.fields[place[1]];
    const items = data.items[target.id] || [];
    const groups = Object.entries(PARTS).map(([k, name]) => {
      const mine = items.filter(i => i[0] === k);
      if (!mine.length) return null;
      const list = el('ul', {}, ...mine.slice(0, SHOWN).map(([, title, href, note]) =>
        el('li', {}, el('a', {href, textContent: title}), el('small', {textContent: note}))));
      const more = mine.length > SHOWN ? [el('p', {className: 'sky-count', textContent: `and ${mine.length - SHOWN} more on the place's page`})] : [];
      return el('section', {}, el('h3', {textContent: name}), list, ...more);
    }).filter(Boolean);
    const up = chain.slice(1).reverse().map(id => data.places[id][0]);
    reading.replaceChildren(
      el('p', {className: 'sky-where'}, el('i', {className: 'dot', style: `background:var(${colour})`}), [fieldName, ...up].join(' › ')),
      el('h2', {}, el('a', {href: target.a.getAttribute('href'), textContent: place[0]})),
      ...(groups.length ? groups : [el('p', {className: 'sky-none', textContent: 'No course, article, research question or tool concerns this place yet.'})]));
  }

  svg.addEventListener('pointermove', e => { if (e.pointerType === 'mouse') read(nearest(e)); });
  svg.addEventListener('pointerenter', load, {once: true});
  // A click opens the place nearest the pointer; on a touch screen the first tap only reads it.
  svg.addEventListener('click', e => {
    const target = nearest(e);
    if (!target) return;
    e.preventDefault();
    if (e.pointerType && e.pointerType !== 'mouse' && (!current || current.id !== target.id)) { read(target); return; }
    location.href = target.a.getAttribute('href');
  });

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
})();
