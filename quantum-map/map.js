// Quantum map renderer (content/quantummap.md §A6): tiles, semantic zoom, labels with collision.
(() => {
  'use strict';
  const meta = JSON.parse(document.getElementById('map-data').textContent);
  const host = document.getElementById('quantum-map');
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
  const LEVELS = [[2, 'Fields'], [4, 'Subfields'], [6, 'Topics'], [8, 'Concepts'], [10, 'Results'], [Infinity, 'Details']];
  const STYLE = {
    subfield: {weight: 600, size: 12, caps: true, colour: 'muted', r: 0, last: 4, region: true},
    topic: {weight: 600, size: 13, colour: 'heading', r: 3},
    concept: {weight: 400, size: 12, colour: 'soft', r: 2.5},
  };
  const LEAF = {weight: 400, size: 11, colour: 'muted', r: 2};
  const styleOf = kind => STYLE[KIND[kind]] || LEAF;
  const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
  const fade = (from, z) => clamp((z - from + FADE) / FADE, 0, 1);

  // Palette from the site's tokens, so light and dark themes both work.
  let palette;
  const widths = new Map();
  function readPalette() {
    const css = getComputedStyle(document.documentElement), v = name => css.getPropertyValue(name).trim() || '#888';
    palette = {
      sea: v('--blue-wash'), heading: v('--heading'), soft: v('--ink-soft'), muted: v('--muted'),
      dark: document.documentElement.dataset.theme === 'dark', land: continents.map(c => v(c.colour)),
      family: getComputedStyle(host).fontFamily || 'system-ui, sans-serif',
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
    if (!sized) { Object.assign(view, fit); sized = true; }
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
  let trail = [], pinch = null;
  canvas.addEventListener('pointerdown', e => {
    canvas.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, {x: e.offsetX, y: e.offsetY});
    stopMotion(); trail = []; pinch = null;
    canvas.classList.add('dragging');
  });
  canvas.addEventListener('pointermove', e => {
    const p = pointers.get(e.pointerId);
    if (!p) return;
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
      places: d.p.map(r => ({id: r[0], name: r[1], kind: r[2], x: r[3], y: r[4], minzoom: r[5], rank: r[6], c: r[7]})),
      borders: d.b.map(r => ({id: r[0], level: r[1], from: r[2], x1: r[3], y1: r[4], x2: r[5], y2: r[6]})),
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
      fetch(`tiles/${t.key}.json?v=${meta.version}`)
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

    const tiles = gather(), places = new Map(), borders = new Map();
    for (const t of tiles.values()) {
      for (const b of t.data.borders) borders.set(b.id, b);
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
        if (capitals > 0.4) claim([x - w / 2, y - size / 2, x + w / 2, y + size / 2]);
        ctx.globalAlpha = capitals;
        ctx.fillStyle = palette.land[i];
        ctx.fillText(c.name, x, y);
      });
    }

    const visible = [...places.values()].filter(p => p.minzoom - FADE <= z && inView(p.x, p.y, 40 / s))
      .sort((p, q) => p.rank - q.rank);
    for (const p of visible) {
      const st = styleOf(p.kind);
      if (st.region) continue;  // regions are named, not marked
      ctx.globalAlpha = fade(p.minzoom, z);
      ctx.fillStyle = palette.land[p.c];
      ctx.beginPath();
      ctx.arc(sx(p.x), sy(p.y), st.r, 0, 2 * Math.PI);
      ctx.fill();
      const x = sx(p.x), y = sy(p.y), r = st.r + 1;
      claim([x - r, y - r, x + r, y + r]);  // no label may cover a marker
    }
    ctx.textAlign = 'left';
    for (const p of visible) {
      const st = styleOf(p.kind);
      if (st.last !== undefined && z > p.minzoom + st.last) continue;
      const x = sx(p.x), y = sy(p.y), text = st.caps ? p.name.toUpperCase() : p.name;
      const font = `${st.weight} ${st.size}px ${palette.family}`;
      const spacing = st.caps ? '1.5px' : '0px', w = measure(text, font, spacing), h = st.size * 1.3;
      const right = [x + st.r + 4, y - h / 2, x + st.r + 4 + w, y + h / 2];
      const left = [x - st.r - 4 - w, y - h / 2, x - st.r - 4, y + h / 2];
      const centred = [x - w / 2, y - h / 2, x + w / 2, y + h / 2];
      const box = st.region ? (free(centred) ? centred : null) : free(right) ? right : free(left) ? left : null;
      if (!box) continue;
      claim(box);
      ctx.font = font;
      ctx.letterSpacing = spacing;
      ctx.globalAlpha = fade(p.minzoom, z);
      ctx.fillStyle = palette[st.colour];
      ctx.fillText(text, box[0], y);
    }
    ctx.letterSpacing = '0px';
    ctx.globalAlpha = 1;

    const level = LEVELS.find(([limit]) => z < limit)[1];
    if (levelText.textContent !== level) levelText.textContent = level;
    return {places: places.size, labels: visible.length};
  }

  // Frame loop: draw only when something changed.
  let pending = false, drawTimes = [];
  function request() { if (!pending && palette) { pending = true; requestAnimationFrame(frame); } }
  function frame(now) {
    pending = false;
    step(now);
    const t0 = performance.now();
    draw();
    drawTimes.push(performance.now() - t0);
    if (drawTimes.length > 600) drawTimes.shift();
    if (anim || momentum) request();
    if (!anim && !momentum && !inflight && !queue.length) { const w = waiters; waiters = []; w.forEach(f => f()); }
  }

  // A small API for tests and, from M2, the place card and search.
  const nextFrame = () => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  window.quantumMap = {
    view: () => ({...view}),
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
