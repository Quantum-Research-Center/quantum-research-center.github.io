// Quantum map renderer (content/quantummap.md §A6): tiles, semantic zoom, labels with collision, roads, directions, layers.
(() => {
  'use strict';
  const meta = JSON.parse(document.getElementById('map-data').textContent);
  const host = document.getElementById('quantum-map');
  // The map's folder, when the page is not in it: the landing page at the site root sets data-base="quantum-map/".
  const BASE = host.dataset.base || '';
  const at = u => /^([a-z]+:|#|\/)/i.test(u) ? u : BASE + u;
  const canvas = host.querySelector('canvas');
  const ctx = canvas.getContext('2d');
  const levelText = document.getElementById('qmap-level');
  const WORLD = meta.world, DATA_ZOOM = meta.dataZoom, MAX_ZOOM = meta.maxZoom, KIND = meta.kinds;
  const FADE = 0.35;           // places fade in over this much zoom before their minzoom
  const CACHE = 512, PARALLEL = 6;
  const tileIndex = meta.tiles.map(keys => new Set(keys));
  const continents = meta.continents.map(c => {
    const xs = c.coast.map(p => p[0]), ys = c.coast.map(p => p[1]);
    return {...c, box: [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)]};
  });
  const land = continents.reduce((b, c) => [Math.min(b[0], c.box[0]), Math.min(b[1], c.box[1]),
    Math.max(b[2], c.box[2]), Math.max(b[3], c.box[3])], [WORLD, WORLD, 0, 0]);
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const LEVELS = [[2, 'Fields'], [3, 'Subfields'], [4, 'Main topics'], [6, 'Topics'], [8, 'Concepts'], [10, 'Results'], [Infinity, 'Details']];
  const STYLE = {
    subfield: {weight: 600, size: 12, caps: true, colour: 'muted', r: 0, last: 4, region: true},
    topic: {weight: 600, size: 13, colour: 'heading', r: 3},
    concept: {weight: 400, size: 12, colour: 'soft', r: 2.5},
  };
  const LEAF = {weight: 400, size: 11, colour: 'muted', r: 2};
  // A topic's marker shows its type (§A2) by colour and by shape, so the type never rests on colour alone:
  // an area (a small field of its own) is a large disc, a method a square, an object a small disc, a principle or
  // effect a diamond. TYPE_MARK is each marker's half-width in pixels.
  const TYPE_MARK = {area: 5, method: 3.5, object: 3, principle: 4.5};
  const TYPE_NAME = {area: 'Area', method: 'Method', object: 'Object', principle: 'Principle or effect'};
  function marker(x, y, type, r) {
    const h = type ? TYPE_MARK[type] : r;
    if (type === 'method') ctx.rect(x - h, y - h, 2 * h, 2 * h);
    else if (type === 'principle') { ctx.moveTo(x, y - h); ctx.lineTo(x + h, y); ctx.lineTo(x, y + h); ctx.lineTo(x - h, y); ctx.closePath(); }
    else ctx.arc(x, y, h, 0, 2 * Math.PI);
  }
  const styleOf = kind => STYLE[KIND[kind]] || LEAF;
  const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
  const fade = (from, z) => clamp((z - from + FADE) / FADE, 0, 1);
  const ROAD_BOW = 0.12;  // as build.py: a road bows to the right of its direction of travel
  const control = (x1, y1, x2, y2) => [(x1 + x2) / 2 - (y2 - y1) * ROAD_BOW, (y1 + y2) / 2 + (x2 - x1) * ROAD_BOW];

  // Palette from the site's tokens, so light and dark themes both work.
  let palette;
  const widths = new Map();
  function readPalette() {
    const css = getComputedStyle(document.documentElement), v = name => css.getPropertyValue(name).trim() || '#888';
    palette = {
      sea: v('--blue-wash'), heading: v('--heading'), soft: v('--ink-soft'), muted: v('--muted'),
      route: v('--blue-strong'), onRoute: v('--on-blue'), card: v('--card'),
      layer: {courses: v('--blue-strong'), news: v('--warm'), research: v('--violet'), tools: v('--section-heading'), progress: v('--topic-information')},
      dark: document.documentElement.dataset.theme === 'dark', land: continents.map(c => v(c.colour)),
      family: getComputedStyle(host).fontFamily || 'system-ui, sans-serif',
      type: (meta.types || []).map(t => getComputedStyle(host).getPropertyValue(`--qmap-type-${t}`).trim() || '#888'),
      path: getComputedStyle(host).getPropertyValue('--qmap-path').trim() || '#e0560b',
      thread: Array.from({length: 14}, (_, i) => i).map(i => getComputedStyle(host).getPropertyValue(`--qmap-thread-${i}`).trim() || '#888'),
    };
    widths.clear();
    request();
  }
  new MutationObserver(readPalette).observe(document.documentElement, {attributes: true, attributeFilter: ['data-theme', 'class']});

  // View: the world point at the canvas centre and a fractional zoom; one world unit is 2^z / 256 px.
  const view = {x: WORLD / 2, y: WORLD / 2, z: 2};
  let W = 1, H = 1, dpr = 1, minZoom = 0, sized = false;
  const scale = () => 2 ** view.z / 256;
  const toWorld = (px, py) => [(px - W / 2) / scale() + view.x, (py - H / 2) / scale() + view.y];
  function fitted() {
    const bw = (land[2] - land[0]) * 1.08, bh = (land[3] - land[1]) * 1.08;
    return {x: (land[0] + land[2]) / 2, y: (land[1] + land[3]) / 2, z: Math.log2(Math.min(W / bw, H / bh) * 256)};
  }
  function settle() {
    view.z = clamp(view.z, minZoom, MAX_ZOOM);
    view.x = clamp(view.x, land[0], land[2]);
    view.y = clamp(view.y, land[1], land[3]);
  }
  function zoomAround(px, py, z) {
    const [wx, wy] = toWorld(px, py);
    view.z = clamp(z, minZoom, MAX_ZOOM);
    view.x = wx - (px - W / 2) / scale();
    view.y = wy - (py - H / 2) / scale();
    settle();
    request();
  }
  function resize() {
    const r = canvas.getBoundingClientRect();
    W = Math.max(1, r.width); H = Math.max(1, r.height); dpr = window.devicePixelRatio || 1;
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    const fit = fitted();
    minZoom = fit.z - 0.5;
    if (!sized) { Object.assign(view, fit); sized = true; applyHash(true); }
    settle();
    request();
  }

  // Motion: short zoom transitions and pan momentum, both off under reduced motion.
  let anim = null, momentum = null;
  function stopMotion() { anim = null; momentum = null; }
  function animateZoom(px, py, dz) {
    const target = clamp((anim && anim.anchor ? anim.to : view.z) + dz, minZoom, MAX_ZOOM);
    if (reduced.matches) { zoomAround(px, py, target); return; }
    momentum = null;
    anim = {anchor: toWorld(px, py), px, py, from: view.z, to: target, t0: performance.now(), ms: 250};
    request();
  }
  function animateTo(target) {
    if (reduced.matches) { Object.assign(view, target); settle(); request(); return; }
    momentum = null;
    anim = {from: {...view}, to: target, t0: performance.now(), ms: 300};
    request();
  }
  function step(now) {
    if (anim) {
      const t = clamp((now - anim.t0) / anim.ms, 0, 1), e = 1 - (1 - t) ** 3;
      if (anim.anchor) {
        view.z = anim.from + (anim.to - anim.from) * e;
        view.x = anim.anchor[0] - (anim.px - W / 2) / scale();
        view.y = anim.anchor[1] - (anim.py - H / 2) / scale();
      } else {
        for (const k of ['x', 'y', 'z']) view[k] = anim.from[k] + (anim.to[k] - anim.from[k]) * e;
      }
      settle();
      if (t === 1) anim = null;
    }
    if (momentum) {
      const dt = Math.min(48, now - momentum.t);
      momentum.t = now;
      view.x -= momentum.vx * dt / scale();
      view.y -= momentum.vy * dt / scale();
      const k = Math.exp(-dt / 325);
      momentum.vx *= k; momentum.vy *= k;
      settle();
      if (Math.hypot(momentum.vx, momentum.vy) < 0.02) momentum = null;
    }
  }

  // Input.
  const pointers = new Map();
  let trail = [], pinch = null, down = null;
  canvas.addEventListener('pointerdown', e => {
    canvas.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, {x: e.offsetX, y: e.offsetY});
    down = pointers.size === 1 ? {x: e.offsetX, y: e.offsetY, multi: false} : {...down, multi: true};
    stopMotion(); trail = []; pinch = null;
    canvas.classList.add('dragging');
  });
  canvas.addEventListener('pointermove', e => {
    const p = pointers.get(e.pointerId);
    if (!p) { canvas.style.cursor = hitAt(e.offsetX, e.offsetY) ? 'pointer' : ''; return; }
    if (pointers.size === 1) {
      view.x -= (e.offsetX - p.x) / scale();
      view.y -= (e.offsetY - p.y) / scale();
      trail.push({t: e.timeStamp, x: e.offsetX, y: e.offsetY});
      while (trail.length > 2 && e.timeStamp - trail[0].t > 100) trail.shift();
    }
    p.x = e.offsetX; p.y = e.offsetY;
    if (pointers.size === 2) {
      const [a, b] = [...pointers.values()];
      const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2, d = Math.hypot(a.x - b.x, a.y - b.y) || 1;
      if (pinch) {
        const [wx, wy] = toWorld(pinch.mx, pinch.my);
        view.z = clamp(view.z + Math.log2(d / pinch.d), minZoom, MAX_ZOOM);
        view.x = wx - (mx - W / 2) / scale();
        view.y = wy - (my - H / 2) / scale();
      }
      pinch = {mx, my, d};
    }
    settle();
    request();
  });
  function release(e) {
    if (!pointers.delete(e.pointerId)) return;
    pinch = null;
    if (pointers.size) { trail = []; return; }
    canvas.classList.remove('dragging');
    if (down && !down.multi && Math.hypot(e.offsetX - down.x, e.offsetY - down.y) < 5) {
      const hit = hitAt(e.offsetX, e.offsetY);
      if (hit && hit.project) openProject(hit.project); else if (hit) select(hit.id); else { deselect(); closeProject(); }
      return;
    }
    const a = trail[0], b = trail[trail.length - 1];
    if (!reduced.matches && a && b && b.t > a.t && e.timeStamp - b.t < 50) {
      const vx = (b.x - a.x) / (b.t - a.t), vy = (b.y - a.y) / (b.t - a.t);
      if (Math.hypot(vx, vy) > 0.1) { momentum = {vx, vy, t: performance.now()}; request(); }
    }
  }
  canvas.addEventListener('pointerup', release);
  canvas.addEventListener('pointercancel', release);
  canvas.addEventListener('wheel', e => {
    e.preventDefault();
    stopMotion();
    const dy = e.deltaY * (e.deltaMode === 1 ? 33 : e.deltaMode === 2 ? H : 1);
    zoomAround(e.offsetX, e.offsetY, view.z + clamp(-dy * (e.ctrlKey ? 0.01 : 0.004), -1, 1));
  }, {passive: false});
  canvas.addEventListener('dblclick', e => { e.preventDefault(); animateZoom(e.offsetX, e.offsetY, e.shiftKey ? -1 : 1); });
  canvas.addEventListener('keydown', e => {
    const d = 120 / scale();
    const moves = {ArrowLeft: [-d, 0], ArrowRight: [d, 0], ArrowUp: [0, -d], ArrowDown: [0, d]};
    if (moves[e.key]) { stopMotion(); view.x += moves[e.key][0]; view.y += moves[e.key][1]; settle(); request(); }
    else if (e.key === '+' || e.key === '=') animateZoom(W / 2, H / 2, 1);
    else if (e.key === '-' || e.key === '_') animateZoom(W / 2, H / 2, -1);
    else if (e.key === 'Home') animateTo(fitted());
    else if (e.key === 'Escape' && selection) deselect();
    else return;
    e.preventDefault();
  });
  host.querySelector('.qmap-controls').addEventListener('click', e => {
    const action = e.target.closest('button')?.dataset.action;
    if (action === 'in') animateZoom(W / 2, H / 2, 1);
    if (action === 'out') animateZoom(W / 2, H / 2, -1);
    if (action === 'fit') animateTo(fitted());
  });

  // Tiles: fetch what the view needs, keep the most recent CACHE, fall back to a loaded ancestor meanwhile.
  const cache = new Map();
  let queue = [], inflight = 0, waiters = [];
  function prepare(d) {
    return {
      places: d.p.map(r => ({id: r[0], name: r[1], kind: r[2], x: r[3], y: r[4], minzoom: r[5], rank: r[6], c: r[7], t: r[9] ?? -1})),
      borders: d.b.map(r => ({id: r[0], level: r[1], from: r[2], x1: r[3], y1: r[4], x2: r[5], y2: r[6]})),
      roads: (d.r || []).map(r => ({id: r[0], kind: r[1], from: r[2], x1: r[3], y1: r[4], x2: r[5], y2: r[6], a: r[7], b: r[8], cross: r[9]})),
    };
  }
  function want(key) {
    let t = cache.get(key);
    if (t) { cache.delete(key); cache.set(key, t); return t; }
    t = {key, state: 'queued'};
    cache.set(key, t);
    queue.push(t);
    return t;
  }
  function pump() {
    while (inflight < PARALLEL && queue.length) {
      const t = queue.shift();
      if (t.state !== 'queued' || cache.get(t.key) !== t) continue;
      t.state = 'loading'; inflight++;
      fetch(at(`tiles/${t.key}.json?v=${meta.version}`))
        .then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })
        .then(d => { t.data = prepare(d); t.state = 'ready'; }, () => { t.state = 'failed'; })
        .finally(() => { inflight--; request(); pump(); });
    }
    while (cache.size > CACHE) cache.delete(cache.keys().next().value);
  }
  function gather() {
    const tz = clamp(Math.floor(view.z + FADE), 0, DATA_ZOOM), size = WORLD / 2 ** tz, n = 2 ** tz;
    const [x0, y0] = toWorld(0, 0), [x1, y1] = toWorld(W, H);
    const tx0 = Math.floor(x0 / size), tx1 = Math.floor(x1 / size), ty0 = Math.floor(y0 / size), ty1 = Math.floor(y1 / size);
    const wanted = new Set(), used = new Map();
    const cx = (tx0 + tx1) / 2, cy = (ty0 + ty1) / 2;
    for (let tx = Math.max(0, tx0 - 1); tx <= Math.min(n - 1, tx1 + 1); tx++) {
      for (let ty = Math.max(0, ty0 - 1); ty <= Math.min(n - 1, ty1 + 1); ty++) {
        if (!tileIndex[tz].has(`${tx}/${ty}`)) continue;
        const key = `${tz}/${tx}/${ty}`, t = want(key);
        wanted.add(key);
        if (tx < tx0 || tx > tx1 || ty < ty0 || ty > ty1) continue;  // ring: prefetch only
        if (t.state === 'ready') { used.set(key, t); continue; }
        for (let z = tz - 1; z >= 0; z--) {
          const ax = tx >> (tz - z), ay = ty >> (tz - z), parent = cache.get(`${z}/${ax}/${ay}`);
          if (parent && parent.state === 'ready') { used.set(parent.key, parent); break; }
        }
      }
    }
    queue = queue.filter(t => wanted.has(t.key) || (cache.delete(t.key), false));
    queue.sort((a, b) => distance(a.key) - distance(b.key));
    function distance(key) { const [, x, y] = key.split('/').map(Number); return (x - cx) ** 2 + (y - cy) ** 2; }
    pump();
    return used;
  }

  // Drawing.
  const sx = x => (x - view.x) * scale() + W / 2, sy = y => (y - view.y) * scale() + H / 2;
  function measure(text, font, spacing = '0px') {
    const key = font + '|' + spacing + '|' + text;
    if (!widths.has(key)) { ctx.font = font; ctx.letterSpacing = spacing; widths.set(key, ctx.measureText(text).width); }
    return widths.get(key);
  }
  function draw() {
    const z = view.z, s = scale();
    hits = [];
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.globalAlpha = 1;
    ctx.fillStyle = palette.sea;
    ctx.fillRect(0, 0, W, H);
    const [vx0, vy0] = toWorld(0, 0), [vx1, vy1] = toWorld(W, H);
    const inView = (x, y, m = 0) => x >= vx0 - m && x <= vx1 + m && y >= vy0 - m && y <= vy1 + m;

    continents.forEach((c, i) => {
      if (c.box[2] < vx0 || c.box[0] > vx1 || c.box[3] < vy0 || c.box[1] > vy1) return;
      ctx.beginPath();
      c.coast.forEach(([x, y], j) => j ? ctx.lineTo(sx(x), sy(y)) : ctx.moveTo(sx(x), sy(y)));
      ctx.closePath();
      ctx.globalAlpha = palette.dark ? 0.16 : 0.11;
      ctx.fillStyle = palette.land[i];
      ctx.fill();
      ctx.globalAlpha = 0.5;
      ctx.strokeStyle = palette.land[i];
      ctx.lineWidth = 1.2;
      ctx.stroke();
    });

    const tiles = gather(), places = new Map(), borders = new Map(), roads = new Map();
    for (const t of tiles.values()) {
      for (const b of t.data.borders) borders.set(b.id, b);
      for (const r of t.data.roads) roads.set(r.id, r);
      for (const p of t.data.places) places.set(p.id, p);
    }
    const groups = new Map();
    for (const b of borders.values()) {
      const a = fade(b.from, z);
      if (!a) continue;
      const key = b.level + '|' + a.toFixed(2);
      if (!groups.has(key)) groups.set(key, {level: b.level, a, list: []});
      groups.get(key).list.push(b);
    }
    ctx.strokeStyle = palette.muted;
    for (const g of [...groups.values()].sort((p, q) => q.level - p.level)) {
      ctx.beginPath();
      for (const b of g.list) { ctx.moveTo(sx(b.x1), sy(b.y1)); ctx.lineTo(sx(b.x2), sy(b.y2)); }
      ctx.globalAlpha = g.a * (g.level === 1 ? 0.55 : 0.3);
      ctx.lineWidth = g.level === 1 ? 1 : 0.8;
      ctx.setLineDash(g.level === 1 ? [] : [4, 4]);
      ctx.stroke();
    }
    ctx.setLineDash([]);
    const sel = selection && selection.e;
    const district = sel && selection.district;
    if (district) drawDistrict(district);
    drawRoads(roads, z, sel && sel.id, inView);
    const stations = drawThreads();
    const routeMarks = drawRoute();
    const districtMarks = new Map((district ? district.c : []).map(([id]) => [id, {e: index.byId.get(id)}]).filter(([, d]) => d.e));
    if (sel && selection.shape) {
      ctx.beginPath();
      selection.shape.forEach(([x, y], j) => j ? ctx.lineTo(sx(x), sy(y)) : ctx.moveTo(sx(x), sy(y)));
      ctx.closePath();
      ctx.globalAlpha = 0.9;
      ctx.strokeStyle = palette.land[sel.c];
      ctx.lineWidth = 2.5;
      ctx.stroke();
    }

    // Labels claim screen space in priority order; a label that would overlap is skipped, its marker stays.
    const grid = new Map(), CELL = 96;
    const cells = b => {
      const out = [];
      for (let i = Math.floor(b[0] / CELL); i <= Math.floor(b[2] / CELL); i++)
        for (let j = Math.floor(b[1] / CELL); j <= Math.floor(b[3] / CELL); j++) out.push(i + ',' + j);
      return out;
    };
    const free = b => cells(b).every(c => !(grid.get(c) || []).some(o => o[0] < b[2] && b[0] < o[2] && o[1] < b[3] && b[1] < o[3]));
    const claim = b => cells(b).forEach(c => { if (!grid.has(c)) grid.set(c, []); grid.get(c).push(b); });
    ctx.textBaseline = 'middle';

    const capitals = Math.max(0, 1 - Math.max(0, z - 3) / 1.5);
    if (capitals > 0) {
      const size = clamp(14 + 3 * z, 16, 30);
      const font = `400 ${size}px Georgia, 'Times New Roman', serif`;
      ctx.textAlign = 'center';
      continents.forEach((c, i) => {
        const x = sx(c.pos[0]), y = sy(c.pos[1]), w = measure(c.name, font);
        ctx.font = font;
        ctx.letterSpacing = '0px';
        if (capitals > 0.4) {
          const box = [x - w / 2, y - size / 2, x + w / 2, y + size / 2];
          claim(box);
          hits.push({id: c.id, b: box});
        }
        ctx.globalAlpha = capitals;
        ctx.fillStyle = palette.land[i];
        ctx.fillText(c.name, x, y);
      });
    }

    const visible = [...places.values()].filter(p => p.minzoom - FADE <= z && inView(p.x, p.y, 40 / s));
    if (sel && sel.kind !== 0 && !places.has(sel.id) && inView(sel.x, sel.y, 40 / s)) visible.push({...sel, rank: -1});
    for (const [marks, rank] of [[routeMarks, -0.5], [stations, -0.4], [districtMarks, -0.3]]) {  // route steps and thread stations are
      for (const [id, mark] of marks) {                                     // labelled at any zoom, when there is room
        const known = visible.find(p => p.id === id);
        if (known) known.rank = Math.min(known.rank, rank);
        else if (inView(mark.e.x, mark.e.y, 40 / s)) visible.push({...mark.e, rank});
      }
    }
    const selId = sel && sel.id, alpha = p => p.id === selId || routeMarks.has(p.id) || stations.has(p.id) || districtMarks.has(p.id) ? 1 : fade(p.minzoom, z);
    visible.sort((p, q) => (q.id === selId) - (p.id === selId) || p.rank - q.rank);  // the selection labels first
    for (const [id, mark] of routeMarks) {
      const x = sx(mark.e.x), y = sy(mark.e.y), r = mark.r;
      ctx.globalAlpha = 1;
      ctx.beginPath();
      ctx.arc(x, y, r, 0, 2 * Math.PI);
      ctx.fillStyle = mark.n ? palette.route : palette.card;
      ctx.fill();
      ctx.lineWidth = 2;
      ctx.strokeStyle = mark.n ? palette.card : palette.route;
      ctx.stroke();
      if (mark.n) {
        ctx.font = `700 ${r > 9 ? 12 : 11}px ${palette.family}`;
        ctx.textAlign = 'center';
        ctx.fillStyle = palette.onRoute;
        ctx.fillText(String(mark.n), x, y + 0.5);
      }
      claim([x - r - 1, y - r - 1, x + r + 1, y + r + 1]);
      hits.push({id, b: [x - r - 2, y - r - 2, x + r + 2, y + r + 2]});
      if (id === selId) {
        ctx.beginPath();
        ctx.arc(x, y, r + 4, 0, 2 * Math.PI);
        ctx.strokeStyle = palette.heading;
        ctx.stroke();
      }
    }
    for (const p of visible) {
      const st = styleOf(p.kind);
      if (st.region || routeMarks.has(p.id)) continue;  // regions are named, not marked; route steps are numbered
      ctx.globalAlpha = alpha(p);
      const type = p.t >= 0 ? meta.types[p.t] : null;
      ctx.fillStyle = type ? palette.type[p.t] : palette.land[p.c];
      ctx.beginPath();
      marker(sx(p.x), sy(p.y), type, st.r);
      ctx.fill();
      const x = sx(p.x), y = sy(p.y), r = (type ? TYPE_MARK[type] : st.r) + 1;
      claim([x - r, y - r, x + r, y + r]);  // no label may cover a marker
      hits.push({id: p.id, b: [x - r - 4, y - r - 4, x + r + 4, y + r + 4]});
      if (p.id === selId) {
        ctx.beginPath();
        ctx.arc(x, y, st.r + 4, 0, 2 * Math.PI);
        ctx.globalAlpha = 1;
        ctx.strokeStyle = palette.heading;
        ctx.lineWidth = 2;
        ctx.stroke();
      }
    }
    for (const [id, {e, ts}] of stations) {  // a ring per station, split between the threads that meet there
      if (routeMarks.has(id) || !inView(e.x, e.y, 20 / s)) continue;
      const x = sx(e.x), y = sy(e.y), r = ts.length > 1 ? 7 : 5;
      ctx.globalAlpha = 1;
      ctx.beginPath();
      ctx.arc(x, y, r, 0, 2 * Math.PI);
      ctx.fillStyle = palette.card;
      ctx.fill();
      ctx.lineWidth = 3;
      ts.forEach((t, i) => {
        ctx.beginPath();
        ctx.arc(x, y, r, -Math.PI / 2 + 2 * Math.PI * i / ts.length, -Math.PI / 2 + 2 * Math.PI * (i + 1) / ts.length);
        ctx.strokeStyle = t === MOVE_MARK ? palette.heading : palette.thread[t.colour];
        ctx.stroke();
      });
      claim([x - r - 2, y - r - 2, x + r + 2, y + r + 2]);
      hits.push({id, b: [x - r - 3, y - r - 3, x + r + 3, y + r + 3]});
    }
    drawProjects(claim, free);
    drawCourse(z, claim, free);
    const badges = drawBadges(z, inView, claim, free);
    ctx.textAlign = 'left';
    for (const p of visible) {
      const mark = routeMarks.get(p.id) || (stations.has(p.id) && {r: stations.get(p.id).ts.length > 1 ? 8 : 6});
      const st = mark ? {...styleOf(p.kind), r: mark.r, caps: false, region: false, last: undefined} : styleOf(p.kind);
      if (st.last !== undefined && z > p.minzoom + st.last && p.id !== selId) continue;
      const x = sx(p.x), y = sy(p.y), text = st.caps ? p.name.toUpperCase() : p.name;
      const font = `${st.weight} ${st.size}px ${palette.family}`;
      const spacing = st.caps ? '1.5px' : '0px', w = measure(text, font, spacing), h = st.size * 1.3;
      const right = [x + st.r + 4, y - h / 2, x + st.r + 4 + w, y + h / 2];
      const left = [x - st.r - 4 - w, y - h / 2, x - st.r - 4, y + h / 2];
      const centred = [x - w / 2, y - h / 2, x + w / 2, y + h / 2];
      const box = st.region ? (free(centred) ? centred : null) : free(right) ? right : free(left) ? left : null;
      if (!box) continue;
      claim(box);
      hits.push({id: p.id, b: box});
      ctx.font = font;
      ctx.letterSpacing = spacing;
      ctx.globalAlpha = alpha(p);
      ctx.fillStyle = palette[st.colour];
      ctx.fillText(text, box[0], y);
    }
    ctx.letterSpacing = '0px';
    ctx.globalAlpha = 1;

    ctx.textAlign = 'left';
    const level = LEVELS.find(([limit]) => z < limit)[1];
    if (levelText.textContent !== level) levelText.textContent = level;
    return {places: places.size, labels: visible.length, roads: roads.size, badges};
  }
  function curve(x1, y1, x2, y2) {
    const [cx, cy] = control(x1, y1, x2, y2);
    ctx.moveTo(sx(x1), sy(y1));
    ctx.quadraticCurveTo(sx(cx), sy(cy), sx(x2), sy(y2));
  }
  // Roads: prerequisite roads solid, related roads dashed; wider for roads between larger places.
  // Roads at the selected place are drawn in its field's colour, so its connections stand out. A road between two
  // fields is drawn only then (or on a route): foundations feed every field, and their roads would net the sea.
  function drawRoads(roads, z, selId, inView) {
    const groups = new Map(), mine = [];
    for (const r of roads.values()) {
      const a = fade(r.from, z);
      if (!a) continue;
      if (selId && (r.a === selId || r.b === selId)) { mine.push(r); continue; }
      if (r.cross) continue;
      const through = !inView(r.x1, r.y1) && !inView(r.x2, r.y2);  // passing through: neither end is on screen
      const key = r.kind + '|' + r.from + '|' + a.toFixed(2) + '|' + through;
      if (!groups.has(key)) groups.set(key, {kind: r.kind, from: r.from, a: through ? a * 0.45 : a, list: []});
      groups.get(key).list.push(r);
    }
    const width = from => from <= 2 ? 2.2 : from <= 4 ? 1.6 : from <= 6 ? 1.2 : 1;
    ctx.strokeStyle = palette.soft;
    ctx.lineCap = 'round';
    for (const g of groups.values()) {
      ctx.beginPath();
      for (const r of g.list) curve(r.x1, r.y1, r.x2, r.y2);
      ctx.globalAlpha = g.a * (g.kind ? 0.22 : 0.3);
      ctx.lineWidth = width(g.from);
      ctx.setLineDash(g.kind ? [3, 4] : []);
      ctx.stroke();
    }
    if (mine.length) {
      ctx.strokeStyle = palette.land[selection.e.c];
      for (const r of mine) {
        ctx.beginPath();
        curve(r.x1, r.y1, r.x2, r.y2);
        ctx.globalAlpha = 0.85;
        ctx.lineWidth = width(r.from) + 1;
        ctx.setLineDash(r.kind ? [3, 4] : []);
        ctx.stroke();
      }
    }
    ctx.setLineDash([]);
    ctx.lineCap = 'butt';
  }
  // Layers (§A6): a count badge per layer at each place that has something in it. What belongs to a place not yet
  // shown is counted at its nearest shown ancestor, so a zoomed-out map shows where the activity is.
  // The news layer is a pin per place, filtered to a time range and strongest where its newest item is most recent.
  const LAYERS = ['courses', 'news', 'research', 'tools', 'progress'];
  // The courses layer counts chapters at their places, or, with one course chosen, draws that course as a path.
  const courseBox = document.getElementById('qmap-course');
  let course = '';
  // The Research panel names every project drawn on the map; choosing one opens its card and frames its places, as
  // clicking its area does. The line under each name says how many places it works on, and in which fields.
  function fillProjects() {
    const list = document.getElementById('qmap-projects');
    if (!list || !layerData) return;
    list.replaceChildren(...(layerData.projects || []).map(p => {
      const fields = [...new Set(p.s.map(id => index.byId.get(id)).filter(Boolean).map(e => continents[e.c].name))];
      return el('li', {}, el('button', {type: 'button', className: 'qmap-link', textContent: p.t,
        onclick: () => openProject(p.id, {fly: true})}),
        el('span', {textContent: `${p.s.length} place${p.s.length === 1 ? '' : 's'} · ${fields.join(', ')}`}));
    }));
  }
  function fillCourses() {
    if (!courseBox || courseBox.options.length > 1 || !layerData) return;
    for (const c of layerData.courses || []) courseBox.append(el('option', {value: c.id, textContent: c.t}));
    courseBox.value = course;
  }
  const courseInfo = document.getElementById('qmap-course-info');
  function showCourseInfo() {
    // The chosen course's own page and its sections on the map, so the layer leads to the course as well as its topics.
    if (!courseInfo) return;
    const c = course && layerData && (layerData.courses || []).find(x => x.id === course);
    courseInfo.hidden = !c;
    if (!c) return courseInfo.replaceChildren();
    const open = el('a', {href: at(c.h), textContent: `Open ${c.t}`});
    courseInfo.replaceChildren(open, el('p', {className: 'qmap-tree-note', textContent: 'Loading the outline…'}));
    loadTree(c.id).then(tree => {
      if (course !== c.id) return;
      if (!tree) return courseInfo.replaceChildren(open);
      courseInfo.replaceChildren(open, el('p', {className: 'qmap-tree-note',
        textContent: 'The course outline. Each heading opens its place in the chapter; a dot beside it shows its topic on the map.'}),
        treeList(tree, 0));
    });
  }
  // The chosen course's outline as a tree: chapters fold open to their sections and subsections.
  const trees = new Map();
  function loadTree(id) {
    if (!trees.has(id)) trees.set(id, fetch(at(`courses/${id}.json?v=${meta.version}`)).then(r => r.ok ? r.json() : null).catch(() => null));
    return trees.get(id);
  }
  function treeList(nodes, depth) {
    return el('ol', {className: depth ? 'qmap-tree qmap-tree-sub' : 'qmap-tree'}, ...nodes.map(([n, title, href, ids, kids]) => {
      const row = el('span', {className: 'qmap-tree-row'}, el('span', {className: 'qmap-tree-n', textContent: n}),
        href ? el('a', {href: at(href), textContent: title}) : el('span', {textContent: title}),
        ...(ids.length ? [el('button', {type: 'button', className: 'qmap-tree-pin', title: 'Show on the map',
          'aria-label': `Show ${title} on the map`, onclick: event => { event.preventDefault(); select(ids[0], {fly: true}); }})] : []));
      if (depth === 0 && kids.length) return el('li', {}, el('details', {}, el('summary', {}, row), treeList(kids, 1)));
      return el('li', {}, row, ...(kids.length ? [treeList(kids, depth + 1)] : []));
    }));
  }
  function setCourse(id, write = true) {
    course = (layerData ? (layerData.courses || []).some(c => c.id === id) : !!id) ? id : '';
    if (courseBox) courseBox.value = course;
    showCourseInfo();
    rollups.clear();
    if (write) writeHash(true);
    request();
  }
  if (courseBox) courseBox.addEventListener('change', () => {
    setCourse(courseBox.value);
    if (course && !layers.has('courses')) setLayers([...(layers.has('progress') ? ['progress'] : []), 'courses']);
    // Frame the whole path beside the open panels, so the course is seen from its first place to its last.
    const c = course && (layerData.courses || []).find(x => x.id === course);
    const pts = c && index ? c.ch.flatMap(([, , ids]) => ids).map(id => index.byId.get(id)).filter(Boolean) : [];
    if (pts.length) go(framing([Math.min(...pts.map(q => q.x)), Math.min(...pts.map(q => q.y)), Math.max(...pts.map(q => q.x)), Math.max(...pts.map(q => q.y))], 6));
  });
  function courseSource() {  // [place id, chapters there]
    const n = new Map();
    for (const c of layerData.courses || []) for (const [, , ids] of c.ch) for (const id of ids) n.set(id, (n.get(id) || 0) + 1);
    return [...n].map(([id, k]) => [id, k, '']);
  }
  const rangeBox = document.getElementById('qmap-news-range');
  const NEWS_DEFAULT = 30;
  let newsRange = NEWS_DEFAULT;
  const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  const today = iso(new Date());
  function newsCut() {
    if (!newsRange) return '';
    const d = new Date();
    d.setDate(d.getDate() - newsRange);
    return iso(d);
  }
  function newsSource() {  // [place id, items in range, newest date]
    const cut = newsCut(), out = [];
    for (const [id, dates] of Object.entries(layerData.news || {})) {
      const kept = cut ? dates.filter(d => d && d >= cut) : dates;
      if (kept.length) out.push([id, kept.length, kept[0] || '']);
    }
    return out;
  }
  function freshness(date) {  // 1 for today, falling to 0.35 at the far end of the range
    if (!date) return 0.35;
    const span = newsRange || 365, age = (Date.parse(today) - Date.parse(date)) / 864e5;
    return Math.max(0.35, Math.min(1, 1 - 0.65 * age / span));
  }
  function setRange(days, write = true) {
    newsRange = [7, 30, 90, 365, 0].includes(days) ? days : NEWS_DEFAULT;
    if (rangeBox) rangeBox.value = String(newsRange);
    rollups.clear();
    if (write) writeHash(true);
    request();
  }
  if (rangeBox) rangeBox.addEventListener('change', () => setRange(+rangeBox.value));
  const layers = new Set(), rollups = new Map();
  let layerData = null, layering = null;
  const learned = new Set(JSON.parse(localStorage.getItem('quantum-map-learned') || '[]'));
  function loadLayers() {
    if (!layering) layering = Promise.all([loadIndex(), fetch(at(`layers.json?v=${meta.version}`)).then(r => r.json())])
      .then(([, d]) => { layerData = d; fillCourses(); fillProjects(); if (course) setCourse(course, false); rollups.clear(); request(); });
    return layering;
  }
  function rollup(z) {
    // layer → Map(target id → count), plus the badges bucketed in a grid of cells about 512 px wide at this zoom,
    // so drawing visits only the cells in view. Cached per step of zoom at which places appear.
    const step = Math.floor(z + FADE / 2), key = step + '|' + [...layers].join() + '|' + learned.size + '|' + newsRange + '|' + course;
    if (!rollups.has(key)) {
      const counts = {}, at = new Map(), cell = 512 * 256 / 2 ** step, grid = new Map();
      for (const layer of LAYERS) {
        if (!layers.has(layer)) continue;
        const c = counts[layer] = new Map(), newest = new Map();
        const source = layer === 'progress' ? [...learned].map(id => [id, 1, ''])
          : layer === 'news' ? newsSource() : layer === 'courses' ? (course ? [] : courseSource())
          : Object.entries(layerData[layer] || {}).map(([id, n]) => [id, n, '']);
        for (const [id, n, date] of source) {
          let t = index.byId.get(id);
          while (t && t.kind !== 0 && t.minzoom > step) t = index.byId.get(t.parent);
          if (!t) continue;
          c.set(t.id, (c.get(t.id) || 0) + n);
          if (date > (newest.get(t.id) || '')) newest.set(t.id, date);
        }
        for (const [id, n] of c) {
          if (!at.has(id)) {
            const e = index.byId.get(id), b = {e, pills: []}, k = Math.floor(e.x / cell) + ',' + Math.floor(e.y / cell);
            at.set(id, b);
            if (!grid.has(k)) grid.set(k, []);
            grid.get(k).push(b);
          }
          at.get(id).pills.push([layer, n, newest.get(id) || '']);
        }
      }
      if (rollups.size > 64) rollups.clear();
      rollups.set(key, {counts, grid, cell});
    }
    return rollups.get(key);
  }
  function shown(id, z) {  // a place, or its nearest ancestor shown at this zoom
    const step = Math.floor(z + FADE / 2);
    let t = index.byId.get(id);
    while (t && t.kind !== 0 && t.minzoom > step) t = index.byId.get(t.parent);
    return t;
  }
  function drawCourse(z, claim, free) {
    // The chosen course's outline as a tree on the places shown at this zoom (until the outline has loaded, a path
    // through its stops in reading order, a numbered stop per place).
    if (!layers.has('courses') || !course || !layerData || !index) return;
    const c = (layerData.courses || []).find(x => x.id === course);
    if (!c) return;
    const stops = [];
    c.ch.forEach(([, , ids, num]) => {
      for (const id of ids) {
        const t = shown(id, z);
        if (!t) continue;
        const last = stops[stops.length - 1];
        if (last && last.e === t) { if (!last.n.includes(num)) last.n.push(num); }
        else stops.push({e: t, n: [num]});
      }
    });
    if (!stops.length) return;
    if (treeData.has(course)) { if (treeData.get(course)) return drawCourseTree(c, treeData.get(course), z); }
    else loadTree(course).then(t => { treeData.set(course, t); request(); });  // drawn as a path until the outline arrives
    ctx.globalAlpha = 0.55;
    ctx.strokeStyle = palette.layer.courses;
    ctx.lineWidth = 2.5;
    ctx.lineJoin = 'round';
    ctx.beginPath();
    stops.forEach((s, k) => k ? ctx.lineTo(sx(s.e.x), sy(s.e.y)) : ctx.moveTo(sx(s.e.x), sy(s.e.y)));
    ctx.stroke();
    ctx.globalAlpha = 1;
    ctx.font = `700 10px ${palette.family}`;
    ctx.letterSpacing = '0px';
    ctx.textAlign = 'center';
    const seen = new Map();  // a place the path returns to keeps one stop, listing every chapter there
    const order = (a, b) => a.localeCompare(b, undefined, {numeric: true});
    for (const s of stops) seen.set(s.e.id, {e: s.e, n: [...new Set([...((seen.get(s.e.id) || {}).n || []), ...s.n])].sort(order)});
    for (const {e, n} of seen.values()) {
      // A dot on the place and the section numbers just above it, so the place's own name still shows beside it.
      const x = sx(e.x), y = sy(e.y), text = n.length > 3 ? `${n[0]}–${n[n.length - 1]}` : n.join(','), w = Math.max(18, measure(text, ctx.font) + 10);
      ctx.fillStyle = palette.layer.courses;
      ctx.beginPath();
      ctx.arc(x, y, 5, 0, 2 * Math.PI);
      ctx.fill();
      ctx.beginPath();
      ctx.roundRect(x - w / 2, y - 26, w, 16, 8);
      ctx.fill();
      ctx.fillStyle = palette.onRoute;
      ctx.fillText(text, x, y - 17.5);
      const box = [x - w / 2 - 1, y - 27, x + w / 2 + 1, y - 9];
      claim(box);
      hits.push({id: e.id, b: [x - w / 2 - 1, y - 27, x + w / 2 + 1, y + 6]});
    }
  }
  const treeData = new Map();
  function drawCourseTree(c, tree, z) {
    // The chosen course as a learning path: the places its chapters reach, in the order the course first reaches
    // them, joined by a curved arrow from each to the next. A chapter's stop is the place most of its headings teach,
    // taken at this zoom (a place not shown is drawn at its nearest shown ancestor), so zoomed out the path runs
    // through fields and subfields and zoomed in through topics. A chapter that returns to a place already on the
    // path adds no arrow: the path only shows where the course goes next that is new, so it never doubles back. The
    // chapters' other places are small rings. No labels: the map's own names say what each place is, and the panel
    // lists the chapters in order.
    const chapters = [];
    for (const [, , , ids, sections] of tree) {
      const count = new Map(), order = [];
      const add = id => {
        const e = shown(id, z);
        if (!e) return;
        if (!count.has(e)) order.push(e);
        count.set(e, (count.get(e) || 0) + 1);
      };
      ids.forEach(add);
      for (const [, , , sids, subs] of sections) {
        sids.forEach(add);
        for (const [, , , uids] of subs) uids.forEach(add);
      }
      if (!order.length) continue;
      const stop = order.reduce((m, e) => count.get(e) > count.get(m) ? e : m, order[0]);
      chapters.push({stop, rest: order.filter(e => e !== stop)});
    }
    if (!chapters.length) return;
    const path = [];  // each place once, where the course first reaches it
    for (const ch of chapters) if (!path.includes(ch.stop)) path.push(ch.stop);
    const stops = new Set(path), colour = palette.path, R = 7, head = 12;
    ctx.strokeStyle = ctx.fillStyle = colour;
    ctx.lineCap = ctx.lineJoin = 'round';
    // The chapters' other places: small rings beneath the path.
    ctx.globalAlpha = 0.85;
    ctx.lineWidth = 2;
    const rings = new Set();
    for (const {rest} of chapters) for (const e of rest) {
      if (stops.has(e) || rings.has(e)) continue;
      rings.add(e);
      const x = sx(e.x), y = sy(e.y);
      ctx.beginPath(); ctx.arc(x, y, 4, 0, 2 * Math.PI); ctx.fillStyle = palette.card; ctx.fill(); ctx.stroke();
      hits.push({id: e.id, b: [x - 6, y - 6, x + 6, y + 6]});
    }
    ctx.fillStyle = colour;
    // The path: from each stop to the next, a curve bent to the left of travel with an arrowhead at its end.
    ctx.globalAlpha = 0.95;
    ctx.lineWidth = 4.5;
    for (let i = 1; i < path.length; i++) {
      const x1 = sx(path[i - 1].x), y1 = sy(path[i - 1].y), x2 = sx(path[i].x), y2 = sy(path[i].y);
      const d = Math.hypot(x2 - x1, y2 - y1);
      if (d < 2 * R + head + 4) continue;
      const bend = Math.min(0.18 * d, 60), cx = (x1 + x2) / 2 + (y2 - y1) / d * bend, cy = (y1 + y2) / 2 - (x2 - x1) / d * bend;
      // Step back along the curve until clear of the target stop, and aim the head along the curve there.
      let tEnd = 1, px = x2, py = y2;
      const at = s => [(1 - s) * (1 - s) * x1 + 2 * (1 - s) * s * cx + s * s * x2, (1 - s) * (1 - s) * y1 + 2 * (1 - s) * s * cy + s * s * y2];
      while (tEnd > 0.5 && Math.hypot(px - x2, py - y2) < R + 3) { tEnd -= 0.01; [px, py] = at(tEnd); }
      const [qx, qy] = at(tEnd - 0.04), ud = Math.hypot(px - qx, py - qy) || 1, ux = (px - qx) / ud, uy = (py - qy) / ud;
      ctx.beginPath(); ctx.moveTo(x1, y1);
      const steps = 24;
      for (let k = 1; k <= steps; k++) { const [x, y] = at(tEnd * k / steps); ctx.lineTo(x - (k === steps ? ux * head * 0.7 : 0), y - (k === steps ? uy * head * 0.7 : 0)); }
      ctx.stroke();
      ctx.beginPath(); ctx.moveTo(px, py);
      ctx.lineTo(px - ux * head - uy * head * 0.5, py - uy * head + ux * head * 0.5);
      ctx.lineTo(px - ux * head + uy * head * 0.5, py - uy * head - ux * head * 0.5);
      ctx.closePath(); ctx.fill();
    }
    // The stops: a filled dot each, a ring round where the course starts and a square round where it ends.
    ctx.globalAlpha = 1;
    for (const e of stops) {
      const x = sx(e.x), y = sy(e.y);
      ctx.beginPath(); ctx.arc(x, y, R, 0, 2 * Math.PI);
      ctx.fillStyle = colour; ctx.fill();
      ctx.lineWidth = 2; ctx.strokeStyle = palette.card; ctx.stroke();
      hits.push({id: e.id, b: [x - R - 3, y - R - 3, x + R + 3, y + R + 3]});  // no claim: the place's name still shows
    }
    ctx.lineWidth = 3; ctx.strokeStyle = colour;
    const s0 = path[0], s1 = path[path.length - 1];
    ctx.beginPath(); ctx.arc(sx(s0.x), sy(s0.y), R + 4, 0, 2 * Math.PI); ctx.stroke();
    if (s1 !== s0) { const x = sx(s1.x), y = sy(s1.y), h = R + 4; ctx.strokeRect(x - h, y - h, 2 * h, 2 * h); }
  }
  function drawProjects(claim, free) {
    // Each project as a dashed area around the places it works on, named at its top.
    if (!layers.has('research') || !layerData || !index) return;
    const pad = 22;
    ctx.font = `700 12px ${palette.family}`;
    ctx.letterSpacing = '0px';
    ctx.textAlign = 'center';
    for (const p of layerData.projects || []) {
      // Places close on screen form one group, drawn as a dashed area; the groups of a project are joined by a thin
      // dashed line and the project is named over its largest group, so a project across fields stays readable.
      const pts = [...new Map(p.s.map(id => shown(id, view.z)).filter(Boolean).map(e => [e.id, [sx(e.x), sy(e.y)]])).values()];
      if (!pts.length) continue;
      const groups = [];
      for (const q of pts) {
        const near = groups.filter(g => g.some(r => Math.hypot(r[0] - q[0], r[1] - q[1]) < 140));
        const merged = near.flat().concat([q]);
        for (const g of near) groups.splice(groups.indexOf(g), 1);
        groups.push(merged);
      }
      const centre = g => [g.reduce((a, q) => a + q[0], 0) / g.length, g.reduce((a, q) => a + q[1], 0) / g.length];
      ctx.strokeStyle = palette.layer.research;
      ctx.fillStyle = palette.layer.research;
      if (groups.length > 1) {
        ctx.globalAlpha = 0.5;
        ctx.lineWidth = 1.2;
        ctx.setLineDash([2, 4]);
        ctx.beginPath();
        groups.map(centre).forEach(([x, y], k) => k ? ctx.lineTo(x, y) : ctx.moveTo(x, y));
        ctx.stroke();
      }
      const on = projectView === p.id;
      for (const g of groups) {
        const hull = convexHull(g), [cx, cy] = centre(hull);
        let box;
        ctx.beginPath();
        if (hull.length < 3) {
          const [a, b] = [hull[0], hull[hull.length - 1]], r = Math.hypot(b[0] - a[0], b[1] - a[1]) / 2 + pad;
          const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2;
          ctx.arc(mx, my, r, 0, 2 * Math.PI);
          box = [mx - r, my - r, mx + r, my + r];
        } else {
          const edge = hull.map(([x, y]) => {
            const d = Math.hypot(x - cx, y - cy) || 1;
            return [x + (x - cx) / d * pad, y + (y - cy) / d * pad];
          });
          edge.forEach(([X, Y], k) => k ? ctx.lineTo(X, Y) : ctx.moveTo(X, Y));
          ctx.closePath();
          box = [Math.min(...edge.map(q => q[0])), Math.min(...edge.map(q => q[1])), Math.max(...edge.map(q => q[0])), Math.max(...edge.map(q => q[1]))];
        }
        hits.push({project: p.id, b: box});  // the area opens the project; places inside it, drawn later, still win
        ctx.globalAlpha = on ? 0.2 : 0.08;
        ctx.fill();
        ctx.globalAlpha = 0.9;
        ctx.lineWidth = on ? 3 : 2;
        ctx.setLineDash([6, 4]);
        ctx.stroke();
      }
      ctx.setLineDash([]);
      const main = groups.reduce((a, g) => g.length > a.length ? g : a), [mx] = centre(main);
      const top = Math.min(...main.map(q => q[1])) - pad - 8, w = measure(p.t, ctx.font);
      const box = [mx - w / 2 - 3, top - 9, mx + w / 2 + 3, top + 6];
      if (free(box)) {
        ctx.globalAlpha = 1;
        ctx.fillText(p.t, mx, top);
        claim(box);
        hits.push({project: p.id, b: box});
      }
    }
    ctx.globalAlpha = 1;
  }
  function convexHull(pts) {  // monotone chain
    const p = [...pts].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    if (p.length < 3) return p;
    const cross = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
    const lower = [], upper = [];
    for (const q of p) { while (lower.length > 1 && cross(lower[lower.length - 2], lower[lower.length - 1], q) <= 0) lower.pop(); lower.push(q); }
    for (const q of p.reverse()) { while (upper.length > 1 && cross(upper[upper.length - 2], upper[upper.length - 1], q) <= 0) upper.pop(); upper.push(q); }
    return lower.slice(0, -1).concat(upper.slice(0, -1));
  }
  function drawBadges(z, inView, claim, free) {
    if (!layers.size || !layerData || !index) return 0;
    const {grid, cell} = rollup(z), pad = 40 / scale();
    const [x0w, y0w] = toWorld(0, 0), [x1w, y1w] = toWorld(W, H);
    const font = `700 10px ${palette.family}`, PH = 16;
    ctx.font = font;
    ctx.letterSpacing = '0px';
    ctx.textAlign = 'center';
    let drawn = 0;
    for (let i = Math.floor((x0w - pad) / cell); i <= Math.floor((x1w + pad) / cell); i++) {
      for (let j = Math.floor((y0w - pad) / cell); j <= Math.floor((y1w + pad) / cell); j++) {
        for (const {e, pills} of grid.get(i + ',' + j) || []) {
          if (!inView(e.x, e.y, pad)) continue;
          drawn++;
          const text = ([layer, n]) => layer === 'progress' ? (n > 1 ? `✓ ${n}` : '✓') : String(n);
          const widths = pills.map(p => Math.max(PH, measure(text(p), font) + 10));
          const total = widths.reduce((a, b) => a + b, 0) + 3 * (pills.length - 1);
          const st = e.kind === 0 ? {r: 0, region: true} : styleOf(e.kind);
          const x0 = st.region ? sx(e.x) - total / 2 : sx(e.x) + st.r + 2;
          // Above the place; below it if a name already stands there.
          const gap = e.kind === 0 ? 16 : st.region ? 11 : 8;
          let y0 = sy(e.y) - gap - PH;
          if (!free([x0, y0, x0 + total, y0 + PH])) y0 = sy(e.y) + gap;
          let x = x0;
          const above = y0 < sy(e.y);
          pills.forEach((p, k) => {
            const w = widths[k];
            ctx.globalAlpha = p[0] === 'news' ? freshness(p[2]) : 1;
            ctx.fillStyle = palette.layer[p[0]];
            ctx.beginPath();
            ctx.roundRect(x, y0, w, PH, PH / 2);
            if (p[0] === 'news') {  // a pin: the badge points at its place
              const cx = x + w / 2, edge = above ? y0 + PH : y0, tip = above ? edge + 5 : edge - 5;
              ctx.moveTo(cx - 4, edge); ctx.lineTo(cx, tip); ctx.lineTo(cx + 4, edge); ctx.closePath();
            }
            ctx.fill();
            ctx.globalAlpha = 1;
            ctx.fillStyle = palette.onRoute;
            ctx.fillText(text(p), x + w / 2, y0 + PH / 2 + 0.5);
            x += w + 3;
          });
          const box = [x0 - 1, y0 - 1, x0 + total + 1, y0 + PH + 1];
          claim(box);
          hits.push({id: e.id, b: box});
        }
      }
    }
    return drawn;
  }
  function setLayers(list, write = true) {
    layers.clear();
    for (const l of list) if (LAYERS.includes(l)) layers.add(l);
    for (const box of layerBoxes) box.checked = layers.has(box.value);
    for (const sec of sections) if (sec.open !== layers.has(sec.dataset.layer)) sec.open = layers.has(sec.dataset.layer);
    if (layers.size) loadLayers();
    if (write) writeHash(true);
    request();
  }
  const layerBoxes = [...document.querySelectorAll('.qmap-progress input')];   // What I have learned, in the Courses panel
  // The site's sections at the top right: opening one shows its layer, alone, and its panel; closing it hides both.
  const sections = [...document.querySelectorAll('.qmap-sec')];  // in the page's top bar, above the map
  for (const sec of sections) sec.addEventListener('toggle', () => {
    const layer = sec.dataset.layer;
    if (sec.open === layers.has(layer)) return;
    const keep = layers.has('progress') ? ['progress'] : [];
    setLayers(sec.open ? [...keep, layer] : [...layers].filter(l => l !== layer));
  });
  for (const box of layerBoxes) box.addEventListener('change', () =>   // turns its own layer on or off, leaving the section's
    setLayers(box.checked ? [...layers, box.value] : [...layers].filter(l => l !== box.value)));
  function setLearned(id, on) {
    if (on) learned.add(id); else learned.delete(id);
    localStorage.setItem('quantum-map-learned', JSON.stringify([...learned].sort()));
    rollups.clear();
    request();
  }

  // Threads (§A6): one deep idea drawn as a river along its course, through every place it shapes. Rivers are drawn
  // for the threads that are on; a place card lists every thread through the place whether or not it is drawn.
  const threadsOn = new Set();
  let threadData = null, threading = null, threadView = null;
  function loadThreads() {
    if (!threading) threading = Promise.all([loadIndex(), fetch(at(`threads.json?v=${meta.version}`)).then(r => r.json())])
      .then(([, list]) => {
        const byId = new Map(list.map(t => [t.id, t])), at = new Map();
        for (const t of list) {
          t.stations = t.stations.filter(([id]) => index.byId.has(id));
          for (const [id, how] of t.stations) { if (!at.has(id)) at.set(id, []); at.get(id).push([t, how]); }
        }
        threadData = {list, byId, at};
        request();
        return threadData;
      });
    return threading;
  }
  // An area's district (§A6): its topics are placed by learning order, so it is drawn on selection only, as the
  // cells of its topics, shaded in the area colour, and a dotted link from each topic to its area.
  function drawDistrict(d) {
    const colour = palette.type[(meta.types || []).indexOf('area')] || palette.muted;
    ctx.fillStyle = ctx.strokeStyle = colour;
    for (const [, poly] of d.c) {
      ctx.beginPath();
      poly.forEach(([x, y], j) => j ? ctx.lineTo(sx(x), sy(y)) : ctx.moveTo(sx(x), sy(y)));
      ctx.closePath();
      ctx.globalAlpha = palette.dark ? 0.2 : 0.14;
      ctx.fill();
      ctx.globalAlpha = 0.45;
      ctx.lineWidth = 1;
      ctx.stroke();
    }
    ctx.globalAlpha = 0.75;
    ctx.lineWidth = 1.5;
    ctx.lineCap = 'round';
    ctx.setLineDash([2, 5]);
    for (const [a, b] of d.e) {
      const p = index.byId.get(a), q = index.byId.get(b);
      if (!p || !q) continue;
      ctx.beginPath();
      ctx.moveTo(sx(p.x), sy(p.y));
      ctx.lineTo(sx(q.x), sy(q.y));
      ctx.stroke();
    }
    ctx.setLineDash([]);
    ctx.lineCap = 'butt';
  }
  function drawThreads() {  // the rivers; returns place id → {e, ts: threads drawn through it}
    const marks = new Map();
    if (highlight) for (const id of highlight.topics) marks.set(id, {e: index.byId.get(id), ts: [MOVE_MARK]});
    if (!threadsOn.size || !threadData) return marks;
    ctx.lineCap = 'round';
    for (const t of threadData.list) {
      if (!threadsOn.has(t.id)) continue;
      ctx.strokeStyle = palette.thread[t.colour];
      ctx.globalAlpha = threadView && threadView !== t.id ? 0.3 : 0.8;
      ctx.lineWidth = threadView === t.id ? 4 : 3;
      ctx.beginPath();
      for (const [a, b] of t.course) {
        const p = index.byId.get(a), q = index.byId.get(b);
        if (p && q) curve(p.x, p.y, q.x, q.y);
      }
      ctx.stroke();
      for (const [id] of t.stations) {
        if (!marks.has(id)) marks.set(id, {e: index.byId.get(id), ts: []});
        marks.get(id).ts.push(t);
      }
    }
    ctx.lineCap = 'butt';
    return marks;
  }
  function setThreads(list, write = true) {
    threadsOn.clear();
    for (const id of list) threadsOn.add(id);
    for (const box of threadBoxes) box.checked = threadsOn.has(box.value);
    if (threadsOn.size) loadThreads().then(d => { for (const id of [...threadsOn]) if (!d.byId.has(id)) threadsOn.delete(id); request(); });
    if (write) writeHash(true);
    request();
  }
  const threadBoxes = [...document.querySelectorAll('.qmap-threads input[name=thread]')];   // in the Courses panel
  for (const box of threadBoxes) box.addEventListener('change', () => setThreads(threadBoxes.filter(b => b.checked).map(b => b.value)));
  function swatch(t) {
    const n = el('span', {className: 'qmap-swatch qmap-thread', ariaHidden: 'true'});
    n.dataset.colour = t.colour;
    return n;
  }
  function threadButton(t) {
    const b = el('button', {type: 'button', className: 'qmap-link qmap-thread-name', onclick: () => openThread(t.id, {fly: true, focus: true})},
      swatch(t), t.name);
    return b;
  }
  function stationItem(head, how) {
    return el('li', {className: 'qmap-station'}, head, el('p', {textContent: how}));
  }
  async function openThread(id, {fly = false, instant = false, focus = false} = {}) {
    const d = await loadThreads(), t = d.byId.get(id);
    if (!t) return false;
    if (dir.open) closeDirections();
    selection = null;
    projectView = null;
    threadView = id;
    if (!threadsOn.has(id)) setThreads([...threadsOn, id], false);
    const title = el('h2', {id: 'qmap-card-title', textContent: t.name, tabindex: '-1'});
    const nodes = [el('button', {type: 'button', className: 'qmap-close', textContent: '×', ariaLabel: 'Close', onclick: () => { closeThread(); canvas.focus(); }}),
      title, el('p', {className: 'kind'}, el('span', {className: 'qmap-thread-name'}, swatch(t), `Thread through ${t.stations.length} places`)),
      el('p', {className: 'summary', textContent: t.idea})];
    const byField = new Map();
    for (const [pid, how] of t.stations) {
      const c = index.byId.get(pid).c;
      if (!byField.has(c)) byField.set(c, []);
      byField.get(c).push([pid, how]);
    }
    for (const [c, list] of [...byField].sort((a, b) => a[0] - b[0]))
      nodes.push(el('h3', {textContent: continents[c].name}), el('ul', {}, ...list.map(([pid, how]) => stationItem(placeButton(pid), how))));
    const meets = t.stations.map(([pid]) => [pid, d.at.get(pid).map(([o]) => o).filter(o => o !== t)]).filter(([, os]) => os.length);
    if (meets.length) nodes.push(el('h3', {textContent: 'Where it meets other threads'}),
      el('ul', {}, ...meets.map(([pid, os]) => el('li', {}, placeButton(pid), ' · ', ...os.flatMap((o, i) => i ? [', ', threadButton(o)] : [threadButton(o)])))));
    if (t.gaps.length) nodes.push(el('h3', {textContent: 'Not yet on the map'}),
      el('ul', {}, ...t.gaps.map(([name, why]) => stationItem(el('strong', {textContent: name}), why))));
    card.replaceChildren(...nodes);
    card.hidden = false;
    if (focus) title.focus({preventScroll: true});
    if (fly) {
      const pts = t.stations.map(([pid]) => index.byId.get(pid));
      go(framing([Math.min(...pts.map(p => p.x)), Math.min(...pts.map(p => p.y)), Math.max(...pts.map(p => p.x)), Math.max(...pts.map(p => p.y))], 6), instant);
    }
    writeHash(true);
    request();
    return true;
  }
  // A research project's card: what it asks, what it is, where it is published, and the places it works on.
  let projectView = null;
  async function openProject(id, {fly = false, instant = false, focus = true} = {}) {
    await loadLayers();
    const p = (layerData.projects || []).find(x => x.id === id);
    if (!p) return false;
    if (dir.open) closeDirections();
    selection = null;
    threadView = null;
    projectView = id;
    if (!layers.has('research')) setLayers([...(layers.has('progress') ? ['progress'] : []), 'research'], false);
    const title = el('h2', {id: 'qmap-card-title', textContent: p.t, tabindex: '-1'});
    const nodes = [el('button', {type: 'button', className: 'qmap-close', textContent: '×', ariaLabel: 'Close', onclick: () => { closeProject(); canvas.focus(); }}),
      title, el('p', {className: 'kind', textContent: 'Research project'})];
    if (p.q) nodes.push(el('p', {className: 'summary', textContent: p.q}));
    if (p.d) nodes.push(el('p', {textContent: p.d}));
    nodes.push(el('p', {className: 'qmap-more'}, el('a', {href: p.h, textContent: 'Open the project'}), ' · ', el('a', {href: p.g, textContent: 'Repository'})));
    const byField = new Map();
    for (const pid of p.s) {
      const e = index.byId.get(pid);
      if (!e) continue;
      if (!byField.has(e.c)) byField.set(e.c, []);
      byField.get(e.c).push(pid);
    }
    nodes.push(el('h3', {textContent: 'Places it works on'}));
    for (const [c, ids] of [...byField].sort((a, b) => a[0] - b[0]))
      nodes.push(el('p', {className: 'qmap-field-head', textContent: continents[c].name}), el('ul', {}, ...ids.map(pid => el('li', {}, placeButton(pid)))));
    card.replaceChildren(...nodes);
    card.hidden = false;
    if (focus) title.focus({preventScroll: true});
    if (fly) {
      const pts = p.s.map(pid => index.byId.get(pid)).filter(Boolean);
      go(framing([Math.min(...pts.map(q => q.x)), Math.min(...pts.map(q => q.y)), Math.max(...pts.map(q => q.x)), Math.max(...pts.map(q => q.y))], 6), instant);
    }
    writeHash(true);
    request();
    return true;
  }
  function closeProject() {
    if (!projectView) return;
    projectView = null;
    if (!selection && !threadView) { card.hidden = true; card.replaceChildren(); }
    writeHash(true);
    request();
  }
  function closeThread() {
    if (!threadView) return;
    threadView = null;
    if (!selection) { card.hidden = true; card.replaceChildren(); }
    writeHash(true);
    request();
  }

  // Strategies and proof moves (§A4) belong to the place card, not to a menu. Choosing one in a card keeps the card
  // open and highlights every topic it connects: they are ringed and labelled on the map until it is chosen again,
  // cleared from the chip above the zoom buttons, or Escape is pressed.
  const MOVE_MARK = {};
  let moveData = null, moving = null, strategyData = null, strategizing = null, highlight = null;
  function loadMoves() {
    if (!moving) moving = Promise.all([loadIndex(), fetch(at(`moves.json?v=${meta.version}`)).then(r => r.json())])
      .then(([, list]) => (moveData = {list, byId: new Map(list.map(a => [a.id, a]))}));
    return moving;
  }
  let districting = null;
  function loadDistricts() {
    if (!districting) districting = fetch(at(`districts.json?v=${meta.version}`)).then(r => r.json());
    return districting;
  }
  function loadStrategies() {
    if (!strategizing) strategizing = Promise.all([loadIndex(), fetch(at(`strategies.json?v=${meta.version}`)).then(r => r.json())])
      .then(([, list]) => (strategyData = {list, byId: new Map(list.map(x => [x.id, x]))}));
    return strategizing;
  }
  const TOPIC_UP = new Set(['topic', 'subfield', 'continent']);
  function topicOf(id) {  // a theorem stands on the map through the topic it sits in
    let e = index.byId.get(id);
    while (e && !TOPIC_UP.has(meta.kinds[e.kind])) e = index.byId.get(e.parent);
    return e && e.id;
  }
  async function highlightTopics(kind, id) {
    const d = kind === 'strategy' ? await loadStrategies() : await loadMoves(), x = d.byId.get(id);
    if (!x) return null;
    const ids = kind === 'strategy' ? x.instances.map(([p]) => p) : x.uses.map(([p]) => p);
    return {kind, id, name: x.name, topics: [...new Set(ids.map(topicOf).filter(t => t && index.byId.has(t)))]};
  }
  const chip = el('button', {type: 'button', className: 'qmap-highlight', hidden: true, onclick: () => setHighlight(null)});
  host.querySelector('.qmap-controls').prepend(chip);
  async function setHighlight(kind, id, {fly = false, instant = false, write = true} = {}) {
    highlight = kind ? await highlightTopics(kind, id) : null;
    chip.hidden = !highlight;
    if (highlight) {
      chip.textContent = `${highlight.name} ×`;
      chip.setAttribute('aria-label', `Stop highlighting the topics of ${highlight.name}`);
    }
    for (const b of card.querySelectorAll('[data-highlight]'))
      b.setAttribute('aria-pressed', String(!!highlight && b.dataset.highlight === `${highlight.kind}:${highlight.id}`));
    if (highlight && fly) {
      const pts = highlight.topics.map(t => index.byId.get(t)).concat(selection ? [selection.e] : []);
      go(framing([Math.min(...pts.map(q => q.x)), Math.min(...pts.map(q => q.y)), Math.max(...pts.map(q => q.x)), Math.max(...pts.map(q => q.y))], 6), instant);
    }
    if (write) writeHash(true);
    request();
  }
  function highlightButton(kind, id, name) {
    const on = () => !!highlight && highlight.kind === kind && highlight.id === id;
    const b = el('button', {type: 'button', className: 'qmap-link', textContent: name, ariaPressed: String(on()),
      title: 'Highlight every topic proved this way', onclick: () => setHighlight(on() ? null : kind, id, {fly: !on()})});
    b.dataset.highlight = `${kind}:${id}`;
    return b;
  }
  function stepList(steps, says) {
    return el('dl', {className: 'qmap-steps'}, ...steps.flatMap((step, i) => [el('dt', {textContent: step}), el('dd', {textContent: says[i]})]));
  }
  function typeset(nodes) {
    const list = nodes.filter(n => /\\\(|\\\[/.test(n.textContent));
    if (list.length) loadMathJax().then(() => MathJax.typesetPromise(list)).catch(() => {});
  }

  // The route: its roads in the route colour (dashed where they leave something you already know), each with an
  // arrowhead where it reaches the step that needs it, and one midway on a long road, so the direction of reading
  // shows without the numbers; and a map of place id → {e, n, r} for the numbered step markers (n = 0 marks a known
  // place the route starts from).
  function drawRoute() {
    const marks = new Map();
    if (!dir.open || !dir.steps.length || !index) return marks;
    const last = dir.steps[dir.steps.length - 1];
    ctx.strokeStyle = ctx.fillStyle = palette.route;
    ctx.lineCap = 'round';
    const head = (x, y, ux, uy, size) => {   // a filled arrowhead with its tip at (x, y), pointing along (ux, uy)
      ctx.beginPath();
      ctx.moveTo(x, y);
      ctx.lineTo(x - ux * size - uy * size * 0.55, y - uy * size + ux * size * 0.55);
      ctx.lineTo(x - ux * size + uy * size * 0.55, y - uy * size - ux * size * 0.55);
      ctx.closePath();
      ctx.fill();
    };
    for (const [a, b, known] of dir.edges) {
      const p = index.byId.get(a), q = index.byId.get(b);
      ctx.beginPath();
      curve(p.x, p.y, q.x, q.y);
      ctx.globalAlpha = known ? 0.55 : 0.75;
      ctx.lineWidth = known ? 2 : 3.5;
      ctx.setLineDash(known ? [5, 5] : []);
      ctx.stroke();
      // Screen points of the curve; its tangent at t is 2(1−t)(C−P0) + 2t(P2−C).
      const [cx, cy] = control(p.x, p.y, q.x, q.y);
      const x0 = sx(p.x), y0 = sy(p.y), x1 = sx(cx), y1 = sy(cy), x2 = sx(q.x), y2 = sy(q.y);
      const at = t => [(1 - t) ** 2 * x0 + 2 * t * (1 - t) * x1 + t * t * x2, (1 - t) ** 2 * y0 + 2 * t * (1 - t) * y1 + t * t * y2];
      const dirAt = t => {
        const dx = 2 * (1 - t) * (x1 - x0) + 2 * t * (x2 - x1), dy = 2 * (1 - t) * (y1 - y0) + 2 * t * (y2 - y1), d = Math.hypot(dx, dy) || 1;
        return [dx / d, dy / d];
      };
      const length = Math.hypot(x2 - x0, y2 - y0), r = b === last ? 11 : 9, size = known ? 8 : 10;
      if (length < r + size + 14) continue;      // too short on screen to carry an arrow
      ctx.setLineDash([]);
      ctx.globalAlpha = known ? 0.7 : 0.95;
      let t = 1;                                 // step back along the curve until clear of the target's marker
      while (t > 0.5 && Math.hypot(at(t)[0] - x2, at(t)[1] - y2) < r + 3) t -= 0.01;
      head(...at(t), ...dirAt(t), size);
      if (length > 220) head(...at(0.55), ...dirAt(0.55), size);
    }
    ctx.setLineDash([]);
    ctx.globalAlpha = 1;
    ctx.lineCap = 'butt';
    for (const id of dir.from) marks.set(id, {e: index.byId.get(id), n: 0, r: 6});
    dir.steps.forEach((id, i) => marks.set(id, {e: index.byId.get(id), n: i + 1, r: i === dir.steps.length - 1 ? 11 : 9}));
    return marks;
  }

  // Frame loop: draw only when something changed.
  let pending = false, drawTimes = [], viewKey = '';
  function request() { if (!pending && palette) { pending = true; requestAnimationFrame(frame); } }
  function frame(now) {
    pending = false;
    step(now);
    const t0 = performance.now();
    draw();
    drawTimes.push(performance.now() - t0);
    if (drawTimes.length > 600) drawTimes.shift();
    if (anim || momentum) request();
    const key = `${Math.round(view.x)},${Math.round(view.y)},${view.z.toFixed(2)}`;
    if (key !== viewKey) { viewKey = key; writeHash(false); }
    if (!anim && !momentum && !inflight && !queue.length) { const w = waiters; waiters = []; w.forEach(f => f()); }
  }

  // Selection, the place card, search, directions and the address bar.
  const card = document.getElementById('qmap-card');
  const dirBox = document.getElementById('qmap-dir');
  let hits = [], selection = null, index = null, indexing = null, routing = null;
  const cards = new Map();
  const dir = {open: false, from: [], to: null, steps: [], edges: [], effort: 0, done: new Set()};
  const norm = t => t.normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[’']/g, '').toLowerCase();
  const kindName = k => KIND[k][0].toUpperCase() + KIND[k].slice(1);
  function loadIndex() {
    // The registry of every place, one file per field (each with its own hash, so unchanged fields stay cached).
    if (!indexing) indexing = Promise.all(Object.entries(meta.search || {}).map(([c, v]) =>
      fetch(at(`search/${c}.json?v=${v}`)).then(r => r.json()))).then(parts => {
      const byId = new Map(), former = new Map();
      const rows = parts.flat().sort((a, b) => a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0);   // one order, as before the split
      for (const r of rows) {
        const e = {id: r[0], name: r[1], aliases: r[2], kind: r[3], c: r[4], minzoom: r[5], x: r[6], y: r[7], parent: r[8], t: r[10] ?? -1};
        e.keys = [e.name, ...e.aliases].map(norm);
        byId.set(e.id, e);
        for (const f of r[9]) former.set(f, e.id);
      }
      index = {byId, former, list: [...byId.values()]};
      return index;
    });
    return indexing;
  }
  const resolve = id => index && (index.byId.has(id) ? id : index.former.get(id));
  function loadRoutes() {
    if (!routing) routing = fetch(at(`routes.json?v=${meta.version}`)).then(r => r.json());
    return routing;
  }
  function loadCards(c) {
    const id = continents[c].id;
    if (!cards.has(id)) cards.set(id, fetch(at(`cards/${id}.json?v=${meta.version}`)).then(r => r.json()));
    return cards.get(id);
  }
  let kidsOf = null;
  function inside(id) {  // every place under id
    if (!kidsOf) {
      kidsOf = new Map();
      for (const e of index.list) if (e.parent) { if (!kidsOf.has(e.parent)) kidsOf.set(e.parent, []); kidsOf.get(e.parent).push(e.id); }
    }
    const out = [], stack = [...(kidsOf.get(id) || [])];
    while (stack.length) { const x = stack.pop(); out.push(x); stack.push(...(kidsOf.get(x) || [])); }
    return out;
  }
  async function cardData(e) {
    // The place's own card, with the site pages and papers of everything inside it added (each marked with where).
    const [all, threads] = await Promise.all([loadCards(e.c), loadThreads()]), own = all[e.id] || {};
    const merge = key => {
      const seen = new Set(), list = [];
      for (const id of [e.id, ...inside(e.id)]) for (const item of (all[id] || {})[key] || [])
        if (!seen.has(item.href)) { seen.add(item.href); list.push(id === e.id ? item : {...item, at: id}); }
      return list;
    };
    const pap = merge('pap').sort((a, b) => (b.d || '').localeCompare(a.d || ''));
    return {...own, res: merge('res'), pap, th: threads.at.get(e.id) || []};
  }
  function chain(e) {
    const out = [];
    for (let p = index.byId.get(e.parent); p; p = index.byId.get(p.parent)) out.unshift(p);
    return out;
  }
  function hitAt(x, y) {
    for (let i = hits.length - 1; i >= 0; i--) {
      const b = hits[i].b;
      if (x >= b[0] - 2 && x <= b[2] + 2 && y >= b[1] - 2 && y <= b[3] + 2) return hits[i];
    }
    return null;
  }
  function covered() {  // map hidden by the open panel: [left, bottom] px (a side panel when wide, a bottom sheet on phones)
    const open = !card.hidden ? card : !dirBox.hidden ? dirBox : null;
    if (!open) return [0, 0];
    const p = open.getBoundingClientRect(), c = canvas.getBoundingClientRect();
    return W < 720 ? [0, Math.max(0, c.bottom - p.top)] : [p.right - c.left, 0];
  }
  function sectionCover() {  // on a wide screen, the map hidden on the right by an open section panel, in px
    const open = W >= 720 && document.querySelector('details.qmap-sec[open] .qmap-secpanel');
    if (!open) return 0;
    return Math.max(0, canvas.getBoundingClientRect().right - open.getBoundingClientRect().left);
  }
  function framing(box, most) {  // the view that shows a world box [x0, y0, x1, y1] in the uncovered part of the map
    const [left, bottom] = covered(), right = sectionCover();
    const z = clamp(Math.log2(Math.min((W - left - right) / ((box[2] - box[0]) * 1.15 || 1), (H - bottom) / ((box[3] - box[1]) * 1.15 || 1)) * 256),
      minZoom, Math.min(most, MAX_ZOOM));
    const s = 2 ** z / 256;
    return {x: (box[0] + box[2]) / 2 - (left - right) / 2 / s, y: (box[1] + box[3]) / 2 + bottom / 2 / s, z};
  }
  function targetFor(e) {
    if (e.kind === 0) return framing(continents[e.c].box, MAX_ZOOM);
    const z = clamp(Math.max(e.minzoom + 1, view.z), minZoom, MAX_ZOOM), [left, bottom] = covered(), s = 2 ** z / 256;
    return {x: e.x - left / 2 / s, y: e.y + bottom / 2 / s, z};
  }
  function go(t, instant) {
    if (instant || reduced.matches) { stopMotion(); Object.assign(view, t); settle(); request(); } else animateTo(t);
  }
  async function select(id, {fly = false, instant = false, focus = false} = {}) {
    const ix = await loadIndex();
    id = resolve(id);
    const e = id && ix.byId.get(id);
    if (!e) return false;
    selection = {id, e, shape: null, district: null};
    threadView = null;
    projectView = null;
    if (!dir.open) renderCard(e, null, focus);
    else markStep();
    if (fly) go(targetFor(e), instant);
    writeHash(true);
    request();
    const data = await cardData(e);
    if (!selection || selection.id !== id) return true;
    selection.shape = data.t || null;
    if (data.dist) loadDistricts().then(all => {
      if (selection && selection.id === id) { selection.district = all[data.dist] || null; request(); }
    });
    if (!dir.open) renderCard(e, data, false);
    request();
    return true;
  }
  function deselect() {
    if (!selection) return;
    selection = null;
    card.hidden = true;
    card.replaceChildren();
    markStep();
    writeHash(true);
    request();
  }
  function el(tag, props = {}, ...kids) {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(props)) k.startsWith('aria') || k === 'role' || k === 'tabindex' ? n.setAttribute(k.replace(/^aria(?=[A-Z])/, 'aria-').toLowerCase(), v) : n[k] = v;
    n.append(...kids);
    return n;
  }
  function placeButton(id) {
    const p = index.byId.get(id);
    return p ? el('button', {type: 'button', className: 'qmap-link', textContent: p.name, onclick: () => select(id, {fly: true, focus: true})})
      : document.createTextNode(id);
  }
  function section(title, ids, collapsed = false) {
    if (!ids || !ids.length) return [];
    const ul = el('ul', {}, ...ids.map(id => el('li', {}, placeButton(id))));
    return collapsed ? [el('details', {}, el('summary', {textContent: `${title} (${ids.length})`}), ul)] : [el('h3', {textContent: title}), ul];
  }
  let mathjax = null;
  function loadMathJax() {
    const add = src => new Promise((ok, fail) => document.head.append(el('script', {src, onload: ok, onerror: fail})));
    const base = at('../assets/');  // from the map's folder, also on the landing page at the site root
    if (!mathjax) mathjax = add(base + 'mathjax-config.js').then(() => add(base + 'vendor/mathjax/tex-svg.js'))
      .then(() => MathJax.startup.promise);
    return mathjax;
  }
  // The neighbourhood of a place, drawn: what it needs on the left, what it leads to on the right, related places
  // below, each in its field's colour and each a way to that place. Lists longer than the drawing holds stay in the
  // card as text, collapsed.
  const HOOD = {each: 5, related: 3, row: 26};
  function neighbourhood(e, data) {
    const pick = ids => (ids || []).map(id => index.byId.get(id)).filter(Boolean);
    const pre = pick(data.pre), lead = pick(data.lead), rel = pick(data.rel);
    if (!pre.length && !lead.length && !rel.length) return null;
    const NS = 'http://www.w3.org/2000/svg';
    const svg = (tag, attrs = {}, ...kids) => {
      const n = document.createElementNS(NS, tag);
      for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
      n.append(...kids);
      return n;
    };
    const short = (name, most) => name.length > most ? name.slice(0, most - 1).trimEnd() + '…' : name;
    const colour = p => `var(${continents[p.c].colour})`;
    const W = 320, top = 26, left = pre.slice(0, HOOD.each), right = lead.slice(0, HOOD.each);
    const rows = Math.max(left.length, right.length, 1), mid = top + (rows - 1) * HOOD.row / 2;
    const below = rel.slice(0, HOOD.related), H = top + rows * HOOD.row + (below.length ? 46 : 0);
    const out = svg('svg', {viewBox: `0 0 ${W} ${H}`, class: 'qmap-hood', role: 'group', 'aria-label': `Around ${e.name}`});
    const node = (p, x, y, anchor, most, role) => {
      const g = svg('g', {class: 'qmap-hood-node', tabindex: '0', role: 'link', 'aria-label': `${role}: ${p.name}`},
        svg('title', {}, p.name), svg('circle', {cx: anchor === 'end' ? x + 8 : anchor === 'start' ? x - 8 : x, cy: y - (anchor === 'middle' ? 12 : 4), r: 4, style: `fill:${colour(p)}`}),
        svg('text', {x, y, 'text-anchor': anchor}, short(p.name, most)));
      const go = () => select(p.id, {fly: true, focus: true});
      g.addEventListener('click', go);
      g.addEventListener('keydown', ev => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); go(); } });
      return g;
    };
    const cx = W / 2;
    if (left.length) out.append(svg('text', {x: 0, y: 12, class: 'qmap-hood-head'}, 'Needs'));
    if (right.length) out.append(svg('text', {x: W, y: 12, class: 'qmap-hood-head', 'text-anchor': 'end'}, 'Leads to'));
    left.forEach((p, i) => {
      const y = top + i * HOOD.row + (rows - left.length) * HOOD.row / 2;
      out.append(svg('path', {class: 'qmap-hood-edge', d: `M128 ${y - 4}C${cx - 18} ${y - 4} ${cx - 34} ${mid} ${cx - 14} ${mid}`, 'marker-end': 'url(#qmap-hood-arrow)'}),
        node(p, 116, y, 'end', 19, 'Needs'));
    });
    right.forEach((p, i) => {
      const y = top + i * HOOD.row + (rows - right.length) * HOOD.row / 2;
      out.append(svg('path', {class: 'qmap-hood-edge', d: `M${cx + 14} ${mid}C${cx + 34} ${mid} ${cx + 18} ${y - 4} ${W - 128} ${y - 4}`, 'marker-end': 'url(#qmap-hood-arrow)'}),
        node(p, W - 116, y, 'start', 19, 'Leads to'));
    });
    below.forEach((p, i) => {
      const x = W * (i + 0.5) / below.length, y = H - 6;
      out.append(svg('path', {class: 'qmap-hood-edge is-related', d: `M${cx} ${mid + 10}L${x} ${y - 24}`}), node(p, x, y, 'middle', 18, 'Related'));
    });
    out.prepend(svg('defs', {}, svg('marker', {id: 'qmap-hood-arrow', viewBox: '0 0 10 10', refX: 9, refY: 5, markerWidth: 6, markerHeight: 6, orient: 'auto'},
      svg('path', {d: 'M0 1L9 5L0 9', class: 'qmap-hood-tip'}))));
    out.append(svg('circle', {cx, cy: mid, r: 9, class: 'qmap-hood-here', style: `fill:${colour(e)}`}));
    return out;
  }
  function renderCard(e, data, focus) {
    const crumbs = chain(e);
    const title = el('h2', {id: 'qmap-card-title', textContent: e.name, tabindex: '-1'});
    const nodes = [el('button', {type: 'button', className: 'qmap-close', textContent: '×', ariaLabel: 'Close', onclick: () => { deselect(); canvas.focus(); }})];
    if (crumbs.length) {
      const nav = el('nav', {className: 'qmap-crumbs', ariaLabel: 'Where this is'});
      crumbs.forEach((p, i) => { if (i) nav.append(el('span', {textContent: '›', ariaHidden: 'true'})); nav.append(placeButton(p.id)); });
      nodes.push(nav);
    }
    const also = e.aliases.length ? ` · also called ${e.aliases.join(', ')}` : '';
    const typed = e.t >= 0 ? ` · ${TYPE_NAME[meta.types[e.t]].toLowerCase()}` : '';
    const standing = data && data.sd ? ` · ${data.sd}` : '';   // how settled a result is (§A4 Theorems)
    nodes.push(title, el('p', {className: 'kind', textContent: (e.kind ? kindName(e.kind) : 'Field') + standing + typed + also}));
    const hood = data && neighbourhood(e, data);
    if (hood) nodes.push(hood);
    if (e.kind) {
      const mark = el('button', {type: 'button', className: 'qmap-learned', ariaPressed: String(learned.has(e.id)),
        textContent: learned.has(e.id) ? 'Learned ✓' : 'Mark as learned'});
      mark.onclick = () => {
        setLearned(e.id, !learned.has(e.id));
        mark.setAttribute('aria-pressed', String(learned.has(e.id)));
        mark.textContent = learned.has(e.id) ? 'Learned ✓' : 'Mark as learned';
      };
      nodes.push(el('div', {className: 'qmap-actions'},
        el('button', {type: 'button', textContent: 'Directions to here', onclick: () => openDirections([], e.id, {fit: true, focus: 'steps'})}),
        el('button', {type: 'button', textContent: 'Directions from here', onclick: () => openDirections([e.id], null, {focus: 'to'})}), mark));
    }
    const summary = el('p', {className: 'summary'});
    if (!data) summary.textContent = 'Loading…';
    else if (data.s) summary.textContent = data.s;
    else { summary.textContent = 'Not yet described.'; summary.classList.add('missing'); }
    nodes.push(summary);
    if (data && data.as) nodes.push(el('p', {className: 'qmap-assumes', textContent: `Assumes ${data.as}.`}));
    if (data && data.th.length) nodes.push(el('h3', {textContent: 'Threads through here'}),
      el('ul', {}, ...data.th.map(([t, how]) => stationItem(threadButton(t), how))));
    let proved = null;  // the proof moves that decide a result here, and the other places they decide results in
    if (data && data.arg && data.arg.length) {
      proved = el('div', {className: 'qmap-proved'}, el('h3', {textContent: 'Proved the same way'}),
        el('ul', {}, ...data.arg.map(([id, name, , step, others, papers = []]) => el('li', {className: 'qmap-station'},
          el('strong', {}, highlightButton('move', id, name)), el('p', {textContent: step}),
          el('p', {className: 'meta'}, 'Also in ', ...others.flatMap(([o], i) => i ? [', ', placeButton(o)] : [placeButton(o)])),
          ...(papers.length ? [el('p', {className: 'meta'}, 'In papers: ', ...papers.flatMap(([id, title], i) => {
            const link = el('a', {href: at(`../news/papers/${id}/index.html`), textContent: title});
            return i ? ['; ', link] : [link];
          }))] : [])))));
      nodes.push(proved);
    }
    let strategies = null;  // the strategies its theorems are proved by; choosing one highlights every topic they reach
    if (data && data.str && data.str.length) {
      const how = (x, thm, says) => {
        const own = thm === e.id;
        return el('details', {}, el('summary', {textContent: own ? 'How it is proved this way' : `How ${index.byId.get(thm).name} is proved this way`}),
          ...(x ? [stepList(x.steps, says)] : []), ...(own ? [] : [el('p', {className: 'meta'}, placeButton(thm))]));
      };
      strategies = el('div', {className: 'qmap-proved'}, el('h3', {textContent: 'Proof strategies'}),
        el('ul', {}, ...data.str.map(([id, name, here]) => {
          const x = strategyData && strategyData.byId.get(id);
          return el('li', {className: 'qmap-station'}, el('strong', {}, highlightButton('strategy', id, name)),
            ...(x ? [el('p', {textContent: x.question})] : []), ...here.map(([thm, ...says]) => how(x, thm, says)));
        })));
      nodes.push(strategies);
      if (!strategyData) loadStrategies().then(() => { if (selection && selection.e === e) renderCard(e, data, false); });
    }
    if (data && data.pg) nodes.push(el('p', {className: 'qmap-more'}, el('a', {href: at(data.pg), textContent: `Read the full page on ${e.name}`})));
    if (data) {
      const kids = data.kids || [];
      const over = (ids, most) => (ids || []).length > most;  // the drawing shows the first few; the full list stays as text
      nodes.push(...(over(data.pre, HOOD.each) ? section('Prerequisites', data.pre, true) : []),
        ...(over(data.lead, HOOD.each) ? section('Leads to', data.lead, true) : []),
        ...(over(data.rel, HOOD.related) ? section('Related', data.rel, true) : []),
        ...section('Also in', data.also), ...section('Inside', kids, true),
        ...section('Part of the area', data.ar ? [data.ar] : []), ...section('Topics in this area', data.mem, true));
      if (data.dist) {
        const name = index.byId.get(data.dist).name;
        nodes.push(el('p', {className: 'qmap-more'}, el('button', {type: 'button', className: 'qmap-link',
          textContent: `Show all of ${name} on the map`, onclick: async () => {
            const pts = (await loadDistricts())[data.dist].c.map(([id]) => index.byId.get(id)).filter(Boolean);
            const box = [Math.min(...pts.map(q => q.x)), Math.min(...pts.map(q => q.y)), Math.max(...pts.map(q => q.x)), Math.max(...pts.map(q => q.y))];
            const pad = Math.max(box[2] - box[0], box[3] - box[1], 2000) * 0.12;   // room for the labels at the edges
            go(framing([box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad], 6));
          }})));
      }
      const KIND = {course: 'Course', chapter: 'Chapter', tool: 'Tool', game: 'Game', paper: 'Paper', news: 'News', project: 'Project', section: ''};
      const item = r => el('li', {className: 'qmap-item'}, el('a', {href: at(r.href), textContent: r.label}),
        el('span', {className: 'meta'}, [r.d, KIND[r.k]].filter(Boolean).join(' · ') + (r.at ? ' · in ' : ''), ...(r.at ? [placeButton(r.at)] : [])));
      const list = (title, items, first = 5) => !items || !items.length ? [] : [el('h3', {textContent: title}),
        el('ul', {}, ...items.slice(0, first).map(item)),
        ...(items.length > first ? [el('details', {}, el('summary', {textContent: `${items.length - first} more`}), el('ul', {}, ...items.slice(first).map(item)))] : [])];
      const taught = [];  // with a course chosen: its sections that teach this place or anything inside it
      const chosen = layers.has('courses') && course && layerData && (layerData.courses || []).find(x => x.id === course);
      if (chosen) {
        const here = new Set([e.id, ...inside(e.id)]);
        for (const [label, href, ids] of chosen.ch) if (ids.some(id => here.has(id))) taught.push({href, label, k: 'section'});
      }
      const pages = [...list(chosen ? `In ${chosen.t}` : '', taught, 8), ...list('On this site', data.res),
        ...list('Research projects', data.prj), ...list('Papers and news', data.pap)];  // paper titles may hold TeX
      nodes.push(...pages);
      if (data.src) nodes.push(el('details', {}, el('summary', {textContent: 'Sources'}), el('ul', {}, ...data.src.map(t => el('li', {textContent: t})))));
      typeset([summary, proved, strategies, ...pages].filter(Boolean));
    }
    card.replaceChildren(...nodes);
    card.hidden = false;
    if (focus) title.focus({preventScroll: true});
  }

  // Search: one matcher, used by the search box and both directions fields (ARIA combobox pattern).
  function find(q, skip = new Set()) {
    q = norm(q.trim());
    if (!q || !index) return [];
    const scored = [];
    for (const e of index.list) {
      if (skip.has(e.id)) continue;
      let best = 9;
      for (const k of e.keys) {
        const rank = k === q ? 0 : k.startsWith(q) ? 1 : k.split(/[\s\-–/]+/).some(w => w.startsWith(q)) ? 2 : k.includes(q) ? 3 : 9;
        best = Math.min(best, rank);
      }
      if (best < 9) scored.push([best, e.minzoom, e.name.length, e]);
    }
    return scored.sort((a, b) => a[0] - b[0] || a[1] - b[1] || a[2] - b[2]).slice(0, 8).map(r => r[3]);
  }
  function combobox(input, results, choose, {skip = () => new Set(), keep = false} = {}) {
    let found = [], active = -1;
    const prefix = results.id;
    const open = on => { results.hidden = !on; input.setAttribute('aria-expanded', String(on)); };
    function show() {
      found = find(input.value, skip());
      active = found.length ? 0 : -1;
      results.replaceChildren(...found.map((e, i) => {
        const li = el('li', {id: `${prefix}-${i}`, role: 'option'}, el('span', {className: 'name', textContent: e.name}),
          el('span', {className: 'where', textContent: chain(e).map(p => p.name).join(' › ') || 'Field'}));
        li.addEventListener('mousedown', ev => { ev.preventDefault(); pick(i); });
        return li;
      }));
      if (!found.length && input.value.trim()) results.append(el('li', {className: 'empty', textContent: 'No place by that name yet.'}));
      open(!!input.value.trim());
      mark();
    }
    function mark() {
      [...results.children].forEach((li, i) => li.setAttribute('aria-selected', String(i === active)));
      if (active >= 0) { input.setAttribute('aria-activedescendant', `${prefix}-${active}`); results.children[active].scrollIntoView({block: 'nearest'}); }
      else input.removeAttribute('aria-activedescendant');
    }
    function pick(i) {
      const e = found[i];
      if (!e) return;
      input.value = keep ? e.name : '';
      open(false);
      choose(e);
    }
    input.addEventListener('focus', loadIndex);
    input.addEventListener('input', () => loadIndex().then(show));
    input.addEventListener('blur', () => open(false));
    input.addEventListener('keydown', ev => {
      if (ev.key === 'ArrowDown' && found.length) { active = (active + 1) % found.length; mark(); }
      else if (ev.key === 'ArrowUp' && found.length) { active = (active - 1 + found.length) % found.length; mark(); }
      else if (ev.key === 'Enter') loadIndex().then(() => { if (!found.length) show(); pick(Math.max(0, active)); });
      else if (ev.key === 'Escape' && !results.hidden) open(false);
      else if (ev.key === 'Escape' && input.value) input.value = '';
      else return;
      ev.preventDefault();
      ev.stopPropagation();
    });
  }
  const input = document.getElementById('qmap-q');
  combobox(input, document.getElementById('qmap-results'), e => select(e.id, {fly: true}), {keep: true});
  document.addEventListener('keydown', ev => {
    if (ev.key === '/' && !/^(INPUT|TEXTAREA|SELECT)$/.test(ev.target.tagName)) { ev.preventDefault(); input.focus(); input.select(); }
    else if (ev.key === 'Escape' && card.contains(ev.target)) { deselect(); closeThread(); setHighlight(null); canvas.focus(); }
    else if (ev.key === 'Escape' && dirBox.contains(ev.target)) { closeDirections(); canvas.focus(); }
  });

  // Directions (§A6): everything the destination needs, minus everything already known, prerequisites first.
  const dirTo = document.getElementById('qmap-dir-to'), dirAdd = document.getElementById('qmap-dir-add');
  const dirFrom = document.getElementById('qmap-dir-from'), dirSummary = document.getElementById('qmap-dir-summary');
  const dirSteps = document.getElementById('qmap-dir-steps');
  combobox(dirTo, document.getElementById('qmap-dir-to-results'), e => { dir.to = e.id; dirTo.value = e.name; update({fit: true}); }, {keep: true});
  combobox(dirAdd, document.getElementById('qmap-dir-add-results'), e => { dir.from.push(e.id); update({fit: !!dir.to}); },
    {skip: () => new Set([...dir.from, dir.to])});
  dirBox.querySelector('.qmap-close').addEventListener('click', () => { closeDirections(); canvas.focus(); });
  function route(routes, from, to) {
    const pre = id => routes.pre[id] || [];
    const byName = (a, b) => index.byId.get(a).name.localeCompare(index.byId.get(b).name);
    const done = new Set(), stack = [...from];
    while (stack.length) { const x = stack.pop(); if (!done.has(x)) { done.add(x); stack.push(...pre(x)); } }
    const steps = [], seen = new Set();
    const visit = id => {  // depth-first, prerequisites in name order: each step comes after everything it needs
      if (seen.has(id) || done.has(id)) return;
      seen.add(id);
      [...pre(id)].sort(byName).forEach(visit);
      steps.push(id);
    };
    if (to) visit(to);
    const edges = [];
    for (const s of steps) for (const p of pre(s)) if (seen.has(p) || done.has(p)) edges.push([p, s, !seen.has(p)]);
    const effort = steps.reduce((t, id) => t + (routes.effort[id] || 1), 0);
    return {steps, edges, done, effort};
  }
  async function update({fit = false, focus = null, instant = false} = {}) {
    const [, routes] = await Promise.all([loadIndex(), loadRoutes()]);
    dir.from = dir.from.map(resolve).filter(Boolean);
    dir.to = resolve(dir.to) || null;
    Object.assign(dir, route(routes, dir.from, dir.to));
    dirTo.value = dir.to ? index.byId.get(dir.to).name : '';
    dirFrom.replaceChildren(...dir.from.map(id => el('li', {}, el('span', {textContent: index.byId.get(id).name}),
      el('button', {type: 'button', className: 'qmap-remove', textContent: '×', ariaLabel: `Remove ${index.byId.get(id).name}`,
        onclick: () => { dir.from = dir.from.filter(x => x !== id); update(); dirAdd.focus(); }}))));
    const extra = [...learned].filter(id => !dir.from.includes(id) && id !== dir.to && index.byId.has(id)).length;
    dirLearned.hidden = !extra;
    dirLearned.textContent = `Add what you have marked learned (${extra})`;
    const to = dir.to && index.byId.get(dir.to);
    const start = dir.from.length ? 'from what you know' : 'from scratch';
    dirSummary.textContent = !to ? 'Choose where you want to go.'
      : !dir.steps.length ? `You already know ${to.name}.`
      : dir.steps.length === 1 ? `${to.name} has no prerequisites recorded yet, so you can start there.`
      : `${dir.steps.length} steps ${start}` + (dir.effort !== dir.steps.length ? ` · effort ${+dir.effort.toFixed(1)}` : '') + '.';
    dirSteps.replaceChildren(...dir.steps.map(id => {
      const e = index.byId.get(id);
      return el('li', {}, placeButton(id), el('span', {className: 'where', textContent: chain(e).slice(-1).map(p => p.name).join('')}));
    }));
    [...dirSteps.children].forEach((li, i) => { li.dataset.id = dir.steps[i]; li.firstChild.onclick = () => select(dir.steps[i], {fly: true}); });
    markStep();
    if (fit && dir.steps.length) {
      const pts = [...dir.steps, ...dir.edges.map(e => e[0])].map(id => index.byId.get(id));
      const box = [Math.min(...pts.map(p => p.x)), Math.min(...pts.map(p => p.y)), Math.max(...pts.map(p => p.x)), Math.max(...pts.map(p => p.y))];
      go(framing(box, (to ? to.minzoom : 4) + 1), instant);
    }
    if (focus === 'to') dirTo.focus();
    else if (focus === 'steps') document.getElementById('qmap-dir-title').focus({preventScroll: true});
    writeHash(true);
    request();
  }
  const dirLearned = document.getElementById('qmap-dir-learned');
  dirLearned.addEventListener('click', () => { dir.from.push(...[...learned].filter(id => !dir.from.includes(id) && id !== dir.to)); update({fit: !!dir.to}); });
  function markStep() {
    for (const li of dirSteps.children) li.toggleAttribute('aria-current', !!selection && li.dataset.id === selection.id);
  }
  function openDirections(from, to, opts = {}) {
    dir.open = true;
    threadView = null;
    dir.from = [...from];
    dir.to = to;
    card.hidden = true;
    dirBox.hidden = false;
    return update(opts);
  }
  function closeDirections() {
    if (!dir.open) return;
    Object.assign(dir, {open: false, from: [], to: null, steps: [], edges: [], done: new Set()});
    dirBox.hidden = true;
    if (selection) { const e = selection.e; renderCard(e, null, false); cardData(e).then(d => { if (selection && selection.e === e) renderCard(e, d, false); }); }
    writeHash(true);
    request();
  }
  document.getElementById('qmap-dir-open').addEventListener('click', () =>
    dir.open ? closeDirections() : selection && selection.e.kind ? openDirections([], selection.id, {fit: true, focus: 'steps'})
      : openDirections([], null, {focus: 'to'}));

  // The address names what is shown: #place=id&layers=news&dir=known,known..destination, nothing when
  // nothing is chosen. The position and zoom are kept in the history entry, so a reload or Back returns
  // to the same view without numbers in the address. An old #@x,y,zz address is still read, then dropped.
  let hashTimer = 0;
  function writeHash(now) {
    clearTimeout(hashTimer);
    const write = () => {
      const parts = [];
      if (selection) parts.push('place=' + selection.id);
      else if (threadView) parts.push('thread=' + threadView);
      else if (projectView) parts.push('project=' + projectView);
      if (highlight) parts.push(`${highlight.kind}=${highlight.id}`);
      if (layers.size) parts.push('layers=' + LAYERS.filter(l => layers.has(l)).join(','));
      if (layers.has('news') && newsRange !== NEWS_DEFAULT) parts.push('news=' + newsRange);
      if (layers.has('courses') && course) parts.push('course=' + course);
      if (threadsOn.size) parts.push('threads=' + [...threadsOn].join(','));
      if (dir.open) parts.push(`dir=${dir.from.join(',')}..${dir.to || ''}`);
      const h = parts.length ? '#' + parts.join('&') : location.pathname + location.search;
      const state = {...(history.state || {}), view: {x: Math.round(view.x), y: Math.round(view.y), z: +view.z.toFixed(2)}};
      history.replaceState(state, '', h);
    };
    if (now) write(); else hashTimer = setTimeout(write, 250);
  }
  function applyHash(initial) {
    const h = {};
    for (const part of location.hash.slice(1).split('&')) {
      const at = /^@(-?[\d.]+),(-?[\d.]+),(-?[\d.]+)z$/.exec(part);
      if (at) h.view = {x: +at[1], y: +at[2], z: +at[3]};
      else if (part.startsWith('place=')) h.place = decodeURIComponent(part.slice(6));
      else if (part.startsWith('layers=')) h.layers = part.slice(7).split(',').flatMap(l => l === 'papers' ? ['news'] : l === 'site' ? ['courses', 'research', 'tools'] : [l]);
      else if (part.startsWith('course=')) h.course = decodeURIComponent(part.slice(7));
      else if (part.startsWith('project=')) h.project = decodeURIComponent(part.slice(8));
      else if (part.startsWith('news=')) h.news = +part.slice(5);
      else if (part.startsWith('threads=')) h.threads = part.slice(8).split(',').filter(Boolean);
      else if (part.startsWith('thread=')) h.thread = decodeURIComponent(part.slice(7));
      else if (part.startsWith('move=')) h.move = decodeURIComponent(part.slice(5));
      else if (part.startsWith('strategy=')) h.strategy = decodeURIComponent(part.slice(9));
      else if (part.startsWith('dir=')) {
        const [from, to] = decodeURIComponent(part.slice(4)).split('..');
        h.dir = {from: (from || '').split(',').filter(Boolean), to: to || null};
      }
    }
    const fromAddress = !!h.view;
    if (!h.view && history.state && history.state.view) h.view = history.state.view;  // reload or Back; a new link has no state
    if (h.view) { stopMotion(); Object.assign(view, h.view); settle(); request(); }
    setRange(h.news === undefined ? NEWS_DEFAULT : h.news, false);
    setCourse(h.course || '', false);
    setLayers(h.layers || [], false);
    setThreads(h.threads || [], false);
    if (h.dir) {
      if (!dir.open || h.dir.to !== dir.to || h.dir.from.join() !== dir.from.join())
        openDirections(h.dir.from, h.dir.to, {fit: !h.view && !h.place, instant: initial});
    } else closeDirections();
    if (h.place && h.place !== (selection && selection.id)) select(h.place, {fly: !h.view, instant: initial, focus: !initial && !h.dir});
    else if (!h.place && selection) deselect();
    if (!h.place && h.thread && h.thread !== threadView) openThread(h.thread, {fly: !h.view, instant: initial, focus: !initial});
    else if (!h.thread && threadView) closeThread();
    if (!h.place && !h.thread && h.project && h.project !== projectView) openProject(h.project, {fly: !h.view, instant: initial, focus: !initial});
    else if (!h.project && projectView) closeProject();
    const want = h.strategy ? ['strategy', h.strategy] : h.move ? ['move', h.move] : null;
    if (String(want) !== String(highlight ? [highlight.kind, highlight.id] : null))
      setHighlight(want && want[0], want && want[1], {fly: !h.view && !h.place, instant: initial, write: false});
    if (fromAddress) writeHash(true);  // drop the numbers from an old address
  }
  window.addEventListener('hashchange', () => applyHash(false));

  // A small API for tests and the browser harness.
  const nextFrame = () => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  window.quantumMap = {
    view: () => ({...view}),
    selected: () => selection && selection.id,
    layers: () => [...layers],
    threads: () => [...threadsOn],
    threadView: () => threadView,
    projectView: () => projectView,
    highlight: () => highlight && `${highlight.kind}:${highlight.id}`,
    highlighted: () => highlight ? [...highlight.topics] : [],
    stations: () => { const out = {}; if (threadData) for (const [id, list] of threadData.at) out[id] = list.map(([t]) => t.id); return out; },
    learned: () => [...learned],
    badges: () => { const z = view.z, out = {}; if (!layers.size || !layerData) return out;
      for (const [layer, counts] of Object.entries(rollup(z).counts)) out[layer] = Object.fromEntries(counts); return out; },
    directions: () => ({open: dir.open, from: [...dir.from], to: dir.to, steps: [...dir.steps], effort: dir.effort}),
    route: async (from, to) => { const [, routes] = await Promise.all([loadIndex(), loadRoutes()]); return route(routes, from, to).steps; },
    select: id => select(id, {fly: true}),
    screenOf: id => { const e = index && index.byId.get(id); return e && [(e.x - view.x) * scale() + W / 2, (e.y - view.y) * scale() + H / 2]; },
    setView(x, y, z) { stopMotion(); Object.assign(view, {x, y, z}); settle(); request(); },
    idle() { return new Promise(r => { waiters.push(r); request(); }); },
    async bench({frames = 240, from, to} = {}) {
      // Zoom from `from` to `to` (each {x, y, z}) and back, once to warm the tile cache, then measured.
      const path = i => { const t = 0.5 - 0.5 * Math.cos(2 * Math.PI * i / frames);
        return {x: from.x + (to.x - from.x) * t, y: from.y + (to.y - from.y) * t, z: from.z + (to.z - from.z) * t}; };
      for (let i = 0; i < frames; i += 12) { const v = path(i); this.setView(v.x, v.y, v.z); await this.idle(); }
      drawTimes = [];
      const stamps = [];
      for (let i = 0; i < frames; i++) { const v = path(i); this.setView(v.x, v.y, v.z); await nextFrame(); stamps.push(performance.now()); }
      const sorted = [...drawTimes].sort((a, b) => a - b), q = f => sorted[Math.min(sorted.length - 1, Math.floor(f * sorted.length))];
      return {frames: sorted.length, medianDrawMs: q(0.5), p95DrawMs: q(0.95), maxDrawMs: sorted[sorted.length - 1]};
    },
    stats: () => draw(),
  };

  readPalette();
  new ResizeObserver(resize).observe(canvas);
})();
