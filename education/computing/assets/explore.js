/* Map and slides: a force-directed graph of the course above a slide deck for the selected node.
   The page works without this script (the slides are listed in order); with it, slides sit on a
   1280×720 canvas, the graph selects decks, and Present shows the canvas full screen.
   explore.html#/slide-<id> opens a slide; explore.html?frame#/slide-<id> shows only the canvas (for video frames). */
(() => {
  const root = document.getElementById('tg-explore');
  if (!root) return;
  const NS = 'http://www.w3.org/2000/svg';
  const el = (name, attrs = {}) => {
    const node = document.createElementNS(NS, name);
    for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
    return node;
  };
  const data = JSON.parse(document.getElementById('tg-graph-data').textContent);
  const byId = new Map(data.nodes.map(n => [n.id, n]));
  const slides = [...root.querySelectorAll('.tg-slide')];
  const frame = root.querySelector('.tg-stage-frame');
  const stage = root.querySelector('.tg-stage');
  const title = root.querySelector('.tg-deck-title');
  const count = root.querySelector('.tg-deck-count');
  const prev = root.querySelector('[data-step="-1"]');
  const next = root.querySelector('[data-step="1"]');
  const read = root.querySelector('.tg-deck-read');
  const narration = root.querySelector('.tg-narration-text');
  const progress = root.querySelector('.tg-progress span');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (new URLSearchParams(location.search).has('frame')) document.documentElement.classList.add('tg-frame-mode');
  root.classList.add('tg-live');

  /* ---------- the slide canvas ---------- */
  const fit = () => {
    const w = frame.clientWidth, h = frame.clientHeight;
    const s = Math.min(w / 1280, h / 720);
    stage.style.transform = `translate(${(w - 1280 * s) / 2}px, ${(h - 720 * s) / 2}px) scale(${s})`;
  };
  new ResizeObserver(fit).observe(frame);

  let current = 0;
  function show(i, { focusGraph = false } = {}) {
    current = Math.max(0, Math.min(slides.length - 1, i));
    const slide = slides[current];
    for (const s of slides) {
      const on = s === slide;
      s.classList.toggle('tg-shown', on);
      s.toggleAttribute('inert', !on);
      s.setAttribute('aria-hidden', on ? 'false' : 'true');
    }
    const deck = slides.filter(s => s.dataset.deck === slide.dataset.deck);
    const node = byId.get(slide.dataset.deck);
    title.textContent = slide.dataset.kicker;
    count.textContent = `${deck.indexOf(slide) + 1} / ${deck.length}`;
    prev.disabled = current === 0;
    next.disabled = current === slides.length - 1;
    read.href = node.href;
    read.textContent = node.status === 'planned' ? 'Read the plan' : node.kind === 'section' ? 'Read this section' : node.kind === 'chapter' ? 'Read this chapter' : 'About the course';
    narration.replaceChildren(...[...slide.querySelector('.tg-narration').childNodes].map(n => n.cloneNode(true)));
    progress.style.width = `${(100 * (current + 1)) / slides.length}%`;
    history.replaceState(null, '', location.search + '#/' + slide.id); // '#/' matches no element, so nothing scrolls
    markCurrent(slide.dataset.deck, focusGraph);
  }
  const step = d => show(current + d);
  prev.addEventListener('click', () => step(-1));
  next.addEventListener('click', () => step(1));
  const openDeck = id => { const i = slides.findIndex(s => s.dataset.deck === id); if (i >= 0) show(i); };

  root.querySelector('[data-present]').addEventListener('click', () => {
    if (document.fullscreenElement) document.exitFullscreen();
    else if (frame.requestFullscreen) frame.requestFullscreen().catch(() => {});
  });
  document.addEventListener('fullscreenchange', fit);
  document.addEventListener('keydown', e => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    const target = e.target;
    const typing = target.closest && target.closest('input, select, textarea, [contenteditable]');
    const inDeck = document.fullscreenElement === frame || root.querySelector('.tg-deck').contains(target) || target === document.body;
    if (typing || !inDeck) return;
    const pageLevel = target === document.body && document.fullscreenElement !== frame;
    if (e.key === 'ArrowRight' || (!pageLevel && ['PageDown', ' '].includes(e.key))) { e.preventDefault(); step(1); }
    else if (e.key === 'ArrowLeft' || (!pageLevel && e.key === 'PageUp')) { e.preventDefault(); step(-1); }
  });

  /* ---------- the graph ---------- */
  const svg = root.querySelector('.tg-graph-svg');
  const view = el('g');
  const linkLayer = el('g'), nodeLayer = el('g');
  view.append(linkLayer, nodeLayer);
  svg.append(view);
  const R = { course: 15, chapter: 10, section: 6 };
  const nodes = data.nodes.map(n => ({ ...n, x: 0, y: 0, vx: 0, vy: 0, r: R[n.kind] }));
  // A larger course spreads out further, and its panel grows, so labels keep their room.
  const S = Math.max(1, Math.sqrt(nodes.length / 38));
  if (S > 1 && innerWidth > 800) svg.style.height = `${Math.round(Math.min(500 * S ** 2, 720))}px`;
  const N = new Map(nodes.map(n => [n.id, n]));
  const links = data.links.map(l => ({ ...l, s: N.get(l.source), t: N.get(l.target) }));
  const neighbours = new Map(nodes.map(n => [n.id, new Set([n.id])]));
  for (const l of links) { neighbours.get(l.source).add(l.target); neighbours.get(l.target).add(l.source); }

  // Deterministic start: chapters on a circle, sections fanned outside their chapter.
  const chapters = nodes.filter(n => n.kind === 'chapter');
  chapters.forEach((c, i) => {
    const a = -Math.PI / 2 + (2 * Math.PI * i) / chapters.length;
    c.x = 380 * S * Math.cos(a); c.y = 190 * S ** 3 * Math.sin(a);
    const kids = links.filter(l => l.kind === 'tree' && l.s === c).map(l => l.t);
    kids.forEach((k, j) => {
      const b = a + (j - (kids.length - 1) / 2) * 0.6;
      k.x = c.x + 95 * Math.cos(b); k.y = c.y + 95 * Math.sin(b);
    });
  });

  let alpha = 1;
  function tick() {
    for (let i = 0; i < nodes.length; i++) for (let j = i + 1; j < nodes.length; j++) {
      const a = nodes[i], b = nodes[j];
      let dx = b.x - a.x, dy = b.y - a.y, d2 = dx * dx + dy * dy || 1;
      const d = Math.sqrt(d2);
      const f = (4200 * S * S * alpha) / d2;
      a.vx -= (dx / d) * f; a.vy -= (dy / d) * f; b.vx += (dx / d) * f; b.vy += (dy / d) * f;
      // Labels are wide and short: keep nodes apart inside an ellipse 150 wide and 56 high.
      const e = Math.hypot(dx / 150, dy / 56);
      if (e < 1) {
        const push = (1 - e) * 6 * Math.max(alpha, 0.2);
        const ux = dx / (d || 1), uy = dy / (d || 1);
        a.vx -= ux * push; a.vy -= uy * push; b.vx += ux * push; b.vy += uy * push;
      }
    }
    for (const l of links) {
      if (l.kind === 'uses') continue; // drawn, but the hierarchy alone decides the layout
      const len = l.s.kind === 'course' ? 270 * S : 90 * S;
      const k = l.s.kind === 'course' ? 0.06 : 0.3;
      const dx = l.t.x - l.s.x, dy = l.t.y - l.s.y, d = Math.hypot(dx, dy) || 1;
      const f = (d - len) * k * alpha;
      l.s.vx += (dx / d) * f; l.s.vy += (dy / d) * f; l.t.vx -= (dx / d) * f; l.t.vy -= (dy / d) * f;
    }
    for (const n of nodes) {
      n.vx -= n.x * 0.003 * alpha; n.vy -= n.y * 0.02 / S ** 4 * alpha; // a wide ellipse suits the panel
      if (n.fixed) { n.vx = n.vy = 0; continue; }
      n.vx *= 0.6; n.vy *= 0.6;
      n.x += n.vx; n.y += n.vy;
    }
    alpha = Math.max(alpha * 0.985, 0.02);
  }
  for (let i = 0; i < 400; i++) tick();

  // Each chapter has its own colour (--tg-ch-1 … --tg-ch-10, repeating past ten); its sections
  // and the links of its subtree wear it. Labels stay in the text colour.
  const chapterOf = new Map();
  for (const n of nodes) if (n.kind === 'chapter') chapterOf.set(n.id, n);
  for (const l of links) if (l.kind === 'tree' && l.s.kind === 'chapter') chapterOf.set(l.t.id, l.s);
  const hue = n => { const c = chapterOf.get(n.id); return c && c.status !== 'planned' ? `var(--tg-ch-${((+c.number - 1) % 10) + 1})` : null; };
  const linkEls = links.map(l => {
    const line = el('line', { class: `tg-link ${l.kind}` });
    const c = l.kind === 'tree' ? hue(l.t) : null;
    if (c) { line.classList.add('tg-hued'); line.style.setProperty('--tg-hue', c); }
    linkLayer.append(line);
    return line;
  });
  const nodeEls = nodes.map(n => {
    const g = el('g', { class: `tg-node ${n.kind} ${n.status}`, tabindex: '0', role: 'button', 'data-id': n.id,
      'aria-label': `${n.kind === 'section' ? 'Section ' + n.number : n.kind === 'chapter' ? 'Chapter ' + n.number : 'Course'}: ${n.label}${n.status === 'planned' ? ' (planned)' : ''}` });
    if (hue(n)) { g.classList.add('tg-hued'); g.style.setProperty('--tg-hue', hue(n)); }
    g.append(el('circle', { r: n.r }));
    const t = el('text', { 'text-anchor': 'middle', y: n.r + 15 });
    const label = n.kind === 'section' ? `${n.number} ${n.label}` : n.kind === 'chapter' ? `${n.number} · ${n.label}` : n.label;
    // Wrap long labels onto two lines at the space nearest the middle.
    const cut = label.length > 24 ? [...label.matchAll(/ /g)].map(m => m.index).sort((a, b) => Math.abs(a - label.length / 2) - Math.abs(b - label.length / 2))[0] : -1;
    for (const [i, part] of (cut > 0 ? [label.slice(0, cut), label.slice(cut + 1)] : [label]).entries()) {
      const span = el('tspan', { x: 0, dy: i ? '1.15em' : 0 });
      span.textContent = part;
      t.append(span);
    }
    g.append(t);
    nodeLayer.append(g);
    return g;
  });
  function draw() {
    links.forEach((l, i) => { const e = linkEls[i]; e.setAttribute('x1', l.s.x); e.setAttribute('y1', l.s.y); e.setAttribute('x2', l.t.x); e.setAttribute('y2', l.t.y); });
    nodes.forEach((n, i) => nodeEls[i].setAttribute('transform', `translate(${n.x} ${n.y})`));
  }

  // Pan and zoom: a transform on the view group.
  let zoom = { k: 1, x: 0, y: 0 };
  const apply = () => view.setAttribute('transform', `translate(${zoom.x} ${zoom.y}) scale(${zoom.k})`);
  function fitView() {
    const w = svg.clientWidth, h = svg.clientHeight;
    const xs = nodes.map(n => n.x), ys = nodes.map(n => n.y);
    const x0 = Math.min(...xs) - 100, x1 = Math.max(...xs) + 100, y0 = Math.min(...ys) - 25, y1 = Math.max(...ys) + 50;
    const k = Math.min(w / (x1 - x0), h / (y1 - y0), 1.6);
    if (w < 600) {
      // On a phone the whole graph would be too small to read: zoom in on the current node and let the reader pan.
      const c = N.get(slides[current].dataset.deck);
      zoom = { k: 0.7, x: w / 2 - 0.7 * c.x, y: h / 2 - 0.7 * c.y };
    } else zoom = { k, x: w / 2 - k * (x0 + x1) / 2, y: h / 2 - k * (y0 + y1) / 2 };
    apply();
  }
  const zoomBy = (f, cx = svg.clientWidth / 2, cy = svg.clientHeight / 2) => {
    const k = Math.max(0.3, Math.min(4, zoom.k * f));
    zoom.x = cx - (cx - zoom.x) * (k / zoom.k); zoom.y = cy - (cy - zoom.y) * (k / zoom.k); zoom.k = k; apply();
  };
  root.querySelector('[data-zoom="in"]').addEventListener('click', () => zoomBy(1.25));
  root.querySelector('[data-zoom="out"]').addEventListener('click', () => zoomBy(0.8));
  root.querySelector('[data-zoom="fit"]').addEventListener('click', fitView);
  svg.addEventListener('wheel', e => {
    if (!e.ctrlKey && !e.metaKey) return; // plain wheel scrolls the page
    e.preventDefault();
    const box = svg.getBoundingClientRect();
    zoomBy(Math.exp(-e.deltaY * 0.002), e.clientX - box.left, e.clientY - box.top);
  }, { passive: false });

  // Running the simulation after a drag lets the graph settle again.
  let running = false;
  function run() {
    if (running || reduced) { draw(); return; }
    running = true;
    const loop = () => {
      tick(); draw();
      if (alpha > 0.03) requestAnimationFrame(loop); else running = false;
    };
    requestAnimationFrame(loop);
  }

  // Pointer: drag a node, drag the background to pan, click a node to open its deck.
  let drag = null;
  svg.addEventListener('pointerdown', e => {
    const g = e.target.closest('.tg-node');
    svg.setPointerCapture(e.pointerId);
    svg.classList.add('tg-dragging');
    drag = { node: g ? N.get(g.dataset.id) : null, x: e.clientX, y: e.clientY, moved: false, zx: zoom.x, zy: zoom.y };
    if (drag.node) drag.node.fixed = true;
  });
  svg.addEventListener('pointermove', e => {
    if (!drag) return;
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    if (Math.hypot(dx, dy) > 4) drag.moved = true;
    if (!drag.moved) return;
    if (drag.node) {
      const box = svg.getBoundingClientRect();
      drag.node.x = (e.clientX - box.left - zoom.x) / zoom.k;
      drag.node.y = (e.clientY - box.top - zoom.y) / zoom.k;
      alpha = Math.max(alpha, 0.3); run();
    } else { zoom.x = drag.zx + dx; zoom.y = drag.zy + dy; apply(); }
  });
  const release = () => {
    if (!drag) return;
    if (drag.node) { drag.node.fixed = false; if (!drag.moved) openDeck(drag.node.id); }
    drag = null;
    svg.classList.remove('tg-dragging');
  };
  svg.addEventListener('pointerup', release);
  svg.addEventListener('pointercancel', release);
  svg.addEventListener('keydown', e => {
    const g = e.target.closest('.tg-node');
    if (g && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); openDeck(g.dataset.id); }
  });

  // Hover or focus: highlight a node and its neighbours, fade the rest.
  const highlight = id => {
    svg.classList.toggle('tg-hovering', !!id);
    const near = id ? neighbours.get(id) : new Set();
    nodeEls.forEach((g, i) => g.classList.toggle('tg-near', near.has(nodes[i].id)));
    linkEls.forEach((line, i) => line.classList.toggle('tg-near', !!id && (links[i].source === id || links[i].target === id)));
  };
  svg.addEventListener('pointerover', e => { const g = e.target.closest('.tg-node'); if (g && !drag) highlight(g.dataset.id); });
  svg.addEventListener('pointerout', e => { if (e.target.closest('.tg-node') && !drag) highlight(null); });
  svg.addEventListener('focusin', e => { const g = e.target.closest('.tg-node'); if (g) highlight(g.dataset.id); });
  svg.addEventListener('focusout', () => highlight(null));

  function markCurrent(id) {
    nodeEls.forEach((g, i) => g.classList.toggle('tg-current', nodes[i].id === id));
    linkEls.forEach((line, i) => line.classList.toggle('tg-current', links[i].source === id || links[i].target === id));
  }

  draw();
  const fromHash = () => {
    const id = location.hash.replace(/^#\/?/, '');
    const i = slides.findIndex(s => s.id === id);
    show(i >= 0 ? i : 0);
  };
  window.addEventListener('hashchange', fromHash);
  fromHash();
  fitView();
  let width = svg.clientWidth;
  new ResizeObserver(() => { if (svg.clientWidth !== width) { width = svg.clientWidth; fitView(); } }).observe(svg);
  fit();
})();
