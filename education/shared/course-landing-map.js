// Obsidian-style interactive Mind Map / Graph Tree for course landing pages:
// radial tree (Course -> Parts -> Chapters -> Sections -> Topics),
// Obsidian hover spotlight & neighborhood dimming, curved conceptual cross-links,
// draggable nodes, smooth pan/zoom, live search, floating cards, and light/dark theme sync.
(() => {
  'use strict';
  const dataEl = document.getElementById('course-map-data');
  const host = document.getElementById('course-map');
  if (!dataEl || !host) return;

  const data = JSON.parse(dataEl.textContent);
  const canvas = host.querySelector('canvas');
  const ctx = canvas.getContext('2d');
  const levelEl = document.getElementById('cmap-level');
  const overviewCard = document.getElementById('cmap-overview');
  const detailCard = document.getElementById('cmap-detail');
  const searchInput = document.getElementById('cmap-q');
  const resultsEl = document.getElementById('cmap-results');
  const overviewBtn = document.getElementById('cmap-overview-btn');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');

  const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
  const smoothstep = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

  // --- Build radial mind-map tree (Course -> Parts -> Chapters -> Sections -> Topics) ---
  const nodes = [];
  const nodeById = new Map();
  const treeEdges = [];
  const crossEdges = [];
  const neighbors = new Map(); // id -> Set<id> for Obsidian hover spotlight

  function addNode(n) {
    nodes.push(n);
    nodeById.set(n.id, n);
    neighbors.set(n.id, new Set());
    return n;
  }
  function link(a, b, list, meta = {}) {
    list.push({ a, b, ...meta });
    neighbors.get(a.id).add(b.id);
    neighbors.get(b.id).add(a.id);
  }

  const rootNode = addNode({
    id: 'course-root',
    kind: 'root',
    label: data.title,
    x: 0, y: 0, r: 12,
    angle: 0,
    partIndex: -1,
    item: data,
  });

  const chapters = data.chapters;
  const chapterByStem = new Map();
  const sectionById = new Map();

  // Radii for concentric mind-map rings, scaled cleanly for larger courses (up to 24 chapters)
  const scaleR = Math.max(1, Math.sqrt(chapters.length / 10));
  const multiPart = data.parts.length > 1;
  const R_PART = Math.round(128 * scaleR);
  const R_CH = Math.round((multiPart ? 285 : 225) * scaleR);
  const R_SEC = Math.round((multiPart ? 445 : 385) * scaleR);
  const R_SUB = Math.round((multiPart ? 590 : 525) * scaleR);

  // Allocate angular sectors proportional to chapter count in each part.
  const totalCh = Math.max(1, chapters.length);
  const parts = data.parts.map((p, idx) => ({
    ...p,
    index: idx,
    chapters: chapters.filter(c => c.part === p.id),
  }));

  const partGap = multiPart ? 0.20 : 0;
  const usableArc = Math.PI * 2 - partGap * (multiPart ? parts.length : 0);
  let cursorAngle;
  if (parts.length === 2) {
    const span0 = usableArc * (parts[0].chapters.length / totalCh);
    cursorAngle = Math.PI - span0 / 2;
  } else {
    cursorAngle = -Math.PI / 2;
  }

  parts.forEach((p, pIdx) => {
    const span = usableArc * (p.chapters.length / totalCh);
    const startA = cursorAngle;
    const midA = startA + span / 2;
    cursorAngle += span + partGap;

    let parentForChapters = rootNode;
    if (multiPart) {
      const pNode = addNode({
        id: 'part-' + p.id,
        kind: 'part',
        label: p.title,
        shortLabel: p.title.replace(/^Part\s+[IVX\d]+\s*[·:—-]\s*/i, ''),
        x: Math.cos(midA) * R_PART,
        y: Math.sin(midA) * R_PART,
        r: 9,
        angle: midA,
        partIndex: pIdx,
        colourVar: p.colour || '--blue',
        item: p,
        parent: rootNode,
      });
      link(rootNode, pNode, treeEdges, { kind: 'part', partIndex: pIdx });
      parentForChapters = pNode;
    }

    const nCh = Math.max(1, p.chapters.length);
    const chStep = span / nCh;

    p.chapters.forEach((c, ci) => {
      const chA = startA + (ci + 0.5) * chStep;
      const cNode = addNode({
        id: 'ch-' + c.stem,
        kind: 'chapter',
        label: c.title,
        num: c.badge || String(c.number).padStart(2, '0'),
        x: Math.cos(chA) * R_CH,
        y: Math.sin(chA) * R_CH,
        r: 7,
        angle: chA,
        partIndex: pIdx,
        item: c,
        parent: parentForChapters,
        part: p,
      });
      c.node = cNode;
      c.index = chapters.indexOf(c);
      chapterByStem.set(c.stem, c);
      link(parentForChapters, cNode, treeEdges, { kind: 'chapter', partIndex: pIdx });

      const secs = c.sections || [];
      const nSec = Math.max(1, secs.length);
      const secSpan = chStep * 0.84;
      const secStart = chA - secSpan / 2;
      const secStep = secSpan / nSec;

      secs.forEach((sec, si) => {
        const secA = secStart + (si + 0.5) * secStep;
        const sObj = { ...sec, chapter: c, part: p };
        const sNode = addNode({
          id: 'sec-' + sec.id,
          kind: 'section',
          label: sec.title,
          num: sec.number,
          x: Math.cos(secA) * R_SEC,
          y: Math.sin(secA) * R_SEC,
          r: 4.5,
          angle: secA,
          partIndex: pIdx,
          item: sObj,
          parent: cNode,
          chapter: c,
        });
        sObj.node = sNode;
        sectionById.set(sec.id, sObj);
        link(cNode, sNode, treeEdges, { kind: 'section', partIndex: pIdx });

        const subs = sec.subsections || [];
        const nSub = Math.max(1, subs.length);
        const subSpan = secStep * 0.86;
        const subStart = secA - subSpan / 2;
        const subStep = subSpan / nSub;

        subs.forEach((sub, ui) => {
          const subA = subStart + (ui + 0.5) * subStep;
          const uNode = addNode({
            id: 'sub-' + sub.id,
            kind: 'subsection',
            label: sub.title,
            num: sub.number,
            x: Math.cos(subA) * R_SUB,
            y: Math.sin(subA) * R_SUB,
            r: 2.8,
            angle: subA,
            partIndex: pIdx,
            item: { ...sub, section: sObj, chapter: c },
            parent: sNode,
            section: sObj,
            chapter: c,
          });
          link(sNode, uNode, treeEdges, { kind: 'subsection', partIndex: pIdx });
        });
      });
    });
  });

  // Reading-order sequence links (subtle arc between consecutive chapters) + conceptual cross-links
  const seqEdges = [];
  for (let i = 1; i < chapters.length; i++) {
    const a = chapters[i - 1].node, b = chapters[i].node;
    if (a && b) seqEdges.push({ a, b });
  }
  (data.links || []).forEach(([fromStem, toStem]) => {
    const a = chapterByStem.get(fromStem)?.node;
    const b = chapterByStem.get(toStem)?.node;
    if (a && b) link(a, b, crossEdges, { kind: 'cross' });
  });

  // Compute lineage set (ancestors + descendants + direct graph neighbors) for Obsidian spotlight
  function spotlightSet(node) {
    const set = new Set([node.id]);
    // Ancestors
    for (let p = node.parent; p; p = p.parent) set.add(p.id);
    // Direct neighbors (including cross-links & immediate children)
    for (const nid of neighbors.get(node.id) || []) set.add(nid);
    // Full subtree descendants when hovering/selecting a part, chapter, or section
    if (node.kind === 'chapter' || node.kind === 'part' || node.kind === 'section') {
      const stack = [node.id];
      while (stack.length) {
        const cur = stack.pop();
        for (const e of treeEdges) {
          if (e.a.id === cur && !set.has(e.b.id)) {
            set.add(e.b.id);
            stack.push(e.b.id);
          }
        }
      }
    }
    return set;
  }

  // --- Theme palette (unified with quantum-map & styles.css) ---
  let palette;
  const widthCache = new Map();
  function readPalette() {
    const css = getComputedStyle(document.documentElement);
    const v = name => css.getPropertyValue(name).trim() || '#667';
    palette = {
      bg: v('--paper'),
      dot: v('--line-strong'),
      heading: v('--heading'),
      ink: v('--ink'),
      soft: v('--ink-soft'),
      muted: v('--muted'),
      route: v('--blue-strong'),
      onRoute: v('--on-blue'),
      card: v('--card'),
      line: v('--line-strong'),
      dark: document.documentElement.dataset.theme === 'dark',
      family: getComputedStyle(host).fontFamily || 'system-ui, sans-serif',
      partColours: parts.map(p => v(p.colour || '--blue')),
    };
    widthCache.clear();
    request();
  }
  new MutationObserver(readPalette).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'class'] });

  function measure(text, font) {
    const key = font + '|' + text;
    if (!widthCache.has(key)) { ctx.font = font; widthCache.set(key, ctx.measureText(text).width); }
    return widthCache.get(key);
  }

  function colourOf(node) {
    if (node.kind === 'root') return palette.route;
    return palette.partColours[node.partIndex] || palette.route;
  }

  // --- Camera & animation ---
  const view = { x: 0, y: 0, s: 0.7 };
  let W = 1, H = 1, dpr = 1, minScale = 0.25, maxScale = 3.8, sized = false;
  let anim = null;
  let showCrossLinks = true;

  const panelOffsetPx = () => (W > 840 && (!overviewCard.hidden || !detailCard.hidden) ? 186 : 0);
  const sx = wx => (wx - view.x) * view.s + W / 2;
  const sy = wy => (wy - view.y) * view.s + H / 2;
  const toWorld = (px, py) => [(px - W / 2) / view.s + view.x, (py - H / 2) / view.s + view.y];

  function fitted(withPanel = true) {
    const padX = withPanel && W > 840 ? 404 : 44;
    const availW = Math.max(240, W - padX - 40);
    const availH = Math.max(200, H - 64);
    const span = (R_SUB + 125) * 2;
    const s = clamp(Math.min(availW / span, availH / span), 0.28, 1.15);
    const shiftX = withPanel && W > 840 ? (186 / s) : 0;
    return { x: -shiftX, y: 0, s };
  }

  function settle() {
    view.s = clamp(view.s, minScale, maxScale);
    const lim = R_SUB + 360;
    view.x = clamp(view.x, -lim, lim);
    view.y = clamp(view.y, -lim, lim);
  }

  function zoomAround(px, py, nextS) {
    const [wx, wy] = toWorld(px, py);
    view.s = clamp(nextS, minScale, maxScale);
    view.x = wx - (px - W / 2) / view.s;
    view.y = wy - (py - H / 2) / view.s;
    settle();
    request();
  }

  function animateTo(target, ms = 320) {
    if (reduced.matches) {
      Object.assign(view, target);
      settle();
      request();
      return;
    }
    anim = { from: { ...view }, to: target, t0: performance.now(), ms };
    request();
  }

  function focusNode(node, targetScale) {
    const s = clamp(targetScale, minScale, maxScale);
    const shift = panelOffsetPx() / s;
    animateTo({ x: node.x - shift, y: node.y, s });
  }

  // --- Selection, hover & hit testing ---
  let selectedNode = null;
  let hoveredNode = null;
  let raf = 0;
  function request() { if (!raf) raf = requestAnimationFrame(tick); }

  function tick(now) {
    raf = 0;
    if (anim) {
      const t = clamp((now - anim.t0) / anim.ms, 0, 1);
      const e = 1 - (1 - t) ** 3;
      view.x = anim.from.x + (anim.to.x - anim.from.x) * e;
      view.y = anim.from.y + (anim.to.y - anim.from.y) * e;
      view.s = anim.from.s + (anim.to.s - anim.from.s) * e;
      settle();
      if (t >= 1) anim = null;
      else request();
    }
    draw();
  }

  // --- Render pass (Obsidian Graph / Mind-Map aesthetic) ---
  function draw() {
    if (!palette) return;
    const s = view.s;
    const activeNode = hoveredNode || selectedNode;
    const spot = activeNode ? spotlightSet(activeNode) : null;

    const secLabelAlpha = smoothstep(0.62, 0.95, s);
    const subLabelAlpha = smoothstep(1.05, 1.48, s);

    if (levelEl) {
      levelEl.textContent = activeNode
        ? `${activeNode.kind === 'subsection' ? 'Topic' : activeNode.kind[0].toUpperCase() + activeNode.kind.slice(1)}: ${activeNode.label}`
        : subLabelAlpha > 0.45 ? 'Mind map · Topics'
        : secLabelAlpha > 0.45 ? 'Mind map · Sections'
        : 'Mind map · Course overview';
    }

    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.globalAlpha = 1;
    ctx.fillStyle = palette.bg;
    ctx.fillRect(0, 0, W, H);

    // Subtle Obsidian-style dot grid background
    const gridStep = s < 0.55 ? 80 : s < 1.2 ? 48 : 32;
    const [vx0, vy0] = toWorld(0, 0), [vx1, vy1] = toWorld(W, H);
    ctx.fillStyle = palette.dot;
    ctx.globalAlpha = palette.dark ? 0.22 : 0.28;
    for (let gx = Math.floor(vx0 / gridStep) * gridStep; gx <= vx1; gx += gridStep) {
      const px = sx(gx);
      for (let gy = Math.floor(vy0 / gridStep) * gridStep; gy <= vy1; gy += gridStep) {
        ctx.fillRect(px - 0.75, sy(gy) - 0.75, 1.5, 1.5);
      }
    }

    // 1. Conceptual cross-links (curved dashed arcs between related chapters)
    if (showCrossLinks || activeNode) {
      ctx.save();
      ctx.setLineDash([4, 4]);
      for (const e of crossEdges) {
        const lit = spot && spot.has(e.a.id) && spot.has(e.b.id);
        if (!showCrossLinks && !lit) continue;
        const x1 = sx(e.a.x), y1 = sy(e.a.y), x2 = sx(e.b.x), y2 = sy(e.b.y);
        // Pull control point gently toward origin so cross-links curve gracefully through the center
        const cx = (x1 + x2) * 0.36 + sx(0) * 0.28;
        const cy = (y1 + y2) * 0.36 + sy(0) * 0.28;
        ctx.strokeStyle = lit ? palette.route : palette.muted;
        ctx.lineWidth = lit ? 1.6 : 1.0;
        ctx.globalAlpha = spot ? (lit ? 0.72 : 0.05) : (palette.dark ? 0.24 : 0.20);
        ctx.beginPath();
        ctx.moveTo(x1, y1);
        ctx.quadraticCurveTo(cx, cy, x2, y2);
        ctx.stroke();
      }
      ctx.restore();
    }

    // 2. Tree branches (smooth radial Bezier curves tapering cleanly by depth)
    for (const e of treeEdges) {
      const lit = !spot || (spot.has(e.a.id) && spot.has(e.b.id));
      const x1 = sx(e.a.x), y1 = sy(e.a.y), x2 = sx(e.b.x), y2 = sy(e.b.y);
      // Radial cubic/quadratic control point halfway in radius along parent's ray
      const mx = (x1 + x2) / 2, my = (y1 + y2) / 2;
      const r1 = Math.hypot(e.a.x, e.a.y), r2 = Math.hypot(e.b.x, e.b.y);
      const rm = (r1 + r2) * 0.5;
      const ca = e.a.kind === 'root' ? e.b.angle : e.a.angle;
      const cpx = sx(Math.cos(ca) * rm), cpy = sy(Math.sin(ca) * rm);

      ctx.save();
      ctx.strokeStyle = palette.partColours[e.partIndex] || palette.route;
      ctx.lineCap = 'round';
      const baseW = e.kind === 'part' ? 2.2 : e.kind === 'chapter' ? 1.65 : e.kind === 'section' ? 1.15 : 0.85;
      ctx.lineWidth = lit && spot ? baseW * 1.25 : baseW;
      ctx.globalAlpha = spot
        ? (lit ? (e.kind === 'subsection' ? 0.62 : 0.78) : 0.08)
        : (e.kind === 'part' ? 0.55 : e.kind === 'chapter' ? 0.48 : e.kind === 'section' ? 0.34 : 0.22);
      ctx.beginPath();
      ctx.moveTo(x1, y1);
      ctx.quadraticCurveTo((mx + cpx) / 2, (my + cpy) / 2, x2, y2);
      ctx.stroke();
      ctx.restore();
    }

    // 3. Nodes (Obsidian circular nodes with glow halo on active/hovered/last-read)
    for (const n of nodes) {
      const lit = !spot || spot.has(n.id);
      const isActive = activeNode && activeNode.id === n.id;
      const isSelected = selectedNode && selectedNode.id === n.id;
      const isLastRead = n.kind === 'chapter' && lastReadStem && n.item.stem === lastReadStem;
      const x = sx(n.x), y = sy(n.y);
      const col = colourOf(n);
      const r = n.r * (isActive ? 1.25 : 1);

      ctx.save();
      ctx.globalAlpha = spot ? (lit ? 1 : 0.14) : (n.kind === 'subsection' ? 0.72 : 0.95);

      if (isActive || isSelected || isLastRead || n.kind === 'root') {
        ctx.beginPath();
        ctx.arc(x, y, r + (isActive ? 5.5 : 4), 0, Math.PI * 2);
        ctx.fillStyle = col;
        ctx.globalAlpha = (isActive ? 0.22 : 0.14) * (lit ? 1 : 0.2);
        ctx.fill();
        ctx.globalAlpha = spot ? (lit ? 1 : 0.14) : 1;
      }

      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fillStyle = col;
      ctx.fill();

      if (n.kind !== 'subsection' || isActive) {
        ctx.strokeStyle = palette.bg;
        ctx.lineWidth = n.kind === 'root' ? 2.5 : n.kind === 'chapter' ? 1.8 : 1.3;
        ctx.stroke();
      }
      ctx.restore();
    }

    // 4. Labels with 2D collision avoidance (priority: active/hovered -> root -> parts -> chapters -> sections -> topics)
    const grid = new Map(), CELL = 96;
    const cells = b => {
      const out = [];
      for (let i = Math.floor(b[0] / CELL); i <= Math.floor(b[2] / CELL); i++)
        for (let j = Math.floor(b[1] / CELL); j <= Math.floor(b[3] / CELL); j++) out.push(i + ',' + j);
      return out;
    };
    const free = b => cells(b).every(c => !(grid.get(c) || []).some(o => o[0] < b[2] && b[0] < o[2] && o[1] < b[3] && b[1] < o[3]));
    const claim = b => cells(b).forEach(c => { if (!grid.has(c)) grid.set(c, []); grid.get(c).push(b); });

    // Reserve central node dots so labels don't sit on top of large nodes
    for (const n of nodes) {
      if (n.kind === 'root' || n.kind === 'part' || n.kind === 'chapter') {
        const x = sx(n.x), y = sy(n.y);
        claim([x - n.r - 2, y - n.r - 2, x + n.r + 2, y + n.r + 2]);
      }
    }

    const order = { root: 0, part: 1, chapter: 2, section: 3, subsection: 4 };
    const sortedNodes = [...nodes].sort((a, b) => {
      const aAct = activeNode && a.id === activeNode.id ? -2 : (spot && spot.has(a.id) ? -1 : 0);
      const bAct = activeNode && b.id === activeNode.id ? -2 : (spot && spot.has(b.id) ? -1 : 0);
      if (aAct !== bAct) return aAct - bAct;
      return order[a.kind] - order[b.kind];
    });

    for (const n of sortedNodes) {
      const lit = !spot || spot.has(n.id);
      const isActive = activeNode && activeNode.id === n.id;

      // Determine label visibility & alpha
      let alpha = 1;
      if (n.kind === 'section') {
        alpha = (spot && lit) ? 0.96 : secLabelAlpha;
        if (alpha < 0.06) continue;
      } else if (n.kind === 'subsection') {
        alpha = (spot && lit && (activeNode.kind === 'section' || activeNode.kind === 'subsection' || activeNode.kind === 'chapter'))
          ? Math.max(subLabelAlpha, activeNode.kind === 'chapter' ? 0.78 : 0.95)
          : subLabelAlpha;
        if (alpha < 0.06) continue;
      } else if (spot && !lit) {
        alpha = 0.14;
      }

      const x = sx(n.x), y = sy(n.y);
      const isLeft = Math.cos(n.angle) < -0.15;
      const isRight = Math.cos(n.angle) > 0.15;

      let text, font, colour, align, base, lx, ly;
      if (n.kind === 'root') {
        text = n.label;
        font = `400 16px Georgia, 'Times New Roman', serif`;
        colour = palette.heading;
        align = 'center'; base = 'bottom';
        lx = x; ly = y - n.r - 7;
      } else if (n.kind === 'part') {
        text = n.shortLabel || n.label;
        font = `400 14.5px Georgia, 'Times New Roman', serif`;
        colour = colourOf(n);
        align = 'center'; base = 'bottom';
        lx = x; ly = y - n.r - 6;
      } else if (n.kind === 'chapter') {
        text = `${n.num} · ${n.label}`;
        font = `${isActive ? 700 : 600} 12.5px ${palette.family}`;
        colour = isActive ? colourOf(n) : palette.heading;
        align = isLeft ? 'right' : isRight ? 'left' : 'center';
        base = (isLeft || isRight) ? 'middle' : (Math.sin(n.angle) < 0 ? 'bottom' : 'top');
        lx = isLeft ? x - n.r - 7 : isRight ? x + n.r + 7 : x;
        ly = (isLeft || isRight) ? y : (Math.sin(n.angle) < 0 ? y - n.r - 6 : y + n.r + 6);
      } else if (n.kind === 'section') {
        text = `${n.num} ${n.label}`;
        font = `${isActive ? 600 : 500} 11.5px ${palette.family}`;
        colour = isActive ? colourOf(n) : palette.ink;
        align = isLeft ? 'right' : 'left';
        base = 'middle';
        lx = isLeft ? x - n.r - 6 : x + n.r + 6;
        ly = y;
      } else {
        text = `${n.num} ${n.label}`;
        font = `400 10.5px ${palette.family}`;
        colour = isActive ? colourOf(n) : palette.soft;
        align = isLeft ? 'right' : 'left';
        base = 'middle';
        lx = isLeft ? x - n.r - 5 : x + n.r + 5;
        ly = y;
      }

      const w = measure(text, font);
      const h = n.kind === 'root' ? 18 : n.kind === 'part' ? 16 : 14;
      const x0 = align === 'center' ? lx - w / 2 : align === 'left' ? lx : lx - w;
      const y0 = base === 'top' ? ly : base === 'bottom' ? ly - h : ly - h / 2;
      const box = [x0 - 3, y0 - 2, x0 + w + 3, y0 + h + 2];

      if (!isActive && !free(box)) continue;
      claim(box);

      ctx.save();
      ctx.globalAlpha = alpha;
      ctx.font = font;
      ctx.textAlign = align;
      ctx.textBaseline = base;
      ctx.fillStyle = colour;
      ctx.fillText(text, lx, ly);
      ctx.restore();
    }
  }

  // --- Hit testing ---
  function pick(px, py) {
    let best = null, bestD = Infinity;
    for (const n of nodes) {
      const d = Math.hypot(px - sx(n.x), py - sy(n.y));
      const hitR = Math.max(n.r + 7, n.kind === 'subsection' ? 9 : 13);
      if (d <= hitR && d < bestD) { best = n; bestD = d; }
    }
    return best;
  }

  // --- Card rendering (reuses the same rich cards & MathJax) ---
  function typeset(el) {
    if (window.MathJax && typeof window.MathJax.typesetPromise === 'function') {
      window.MathJax.typesetPromise([el]).catch(() => {});
    }
  }
  function escHtml(s) {
    return String(s).replace(/[&<>"']/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch]));
  }

  function showOverview(refit = false) {
    selectedNode = null;
    detailCard.hidden = true;
    overviewCard.hidden = false;
    if (location.hash) history.replaceState(null, '', location.pathname + location.search);
    if (refit) animateTo(fitted(true));
    request();
  }

  function closeCards() {
    selectedNode = null;
    overviewCard.hidden = true;
    detailCard.hidden = true;
    if (location.hash) history.replaceState(null, '', location.pathname + location.search);
    request();
  }

  function showChapter(c, zoom = true) {
    selectedNode = c.node;
    overviewCard.hidden = true;
    detailCard.hidden = false;
    const prev = chapters[c.index - 1], next = chapters[c.index + 1];

    const secHtml = c.sections.map(sec =>
      `<li><span class="cmap-item-main"><span class="cmap-num">${escHtml(sec.number)}</span>` +
      `<button type="button" class="cmap-link" data-open-section="${escHtml(sec.id)}">${escHtml(sec.title)}</button></span>` +
      `<a class="cmap-open-link" href="${escHtml(sec.url || (c.stem + '.html#' + sec.id))}">Read →</a></li>`
    ).join('');

    const guideHtml = (c.guide || []).map(([label, text]) =>
      `<p><strong>${escHtml(label)}:</strong> ${text}</p>`
    ).join('');

    const placesHtml = (c.places && c.places.length)
      ? `<h3>On the Quantum Map</h3><ul class="cmap-chips">${c.places.map(pid =>
          `<li><a href="../../index.html#place=${escHtml(pid)}">${escHtml(pid.replace(/-/g, ' '))}</a></li>`
        ).join('')}</ul>`
      : '';

    detailCard.innerHTML =
      `<button type="button" class="cmap-close" aria-label="Close card">×</button>` +
      `<p class="cmap-trail"><button type="button" class="cmap-link" data-show-overview>${escHtml(data.title)}</button> <span>›</span> ${escHtml(c.node.part.title)}</p>` +
      `<p class="cmap-kicker">Chapter ${String(c.number).padStart(2, '0')} · ${c.sections.length} sections${c.exercise_count ? ` · ${c.exercise_count} problems` : ''}</p>` +
      `<h2>${escHtml(c.title)}</h2>` +
      (c.question ? `<p class="cmap-summary">${escHtml(c.question)}</p>` : '') +
      `<div class="cmap-actions">` +
      `<a class="cmap-btn-primary" href="${escHtml(c.stem)}.html">Read Chapter ${String(c.number).padStart(2, '0')} →</a>` +
      `<button type="button" class="cmap-btn" data-zoom-chapter="${escHtml(c.stem)}">Focus branch</button>` +
      `</div>` +
      `<h3>Sections</h3><ul class="cmap-list">${secHtml}</ul>` +
      (guideHtml ? `<details open><summary>Reading guide</summary><div class="cmap-guide">${guideHtml}</div></details>` : '') +
      placesHtml +
      `<div class="cmap-step-row">` +
      (prev ? `<button type="button" class="cmap-link" data-open-chapter="${escHtml(prev.stem)}">← Ch ${String(prev.number).padStart(2, '0')}: ${escHtml(prev.title)}</button>` : '<span></span>') +
      (next ? `<button type="button" class="cmap-link" data-open-chapter="${escHtml(next.stem)}">Ch ${String(next.number).padStart(2, '0')}: ${escHtml(next.title)} →</button>` : '<span></span>') +
      `</div>`;

    wireDetailCard();
    typeset(detailCard);
    history.replaceState(null, '', '#chapter=' + encodeURIComponent(c.stem));
    if (zoom) focusNode(c.node, Math.max(view.s, 1.15));
    request();
  }

  function showSection(sec, zoom = true) {
    selectedNode = sec.node;
    overviewCard.hidden = true;
    detailCard.hidden = false;
    const c = sec.chapter;

    const subHtml = (sec.subsections || []).map(sub =>
      `<li><span class="cmap-item-main"><span class="cmap-num">${escHtml(sub.number)}</span>` +
      `<a href="${escHtml(sub.url || (c.stem + '.html#' + sub.id))}">${escHtml(sub.title)}</a></span></li>`
    ).join('');

    const placesHtml = (sec.places && sec.places.length)
      ? `<h3>On the Quantum Map</h3><ul class="cmap-chips">${sec.places.map(pid =>
          `<li><a href="../../index.html#place=${escHtml(pid)}">${escHtml(pid.replace(/-/g, ' '))}</a></li>`
        ).join('')}</ul>`
      : '';

    detailCard.innerHTML =
      `<button type="button" class="cmap-close" aria-label="Close card">×</button>` +
      `<p class="cmap-trail"><button type="button" class="cmap-link" data-show-overview>${escHtml(data.title)}</button> ` +
      `<span>›</span> <button type="button" class="cmap-link" data-open-chapter="${escHtml(c.stem)}">Chapter ${String(c.number).padStart(2, '0')}</button></p>` +
      `<p class="cmap-kicker">Section ${escHtml(sec.number)}</p>` +
      `<h2>${escHtml(sec.title)}</h2>` +
      `<div class="cmap-actions">` +
      `<a class="cmap-btn-primary" href="${escHtml(sec.url || (c.stem + '.html#' + sec.id))}">Read section ${escHtml(sec.number)} →</a>` +
      `<button type="button" class="cmap-btn" data-open-chapter="${escHtml(c.stem)}">Chapter overview</button>` +
      `</div>` +
      (subHtml ? `<h3>Topics in this section</h3><ul class="cmap-list">${subHtml}</ul>` : '') +
      placesHtml;

    wireDetailCard();
    typeset(detailCard);
    history.replaceState(null, '', '#section=' + encodeURIComponent(sec.id));
    if (zoom) focusNode(sec.node, Math.max(view.s, 1.48));
    request();
  }

  function wireDetailCard() {
    const closeBtn = detailCard.querySelector('.cmap-close');
    if (closeBtn) closeBtn.onclick = closeCards;
    const ov = detailCard.querySelector('[data-show-overview]');
    if (ov) ov.onclick = () => showOverview(true);
    detailCard.querySelectorAll('[data-open-chapter]').forEach(btn => {
      btn.onclick = () => {
        const c = chapterByStem.get(btn.dataset.openChapter);
        if (c) showChapter(c, true);
      };
    });
    detailCard.querySelectorAll('[data-zoom-chapter]').forEach(btn => {
      btn.onclick = () => {
        const c = chapterByStem.get(btn.dataset.zoomChapter);
        if (c) focusNode(c.node, 1.38);
      };
    });
    detailCard.querySelectorAll('[data-open-section]').forEach(btn => {
      btn.onclick = () => {
        const s = sectionById.get(btn.dataset.openSection);
        if (s) showSection(s, true);
      };
    });
  }

  const overviewClose = overviewCard.querySelector('.cmap-close');
  if (overviewClose) overviewClose.onclick = closeCards;
  if (overviewBtn) overviewBtn.onclick = () => showOverview(true);

  let lastReadStem = null;
  const resumeLink = document.getElementById('resume-reading');
  if (resumeLink && data.bookKey) {
    try {
      const saved = JSON.parse(localStorage.getItem(data.bookKey + '-book-position') || 'null');
      if (saved && saved.url) {
        resumeLink.href = saved.url;
        resumeLink.hidden = false;
        lastReadStem = saved.url.split('.html')[0];
      }
    } catch {}
  }

  host.querySelectorAll('[data-pin-chapter]').forEach(btn => {
    btn.addEventListener('click', () => {
      const c = chapterByStem.get(btn.dataset.pinChapter);
      if (c) showChapter(c, true);
    });
  });
  host.querySelectorAll('[data-pin-section]').forEach(btn => {
    btn.addEventListener('click', () => {
      const s = sectionById.get(btn.dataset.pinSection);
      if (s) showSection(s, true);
    });
  });

  // --- Search ---
  const searchPool = nodes
    .filter(n => n.kind === 'chapter' || n.kind === 'section' || n.kind === 'subsection')
    .map(n => {
      if (n.kind === 'chapter') return { node: n, name: `Ch ${n.num} · ${n.label}`, where: n.part.title, hay: `${n.num} ${n.label} ${n.item.question || ''}`.toLowerCase() };
      if (n.kind === 'section') return { node: n, name: `${n.num} ${n.label}`, where: `Chapter ${String(n.chapter.number).padStart(2, '0')} · ${n.chapter.title}`, hay: `${n.num} ${n.label} ${n.chapter.title}`.toLowerCase() };
      return { node: n, name: `${n.num} ${n.label}`, where: `${n.section.number} ${n.section.title}`, hay: `${n.num} ${n.label} ${n.section.title}`.toLowerCase() };
    });
  let activeIdx = -1, currentMatches = [];

  function renderResults(q) {
    const query = q.trim().toLowerCase();
    if (!query) {
      resultsEl.hidden = true;
      searchInput.setAttribute('aria-expanded', 'false');
      currentMatches = [];
      activeIdx = -1;
      return;
    }
    const words = query.split(/\s+/);
    currentMatches = searchPool.filter(item => words.every(w => item.hay.includes(w))).slice(0, 14);
    activeIdx = currentMatches.length ? 0 : -1;
    resultsEl.innerHTML = currentMatches.length
      ? currentMatches.map((m, i) =>
          `<li role="option" aria-selected="${i === 0 ? 'true' : 'false'}" data-idx="${i}">` +
          `<span class="name">${escHtml(m.name)}</span><span class="where">${escHtml(m.where)}</span></li>`
        ).join('')
      : '<li class="empty">No matching chapters or topics.</li>';
    resultsEl.hidden = false;
    searchInput.setAttribute('aria-expanded', 'true');
  }

  function activateNode(n) {
    if (n.kind === 'root') showOverview(true);
    else if (n.kind === 'part') { selectedNode = n; focusNode(n, 0.92); request(); }
    else if (n.kind === 'chapter') showChapter(n.item, true);
    else if (n.kind === 'section') showSection(n.item, true);
    else if (n.kind === 'subsection') showSection(n.section, true);
  }

  function chooseResult(idx) {
    const m = currentMatches[idx];
    if (!m) return;
    resultsEl.hidden = true;
    searchInput.setAttribute('aria-expanded', 'false');
    searchInput.value = '';
    activateNode(m.node);
  }

  searchInput.addEventListener('input', () => renderResults(searchInput.value));
  searchInput.addEventListener('keydown', (e) => {
    if (resultsEl.hidden) return;
    if (e.key === 'ArrowDown') { e.preventDefault(); activeIdx = (activeIdx + 1) % Math.max(1, currentMatches.length); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); activeIdx = (activeIdx - 1 + currentMatches.length) % Math.max(1, currentMatches.length); }
    else if (e.key === 'Enter' && activeIdx >= 0) { e.preventDefault(); chooseResult(activeIdx); return; }
    else if (e.key === 'Escape') { resultsEl.hidden = true; searchInput.setAttribute('aria-expanded', 'false'); return; }
    else return;
    resultsEl.querySelectorAll('li[data-idx]').forEach((li, i) => li.setAttribute('aria-selected', i === activeIdx ? 'true' : 'false'));
  });
  resultsEl.addEventListener('click', (e) => {
    const li = e.target.closest('li[data-idx]');
    if (li) chooseResult(Number(li.dataset.idx));
  });
  document.addEventListener('click', (e) => {
    if (!e.target.closest('.cmap-search')) {
      resultsEl.hidden = true;
      searchInput.setAttribute('aria-expanded', 'false');
    }
  });

  // --- Pointer (pan canvas OR drag any node like Obsidian!), wheel, pinch & keyboard ---
  const pointers = new Map();
  let drag = null, dragNode = null, pinch = null, moved = false;

  canvas.addEventListener('pointerdown', (e) => {
    if (e.button !== 0 && e.pointerType === 'mouse') return;
    canvas.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    anim = null;
    const rect = canvas.getBoundingClientRect();
    const px = e.clientX - rect.left, py = e.clientY - rect.top;
    if (pointers.size === 1) {
      const hit = pick(px, py);
      if (hit && hit.kind !== 'root') {
        dragNode = { node: hit, startX: e.clientX, startY: e.clientY, nx: hit.x, ny: hit.y };
        drag = null;
      } else {
        drag = { x: e.clientX, y: e.clientY, vx: view.x, vy: view.y };
        dragNode = null;
      }
      moved = false;
      canvas.classList.add('dragging');
    } else if (pointers.size === 2) {
      drag = null;
      dragNode = null;
      const [a, b] = [...pointers.values()];
      pinch = { dist: Math.hypot(b.x - a.x, b.y - a.y), s: view.s };
    }
  });

  canvas.addEventListener('pointermove', (e) => {
    const rect = canvas.getBoundingClientRect();
    const px = e.clientX - rect.left, py = e.clientY - rect.top;
    if (pointers.has(e.pointerId)) {
      pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (pointers.size === 2 && pinch) {
        const [a, b] = [...pointers.values()];
        const dist = Math.hypot(b.x - a.x, b.y - a.y);
        const mx = (a.x + b.x) / 2 - rect.left, my = (a.y + b.y) / 2 - rect.top;
        if (pinch.dist > 10) zoomAround(mx, my, pinch.s * (dist / pinch.dist));
        moved = true;
        return;
      }
      if (dragNode) {
        const dx = e.clientX - dragNode.startX, dy = e.clientY - dragNode.startY;
        if (Math.hypot(dx, dy) > 4) moved = true;
        if (moved) {
          dragNode.node.x = dragNode.nx + dx / view.s;
          dragNode.node.y = dragNode.ny + dy / view.s;
          dragNode.node.angle = Math.atan2(dragNode.node.y, dragNode.node.x);
          request();
        }
        return;
      }
      if (drag) {
        const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
        if (Math.hypot(dx, dy) > 4) moved = true;
        view.x = drag.vx - dx / view.s;
        view.y = drag.vy - dy / view.s;
        settle();
        request();
        return;
      }
    }
    const h = pick(px, py);
    if (h !== hoveredNode) {
      hoveredNode = h;
      canvas.classList.toggle('is-hover', Boolean(h));
      request();
    }
  });

  function endPointer(e) {
    const rect = canvas.getBoundingClientRect();
    const px = e.clientX - rect.left, py = e.clientY - rect.top;
    const wasTap = pointers.size === 1 && !moved;
    const tappedNode = dragNode ? dragNode.node : null;
    pointers.delete(e.pointerId);
    if (pointers.size < 2) pinch = null;
    if (pointers.size === 0) {
      drag = null;
      dragNode = null;
      canvas.classList.remove('dragging');
    }
    if (wasTap) {
      const h = tappedNode || pick(px, py);
      if (h) activateNode(h);
    }
  }
  canvas.addEventListener('pointerup', endPointer);
  canvas.addEventListener('pointercancel', endPointer);

  canvas.addEventListener('wheel', (e) => {
    e.preventDefault();
    anim = null;
    const rect = canvas.getBoundingClientRect();
    const factor = Math.exp(-e.deltaY * 0.0018);
    zoomAround(e.clientX - rect.left, e.clientY - rect.top, view.s * factor);
  }, { passive: false });

  canvas.addEventListener('dblclick', (e) => {
    const rect = canvas.getBoundingClientRect();
    const [wx, wy] = toWorld(e.clientX - rect.left, e.clientY - rect.top);
    animateTo({ x: wx, y: wy, s: clamp(view.s * 1.55, minScale, maxScale) });
  });

  // Add subtle Cross-links toggle to bottom-right controls
  const controls = host.querySelector('.cmap-controls');
  if (controls && crossEdges.length) {
    const linkBtn = document.createElement('button');
    linkBtn.type = 'button';
    linkBtn.dataset.action = 'links';
    linkBtn.textContent = 'Links';
    linkBtn.title = 'Toggle conceptual cross-links';
    linkBtn.setAttribute('aria-pressed', 'true');
    linkBtn.addEventListener('click', () => {
      showCrossLinks = !showCrossLinks;
      linkBtn.setAttribute('aria-pressed', String(showCrossLinks));
      request();
    });
    controls.appendChild(linkBtn);
  }

  host.querySelectorAll('.cmap-controls button').forEach(btn => {
    btn.addEventListener('click', () => {
      const act = btn.dataset.action;
      if (act === 'in') animateTo({ x: view.x, y: view.y, s: clamp(view.s * 1.38, minScale, maxScale) });
      else if (act === 'out') animateTo({ x: view.x, y: view.y, s: clamp(view.s / 1.38, minScale, maxScale) });
      else if (act === 'fit') animateTo(fitted(!overviewCard.hidden || !detailCard.hidden));
    });
  });

  document.addEventListener('keydown', (e) => {
    if (e.target.matches('input, textarea, select')) return;
    if (e.key === '/') { e.preventDefault(); searchInput.focus(); }
    else if (e.key === 'Escape') { closeCards(); }
    else if (e.key === 'Home') { animateTo(fitted(!overviewCard.hidden || !detailCard.hidden)); }
    else if (e.key === '+' || e.key === '=') { animateTo({ x: view.x, y: view.y, s: clamp(view.s * 1.35, minScale, maxScale) }); }
    else if (e.key === '-' || e.key === '_') { animateTo({ x: view.x, y: view.y, s: clamp(view.s / 1.35, minScale, maxScale) }); }
    else if (['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown'].includes(e.key) && document.activeElement === canvas) {
      e.preventDefault();
      const step = 80 / view.s;
      if (e.key === 'ArrowLeft') view.x -= step;
      if (e.key === 'ArrowRight') view.x += step;
      if (e.key === 'ArrowUp') view.y -= step;
      if (e.key === 'ArrowDown') view.y += step;
      settle();
      request();
    }
  });

  function applyHash() {
    const h = location.hash.slice(1);
    if (h.startsWith('chapter=')) {
      const c = chapterByStem.get(decodeURIComponent(h.slice(8)));
      if (c) { showChapter(c, true); return true; }
    } else if (h.startsWith('section=')) {
      const s = sectionById.get(decodeURIComponent(h.slice(8)));
      if (s) { showSection(s, true); return true; }
    }
    return false;
  }

  function resize() {
    const r = canvas.getBoundingClientRect();
    W = Math.max(1, r.width);
    H = Math.max(1, r.height);
    dpr = window.devicePixelRatio || 1;
    canvas.width = Math.round(W * dpr);
    canvas.height = Math.round(H * dpr);
    const fit = fitted(true);
    minScale = Math.min(0.25, fit.s * 0.72);
    if (!sized) {
      Object.assign(view, fit);
      sized = true;
      applyHash();
    }
    settle();
    request();
  }

  addEventListener('resize', resize);
  addEventListener('hashchange', applyHash);
  readPalette();
  resize();
})();
