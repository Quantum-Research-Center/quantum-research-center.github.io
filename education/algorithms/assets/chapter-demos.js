// Colorful interactive SVG + MathJax animated figures for Quantum Algorithms Chapter 1:
// 1) pipeline: 6-stage quantum algorithm scheme (Input -> Unitary -> Output -> Measure -> Analysis -> Inference)
// 2) kickback: Phase kickback (target |->) vs which-path record (target |0>) interference simulator
// 3) fourier:  Periodic superposition -> Quantum Fourier Transform constructive peaks
// 4) rotation: Two-reflection planar rotation (amplitude amplification & overshoot)
(() => {
  'use strict';
  const hosts = [...document.querySelectorAll('figure.qa-demo[data-demo]')];
  if (!hosts.length) return;

  const NS = 'http://www.w3.org/2000/svg';
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const texCache = new Map();

  // Vivid, color-vision-friendly palette that reads crisply in both light and dark themes
  const C = {
    teal: '#0d9488',
    blue: '#2563eb',
    indigo: '#4f46e5',
    violet: '#7c3aed',
    magenta: '#c026d3',
    amber: '#d97706',
    coral: '#e11d48',
    emerald: '#059669',
    cyan: '#0284c7',
  };

  function el(tag, attrs = {}, parent = null) {
    const node = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
    if (parent) parent.appendChild(node);
    return node;
  }

  function svgText(parent, x, y, text, attrs = {}) {
    const t = el('text', { x, y, ...attrs }, parent);
    t.textContent = text;
    return t;
  }

  function waitMathJax() {
    if (window.MathJax && window.MathJax.startup && window.MathJax.startup.promise) {
      return window.MathJax.startup.promise;
    }
    return new Promise((resolve) => {
      let tries = 0;
      const iv = setInterval(() => {
        tries++;
        if ((window.MathJax && typeof window.MathJax.tex2svgPromise === 'function') || tries > 80) {
          clearInterval(iv);
          const p = window.MathJax && window.MathJax.startup && window.MathJax.startup.promise;
          if (p) p.then(resolve, resolve); else resolve();
        }
      }, 50);
    });
  }

  function compileTex(tex) {
    if (texCache.has(tex)) return texCache.get(tex);
    const p = waitMathJax().then(() => {
      if (!window.MathJax || typeof window.MathJax.tex2svgPromise !== 'function') return null;
      return window.MathJax.tex2svgPromise(tex, { display: false }).then((wrapper) => {
        const eq = wrapper.querySelector('svg');
        if (!eq) return null;
        const vb = (eq.getAttribute('viewBox') || '0 0 1000 1000').split(/\s+/).map(Number);
        return { eq, vb };
      }).catch(() => null);
    });
    texCache.set(tex, p);
    return p;
  }

  function svgMath(parent, x, y, tex, { size = 13, anchor = 'middle', color = 'var(--ink)', maxWidth = 0 } = {}) {
    const slot = el('g', { class: 'qa-math-slot' }, parent);
    slot.style.color = color;
    compileTex(tex).then((res) => {
      if (!slot.isConnected) return;
      if (!res) {
        svgText(slot, x, y, tex, { 'text-anchor': anchor, 'font-size': size, fill: color });
        return;
      }
      const [vx, vy, vw, vh] = res.vb;
      const scale = Math.min(size / 1000, maxWidth ? maxWidth / Math.max(1, vw) : Infinity);
      const dx = anchor === 'middle' ? (vw * scale) / 2 : anchor === 'end' ? vw * scale : 0;
      const dy = (vy + vh / 2) * scale;
      const g = el('g', {
        class: 'diagram-math',
        transform: `translate(${(x - dx - vx * scale).toFixed(2)} ${(y - dy).toFixed(2)}) scale(${scale.toFixed(5)})`,
      }, slot);
      g.style.color = color;
      for (const child of res.eq.childNodes) g.appendChild(child.cloneNode(true));
    });
    return slot;
  }

  const readoutState = new WeakMap();
  function setReadout(node, html) {
    if (!node) return;
    node.innerHTML = html;
    let st = readoutState.get(node);
    if (!st) { st = { busy: false, pending: false }; readoutState.set(node, st); }
    if (st.busy) { st.pending = true; return; }
    st.busy = true;
    waitMathJax().then(() => {
      if (!window.MathJax || typeof window.MathJax.typesetPromise !== 'function') {
        st.busy = false;
        return;
      }
      return window.MathJax.typesetPromise([node]);
    }).catch(() => {}).finally(() => {
      st.busy = false;
      if (st.pending) { st.pending = false; setReadout(node, node.innerHTML); }
    });
  }

  function clearSvg(svg, w, h) {
    svg.setAttribute('viewBox', `0 0 ${w} ${h}`);
    svg.replaceChildren();
  }

  function makeClickable(parent, label, onSelect) {
    const g = el('g', { class: 'qa-clickable', role: 'button', tabindex: '0', 'aria-label': label }, parent);
    g.addEventListener('click', onSelect);
    g.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); onSelect(); }
    });
    return g;
  }

  // --- 1. Six-stage generic pipeline animation (directly clickable stages) ---
  function initPipeline(fig) {
    const W = 720, H = 306;
    const svg = fig.querySelector('svg.qa-demo-svg');
    const readout = fig.querySelector('.qa-demo-readout');

    const stages = [
      { name: 'Input', tex: '\\ket{000}', col: C.teal },
      { name: 'Unitary', tex: 'U', col: C.blue },
      { name: 'Output', tex: '\\ket{\\psi}\\in\\mathbb{C}^8', col: C.indigo },
      { name: 'Measure', tex: 'x\\sim|\\psi_x|^2', col: C.violet },
      { name: 'Analysis', tex: 'R\\text{ shots}', col: C.amber },
      { name: 'Inference', tex: 'x^*=101', col: C.coral },
    ];
    const target = 5;
    const ampsByStage = [
      [1, 0, 0, 0, 0, 0, 0, 0],
      [0.35, -0.35, 0.35, -0.35, 0.35, 0.35, -0.35, 0.35],
      [0.10, -0.08, 0.09, -0.10, 0.08, 0.96, -0.09, 0.10],
      [0, 0, 0, 0, 0, 1, 0, 0],
      [1, 0, 1, 1, 0, 26, 1, 0],
      [1, 0, 1, 1, 0, 26, 1, 0],
    ];
    const descriptions = [
      '<strong>Stage 1 (Input):</strong> initialize \\(3\\) qubits in \\(\\ket{000}\\) — all amplitude sits on \\(000\\).',
      '<strong>Stage 2 (Unitary):</strong> \\(U\\) spreads amplitudes across all \\(8\\) basis states with signed phases.',
      '<strong>Stage 3 (Output):</strong> destructive interference cancels wrong states; \\(\\ket{101}\\) concentrates \\(92\\%\\) probability.',
      '<strong>Stage 4 (Measurement):</strong> one shot collapses \\(\\ket{\\psi}\\) to a single \\(3\\)-bit string (here \\(x=101\\)).',
      '<strong>Stage 5 (Analysis):</strong> repeating \\(R=30\\) fresh runs builds an empirical histogram.',
      '<strong>Stage 6 (Inference):</strong> classical post-processing infers the target answer \\(x^*=101\\) with high confidence.',
    ];

    let stage = 0;

    function draw() {
      clearSvg(svg, W, H);
      const margin = 12, gap = 12, bw = (W - 2 * margin - 5 * gap) / 6, bh = 58, y0 = 34;

      const qx0 = margin, qx1 = margin + 2 * (bw + gap) + bw;
      const cx0 = margin + 3 * (bw + gap), cx1 = margin + 5 * (bw + gap) + bw;
      el('path', { d: `M${qx0} ${y0 - 6}V${y0 - 13}H${qx1}V${y0 - 6}`, fill: 'none', stroke: C.blue, 'stroke-width': 1.5, 'stroke-opacity': 0.7 }, svg);
      svgText(svg, (qx0 + qx1) / 2, y0 - 18, 'Quantum evolution', { 'text-anchor': 'middle', 'font-size': 11.5, 'font-weight': 600, fill: C.blue });
      el('path', { d: `M${cx0} ${y0 - 6}V${y0 - 13}H${cx1}V${y0 - 6}`, fill: 'none', stroke: C.amber, 'stroke-width': 1.5, 'stroke-opacity': 0.8 }, svg);
      svgText(svg, (cx0 + cx1) / 2, y0 - 18, 'Readout & classical inference', { 'text-anchor': 'middle', 'font-size': 11.5, 'font-weight': 600, fill: C.amber });

      stages.forEach((st, i) => {
        const x = margin + i * (bw + gap);
        const active = i === stage;
        const done = i < stage;
        const g = makeClickable(svg, `Stage ${i + 1}: ${st.name}`, () => { stage = i; draw(); });
        g.setAttribute('aria-pressed', String(active));

        if (active) {
          el('rect', {
            x: x - 3, y: y0 - 3, width: bw + 6, height: bh + 6, rx: 9,
            fill: st.col, 'fill-opacity': 0.18,
          }, g);
        }
        el('rect', {
          x, y: y0, width: bw, height: bh, rx: 7,
          fill: st.col,
          'fill-opacity': active ? 0.94 : (done ? 0.16 : 0.08),
          stroke: st.col,
          'stroke-width': active ? 2.2 : 1.5,
          'stroke-opacity': active || done ? 1 : 0.65,
        }, g);

        svgText(g, x + bw / 2, y0 + 21, st.name, {
          'text-anchor': 'middle', 'font-size': 13, 'font-weight': 700,
          fill: active ? '#ffffff' : st.col,
        });
        svgMath(g, x + bw / 2, y0 + 42, st.tex, {
          size: 11.5, color: active ? '#ffffff' : 'var(--ink)', maxWidth: bw - 10,
        });

        if (i < 5) {
          const ax1 = x + bw + 2, ax2 = x + bw + gap - 2, ay = y0 + bh / 2;
          const acol = i < stage ? st.col : 'var(--line-strong)';
          el('line', { x1: ax1, y1: ay, x2: ax2 - 4, y2: ay, stroke: acol, 'stroke-width': 1.8 }, svg);
          el('polygon', { points: `${ax2},${ay} ${ax2 - 5},${ay - 3.5} ${ax2 - 5},${ay + 3.5}`, fill: acol }, svg);
        }
      });

      const fx = margin + 4 * (bw + gap) + bw / 2;
      const tx = margin + bw / 2;
      const fy = y0 + bh + 18;
      el('path', {
        d: `M${fx} ${y0 + bh + 2}V${fy}H${tx}V${y0 + bh + 6}`,
        fill: 'none', stroke: stage >= 4 ? C.amber : 'var(--muted)',
        'stroke-width': stage >= 4 ? 1.6 : 1.2, 'stroke-dasharray': '5 4', 'stroke-opacity': stage >= 4 ? 0.9 : 0.45,
      }, svg);
      el('polygon', {
        points: `${tx},${y0 + bh + 2} ${tx - 4},${y0 + bh + 8} ${tx + 4},${y0 + bh + 8}`,
        fill: stage >= 4 ? C.amber : 'var(--muted)', 'fill-opacity': stage >= 4 ? 0.9 : 0.45,
      }, svg);
      svgMath(svg, (fx + tx) / 2, fy - 7, 'R\\text{ independent runs (or feedback)}', { size: 10.5, color: stage >= 4 ? C.amber : 'var(--muted)' });

      const baseY = stage <= 2 ? 226 : 262;
      const maxBar = stage <= 2 ? 62 : 94;
      const vals = ampsByStage[stage];
      const maxV = stage >= 4 ? 30 : 1;
      const barW = 50, barGap = 24, startX = (W - (8 * barW + 7 * barGap)) / 2;

      el('rect', {
        x: startX - 20, y: 128, width: W - 2 * (startX - 20), height: 170, rx: 8,
        fill: stages[stage].col, 'fill-opacity': 0.04,
        stroke: stages[stage].col, 'stroke-opacity': 0.22, 'stroke-width': 1,
      }, svg);

      el('line', { x1: startX - 10, y1: baseY, x2: W - startX + 10, y2: baseY, stroke: 'var(--line-strong)', 'stroke-width': 1 }, svg);
      if (stage <= 2) {
        svgText(svg, startX - 6, 148, 'Signed amplitudes', { 'font-size': 12, 'font-weight': 600, fill: stages[stage].col });
        svgMath(svg, startX + 114, 144, '\\psi_x', { size: 13, anchor: 'start', color: stages[stage].col });
      } else if (stage === 3) {
        svgText(svg, startX - 6, 148, 'Single-shot collapse', { 'font-size': 12, 'font-weight': 600, fill: C.violet });
      } else {
        svgText(svg, startX - 6, 148, 'Empirical histogram', { 'font-size': 12, 'font-weight': 600, fill: stages[stage].col });
        svgMath(svg, startX + 124, 144, '(R=30)', { size: 12, anchor: 'start', color: stages[stage].col });
      }

      vals.forEach((v, i) => {
        const bx = startX + i * (barW + barGap);
        const h = (v / maxV) * maxBar;
        const isTarget = i === target;
        const fill = isTarget
          ? (stage >= 4 ? C.coral : stage === 3 ? C.violet : C.emerald)
          : (v < 0 ? C.magenta : C.cyan);
        el('rect', {
          x: bx, y: h >= 0 ? baseY - h : baseY, width: barW, height: Math.abs(h), rx: 3,
          fill, 'fill-opacity': isTarget ? 0.92 : 0.65,
        }, svg);

        const bits = i.toString(2).padStart(3, '0');
        svgMath(svg, bx + barW / 2, 282, `\\ket{${bits}}`, {
          size: 12, color: isTarget ? fill : 'var(--muted)', maxWidth: barW + 12,
        });

        if (Math.abs(v) > 0.001) {
          const lbl = stage >= 4 ? String(v) : (v > 0 ? `+${v.toFixed(2)}` : v.toFixed(2));
          svgText(svg, bx + barW / 2, h >= 0 ? baseY - h - 6 : baseY - h + 13, lbl, {
            'text-anchor': 'middle', 'font-size': 11, 'font-weight': isTarget ? 700 : 500,
            'font-family': 'ui-monospace, monospace', fill: isTarget ? fill : 'var(--ink-soft)',
          });
        }
      });

      setReadout(readout, descriptions[stage]);
    }
    draw();
  }

  // --- 2. Phase kickback (|->) vs Which-path record (|0>) (live circuit + clickable slices) ---
  function initKickback(fig) {
    const W = 720, H = 348;
    const svg = fig.querySelector('svg.qa-demo-svg');
    const readout = fig.querySelector('.qa-demo-readout');
    const modeSel = fig.querySelector('[data-control="mode"]');
    const fnSel = fig.querySelector('[data-control="fn"]');

    const fns = {
      '00': [0, 0, 'constant (\\(d=0\\))'],
      '01': [0, 1, 'balanced (\\(d=1\\))'],
      '10': [1, 0, 'balanced (\\(d=1\\))'],
      '11': [1, 1, 'constant (\\(d=0\\))'],
    };
    let step = 2;

    function compute() {
      const [f0, f1, desc] = fns[fnSel.value];
      const kick = modeSel.value === 'minus';
      if (kick) {
        const s0 = f0 ? -1 : 1, s1 = f1 ? -1 : 1;
        if (step === 0) return { kick, texLabels: ['\\ket{0}\\ket{-}', '\\ket{1}\\ket{-}'], amps: [0.707, 0.707], p0: 0.5, p1: 0.5, note: 'After initial \\(H\\): uniform superposition \\(\\ket{+}\\ket{-}\\).' };
        if (step === 1) return { kick, texLabels: ['\\ket{0}\\ket{-}', '\\ket{1}\\ket{-}'], amps: [0.707 * s0, 0.707 * s1], p0: 0.5, p1: 0.5, note: `After \\(U_f\\): phase kickback writes signs \\((${s0 > 0 ? '+' : '-'},\\,${s1 > 0 ? '+' : '-'})\\) with target \\(\\ket{-}\\) unchanged.` };
        const a0 = (s0 + s1) / 2, a1 = (s0 - s1) / 2;
        return { kick, texLabels: ['\\ket{0}\\ket{-}', '\\ket{1}\\ket{-}'], amps: [a0, a1], p0: a0 * a0, p1: a1 * a1, note: `After final \\(H\\): interference yields \\(P(0)=${a0 * a0}\\), \\(P(1)=${a1 * a1}\\) — exact readout of ${desc}.` };
      } else {
        if (step === 0) return { kick, texLabels: ['\\ket{00}', '\\ket{01}', '\\ket{10}', '\\ket{11}'], amps: [0.707, 0, 0.707, 0], p0: 0.5, p1: 0.5, note: 'After initial \\(H\\): \\(\\ket{+}\\ket{0}\\).' };
        if (step === 1) {
          const a = [0, 0, 0, 0];
          a[f0] = 0.707; a[2 + f1] = 0.707;
          return { kick, texLabels: ['\\ket{00}', '\\ket{01}', '\\ket{10}', '\\ket{11}'], amps: a, p0: 0.5, p1: 0.5, note: `After \\(U_f\\): target stores \\(\\ket{f(0)}=\\ket{${f0}}\\) and \\(\\ket{f(1)}=\\ket{${f1}}\\) — a which-path record when \\(f\\) is balanced.` };
        }
        const a = [0, 0, 0, 0];
        a[f0] += 0.5; a[2 + f0] += 0.5;
        a[f1] += 0.5; a[2 + f1] -= 0.5;
        const p0 = a[0] * a[0] + a[1] * a[1], p1 = a[2] * a[2] + a[3] * a[3];
        return { kick, texLabels: ['\\ket{00}', '\\ket{01}', '\\ket{10}', '\\ket{11}'], amps: a, p0, p1, note: `After final \\(H\\): \\(P(0)=${p0.toFixed(2)}\\), \\(P(1)=${p1.toFixed(2)}\\)${f0 !== f1 ? ' — orthogonal target records prevent cancellation.' : ' (constant leaves no record).'}` };
      }
    }

    function draw() {
      clearSvg(svg, W, H);
      const st = compute();
      const stepDefs = [
        ['1. Prepare', null, C.teal, 250],
        ['2. Oracle', 'U_f', C.blue, 412],
        ['3. Readout', 'H', C.violet, 544],
      ];

      // Top clickable step pills
      stepDefs.forEach(([txt, tex, col], i) => {
        const x = 18 + i * 164;
        const on = i === step;
        const g = makeClickable(svg, txt, () => { step = i; draw(); });
        g.setAttribute('aria-pressed', String(on));
        el('rect', {
          x, y: 10, width: 152, height: 28, rx: 14,
          fill: col, 'fill-opacity': on ? 0.95 : 0.1,
          stroke: col, 'stroke-width': on ? 1.8 : 1.2,
        }, g);
        if (tex) {
          svgText(g, x + 58, 28, txt, { 'text-anchor': 'middle', 'font-size': 12, 'font-weight': 600, fill: on ? '#ffffff' : col });
          svgMath(g, x + 114, 24, tex, { size: 12, color: on ? '#ffffff' : col });
        } else {
          svgText(g, x + 76, 28, txt, { 'text-anchor': 'middle', 'font-size': 12, 'font-weight': 600, fill: on ? '#ffffff' : col });
        }
      });

      // Middle panel: Live 2-qubit circuit adapting to target |-> vs |0>
      const y1 = 84, y2 = 132, mX = 594;
      const activeCol = stepDefs[step][2];
      el('rect', { x: 18, y: 48, width: 684, height: 106, rx: 8, fill: 'var(--paper)', stroke: 'var(--line-strong)', 'stroke-opacity': 0.55 }, svg);

      // Quantum wires & top classical double wire after measurement
      el('line', { x1: 94, y1, x2: mX, y2: y1, stroke: 'var(--ink-soft)', 'stroke-width': 1.8 }, svg);
      el('line', { x1: 94, y1: y2, x2: 632, y2: y2, stroke: 'var(--ink-soft)', 'stroke-width': 1.8 }, svg);
      el('line', { x1: mX + 18, y1: y1 - 2.5, x2: 644, y2: y1 - 2.5, stroke: C.violet, 'stroke-width': 1.5 }, svg);
      el('line', { x1: mX + 18, y1: y1 + 2.5, x2: 644, y2: y1 + 2.5, stroke: C.violet, 'stroke-width': 1.5 }, svg);

      // Input & output labels
      svgMath(svg, 82, y1, '\\ket{0}', { size: 13, anchor: 'end', color: C.teal });
      svgMath(svg, 82, y2, st.kick ? '\\ket{1}' : '\\ket{0}', { size: 13, anchor: 'end', color: st.kick ? C.teal : C.coral });
      svgMath(svg, 654, y1, st.kick ? 'd' : '0/1', { size: 13, anchor: 'start', color: C.violet });
      svgMath(svg, 642, y2, st.kick ? '\\ket{-}' : '\\ket{f(x)}', { size: 12.5, anchor: 'start', color: st.kick ? C.emerald : C.coral });

      // Clickable gate 1: Prepare H (both wires for |-> mode, top wire only for |0> mode)
      const gPrep = makeClickable(svg, 'Step 1: Prepare superposition', () => { step = 0; draw(); });
      el('rect', {
        x: 162, y: y1 - 18, width: 42, height: 36, rx: 5,
        fill: step === 0 ? C.teal : 'var(--card)', stroke: C.teal, 'stroke-width': step === 0 ? 2.2 : 1.7,
      }, gPrep);
      svgMath(gPrep, 183, y1, 'H', { size: 13.5, color: step === 0 ? '#ffffff' : C.teal });
      if (st.kick) {
        el('rect', {
          x: 162, y: y2 - 18, width: 42, height: 36, rx: 5,
          fill: step === 0 ? C.teal : 'var(--card)', stroke: C.teal, 'stroke-width': step === 0 ? 2.2 : 1.7,
        }, gPrep);
        svgMath(gPrep, 183, y2, 'H', { size: 13.5, color: step === 0 ? '#ffffff' : C.teal });
      }

      // Clickable gate 2: Oracle U_f spanning both wires
      const gUf = makeClickable(svg, 'Step 2: Oracle U_f', () => { step = 1; draw(); });
      el('rect', {
        x: 294, y: y1 - 20, width: 78, height: (y2 - y1) + 40, rx: 6,
        fill: step === 1 ? C.blue : 'var(--card)', stroke: C.blue, 'stroke-width': step === 1 ? 2.2 : 1.8,
      }, gUf);
      svgMath(gUf, 333, (y1 + y2) / 2, 'U_f', { size: 15, color: step === 1 ? '#ffffff' : C.blue });

      // Clickable gate 3: Final Hadamard + measurement meter on top wire
      const gRead = makeClickable(svg, 'Step 3: Hadamard readout', () => { step = 2; draw(); });
      el('rect', {
        x: 462, y: y1 - 18, width: 42, height: 36, rx: 5,
        fill: step === 2 ? C.violet : 'var(--card)', stroke: C.violet, 'stroke-width': step === 2 ? 2.2 : 1.7,
      }, gRead);
      svgMath(gRead, 483, y1, 'H', { size: 13.5, color: step === 2 ? '#ffffff' : C.violet });

      el('rect', {
        x: mX - 18, y: y1 - 16, width: 36, height: 32, rx: 5,
        fill: step === 2 ? C.violet : 'var(--card)', stroke: C.violet, 'stroke-width': step === 2 ? 2.2 : 1.7,
      }, gRead);
      el('path', {
        d: `M ${mX - 10} ${y1 + 6} A 10 10 0 0 1 ${mX + 10} ${y1 + 6}`,
        fill: 'none', stroke: step === 2 ? '#ffffff' : C.violet, 'stroke-width': 1.6,
      }, gRead);
      el('line', {
        x1: mX, y1: y1 + 6, x2: mX + 7, y2: y1 - 6,
        stroke: step === 2 ? '#ffffff' : C.violet, 'stroke-width': 1.6, 'stroke-linecap': 'round',
      }, gRead);

      // Active vertical slice line
      const sliceX = stepDefs[step][3];
      el('line', {
        x1: sliceX, y1: 54, x2: sliceX, y2: 150,
        stroke: activeCol, 'stroke-width': 2, 'stroke-dasharray': '5 4',
      }, svg);
      el('circle', { cx: sliceX, cy: 54, r: 4, fill: activeCol }, svg);

      // Lower-left panel: signed amplitude bars
      const baseY = 252, maxH = 60;
      const n = st.texLabels.length, bw = n === 2 ? 76 : 52, gap = n === 2 ? 44 : 24, x0 = 50;
      el('rect', { x: 18, y: 164, width: 416, height: 174, rx: 8, fill: C.blue, 'fill-opacity': 0.04, stroke: C.blue, 'stroke-opacity': 0.2 }, svg);
      el('line', { x1: x0 - 16, y1: baseY, x2: x0 + n * bw + (n - 1) * gap + 16, y2: baseY, stroke: 'var(--line-strong)', 'stroke-width': 1 }, svg);

      st.amps.forEach((a, i) => {
        const bx = x0 + i * (bw + gap);
        const h = a * maxH;
        const col = a >= 0 ? C.emerald : C.coral;
        el('rect', {
          x: bx, y: h >= 0 ? baseY - h : baseY, width: bw, height: Math.abs(h), rx: 3,
          fill: col, 'fill-opacity': 0.85,
        }, svg);
        svgMath(svg, bx + bw / 2, 324, st.texLabels[i], { size: 12.5, color: 'var(--ink)', maxWidth: bw + 18 });
        if (Math.abs(a) > 0.01) {
          svgText(svg, bx + bw / 2, h >= 0 ? baseY - h - 7 : baseY - h + 13, (a > 0 ? '+' : '') + a.toFixed(2), {
            'text-anchor': 'middle', 'font-size': 11, 'font-weight': 600, 'font-family': 'ui-monospace, monospace', fill: col,
          });
        }
      });

      // Lower-right panel: readout probabilities
      const rx = 466, ry = 192;
      el('rect', { x: 448, y: 164, width: 254, height: 174, rx: 8, fill: C.violet, 'fill-opacity': 0.04, stroke: C.violet, 'stroke-opacity': 0.22 }, svg);
      svgText(svg, rx, ry - 10, 'Input readout probabilities', { 'font-size': 12, 'font-weight': 600, fill: C.violet });
      [['P(0)', st.p0, C.blue], ['P(1)', st.p1, C.magenta]].forEach(([tex, prob, col], i) => {
        const y = ry + 6 + i * 54;
        el('rect', { x: rx, y, width: 218, height: 22, rx: 5, fill: col, 'fill-opacity': 0.1, stroke: col, 'stroke-opacity': 0.35, 'stroke-width': 1 }, svg);
        if (prob > 0.001) {
          el('rect', { x: rx, y, width: 218 * prob, height: 22, rx: 5, fill: col, 'fill-opacity': 0.88 }, svg);
        }
        svgMath(svg, rx, y + 36, `${tex} = ${(prob * 100).toFixed(0)}\\%`, { size: 12, anchor: 'start', color: col });
      });

      setReadout(readout, st.note);
    }

    modeSel.addEventListener('change', draw);
    fnSel.addEventListener('change', draw);
    draw();
  }

  // --- 3. Periodic superposition -> QFT constructive peaks ---
  function initFourier(fig) {
    const W = 720, H = 236;
    const svg = fig.querySelector('svg.qa-demo-svg');
    const readout = fig.querySelector('.qa-demo-readout');
    const periodSel = fig.querySelector('[data-control="period"]');
    const toggleBtn = fig.querySelector('[data-action="toggle"]');

    const N = 16;
    let isQft = true;

    function build() {
      clearSvg(svg, W, H);
      const r = Number(periodSel.value);
      const stepK = N / r;
      const bw = 28, gap = 13, startX = (W - (N * bw + (N - 1) * gap)) / 2;
      const baseY = 180, maxH = 114;
      const accent = isQft ? C.violet : C.cyan;

      el('rect', { x: 14, y: 8, width: W - 28, height: H - 16, rx: 8, fill: accent, 'fill-opacity': 0.04, stroke: accent, 'stroke-opacity': 0.22 }, svg);

      if (!isQft) {
        svgText(svg, startX, 32, 'Before QFT: periodic superposition', { 'font-size': 12.5, 'font-weight': 600, fill: C.cyan });
        svgMath(svg, startX + 225, 28, `(r=${r},\\; N=16)`, { size: 12.5, anchor: 'start', color: C.teal });
      } else {
        svgText(svg, startX, 32, 'After QFT: constructive peaks at multiples of', { 'font-size': 12.5, 'font-weight': 600, fill: C.violet });
        svgMath(svg, startX + 286, 28, `N/r = ${stepK}`, { size: 12.5, anchor: 'start', color: C.magenta });
      }

      el('line', { x1: startX - 10, y1: baseY, x2: W - startX + 10, y2: baseY, stroke: 'var(--line-strong)', 'stroke-width': 1 }, svg);

      for (let i = 0; i < N; i++) {
        const isPeak = isQft ? (i % stepK === 0) : (i % r === 0);
        const amp = isQft ? (isPeak ? Math.sqrt(1 / r) : 0) : (isPeak ? Math.sqrt(r / N) : 0);
        const prob = amp * amp;
        const h = Math.min(maxH, prob * maxH * (r === 2 ? 1.8 : r === 4 ? 3.2 : 5.2));
        const bx = startX + i * (bw + gap);

        if (isPeak) {
          el('rect', { x: bx - 3, y: baseY - maxH - 4, width: bw + 6, height: maxH + 4, rx: 4, fill: accent, 'fill-opacity': 0.08 }, svg);
        }
        const barCol = isQft ? (i === 0 ? C.violet : C.magenta) : C.cyan;
        const rect = el('rect', {
          x: bx, y: baseY - h, width: bw, height: h, rx: 3,
          fill: barCol, 'fill-opacity': isPeak ? 0.9 : 0.2,
        }, svg);
        rect.style.transition = reduced.matches ? 'none' : 'y 320ms ease, height 320ms ease, fill 220ms ease';

        svgText(svg, bx + bw / 2, baseY + 16, String(i), {
          'text-anchor': 'middle', 'font-size': 11, 'font-weight': isPeak ? 700 : 400,
          'font-family': 'ui-monospace, monospace', fill: isPeak ? barCol : 'var(--muted)',
        });
      }
      svgMath(svg, W / 2, baseY + 38, isQft ? '\\text{Frequency index } k' : '\\text{Input basis index } x', { size: 12, color: accent });

      const peaks = Array.from({ length: r }, (_, j) => j * stepK).join(',\\,');
      const inputs = Array.from({ length: stepK }, (_, j) => j * r).join(',\\,');
      setReadout(readout, isQft
        ? `QFT concentrates \\(100\\%\\) probability onto \\(k\\in\\{${peaks}\\}\\) (spacing \\(N/r=${stepK}\\)), revealing \\(r=${r}\\).`
        : `Period \\(r=${r}\\): uniform amplitude sits on \\(x\\in\\{${inputs}\\}\\).`);
    }

    toggleBtn.addEventListener('click', () => {
      isQft = !isQft;
      toggleBtn.textContent = isQft ? 'Show before QFT' : 'Apply QFT →';
      build();
    });
    periodSel.addEventListener('change', build);
    build();
  }

  // --- 4. Two-reflection planar rotation (Amplitude Amplification) ---
  function initRotation(fig) {
    const W = 720, H = 252;
    const svg = fig.querySelector('svg.qa-demo-svg');
    const readout = fig.querySelector('.qa-demo-readout');
    const probSel = fig.querySelector('[data-control="prob"]');
    let k = 0;

    function draw() {
      clearSvg(svg, W, H);
      const prob0 = Number(probSel.value);
      const theta = Math.asin(Math.sqrt(prob0));
      const optK = Math.max(1, Math.round(Math.PI / (4 * theta) - 0.5));
      const angle = (2 * k + 1) * theta;
      const succ = Math.sin(angle) ** 2;

      const cx = 134, cy = 204, R = 146;
      // Soft tinted quadrant backdrop
      el('path', {
        d: `M ${cx} ${cy} L ${cx + R} ${cy} A ${R} ${R} 0 0 0 ${cx} ${cy - R} Z`,
        fill: C.blue, 'fill-opacity': 0.06,
      }, svg);
      el('path', {
        d: `M ${cx} ${cy - R} A ${R} ${R} 0 0 1 ${cx + R} ${cy}`,
        fill: 'none', stroke: C.blue, 'stroke-opacity': 0.4, 'stroke-width': 1.4,
      }, svg);
      el('line', { x1: cx - 16, y1: cy, x2: cx + R + 22, y2: cy, stroke: 'var(--line-strong)', 'stroke-width': 1.3 }, svg);
      el('line', { x1: cx, y1: cy + 16, x2: cx, y2: cy - R - 20, stroke: C.emerald, 'stroke-width': 1.5 }, svg);

      svgMath(svg, cx + R + 28, cy, '\\ket{\\text{bad}}', { size: 12.5, anchor: 'start', color: 'var(--muted)' });
      svgMath(svg, cx, cy - R - 32, '\\ket{\\text{good}}', { size: 12.5, anchor: 'middle', color: C.emerald });

      // Initial state |s> dashed coral reference
      el('line', {
        x1: cx, y1: cy, x2: cx + Math.cos(theta) * R, y2: cy - Math.sin(theta) * R,
        stroke: C.amber, 'stroke-width': 1.5, 'stroke-dasharray': '4 4',
      }, svg);

      for (let j = 0; j < k; j++) {
        const aj = (2 * j + 1) * theta;
        el('line', {
          x1: cx, y1: cy, x2: cx + Math.cos(aj) * R, y2: cy - Math.sin(aj) * R,
          stroke: C.violet, 'stroke-opacity': 0.28, 'stroke-width': 1.3,
        }, svg);
      }

      const vx = cx + Math.cos(angle) * R, vy = cy - Math.sin(angle) * R;
      const vcol = k > optK ? C.coral : (succ > 0.85 ? C.emerald : C.blue);
      el('line', { x1: cx, y1: cy, x2: vx, y2: vy, stroke: vcol, 'stroke-width': 3, 'stroke-linecap': 'round' }, svg);
      el('circle', { cx: vx, cy: vy, r: 9, fill: vcol, 'fill-opacity': 0.2 }, svg);
      el('circle', { cx: vx, cy: vy, r: 5, fill: vcol }, svg);

      // Right: shaded success probability curve
      const rx = 382, ry = 204, rw = 304, rh = 136;
      const maxK = Math.max(8, optK * 2 + 1);
      el('rect', { x: rx - 14, y: ry - rh - 34, width: rw + 28, height: rh + 66, rx: 8, fill: C.violet, 'fill-opacity': 0.04, stroke: C.violet, 'stroke-opacity': 0.2 }, svg);
      el('path', { d: `M ${rx} ${ry - rh} V ${ry} H ${rx + rw}`, fill: 'none', stroke: 'var(--line-strong)', 'stroke-width': 1.1 }, svg);
      svgText(svg, rx, ry - rh - 14, 'Success probability', { 'font-size': 12, 'font-weight': 600, fill: C.violet });
      svgMath(svg, rx + 124, ry - rh - 18, '\\sin^2\\big((2k+1)\\theta\\big)', { size: 12.5, anchor: 'start', color: C.violet });

      const pts = [];
      for (let j = 0; j <= maxK; j++) {
        const px = rx + (j / maxK) * rw;
        const py = ry - (Math.sin((2 * j + 1) * theta) ** 2) * rh;
        pts.push(`${j === 0 ? 'M' : 'L'} ${px.toFixed(1)} ${py.toFixed(1)}`);
      }
      el('path', { d: `${pts.join(' ')} L ${rx + rw} ${ry} L ${rx} ${ry} Z`, fill: C.blue, 'fill-opacity': 0.1 }, svg);
      el('path', { d: pts.join(' '), fill: 'none', stroke: C.blue, 'stroke-width': 2.2 }, svg);

      // Optimal k* vertical guide
      const ox = rx + (optK / maxK) * rw;
      el('line', { x1: ox, y1: ry - rh, x2: ox, y2: ry, stroke: C.emerald, 'stroke-width': 1.2, 'stroke-dasharray': '3 3' }, svg);

      // Clickable step dots along the curve (k = 0..maxK)
      for (let j = 0; j <= maxK; j++) {
        const px = rx + (j / maxK) * rw;
        const py = ry - (Math.sin((2 * j + 1) * theta) ** 2) * rh;
        const isCur = j === k;
        const g = makeClickable(svg, `Iteration k = ${j}`, () => { k = j; draw(); });
        g.setAttribute('aria-pressed', String(isCur));
        el('circle', { cx: px, cy: py, r: 12, fill: 'transparent' }, g);
        if (isCur) {
          el('circle', { cx: px, cy: py, r: 9.5, fill: vcol, 'fill-opacity': 0.22 }, g);
        }
        el('circle', {
          class: 'qa-pt', cx: px, cy: py, r: isCur ? 5.8 : 4,
          fill: isCur ? vcol : (j === optK ? C.emerald : C.blue),
          stroke: '#ffffff', 'stroke-width': 1.3,
        }, g);
      }

      svgMath(svg, rx, ry + 18, 'k=0', { size: 11, color: 'var(--muted)' });
      svgMath(svg, ox, ry + 18, `k^*\\approx ${optK}`, { size: 11, color: C.emerald });
      svgMath(svg, rx + rw, ry + 18, `k=${maxK}`, { size: 11, color: 'var(--muted)' });

      setReadout(readout, `\\(p=1/${Math.round(1 / prob0)}\\) (\\(\\theta=${(theta * 180 / Math.PI).toFixed(1)}^\\circ\\)) · step \\(k=${k}\\) · success \\(=${(succ * 100).toFixed(1)}\\%\\) (optimal \\(k^*=${optK}\\)${k > optK ? ' — overshooting!' : ''}).`);
    }

    probSel.addEventListener('change', () => { k = 0; draw(); });
    draw();
  }

  // --- 5. Interactive visual of the 5 computational task output types ---
  function initTasks(fig) {
    const W = 720, H = 236;
    const svg = fig.querySelector('svg.qa-demo-svg');
    const readout = fig.querySelector('.qa-demo-readout');
    const btns = [...fig.querySelectorAll('[data-task]')];

    const marked = new Set([2, 5, 6]); // 3 of 8 items marked (p = 3/8 = 0.375)
    const meta = {
      decision: {
        col: C.blue,
        title: 'Decision problem',
        note: '<strong>Decision problem:</strong> given an instance (here \\(f:\\{0,1\\}^n\\to\\{0,1\\}\\)) and a yes/no property, output one bit \\(b\\in\\{0,1\\}\\) answering whether the property holds (e.g., \\(\\exists x:\\,f(x)=1\\)), correct with probability \\(\\ge 1-\\delta\\).',
      },
      search: {
        col: C.emerald,
        title: 'Search problem',
        note: '<strong>Search problem:</strong> given a checkable condition \\(f(x)=1\\), output a valid witness \\(x^*\\in\\{0,1\\}^n\\) satisfying \\(f(x^*)=1\\)—or report that none exists—with probability \\(\\ge 1-\\delta\\).',
      },
      estimation: {
        col: C.amber,
        title: 'Estimation problem',
        note: '<strong>Estimation problem:</strong> given a target real quantity \\(p\\) (here \\(p=2^{-n}\\sum_x f(x)=3/8\\)), tolerance \\(\\epsilon&gt;0\\), and failure bound \\(\\delta\\), output a number \\(\\tilde{p}\\) with \\(|\\tilde{p}-p|\\le\\epsilon\\) with probability \\(\\ge 1-\\delta\\).',
      },
      sampling: {
        col: C.violet,
        title: 'Sampling problem',
        note: '<strong>Sampling problem:</strong> given a target distribution \\(q(x)\\) over \\(\\{0,1\\}^n\\) (here uniform on marked inputs), output a random string \\(x\\) from a distribution \\(\\tilde{q}\\) satisfying \\(\\tfrac{1}{2}\\sum_x|\\tilde{q}(x)-q(x)|\\le\\epsilon\\).',
      },
      state: {
        col: C.indigo,
        title: 'Quantum state preparation',
        note: '<strong>Quantum state preparation:</strong> prepare a register in a state \\(\\ket{\\tilde{v}}\\) close to a target \\(\\ket{v}=\\sum_x v_x\\ket{x}\\) (\\(\\|\\ket{\\tilde{v}}-\\ket{v}\\|\\le\\epsilon\\)) for input to a subsequent unitary \\(U_2\\)—not a classical printout of its \\(2^n\\) amplitudes.',
      },
    };

    let current = 'decision';

    function draw() {
      clearSvg(svg, W, H);
      const m = meta[current];
      const col = m.col;

      // Left panel: shared 8-element domain {000..111} with 3 marked items (010, 101, 110)
      el('rect', { x: 14, y: 12, width: 252, height: 212, rx: 8, fill: C.teal, 'fill-opacity': 0.04, stroke: C.teal, 'stroke-opacity': 0.25 }, svg);
      svgText(svg, 28, 34, 'Same 8-input domain', { 'font-size': 12, 'font-weight': 700, fill: C.teal });
      svgMath(svg, 174, 30, 'f(x)\\in\\{0,1\\}', { size: 11.5, anchor: 'start', color: 'var(--muted)' });

      for (let i = 0; i < 8; i++) {
        const row = Math.floor(i / 2), cIdx = i % 2;
        const bx = 28 + cIdx * 116, by = 48 + row * 40;
        const isM = marked.has(i);
        const isPick = current === 'search' && i === 5;
        el('rect', {
          x: bx, y: by, width: 104, height: 30, rx: 6,
          fill: isPick ? C.emerald : (isM ? C.emerald : 'var(--paper)'),
          'fill-opacity': isPick ? 0.92 : (isM ? 0.16 : 1),
          stroke: isM ? C.emerald : 'var(--line-strong)',
          'stroke-width': isPick ? 2.2 : 1.2,
        }, svg);
        const bits = i.toString(2).padStart(3, '0');
        svgText(svg, bx + 32, by + 19, bits, {
          'text-anchor': 'middle', 'font-size': 12, 'font-weight': isM ? 700 : 500,
          'font-family': 'ui-monospace, monospace', fill: isPick ? '#ffffff' : (isM ? C.emerald : 'var(--muted)'),
        });
        svgMath(svg, bx + 78, by + 15, isM ? '1' : '0', {
          size: 11.5, color: isPick ? '#ffffff' : (isM ? C.emerald : 'var(--muted)'),
        });
      }

      // Connecting arrow from domain to output panel
      el('line', { x1: 272, y1: 118, x2: 318, y2: 118, stroke: col, 'stroke-width': 2.2 }, svg);
      el('polygon', { points: '324,118 315,113 315,123', fill: col }, svg);

      // Right panel: visual meaning of the selected output type
      const rx = 330, rw = 376;
      el('rect', { x: rx, y: 12, width: rw, height: 212, rx: 8, fill: col, 'fill-opacity': 0.05, stroke: col, 'stroke-opacity': 0.3 }, svg);
      svgText(svg, rx + 16, 34, m.title, { 'font-size': 13, 'font-weight': 700, fill: col });

      if (current === 'decision') {
        // Funnel lines from left edge into one glowing YES/NO bit badge
        [68, 102, 136, 170].forEach(y => {
          el('path', { d: `M ${rx + 18} ${y} C ${rx + 90} ${y} ${rx + 100} 118 ${rx + 152} 118`, fill: 'none', stroke: col, 'stroke-opacity': 0.35, 'stroke-width': 1.6 }, svg);
        });
        el('circle', { cx: rx + 210, cy: 118, r: 46, fill: col, 'fill-opacity': 0.14 }, svg);
        el('circle', { cx: rx + 210, cy: 118, r: 36, fill: col }, svg);
        svgText(svg, rx + 210, 114, 'YES', { 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: '#ffffff' });
        svgMath(svg, rx + 210, 132, '1\\text{ bit}', { size: 11, color: '#ffffff' });
        svgMath(svg, rx + 210, 186, '\\Pr[\\text{correct}]\\ge 1-\\delta', { size: 12.5, color: col });
      } else if (current === 'search') {
        // Witness card + verification badge
        el('rect', { x: rx + 30, y: 74, width: 136, height: 74, rx: 10, fill: C.emerald, 'fill-opacity': 0.14, stroke: C.emerald, 'stroke-width': 2 }, svg);
        svgText(svg, rx + 98, 98, 'Witness output', { 'text-anchor': 'middle', 'font-size': 11.5, 'font-weight': 600, fill: C.emerald });
        svgMath(svg, rx + 98, 124, 'x^* = 101', { size: 15, color: 'var(--ink)' });

        el('line', { x1: rx + 172, y1: 111, x2: rx + 214, y2: 111, stroke: C.emerald, 'stroke-width': 2 }, svg);
        el('polygon', { points: `${rx + 220},111 ${rx + 212},106 ${rx + 212},116`, fill: C.emerald }, svg);

        el('rect', { x: rx + 226, y: 74, width: 124, height: 74, rx: 10, fill: C.emerald }, svg);
        svgText(svg, rx + 288, 98, '1-query check', { 'text-anchor': 'middle', 'font-size': 11.5, 'font-weight': 600, fill: '#ffffff' });
        svgMath(svg, rx + 288, 124, 'f(101)=1\\;\\checkmark', { size: 13, color: '#ffffff' });
        svgText(svg, rx + 188, 184, 'Any marked item succeeds; false outputs are caught immediately.', { 'text-anchor': 'middle', 'font-size': 11.5, fill: 'var(--muted)' });
      } else if (current === 'estimation') {
        // Number line [0, 1] with true p = 0.375, tolerance band [p-eps, p+eps], and estimate p-tilde
        const lx = rx + 30, lw = 316, ly = 122;
        el('line', { x1: lx, y1: ly, x2: lx + lw, y2: ly, stroke: 'var(--line-strong)', 'stroke-width': 2 }, svg);
        [0, 0.25, 0.5, 0.75, 1].forEach(v => {
          const x = lx + v * lw;
          el('line', { x1: x, y1: ly - 5, x2: x, y2: ly + 5, stroke: 'var(--muted)', 'stroke-width': 1.2 }, svg);
          svgText(svg, x, ly + 22, v.toFixed(2), { 'text-anchor': 'middle', 'font-size': 10.5, 'font-family': 'ui-monospace, monospace', fill: 'var(--muted)' });
        });
        const px = lx + 0.375 * lw, epsW = 0.10 * lw;
        el('rect', { x: px - epsW, y: ly - 22, width: 2 * epsW, height: 44, rx: 6, fill: C.amber, 'fill-opacity': 0.2, stroke: C.amber, 'stroke-width': 1.4, 'stroke-dasharray': '4 3' }, svg);
        el('line', { x1: px, y1: ly - 26, x2: px, y2: ly + 26, stroke: C.emerald, 'stroke-width': 2.2 }, svg);
        svgMath(svg, px, ly - 38, 'p = 3/8', { size: 12, color: C.emerald });
        const estX = lx + 0.415 * lw;
        el('circle', { cx: estX, cy: ly, r: 6.5, fill: C.amber }, svg);
        svgMath(svg, estX + 34, ly - 38, '\\tilde{p}', { size: 13, color: C.amber });
        svgMath(svg, rx + rw / 2, 188, '|\\tilde{p}-p|\\le\\epsilon\\quad(\\text{prob. }\\ge 1-\\delta)', { size: 12, color: C.amber });
      } else if (current === 'sampling') {
        // Target distribution q(x) bars + stochastic sample drops
        const sx = rx + 26, bw = 32, gap = 10, baseY = 174;
        const probs = [0.02, 0.02, 0.30, 0.02, 0.02, 0.31, 0.29, 0.02];
        const drops = [2, 5, 6, 5, 2, 6, 5];
        el('line', { x1: sx - 6, y1: baseY, x2: rx + rw - 18, y2: baseY, stroke: 'var(--line-strong)', 'stroke-width': 1 }, svg);
        probs.forEach((pr, i) => {
          const x = sx + i * (bw + gap), h = pr * 320;
          const isM = marked.has(i);
          el('rect', { x, y: baseY - h, width: bw, height: h, rx: 3, fill: isM ? C.violet : 'var(--muted)', 'fill-opacity': isM ? 0.78 : 0.25 }, svg);
          svgText(svg, x + bw / 2, baseY + 14, i.toString(2).padStart(3, '0'), { 'text-anchor': 'middle', 'font-size': 9.5, 'font-family': 'ui-monospace, monospace', fill: isM ? C.violet : 'var(--muted)' });
        });
        drops.forEach((idx, j) => {
          const x = sx + idx * (bw + gap) + bw / 2 + ((j % 3) - 1) * 7;
          const y = baseY - 22 - (j % 3) * 20;
          el('circle', { cx: x, cy: y, r: 4, fill: C.magenta, stroke: '#ffffff', 'stroke-width': 1 }, svg);
        });
        svgMath(svg, rx + rw / 2, 206, '\\text{Draws } x\\sim q(x)\\text{ (judged by distribution)}', { size: 11.5, color: C.violet });
      } else {
        // Quantum state amplitude vector flowing directly into next unitary U_2
        const sx = rx + 24, baseY = 136;
        const amps = [0.18, -0.15, 0.52, -0.14, 0.16, 0.56, -0.52, 0.14];
        el('line', { x1: sx - 4, y1: baseY, x2: sx + 196, y2: baseY, stroke: 'var(--line-strong)', 'stroke-width': 1 }, svg);
        amps.forEach((a, i) => {
          const x = sx + i * 24, h = a * 82;
          el('rect', { x, y: h >= 0 ? baseY - h : baseY, width: 16, height: Math.abs(h), rx: 2, fill: a >= 0 ? C.indigo : C.magenta, 'fill-opacity': 0.85 }, svg);
        });
        svgMath(svg, sx + 96, 68, '\\ket{v}=\\sum_x v_x\\ket{x}', { size: 12.5, color: C.indigo });
        el('line', { x1: sx + 204, y1: 122, x2: sx + 244, y2: 122, stroke: C.indigo, 'stroke-width': 2 }, svg);
        el('polygon', { points: `${sx + 250},122 ${sx + 242},117 ${sx + 242},127`, fill: C.indigo }, svg);
        el('rect', { x: sx + 254, y: 92, width: 82, height: 60, rx: 8, fill: C.indigo }, svg);
        svgMath(svg, sx + 295, 114, 'U_2', { size: 15, color: '#ffffff' });
        svgText(svg, sx + 295, 138, 'next stage', { 'text-anchor': 'middle', 'font-size': 10.5, fill: '#ffffff' });
        svgMath(svg, rx + rw / 2, 200, '\\text{Reading all } 2^n \\text{ entries costs } \\Omega(2^n)', { size: 11.5, color: C.coral });
      }

      btns.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.task === current)));
      setReadout(readout, m.note);
    }

    btns.forEach(b => b.addEventListener('click', () => { current = b.dataset.task; draw(); }));
    draw();
  }

  // --- 1b. Quantum parallelism & bit oracle (live circuit + clickable slices) ---
  function initParallelism(fig) {
    const W = 720, H = 348;
    const svg = fig.querySelector('svg.qa-demo-svg');
    const readout = fig.querySelector('.qa-demo-readout');
    const fnSel = fig.querySelector('[data-control="pfn"]');

    const fns = {
      xor: { vals: [0, 1, 1, 0], tex: 'f(x_1x_2)=x_1\\oplus x_2' },
      and: { vals: [0, 0, 0, 1], tex: 'f(x_1x_2)=x_1\\land x_2' },
      first: { vals: [0, 0, 1, 1], tex: 'f(x_1x_2)=x_1' },
    };
    const steps = [
      ['1. Input', '\\ket{00}\\ket{0}', C.teal, 134],
      ['2. Superpose', 'H^{\\otimes 2}', C.blue, 294],
      ['3. Oracle', 'U_f', C.emerald, 466],
      ['4. Measure', '(x,f(x))', C.violet, 622],
    ];
    let step = 2;

    function draw() {
      clearSvg(svg, W, H);
      const fn = fns[fnSel.value];
      const activeCol = steps[step][2];

      // Top clickable step pills
      steps.forEach(([txt, tex, col], i) => {
        const x = 16 + i * 174;
        const on = i === step;
        const g = makeClickable(svg, txt, () => { step = i; draw(); });
        g.setAttribute('aria-pressed', String(on));
        el('rect', {
          x, y: 10, width: 162, height: 30, rx: 15,
          fill: col, 'fill-opacity': on ? 0.94 : 0.1,
          stroke: col, 'stroke-width': on ? 1.8 : 1.2,
        }, g);
        svgText(g, x + 52, 29, txt, { 'text-anchor': 'middle', 'font-size': 11.5, 'font-weight': 600, fill: on ? '#ffffff' : col });
        svgMath(g, x + 122, 25, tex, { size: 11, color: on ? '#ffffff' : col, maxWidth: 66 });
      });

      // Middle panel: Quantum circuit diagram with live vertical slice indicator
      const y1 = 84, y2 = 132;
      el('rect', { x: 16, y: 50, width: 688, height: 106, rx: 8, fill: 'var(--paper)', stroke: 'var(--line-strong)', 'stroke-opacity': 0.55 }, svg);

      // Quantum wires (left of meters) and classical double wires (right of meters)
      const mX = 548;
      el('line', { x1: 96, y1, x2: mX, y2: y1, stroke: 'var(--ink-soft)', 'stroke-width': 1.8 }, svg);
      el('line', { x1: 96, y1: y2, x2: mX, y2: y2, stroke: 'var(--ink-soft)', 'stroke-width': 1.8 }, svg);
      // 2-qubit register slash on top wire
      el('line', { x1: 112, y1: y1 + 7, x2: 122, y2: y1 - 7, stroke: 'var(--ink-soft)', 'stroke-width': 1.5 }, svg);
      svgText(svg, 124, y1 - 8, '2', { 'font-size': 10.5, 'font-weight': 600, fill: 'var(--muted)' });
      // Classical double wires after measurement
      [y1, y2].forEach(y => {
        el('line', { x1: mX + 18, y1: y - 2.5, x2: 644, y2: y - 2.5, stroke: C.violet, 'stroke-width': 1.5 }, svg);
        el('line', { x1: mX + 18, y1: y + 2.5, x2: 644, y2: y + 2.5, stroke: C.violet, 'stroke-width': 1.5 }, svg);
      });

      // Input and output wire labels
      svgMath(svg, 84, y1, '\\ket{00}', { size: 13, anchor: 'end', color: C.teal });
      svgMath(svg, 84, y2, '\\ket{0}', { size: 13, anchor: 'end', color: C.teal });
      svgMath(svg, 654, y1, 'x', { size: 13, anchor: 'start', color: C.violet });
      svgMath(svg, 654, y2, 'f(x)', { size: 13, anchor: 'start', color: C.violet });

      // Clickable gate 1: H^{\otimes 2}
      const gH = makeClickable(svg, 'Superpose: Hadamard layer', () => { step = 1; draw(); });
      el('rect', {
        x: 186, y: y1 - 20, width: 64, height: 40, rx: 5,
        fill: step === 1 ? C.blue : 'var(--card)', stroke: C.blue, 'stroke-width': step === 1 ? 2.2 : 1.7,
      }, gH);
      svgMath(gH, 218, y1, 'H^{\\otimes 2}', { size: 13, color: step === 1 ? '#ffffff' : C.blue });

      // Clickable gate 2: Oracle U_f spanning both wires
      const gU = makeClickable(svg, 'Oracle U_f', () => { step = 2; draw(); });
      el('rect', {
        x: 344, y: y1 - 20, width: 82, height: (y2 - y1) + 40, rx: 6,
        fill: step === 2 ? C.emerald : 'var(--card)', stroke: C.emerald, 'stroke-width': step === 2 ? 2.2 : 1.8,
      }, gU);
      svgMath(gU, 385, (y1 + y2) / 2, 'U_f', { size: 15, color: step === 2 ? '#ffffff' : C.emerald });

      // Clickable gate 3: Measurement meters on both wires
      const gM = makeClickable(svg, 'Measure both registers', () => { step = 3; draw(); });
      [y1, y2].forEach(y => {
        el('rect', {
          x: mX - 18, y: y - 16, width: 36, height: 32, rx: 5,
          fill: step === 3 ? C.violet : 'var(--card)', stroke: C.violet, 'stroke-width': step === 3 ? 2.2 : 1.7,
        }, gM);
        el('path', {
          d: `M ${mX - 10} ${y + 6} A 10 10 0 0 1 ${mX + 10} ${y + 6}`,
          fill: 'none', stroke: step === 3 ? '#ffffff' : C.violet, 'stroke-width': 1.6,
        }, gM);
        el('line', {
          x1: mX, y1: y + 6, x2: mX + 7, y2: y - 6,
          stroke: step === 3 ? '#ffffff' : C.violet, 'stroke-width': 1.6, 'stroke-linecap': 'round',
        }, gM);
      });

      // Active vertical slice marker across the circuit
      const sliceX = steps[step][3];
      el('line', {
        x1: sliceX, y1: 56, x2: sliceX, y2: 152,
        stroke: activeCol, 'stroke-width': 2, 'stroke-dasharray': '5 4',
      }, svg);
      el('circle', { cx: sliceX, cy: 56, r: 4, fill: activeCol }, svg);

      // Lower panel: four input-output branches |x>|y>
      el('rect', { x: 16, y: 168, width: 688, height: 170, rx: 8, fill: activeCol, 'fill-opacity': 0.04, stroke: activeCol, 'stroke-opacity': 0.22 }, svg);
      const startX = 56, bw = 132, gap = 26, baseY = 294, maxH = 88;
      el('line', { x1: 36, y1: baseY, x2: 684, y2: baseY, stroke: 'var(--line-strong)', 'stroke-width': 1 }, svg);

      const picked = 2;
      for (let i = 0; i < 4; i++) {
        const bits = i.toString(2).padStart(2, '0');
        const fx = fn.vals[i];
        const bx = startX + i * (bw + gap);
        let amp = 0, targetBit = 0, bCol = C.cyan;
        if (step === 0) { amp = i === 0 ? 1 : 0; targetBit = 0; bCol = C.teal; }
        else if (step === 1) { amp = 0.5; targetBit = 0; bCol = C.blue; }
        else if (step === 2) { amp = 0.5; targetBit = fx; bCol = fx ? C.emerald : C.cyan; }
        else { amp = i === picked ? 1 : 0; targetBit = fx; bCol = i === picked ? C.violet : 'var(--muted)'; }

        const h = amp * maxH;
        el('rect', {
          x: bx + 26, y: baseY - h, width: bw - 52, height: h, rx: 4,
          fill: bCol, 'fill-opacity': amp > 0 ? 0.88 : 0.15,
        }, svg);

        if (amp > 0) {
          svgMath(svg, bx + bw / 2, baseY - h - 12, step === 3 ? '\\text{collapsed}' : (amp === 1 ? '1' : '\\tfrac{1}{2}'), {
            size: 11.5, color: bCol,
          });
        }
        svgMath(svg, bx + bw / 2, 318, `\\ket{${bits}}\\ket{${targetBit}}`, {
          size: 12.5, color: amp > 0 ? (step === 2 && fx ? C.emerald : 'var(--ink)') : 'var(--muted)',
        });
      }

      const notes = [
        `<strong>1. Input:</strong> register starts in \\(\\ket{00}\\ket{0}\\) with \\(${fn.tex}\\).`,
        '<strong>2. Superpose:</strong> \\(H^{\\otimes 2}\\) spreads amplitude uniformly across all \\(4\\) inputs \\(\\tfrac{1}{2}\\sum_x\\ket{x}\\ket{0}\\).',
        `<strong>3. Oracle \\(U_f\\):</strong> one coherent query evaluates all \\(4\\) outputs simultaneously: \\(\\tfrac{1}{2}\\sum_x\\ket{x}\\ket{f(x)}\\) (green bars mark \\(f(x)=1\\)).`,
        `<strong>4. Measure:</strong> one measurement collapses the state to a single random pair (here \\((10,${fn.vals[picked]})\\), probability \\(1/4\\)) — parallelism alone reveals only one value.`,
      ];
      setReadout(readout, notes[step]);
    }

    fnSel.addEventListener('change', draw);
    draw();
  }

  // --- 2b. Controlled unitary & eigenphase readout (live circuit + clickable slices & eigenphases) ---
  function initCtrlU(fig) {
    const W = 720, H = 362;
    const svg = fig.querySelector('svg.qa-demo-svg');
    const readout = fig.querySelector('.qa-demo-readout');

    const phases = [
      { val: 0, tex: '\\phi=0', col: C.blue },
      { val: Math.PI / 2, tex: '\\phi=\\tfrac{\\pi}{2}', col: C.teal },
      { val: Math.PI, tex: '\\phi=\\pi', col: C.magenta },
      { val: 3 * Math.PI / 2, tex: '\\phi=\\tfrac{3\\pi}{2}', col: C.amber },
    ];
    const steps = [
      ['1. Input', '\\ket{0}\\ket{u}', C.teal, 128],
      ['2. Hadamard', 'H', C.blue, 254],
      ['3. Controlled', '\\text{c-}U', C.indigo, 412],
      ['4. Readout', 'H', C.violet, 548],
    ];
    let step = 3, pIdx = 2;

    function draw() {
      clearSvg(svg, W, H);
      const ph = phases[pIdx];
      const phi = ph.val;
      const activeCol = steps[step][2];

      // Top clickable circuit steps
      steps.forEach(([txt, tex, col], i) => {
        const x = 16 + i * 174;
        const on = i === step;
        const g = makeClickable(svg, txt, () => { step = i; draw(); });
        g.setAttribute('aria-pressed', String(on));
        el('rect', {
          x, y: 10, width: 162, height: 30, rx: 15,
          fill: col, 'fill-opacity': on ? 0.94 : 0.1,
          stroke: col, 'stroke-width': on ? 1.8 : 1.2,
        }, g);
        svgText(g, x + 54, 29, txt, { 'text-anchor': 'middle', 'font-size': 11.5, 'font-weight': 600, fill: on ? '#ffffff' : col });
        svgMath(g, x + 124, 25, tex, { size: 11, color: on ? '#ffffff' : col, maxWidth: 64 });
      });

      // Middle panel: Live controlled-U circuit with clickable gates and vertical slice line
      const y1 = 84, y2 = 132, mX = 594;
      el('rect', { x: 16, y: 48, width: 688, height: 106, rx: 8, fill: 'var(--paper)', stroke: 'var(--line-strong)', 'stroke-opacity': 0.55 }, svg);

      // Quantum wires & top classical double wire after measurement
      el('line', { x1: 94, y1, x2: mX, y2: y1, stroke: 'var(--ink-soft)', 'stroke-width': 1.8 }, svg);
      el('line', { x1: 94, y1: y2, x2: 634, y2: y2, stroke: 'var(--ink-soft)', 'stroke-width': 1.8 }, svg);
      el('line', { x1: mX + 18, y1: y1 - 2.5, x2: 644, y2: y1 - 2.5, stroke: C.violet, 'stroke-width': 1.5 }, svg);
      el('line', { x1: mX + 18, y1: y1 + 2.5, x2: 644, y2: y1 + 2.5, stroke: C.violet, 'stroke-width': 1.5 }, svg);

      // Input & output labels
      svgMath(svg, 82, y1, '\\ket{0}', { size: 13, anchor: 'end', color: C.teal });
      svgMath(svg, 82, y2, '\\ket{u}', { size: 13, anchor: 'end', color: C.teal });
      svgMath(svg, 654, y1, '0/1', { size: 12.5, anchor: 'start', color: C.violet });
      svgMath(svg, 646, y2, '\\ket{u}', { size: 13, anchor: 'start', color: C.emerald });

      // Clickable gate 1: initial H on control wire
      const gH1 = makeClickable(svg, 'Step 2: Hadamard on control qubit', () => { step = 1; draw(); });
      el('rect', {
        x: 170, y: y1 - 18, width: 42, height: 36, rx: 5,
        fill: step === 1 ? C.blue : 'var(--card)', stroke: C.blue, 'stroke-width': step === 1 ? 2.2 : 1.7,
      }, gH1);
      svgMath(gH1, 191, y1, 'H', { size: 13.5, color: step === 1 ? '#ffffff' : C.blue });

      // Clickable gate 2: Controlled-U (control dot on top wire, vertical line, U box on bottom wire)
      const gCU = makeClickable(svg, 'Step 3: Controlled unitary U', () => { step = 2; draw(); });
      const cuX = 338;
      el('line', { x1: cuX, y1, x2: cuX, y2: y2 - 19, stroke: C.indigo, 'stroke-width': step === 2 ? 2.4 : 1.9 }, gCU);
      el('circle', { cx: cuX, cy: y1, r: 5.5, fill: C.indigo }, gCU);
      el('rect', {
        x: cuX - 26, y: y2 - 19, width: 52, height: 38, rx: 5,
        fill: step === 2 ? C.indigo : 'var(--card)', stroke: C.indigo, 'stroke-width': step === 2 ? 2.2 : 1.8,
      }, gCU);
      svgMath(gCU, cuX, y2, 'U', { size: 14, color: step === 2 ? '#ffffff' : C.indigo });

      // Clickable gate 3: Final H + measurement meter on control wire
      const gRead = makeClickable(svg, 'Step 4: Hadamard readout', () => { step = 3; draw(); });
      el('rect', {
        x: 464, y: y1 - 18, width: 42, height: 36, rx: 5,
        fill: step === 3 ? C.violet : 'var(--card)', stroke: C.violet, 'stroke-width': step === 3 ? 2.2 : 1.7,
      }, gRead);
      svgMath(gRead, 485, y1, 'H', { size: 13.5, color: step === 3 ? '#ffffff' : C.violet });

      el('rect', {
        x: mX - 18, y: y1 - 16, width: 36, height: 32, rx: 5,
        fill: step === 3 ? C.violet : 'var(--card)', stroke: C.violet, 'stroke-width': step === 3 ? 2.2 : 1.7,
      }, gRead);
      el('path', {
        d: `M ${mX - 10} ${y1 + 6} A 10 10 0 0 1 ${mX + 10} ${y1 + 6}`,
        fill: 'none', stroke: step === 3 ? '#ffffff' : C.violet, 'stroke-width': 1.6,
      }, gRead);
      el('line', {
        x1: mX, y1: y1 + 6, x2: mX + 7, y2: y1 - 6,
        stroke: step === 3 ? '#ffffff' : C.violet, 'stroke-width': 1.6, 'stroke-linecap': 'round',
      }, gRead);

      // Active vertical slice line
      const sliceX = steps[step][3];
      el('line', {
        x1: sliceX, y1: 54, x2: sliceX, y2: 150,
        stroke: activeCol, 'stroke-width': 2, 'stroke-dasharray': '5 4',
      }, svg);
      el('circle', { cx: sliceX, cy: 54, r: 4, fill: activeCol }, svg);

      // Lower-left panel: clickable eigenphase selector + phasor circle
      el('rect', { x: 16, y: 164, width: 326, height: 188, rx: 8, fill: ph.col, 'fill-opacity': 0.04, stroke: ph.col, 'stroke-opacity': 0.24 }, svg);
      svgText(svg, 28, 184, 'Select eigenphase', { 'font-size': 11.5, 'font-weight': 600, fill: 'var(--muted)' });
      svgMath(svg, 142, 180, 'U\\ket{u}=e^{i\\phi}\\ket{u}', { size: 11.5, anchor: 'start', color: ph.col });

      phases.forEach((item, idx) => {
        const px = 28 + idx * 76, py = 194;
        const on = idx === pIdx;
        const g = makeClickable(svg, `Select eigenphase ${item.tex}`, () => { pIdx = idx; draw(); });
        g.setAttribute('aria-pressed', String(on));
        el('rect', {
          x: px, y: py, width: 70, height: 28, rx: 6,
          fill: item.col, 'fill-opacity': on ? 0.92 : 0.1,
          stroke: item.col, 'stroke-width': on ? 1.8 : 1.1,
        }, g);
        svgMath(g, px + 35, py + 14, item.tex, { size: 11, color: on ? '#ffffff' : item.col });
      });

      const cx = 178, cy = 290, R = 48;
      el('circle', { cx, cy, r: R, fill: ph.col, 'fill-opacity': 0.06, stroke: 'var(--line-strong)', 'stroke-width': 1.2 }, svg);
      el('line', { x1: cx - R - 10, y1: cy, x2: cx + R + 10, y2: cy, stroke: 'var(--line-strong)', 'stroke-width': 1 }, svg);
      el('line', { x1: cx, y1: cy - R - 10, x2: cx, y2: cy + R + 10, stroke: 'var(--line-strong)', 'stroke-width': 1 }, svg);
      svgMath(svg, cx + R + 18, cy, '+1', { size: 10.5, color: 'var(--muted)' });
      svgMath(svg, cx - R - 18, cy, '-1', { size: 10.5, color: 'var(--muted)' });
      svgMath(svg, cx, cy - R - 16, '+i', { size: 10.5, color: 'var(--muted)' });

      const activePhi = step >= 2 ? phi : 0;
      if (step >= 1) {
        const vx = cx + Math.cos(activePhi) * R, vy = cy - Math.sin(activePhi) * R;
        el('line', { x1: cx, y1: cy, x2: vx, y2: vy, stroke: ph.col, 'stroke-width': 2.8, 'stroke-linecap': 'round' }, svg);
        el('circle', { cx: vx, cy: vy, r: 8, fill: ph.col, 'fill-opacity': 0.22 }, svg);
        el('circle', { cx: vx, cy: vy, r: 4.8, fill: ph.col }, svg);
      } else {
        el('circle', { cx, cy, r: 5, fill: C.teal }, svg);
      }

      // Lower-right panel: control qubit readout probabilities P(0), P(1)
      el('rect', { x: 358, y: 164, width: 346, height: 188, rx: 8, fill: C.violet, 'fill-opacity': 0.04, stroke: C.violet, 'stroke-opacity': 0.22 }, svg);
      svgText(svg, 376, 188, 'Control qubit readout probabilities', { 'font-size': 12, 'font-weight': 600, fill: C.violet });

      let p0 = 1, p1 = 0;
      if (step === 0) { p0 = 1; p1 = 0; }
      else if (step === 1 || step === 2) { p0 = 0.5; p1 = 0.5; }
      else { p0 = Math.cos(phi / 2) ** 2; p1 = Math.sin(phi / 2) ** 2; }

      [['P(0)', p0, C.blue], ['P(1)', p1, C.magenta]].forEach(([tex, prob, col], i) => {
        const y = 208 + i * 56;
        el('rect', { x: 376, y, width: 308, height: 24, rx: 5, fill: col, 'fill-opacity': 0.1, stroke: col, 'stroke-opacity': 0.35 }, svg);
        if (prob > 0.001) {
          el('rect', { x: 376, y, width: 308 * prob, height: 24, rx: 5, fill: col, 'fill-opacity': 0.88 }, svg);
        }
        svgMath(svg, 376, y + 38, `${tex} = ${(prob * 100).toFixed(0)}\\%`, { size: 12, anchor: 'start', color: col });
      });
      svgMath(svg, 530, 336, step === 3 ? 'P(0)=\\cos^2(\\phi/2),\\; P(1)=\\sin^2(\\phi/2)' : '\\text{Target } \\ket{u} \\text{ stays unentangled}', { size: 11.5, color: 'var(--muted)' });

      const notes = [
        '<strong>1. Input:</strong> control qubit in \\(\\ket{0}\\) and target in eigenstate \\(\\ket{u}\\) with \\(U\\ket{u}=e^{i\\phi}\\ket{u}\\).',
        '<strong>2. Hadamard:</strong> control enters \\(\\ket{+}=\\tfrac{1}{\\sqrt{2}}(\\ket{0}+\\ket{1})\\).',
        `<strong>3. Controlled-\\(U\\):</strong> kicks eigenphase \\(e^{i\\phi}\\) onto the \\(\\ket{1}\\) branch, yielding \\(\\tfrac{1}{\\sqrt{2}}(\\ket{0}+e^{i\\phi}\\ket{1})\\ket{u}\\) with \\(${ph.tex}\\).`,
        `<strong>4. Final \\(H\\) readout:</strong> converts relative phase \\(${ph.tex}\\) into probabilities \\(P(0)=${(p0 * 100).toFixed(0)}\\%\\), \\(P(1)=${(p1 * 100).toFixed(0)}\\%\\)${phi === 0 || Math.abs(phi - Math.PI) < 0.01 ? ' — orthogonal states separated with certainty!' : '.'}`,
      ];
      setReadout(readout, notes[step]);
    }

    draw();
  }

  // --- 2c. Universality illustration (Clifford finite grid vs Clifford+T dense coverage vs Continuous) ---
  function initUniversality(fig) {
    const W = 720, H = 286;
    const svg = fig.querySelector('svg.qa-demo-svg');
    const readout = fig.querySelector('.qa-demo-readout');

    const modes = [
      { id: 'clifford', label: 'Clifford only', tex: '\\{H,S,\\text{CNOT}\\}', col: C.coral },
      { id: 'cliffordT', label: 'Clifford + T', tex: '\\{H,S,\\text{CNOT},T\\}', col: C.violet },
      { id: 'continuous', label: 'Continuous', tex: '\\{R_x,R_y,R_z,\\text{CNOT}\\}', col: C.emerald },
    ];
    const depths = [2, 4, 6, 8];
    let mode = 'cliffordT', depthIdx = 2;

    // Generate reachable single-qubit Bloch (x, z) projections from |0> under {H, S} or {H, T}
    function mul2(A, B) {
      return [
        [A[0][0] * B[0][0] + A[0][1] * B[1][0], A[0][0] * B[0][1] + A[0][1] * B[1][1]],
        [A[1][0] * B[0][0] + A[1][1] * B[1][0], A[1][0] * B[0][1] + A[1][1] * B[1][1]],
      ];
    }
    // Complex helper [re, im]
    const cAdd = (a, b) => [a[0] + b[0], a[1] + b[1]];
    const cMul = (a, b) => [a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0]];
    const invSqrt2 = 1 / Math.SQRT2;
    const applyGate = (st, g) => {
      const [a, b] = st;
      if (g === 'H') return [
        [(a[0] + b[0]) * invSqrt2, (a[1] + b[1]) * invSqrt2],
        [(a[0] - b[0]) * invSqrt2, (a[1] - b[1]) * invSqrt2],
      ];
      if (g === 'S') return [a, [-b[1], b[0]]];
      if (g === 'T') return [a, cMul([invSqrt2, invSqrt2], b)];
      return st;
    };
    const bloch = ([a, b]) => {
      // x = 2 Re(a* b), y = 2 Im(a* b), z = |a|^2 - |b|^2
      const ab = [a[0] * b[0] + a[1] * b[1], a[0] * b[1] - a[1] * b[0]];
      return [2 * ab[0], 2 * ab[1], (a[0] * a[0] + a[1] * a[1]) - (b[0] * b[0] + b[1] * b[1])];
    };

    function reachable(gateList, maxD) {
      const pts = [];
      const seen = new Set();
      let frontier = [[[1, 0], [0, 0]]];
      const add = (st) => {
        const [x, y, z] = bloch(st);
        const key = `${Math.round(x * 25)},${Math.round(y * 25)},${Math.round(z * 25)}`;
        if (!seen.has(key)) { seen.add(key); pts.push([x, y, z]); return true; }
        return false;
      };
      add(frontier[0]);
      for (let d = 0; d < maxD; d++) {
        const next = [];
        for (const st of frontier) {
          for (const g of gateList) {
            const ns = applyGate(st, g);
            if (add(ns)) next.push(ns);
          }
        }
        frontier = next.slice(0, 180);
      }
      return pts;
    }

    // Target arbitrary state on Bloch sphere (non-Clifford point)
    const target = [0.58, 0.36, 0.73]; // unit-ish vector in upper-right octant

    function draw() {
      clearSvg(svg, W, H);
      const cur = modes.find(m => m.id === mode);
      const col = cur.col;

      // Top clickable gate-set tabs
      modes.forEach((m, i) => {
        const x = 16 + i * 232, on = m.id === mode;
        const g = makeClickable(svg, m.label, () => { mode = m.id; draw(); });
        g.setAttribute('aria-pressed', String(on));
        el('rect', {
          x, y: 10, width: 220, height: 34, rx: 17,
          fill: m.col, 'fill-opacity': on ? 0.94 : 0.1,
          stroke: m.col, 'stroke-width': on ? 1.8 : 1.2,
        }, g);
        svgText(g, x + 56, 31, m.label, { 'text-anchor': 'middle', 'font-size': 11.5, 'font-weight': 700, fill: on ? '#ffffff' : m.col });
        svgMath(g, x + 158, 27, m.tex, { size: 10.5, color: on ? '#ffffff' : m.col, maxWidth: 112 });
      });

      // Left panel: Bloch sphere projection showing reachable states vs target state
      el('rect', { x: 16, y: 54, width: 320, height: 222, rx: 8, fill: col, 'fill-opacity': 0.04, stroke: col, 'stroke-opacity': 0.24 }, svg);
      const cx = 176, cy = 166, R = 86;
      // Sphere outline & equator
      el('circle', { cx, cy, r: R, fill: mode === 'continuous' ? C.emerald : col, 'fill-opacity': mode === 'continuous' ? 0.16 : 0.04, stroke: 'var(--line-strong)', 'stroke-width': 1.3 }, svg);
      el('ellipse', { cx, cy, rx: R, ry: R * 0.28, fill: 'none', stroke: 'var(--line-strong)', 'stroke-width': 1, 'stroke-dasharray': '4 3' }, svg);
      el('line', { x1: cx, y1: cy - R - 8, x2: cx, y2: cy + R + 8, stroke: 'var(--line-strong)', 'stroke-width': 1 }, svg);
      svgMath(svg, cx, cy - R - 16, '\\ket{0}', { size: 11.5, color: 'var(--muted)' });
      svgMath(svg, cx, cy + R + 16, '\\ket{1}', { size: 11.5, color: 'var(--muted)' });
      svgMath(svg, cx + R + 18, cy, '\\ket{+}', { size: 11, color: 'var(--muted)' });
      svgMath(svg, cx - R - 18, cy, '\\ket{-}', { size: 11, color: 'var(--muted)' });

      // Simple orthographic projection of Bloch (x, y, z)
      const proj = ([x, y, z]) => [cx + (x + 0.32 * y) * R, cy - (z - 0.18 * y) * R];
      const [tx, ty] = proj(target);

      let bestDist = 0, count = 0;
      if (mode === 'clifford') {
        const pts = reachable(['H', 'S'], 6);
        count = pts.length;
        bestDist = Math.min(...pts.map(p => Math.hypot(p[0] - target[0], p[1] - target[1], p[2] - target[2])));
        pts.forEach(p => {
          const [px, py] = proj(p);
          el('circle', { cx: px, cy: py, r: 4.5, fill: C.coral, stroke: '#ffffff', 'stroke-width': 1.2 }, svg);
        });
      } else if (mode === 'cliffordT') {
        const maxD = depths[depthIdx];
        const pts = reachable(['H', 'T'], maxD);
        count = pts.length;
        let bestP = pts[0];
        bestDist = Infinity;
        pts.forEach(p => {
          const d = Math.hypot(p[0] - target[0], p[1] - target[1], p[2] - target[2]);
          if (d < bestDist) { bestDist = d; bestP = p; }
          const [px, py] = proj(p);
          el('circle', { cx: px, cy: py, r: maxD >= 6 ? 2.1 : 3.0, fill: C.violet, 'fill-opacity': 0.72 }, svg);
        });
        // Highlight closest approximation & epsilon circle around target
        const [bx, by] = proj(bestP);
        el('circle', { cx: tx, cy: ty, r: Math.max(8, bestDist * R), fill: C.emerald, 'fill-opacity': 0.12, stroke: C.emerald, 'stroke-width': 1.2, 'stroke-dasharray': '3 3' }, svg);
        el('circle', { cx: bx, cy: by, r: 4.5, fill: C.blue, stroke: '#ffffff', 'stroke-width': 1.2 }, svg);
      } else {
        bestDist = 0;
        count = Infinity;
        el('circle', { cx: tx, cy: ty, r: 10, fill: C.emerald, 'fill-opacity': 0.25 }, svg);
      }

      // Target state marker (gold/emerald star dot)
      el('circle', { cx: tx, cy: ty, r: 5.5, fill: C.emerald, stroke: '#ffffff', 'stroke-width': 1.6 }, svg);
      svgMath(svg, tx + 22, ty - 10, '\\ket{\\psi^*}', { size: 12, color: C.emerald });

      // Right panel: depth selector (for Clifford+T) & universality summary
      el('rect', { x: 352, y: 54, width: 352, height: 222, rx: 8, fill: 'var(--paper)', stroke: 'var(--line-strong)', 'stroke-opacity': 0.6 }, svg);
      svgText(svg, 370, 78, cur.label + ' reachability', { 'font-size': 13, 'font-weight': 700, fill: col });

      if (mode === 'cliffordT') {
        svgText(svg, 370, 102, 'Select circuit depth (number of H, T gates):', { 'font-size': 11.5, fill: 'var(--muted)' });
        depths.forEach((d, idx) => {
          const dx = 370 + idx * 80, dy = 112;
          const on = idx === depthIdx;
          const g = makeClickable(svg, `Depth ${d}`, () => { depthIdx = idx; draw(); });
          g.setAttribute('aria-pressed', String(on));
          el('rect', {
            x: dx, y: dy, width: 72, height: 28, rx: 6,
            fill: C.violet, 'fill-opacity': on ? 0.94 : 0.1,
            stroke: C.violet, 'stroke-width': on ? 1.8 : 1.1,
          }, g);
          svgMath(g, dx + 36, dy + 14, `d=${d}`, { size: 11.5, color: on ? '#ffffff' : C.violet });
        });
      }

      const infoY = mode === 'cliffordT' ? 168 : 114;
      const reachTex = mode === 'continuous'
        ? '\\text{Reachable states: entire Bloch sphere (exact)}'
        : `\\text{Distinct states shown: } ${count}`;
      svgMath(svg, 370, infoY, reachTex, { size: 12, anchor: 'start', color: 'var(--ink)' });

      const errTex = mode === 'continuous'
        ? '\\text{Approximation error: } \\epsilon = 0'
        : `\\text{Closest distance to } \\ket{\\psi^*}:\\; \\epsilon \\approx ${bestDist.toFixed(2)}`;
      svgMath(svg, 370, infoY + 28, errTex, { size: 12, anchor: 'start', color: mode === 'clifford' ? C.coral : C.emerald });

      const scaleTex = mode === 'clifford'
        ? '\\text{Finite group (Gottesman–Knill: classically simulable)}'
        : mode === 'cliffordT'
          ? '\\text{Dense in } SU(2):\\; O(\\operatorname{polylog}(1/\\epsilon)) \\text{ gates}'
          : '\\text{Exact synthesis in finite continuous rotations + CNOT}';
      svgMath(svg, 370, infoY + 58, scaleTex, { size: 11.5, anchor: 'start', color: col, maxWidth: 320 });

      const notes = {
        clifford: '<strong>Clifford only (not universal):</strong> \\(\\{H,S\\}\\) generates only \\(6\\) stabilizer states on the Bloch sphere—it can never approach an arbitrary target \\(\\ket{\\psi^*}\\).',
        cliffordT: `<strong>Clifford + \\(T\\) (approximately universal):</strong> at depth \\(d=${depths[depthIdx]}\\), \\(${count}\\) distinct states cover the sphere and approach \\(\\ket{\\psi^*}\\) to within \\(\\epsilon\\approx ${bestDist.toFixed(2)}\\); Solovay–Kitaev shrinks \\(\\epsilon\\) exponentially with gate count.`,
        continuous: '<strong>Continuous universal set:</strong> arbitrary single-qubit rotations plus CNOT hit any target \\(\\ket{\\psi^*}\\) exactly (\\(\\epsilon=0\\)) in finitely many gates.',
      };
      setReadout(readout, notes[mode]);
    }

    draw();
  }

  hosts.forEach(fig => {
    const kind = fig.dataset.demo;
    if (kind === 'pipeline') initPipeline(fig);
    else if (kind === 'tasks') initTasks(fig);
    else if (kind === 'parallelism') initParallelism(fig);
    else if (kind === 'kickback') initKickback(fig);
    else if (kind === 'ctrl-u') initCtrlU(fig);
    else if (kind === 'universality') initUniversality(fig);
    else if (kind === 'fourier') initFourier(fig);
    else if (kind === 'rotation') initRotation(fig);
  });
})();
