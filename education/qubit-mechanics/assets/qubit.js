/* Interactive figures for Qubit Mechanics.
   Each figure is a <figure data-qm="kind">. qm_figures.py draws its initial state as static SVG; this script
   redraws the layer marked data-layer="dynamic" from the same formulas whenever a control changes, and runs the
   animations. Labels that need TeX are static groups (data-tag) that the script only moves. Readouts are plain
   text, as the site's rule for script-written numbers asks. */
(() => {
  const RAD = Math.PI / 180;
  const f = x => x.toFixed(1);
  const n3 = x => (Math.abs(x) < 5e-4 ? 0 : x).toFixed(3);
  const n2 = x => (Math.abs(x) < 5e-3 ? 0 : x).toFixed(2);
  const clamp = (x, lo, hi) => Math.max(lo, Math.min(hi, x));
  const lerp = (a, b, s) => a + (b - a) * s;
  const ease = s => s < 0.5 ? 2 * s * s : 1 - 2 * (1 - s) * (1 - s);

  function arrow(x1, y1, x2, y2, cls, head = 9) {
    const dx = x2 - x1, dy = y2 - y1, n = Math.hypot(dx, dy);
    if (n < 1) return '';
    const ux = dx / n, uy = dy / n, h = Math.min(head, n * 0.6);
    const bx = x2 - ux * h, by = y2 - uy * h, px = -uy * h * 0.45, py = ux * h * 0.45;
    return `<line class="qm-shaft ${cls}" x1="${f(x1)}" y1="${f(y1)}" x2="${f(bx)}" y2="${f(by)}"/>` +
      `<polygon class="qm-head ${cls}" points="${f(x2)},${f(y2)} ${f(bx + px)},${f(by + py)} ${f(bx - px)},${f(by - py)}"/>`;
  }
  const line = (a, b, cls) => `<line class="${cls}" x1="${f(a[0])}" y1="${f(a[1])}" x2="${f(b[0])}" y2="${f(b[1])}"/>`;
  const dot = (p, r, cls) => `<circle class="${cls}" cx="${f(p[0])}" cy="${f(p[1])}" r="${r}"/>`;
  const path = pts => 'M' + pts.map(([x, y]) => `${f(x)} ${f(y)}`).join('L');

  function plane(cx, cy, s) {
    const P = (x, y) => [cx + s * x, cy - s * y];
    P.arrow = (a, b, cls, head) => arrow(...P(...a), ...P(...b), cls, head);
    P.o = [cx, cy];
    return P;
  }
  function push(pt, origin, dist) {
    const dx = pt[0] - origin[0], dy = pt[1] - origin[1], n = Math.hypot(dx, dy) || 1;
    return [pt[0] + dx / n * dist, pt[1] + dy / n * dist + 5];
  }

  /* A figure's controls, layer, labels and readout. */
  function kit(fig) {
    const layer = fig.querySelector('[data-layer="dynamic"]');
    const readout = fig.querySelector('[data-readout]');
    const input = name => fig.querySelector(`[name="${name}"]`);
    const num = name => Number(input(name).value);
    const set = (name, value) => { const el = input(name); el.value = value; show(el); };
    const show = el => {
      const out = fig.querySelector(`output[data-for="${el.name}"]`);
      if (out) out.value = Number(el.value).toFixed(out.dataset.unit === '°' || Number(el.step) >= 1 ? 0 : 2) + (out.dataset.unit || '');
    };
    fig.querySelectorAll('input[type="range"]').forEach(el => { el.addEventListener('input', () => show(el)); show(el); });
    const tag = (name, pt, hidden) => {
      const g = fig.querySelector(`[data-tag="${name}"]`);
      if (!g) return;
      if (pt) g.setAttribute('transform', `translate(${f(pt[0])} ${f(pt[1])})`);
      g.classList.toggle('qm-hidden', !!hidden);
    };
    const say = text => { if (readout) readout.textContent = text; };
    const draw = html => { layer.innerHTML = html; };
    const on = (action, fn) => fig.querySelectorAll(`[data-action^="${action}"]`).forEach(b => b.addEventListener('click', () => fn(b.dataset.action.split(':').slice(1))));
    return { input, num, set, tag, say, draw, on };
  }

  /* One animation per figure. step(s, dt) returns false to stop; s runs from 0 to 1 over `ms`, or forever without ms. */
  function animator(fig, button) {
    let raf = 0, last = 0, t0 = 0, opts = null;
    const label = button ? button.textContent : '';
    function frame(now) {
      const dt = Math.min(0.05, (now - last) / 1000); last = now;
      const s = opts.ms ? Math.min(1, (now - t0) / opts.ms) : 0;
      const more = opts.step(s, dt) !== false && (!opts.ms || s < 1);
      if (more) raf = requestAnimationFrame(frame); else stop(true);
    }
    function start(o) {
      stop(); opts = o; last = t0 = performance.now();
      if (button && !o.ms) { button.textContent = 'Pause'; button.setAttribute('aria-pressed', 'true'); }
      raf = requestAnimationFrame(frame);
    }
    function stop(done) {
      if (raf) cancelAnimationFrame(raf);
      raf = 0;
      if (button) { button.textContent = label; button.removeAttribute('aria-pressed'); }
      if (done && opts && opts.done) opts.done();
    }
    fig.closest('section')?.addEventListener('slideleave', () => stop());
    return { start, stop, get running() { return raf !== 0; } };
  }

  /* ---------- Bloch sphere camera, emitted by qm_figures.py from the Tools camera ---------- */
  function camera(fig) {
    const stage = fig.querySelector('.qm-stage');
    const b = stage.dataset.basis.split(',').map(Number);
    const [cx, cy] = stage.dataset.center.split(',').map(Number);
    const R = Number(stage.dataset.radius);
    const right = b.slice(0, 3), up = b.slice(3, 6), fwd = b.slice(6, 9);
    const dotp = (a, c) => a[0] * c[0] + a[1] * c[1] + a[2] * c[2];
    const proj = p => [cx + R * dotp(p, right), cy - R * dotp(p, up)];
    proj.front = p => dotp(p, fwd) < 0;
    proj.c = [cx, cy];
    proj.state = (v, cls = 'qm-a', withDot = true) => {
      const t = proj(v), foot = proj([v[0], v[1], 0]);
      return line(proj.c, foot, 'qm-guide') + line(t, foot, 'qm-guide') + arrow(...proj.c, ...t, cls) + (withDot ? dot(t, 4.5, `qm-tip ${cls}`) : '');
    };
    // Beside the tip, a right angle from the radial direction, clear of the axis labels (as tip_tag in Python).
    proj.tagAt = v => {
      const t = proj(v), dx = t[0] - cx, dy = t[1] - cy, n = Math.hypot(dx, dy);
      if (n < 8) return [t[0] + 18, t[1] - 12];
      const ux = dx / n, uy = dy / n;
      return [t[0] + ux * 6 - uy * 32, t[1] + uy * 6 + ux * 32 + 5];
    };
    return proj;
  }
  const bvec = (th, ph) => [Math.sin(th * RAD) * Math.cos(ph * RAD), Math.sin(th * RAD) * Math.sin(ph * RAD), Math.cos(th * RAD)];
  const vdot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const vlen = a => Math.sqrt(vdot(a, a));
  function rotate(v, n, a) {
    const c = Math.cos(a), s = Math.sin(a), d = vdot(n, v);
    const cr = [n[1] * v[2] - n[2] * v[1], n[2] * v[0] - n[0] * v[2], n[0] * v[1] - n[1] * v[0]];
    return [0, 1, 2].map(i => v[i] * c + cr[i] * s + n[i] * d * (1 - c));
  }
  function slerp(a, b, s) {
    const d = clamp(vdot(a, b), -1, 1), w = Math.acos(d);
    if (w < 1e-6) return a.slice();
    if (Math.PI - w < 1e-3) {  // antipodal: go over a perpendicular great circle
      const p = Math.abs(a[2]) < 0.9 ? [0, 0, 1] : [1, 0, 0];
      const axis = [a[1] * p[2] - a[2] * p[1], a[2] * p[0] - a[0] * p[2], a[0] * p[1] - a[1] * p[0]];
      const l = vlen(axis);
      return rotate(a, axis.map(x => x / l), s * Math.PI);
    }
    const k1 = Math.sin((1 - s) * w) / Math.sin(w), k2 = Math.sin(s * w) / Math.sin(w);
    return [0, 1, 2].map(i => k1 * a[i] + k2 * b[i]);
  }
  const vstr = v => `(${v.map(n3).join(', ')})`;

  /* ---------- Chapter 1: complex numbers ---------- */
  function arcPath(P, rad, a0, a1) {
    const n = Math.max(2, Math.floor(Math.abs(a1 - a0) / 4) + 2), pts = [];
    for (let i = 0; i < n; i++) { const a = (a0 + (a1 - a0) * i / (n - 1)) * RAD; pts.push(P(rad * Math.cos(a), rad * Math.sin(a))); }
    return path(pts);
  }
  function phasor(fig) {
    const k = kit(fig), P = plane(200, 200, 100);
    const anim = animator(fig, fig.querySelector('[data-action="play"]'));
    function render() {
      const r1 = k.num('r1'), a1 = k.num('a1'), r2 = k.num('r2'), a2 = k.num('a2');
      const z = [r1 * Math.cos(a1 * RAD), r1 * Math.sin(a1 * RAD)], w = [r2 * Math.cos(a2 * RAD), r2 * Math.sin(a2 * RAD)];
      const zw = [z[0] * w[0] - z[1] * w[1], z[0] * w[1] + z[1] * w[0]];
      k.draw(`<path class="qm-arc qm-a" d="${arcPath(P, 0.35, 0, a1)}"/>` + P.arrow([0, 0], [z[0], -z[1]], 'qm-faint') + P.arrow([0, 0], w, 'qm-b') + P.arrow([0, 0], zw, 'qm-c') + P.arrow([0, 0], z, 'qm-a'));
      k.tag('z', push(P(...z), P.o, 14)); k.tag('zbar', push(P(z[0], -z[1]), P.o, 14)); k.tag('w', push(P(...w), P.o, 14)); k.tag('zw', push(P(...zw), P.o, 14));
      let arg = a1 + a2; arg = ((arg + 540) % 360) - 180;
      k.say(`z = ${n3(z[0])} ${z[1] < 0 ? '−' : '+'} ${n3(Math.abs(z[1]))}i, length ${n2(r1)}, angle ${a1}°.  zw = ${n3(zw[0])} ${zw[1] < 0 ? '−' : '+'} ${n3(Math.abs(zw[1]))}i, length ${n2(r1)} × ${n2(r2)} = ${n2(r1 * r2)}, angle ${a1}° + ${a2}° = ${arg}°.`);
    }
    fig.addEventListener('input', render);
    k.on('play', () => anim.running ? anim.stop() : anim.start({ step: (s, dt) => { let a = k.num('a1') + 60 * dt; if (a > 180) a -= 360; k.set('a1', a.toFixed(1)); render(); } }));
    render();
  }

  /* ---------- Chapter 1: linear combinations ---------- */
  const BASES = { standard: [[1, 0], [0, 1]], skewed: [[1, 0.4], [0.5, 1.1]], narrow: [[1, 0.25], [0.9, 0.7]] };
  function combination(fig) {
    const k = kit(fig), P = plane(200, 210, 60), anim = animator(fig);
    const clip = fig.querySelector('clipPath').id;
    let basis = BASES.standard.map(b => b.slice()), c = [k.num('c1'), k.num('c2')];
    function lattice(b1, b2) {
      let out = '';
      for (let i = -6; i <= 6; i++) for (const [a, b] of [[b1, b2], [b2, b1]])
        out += line(P(i * a[0] - 8 * b[0], i * a[1] - 8 * b[1]), P(i * a[0] + 8 * b[0], i * a[1] + 8 * b[1]), 'qm-lattice');
      return out;
    }
    function render() {
      const [b1, b2] = basis, v = [c[0] * b1[0] + c[1] * b2[0], c[0] * b1[1] + c[1] * b2[1]], m = [c[0] * b1[0], c[0] * b1[1]];
      k.draw(`<g clip-path="url(#${clip})">${lattice(b1, b2)}</g>` + P.arrow([0, 0], m, 'qm-a') + P.arrow(m, v, 'qm-b') + P.arrow([0, 0], b1, 'qm-basis', 7) + P.arrow([0, 0], b2, 'qm-basis', 7) + P.arrow([0, 0], v, 'qm-c'));
      k.tag('b1', push(P(...b1), P.o, 13)); k.tag('b2', push(P(...b2), P.o, 13)); k.tag('v', push(P(...v), P.o, 14));
      k.say(`v = (${n2(v[0])}, ${n2(v[1])}) = ${n2(c[0])} b₁ + ${n2(c[1])} b₂, with b₁ = (${b1.map(n2).join(', ')}) and b₂ = (${b2.map(n2).join(', ')}).`);
    }
    fig.querySelectorAll('input[type="range"]').forEach(el => el.addEventListener('input', () => { anim.stop(); c = [k.num('c1'), k.num('c2')]; render(); }));
    k.input('basis').addEventListener('change', () => {
      const from = basis.map(b => b.slice()), to = BASES[k.input('basis').value];
      const v = [c[0] * from[0][0] + c[1] * from[1][0], c[0] * from[0][1] + c[1] * from[1][1]];
      anim.start({ ms: 900, step: s => {
        const e = ease(s);
        basis = [0, 1].map(i => [lerp(from[i][0], to[i][0], e), lerp(from[i][1], to[i][1], e)]);
        const [b1, b2] = basis, det = b1[0] * b2[1] - b2[0] * b1[1];
        c = [(v[0] * b2[1] - b2[0] * v[1]) / det, (b1[0] * v[1] - v[0] * b1[1]) / det];
        k.set('c1', clamp(c[0], -2, 2).toFixed(2)); k.set('c2', clamp(c[1], -2, 2).toFixed(2));
        render();
      } });
    });
    render();
  }

  /* ---------- Chapter 2: projection and Cauchy–Schwarz ---------- */
  function projection(fig) {
    const k = kit(fig), P = plane(200, 250, 110);
    function render() {
      const al = k.num('alpha') * RAD, be = k.num('beta') * RAD, ln = k.num('len');
      const u = [Math.cos(al), Math.sin(al)], v = [ln * Math.cos(be), ln * Math.sin(be)];
      const ip = u[0] * v[0] + u[1] * v[1], p = [ip * u[0], ip * u[1]];
      k.draw(line(P(-1.8 * u[0], -1.8 * u[1]), P(1.8 * u[0], 1.8 * u[1]), 'qm-span') + line(P(...v), P(...p), 'qm-perp') +
        P.arrow([0, 0], p, 'qm-c') + P.arrow([0, 0], u, 'qm-a') + P.arrow([0, 0], v, 'qm-b') +
        `<rect class="qm-bar qm-c" x="120" y="22" width="${f(Math.abs(ip) * 150)}" height="16"/><rect class="qm-bar qm-ink" x="120" y="54" width="${f(ln * 150)}" height="16"/>`);
      const mid = P(p[0] / 2, p[1] / 2), pv = P(...v), pp = P(...p);
      let dx = pv[0] - pp[0], dy = pv[1] - pp[1], n = Math.hypot(dx, dy);
      if (n < 4) { dx = u[1]; dy = u[0]; n = 1; }
      k.tag('u', push(P(...u), P.o, 14)); k.tag('v', push(pv, P.o, 14)); k.tag('p', [mid[0] - dx / n * 22, mid[1] - dy / n * 22 + 5]);
      const ang = Math.acos(clamp(ip / ln, -1, 1)) / RAD;
      k.say(`⟨u|v⟩ = ${n3(ip)},  ‖u‖‖v‖ = ${n3(ln)},  angle between u and v = ${ang.toFixed(0)}°.  Equality |⟨u|v⟩| = ‖u‖‖v‖ holds only when v lies on the line through u.`);
    }
    fig.addEventListener('input', render);
    render();
  }

  /* ---------- Chapter 2: Gram–Schmidt ---------- */
  function gram(fig) {
    const k = kit(fig), P = plane(130, 270, 100), anim = animator(fig);
    const V1 = [1.6, 0.5], L2 = 1.65;
    let step = 0;
    const steps = [...fig.querySelectorAll('[data-step]')];
    function render(s = 1) {
      const a = k.num('angle') * RAD, v2 = [L2 * Math.cos(a), L2 * Math.sin(a)];
      const n1 = Math.hypot(...V1), e1 = [V1[0] / n1, V1[1] / n1], ip = e1[0] * v2[0] + e1[1] * v2[1];
      const w2 = [v2[0] - ip * e1[0], v2[1] - ip * e1[1]], n2v = Math.hypot(...w2), e2 = [w2[0] / n2v, w2[1] / n2v];
      const mix = (x, y, t) => [lerp(x[0], y[0], t), lerp(x[1], y[1], t)];
      let out = '';
      const tags = { v1: push(P(...V1), P.o, 14), v2: push(P(...v2), P.o, 14) }, hide = { e1: true, w2: true, e2: true };
      if (step === 0) out += P.arrow([0, 0], V1, 'qm-a') + P.arrow([0, 0], v2, 'qm-b');
      if (step === 1) {
        const e = mix(V1, e1, s);
        out += P.arrow([0, 0], V1, 'qm-faint') + P.arrow([0, 0], v2, 'qm-b') + P.arrow([0, 0], e, 'qm-a');
        tags.e1 = push(P(...e), P.o, -30); hide.e1 = s < 1;
      }
      if (step >= 2) {
        out += P.arrow([0, 0], V1, 'qm-faint') + P.arrow([0, 0], e1, 'qm-a');
        tags.e1 = [P(...e1)[0] + 4, P(...e1)[1] + 20]; hide.e1 = false;
      }
      if (step === 2) {
        const w = mix(v2, w2, s), proj = [ip * e1[0], ip * e1[1]];
        out += line(P(...proj), P(...v2), 'qm-perp') + P.arrow([0, 0], proj, 'qm-span-arrow') + P.arrow([0, 0], v2, 'qm-faint') + line(P(...v2), P(...w), 'qm-perp') + P.arrow([0, 0], w, 'qm-c');
        tags.w2 = push(P(...w), P.o, 14); hide.w2 = s < 1;
      }
      if (step === 3) {
        const e = mix(w2, e2, s);
        out += P.arrow([0, 0], v2, 'qm-faint') + P.arrow([0, 0], w2, 'qm-faint') + P.arrow([0, 0], e, 'qm-c');
        if (s === 1) {
          const q = 0.12, c1 = P(e1[0] * q, e1[1] * q), c2 = P(e2[0] * q, e2[1] * q), c3 = P((e1[0] + e2[0]) * q, (e1[1] + e2[1]) * q);
          out += `<path class="qm-right" d="M${f(c1[0])} ${f(c1[1])}L${f(c3[0])} ${f(c3[1])}L${f(c2[0])} ${f(c2[1])}"/>`;
        }
        tags.e2 = push(P(...e), P.o, 14); hide.e2 = s < 1;
      }
      k.draw(out);
      for (const name of ['v1', 'v2', 'e1', 'w2', 'e2']) k.tag(name, tags[name], hide[name]);
      steps.forEach(p => { p.hidden = Number(p.dataset.step) !== step; });
      k.say(`⟨e₁|v₂⟩ = ${n3(ip)},  ‖w₂‖ = ${n3(n2v)},  ⟨e₁|e₂⟩ = ${n3(e1[0] * e2[0] + e1[1] * e2[1])}.`);
    }
    function go(to, then) {
      step = clamp(to, 0, 3);
      if (step === 0) { anim.stop(); render(); return; }
      anim.start({ ms: 800, step: s => render(ease(s)), done: then });
    }
    k.on('next', () => go(step + 1));
    k.on('prev', () => { anim.stop(); step = Math.max(0, step - 1); render(); });
    k.on('play', () => { step = 0; render(); go(1, () => setTimeout(() => go(2, () => setTimeout(() => go(3), 500)), 500)); });
    k.input('angle').addEventListener('input', () => { anim.stop(); render(); });
    render();
  }

  /* ---------- Chapter 3: a matrix acting on the plane ---------- */
  const MATRICES = { shear: [1, 1, 0, 1], rotation: [0.5, -0.866, 0.866, 0.5], reflection: [1, 0, 0, -1], stretch: [1.6, 0, 0, 0.5], projection: [1, 0, 0, 0], symmetric: [1.25, 0.75, 0.75, 1.25] };
  function imageCircle(P, [a, b, c, d]) {
    const pts = [];
    for (let i = 0; i < 72; i++) { const t = 2 * Math.PI * i / 72; pts.push(P(a * Math.cos(t) + b * Math.sin(t), c * Math.cos(t) + d * Math.sin(t))); }
    return path(pts) + 'Z';
  }
  function matrixMap(fig) {
    const k = kit(fig), P = plane(200, 200, 55), anim = animator(fig);
    const clip = fig.querySelector('clipPath').id;
    const A = () => ['a', 'b', 'c', 'd'].map(n => Number(k.input(n).value) || 0);
    function render() {
      const t = k.num('t'), [a0, b0, c0, d0] = A();
      const m = [lerp(1, a0, t), lerp(0, b0, t), lerp(0, c0, t), lerp(1, d0, t)], [a, b, c, d] = m;
      let grid = '';
      for (let i = -4; i <= 4; i++) for (const [x0, y0, x1, y1] of [[i, -4, i, 4], [-4, i, 4, i]])
        grid += line(P(a * x0 + b * y0, c * x0 + d * y0), P(a * x1 + b * y1, c * x1 + d * y1), i === 0 ? 'qm-axis' : 'qm-lattice');
      const sq = [P(0, 0), P(a, c), P(a + b, c + d), P(b, d)];
      k.draw(`<g clip-path="url(#${clip})">${grid}</g><polygon class="qm-cell" points="${sq.map(p => p.map(f).join(',')).join(' ')}"/>` +
        `<path class="qm-image" d="${imageCircle(P, m)}"/>` + P.arrow([0, 0], [a, c], 'qm-a') + P.arrow([0, 0], [b, d], 'qm-b'));
      k.tag('e1', push(P(a, c), P.o, 16)); k.tag('e2', push(P(b, d), P.o, 16));
      k.say(`det A = ${n2(a0 * d0 - b0 * c0)}, tr A = ${n2(a0 + d0)}.  Drawn: (1 − t)I + tA at t = ${t.toFixed(2)}, whose unit square has area |det| = ${n2(Math.abs(a * d - b * c))}.`);
    }
    k.input('preset').addEventListener('change', () => {
      MATRICES[k.input('preset').value].forEach((v, i) => { k.input('abcd'[i]).value = v; });
      play();
    });
    ['a', 'b', 'c', 'd'].forEach(n => k.input(n).addEventListener('input', render));
    k.input('t').addEventListener('input', () => { anim.stop(); render(); });
    const play = () => anim.start({ ms: 1600, step: s => { k.set('t', ease(s).toFixed(2)); render(); } });
    k.on('play', play);
    render();
  }

  /* ---------- Chapter 4: eigenvectors ---------- */
  const EIGEN = { symmetric: [2, 1, 1, 2], pauli: [0, 1, 1, 0], shear: [1, 1, 0, 1], rotation: [0, -1, 1, 0], diagonal: [2, 0, 0, 0.5] };
  function eigenlines([a, b, c, d]) {
    const tr = a + d, det = a * d - b * c, disc = tr * tr / 4 - det;
    if (disc < -1e-12) return { complex: [tr / 2, Math.sqrt(-disc)], lines: [] };
    if (Math.abs(b) < 1e-9 && Math.abs(c) < 1e-9 && Math.abs(a - d) < 1e-9) return { lines: [[a, [1, 0]]] };
    const lams = [...new Set([tr / 2 - Math.sqrt(Math.max(disc, 0)), tr / 2 + Math.sqrt(Math.max(disc, 0))].map(x => +x.toFixed(9)))];
    return { lines: lams.map(l => {
      let v = Math.abs(b) > 1e-9 ? [b, l - a] : Math.abs(c) > 1e-9 ? [l - d, c] : (Math.abs(l - a) < 1e-9 ? [1, 0] : [0, 1]);
      const n = Math.hypot(...v); return [l, [v[0] / n, v[1] / n]];
    }) };
  }
  function eigen(fig) {
    const k = kit(fig), P = plane(200, 200, 55);
    const anim = animator(fig, fig.querySelector('[data-action="play"]'));
    function render() {
      const m = EIGEN[k.input('preset').value], [a, b, c, d] = m, t = k.num('t') * RAD;
      const x = [Math.cos(t), Math.sin(t)], ax = [a * x[0] + b * x[1], c * x[0] + d * x[1]];
      const info = eigenlines(m), nax = Math.hypot(...ax), cross = x[0] * ax[1] - x[1] * ax[0];
      const kept = nax < 1e-6 || Math.abs(cross) < 0.03 * Math.max(nax, 0.2);
      let out = `<path class="qm-image" d="${imageCircle(P, m)}"/>`;
      for (const [, v] of info.lines) out += line(P(-3.4 * v[0], -3.4 * v[1]), P(3.4 * v[0], 3.4 * v[1]), 'qm-eigenline');
      out += P.arrow([0, 0], ax, kept ? 'qm-c' : 'qm-b') + P.arrow([0, 0], x, kept ? 'qm-c' : 'qm-a');
      k.draw(out);
      k.tag('x', push(P(...x), P.o, 14)); k.tag('ax', push(P(...ax), P.o, nax > 0.05 ? 14 : 30));
      const lam = info.complex ? `eigenvalues ${n2(info.complex[0])} ± ${n2(info.complex[1])}i, so no real direction is kept`
        : `eigenvalue${info.lines.length > 1 ? 's' : ''} ${info.lines.map(([l]) => n2(l)).join(' and ')}`;
      const turn = nax < 1e-6 ? 'Ax = 0' : `angle from x to Ax = ${(Math.atan2(cross, x[0] * ax[0] + x[1] * ax[1]) / RAD).toFixed(0)}°`;
      k.say(`${kept ? 'x is an eigenvector here: Ax = ' + n2((x[0] * ax[0] + x[1] * ax[1])) + ' x.  ' : ''}${turn};  ${lam}.`);
    }
    fig.addEventListener('input', render);
    k.on('play', () => anim.running ? anim.stop() : anim.start({ step: (s, dt) => { k.set('t', ((k.num('t') + 40 * dt) % 360).toFixed(1)); render(); } }));
    render();
  }

  /* ---------- Chapter 5: the Bloch sphere ---------- */
  const AMP = [[440, 120], [570, 120]], AMP_R = 50;
  function blochFig(fig) {
    const k = kit(fig), C = camera(fig), anim = animator(fig);
    function render() {
      const th = k.num('theta'), ph = k.num('phi'), ga = k.num('gamma');
      const v = bvec(th, ph), anti = v.map(x => -x);
      const ra = Math.cos(th * RAD / 2), rb = Math.sin(th * RAD / 2), pa = ga * RAD, pb = (ga + ph) * RAD;
      let out = dot(C(anti), 4, 'qm-antipode') + C.state(v);
      for (const [[x, y], r, p, cls] of [[AMP[0], ra, pa, 'qm-a'], [AMP[1], rb, pb, 'qm-b']]) out += arrow(x, y, x + AMP_R * r * Math.cos(p), y - AMP_R * r * Math.sin(p), cls, 7);
      for (const [[x], p, cls] of [[AMP[0], ra * ra, 'qm-a'], [AMP[1], rb * rb, 'qm-b']]) out += `<rect class="qm-bar ${cls}" x="${x - 22}" y="${f(360 - 110 * p)}" width="44" height="${f(110 * p)}"/>`;
      k.draw(out);
      k.tag('psi', C.tagAt(v)); k.tag('perp', C.tagAt(anti));
      const deg = x => `${((x % 360) + 360) % 360}°`;
      k.say(`α = ${n3(ra)}·e^(i·${deg(ga)}),  β = ${n3(rb)}·e^(i·${deg(ga + ph)}).  p₀ = ${n3(ra * ra)}, p₁ = ${n3(rb * rb)}.  Bloch vector ${vstr(v)}.`);
    }
    fig.querySelectorAll('input').forEach(el => el.addEventListener('input', () => { anim.stop(); render(); }));
    k.on('preset', ([t, p]) => {
      const t0 = k.num('theta'), p0 = k.num('phi'), t1 = Number(t);
      let p1 = Number(p); if (t1 === 0 || t1 === 180) p1 = p0;
      let dp = p1 - p0; if (dp > 180) dp -= 360; if (dp < -180) dp += 360;
      anim.start({ ms: 700, step: s => { const e = ease(s); k.set('theta', lerp(t0, t1, e).toFixed(1)); k.set('phi', (((p0 + dp * e) % 360) + 360) % 360); render(); } });
    });
    render();
  }

  /* ---------- Chapter 6: measurement ---------- */
  const AXES = { z: [0, 0, 1], x: [1, 0, 0], y: [0, 1, 0] };
  const HIST = [440, 570];
  function measure(fig) {
    const k = kit(fig), C = camera(fig), anim = animator(fig);
    let shown = null, collapsed = null, plus = 0, minus = 0, note = '';
    const prepared = () => bvec(k.num('theta'), k.num('phi'));
    const axis = () => AXES[k.input('axis').value];
    function render() {
      const m = axis(), r = prepared(), cur = shown || r, p = (1 + vdot(r, m)) / 2;
      const P1 = C(m), P2 = C(m.map(x => -x));
      let out = line(P2, P1, 'qm-maxis') + dot(P1, 6, 'qm-pole qm-plus') + dot(P2, 6, 'qm-pole qm-minus') + C.state(cur);
      const n = plus + minus;
      for (const [x, cnt, q, cls] of [[HIST[0], plus, p, 'qm-a'], [HIST[1], minus, 1 - p, 'qm-b']]) {
        const h = 240 * (n ? cnt / n : 0);
        out += `<rect class="qm-bar ${cls}" x="${x - 30}" y="${f(340 - h)}" width="60" height="${f(h)}"/><line class="qm-expect" x1="${x - 40}" y1="${f(340 - 240 * q)}" x2="${x + 40}" y2="${f(340 - 240 * q)}"/><text class="qm-count" x="${x}" y="${f(334 - h)}" text-anchor="middle">${cnt}</text>`;
      }
      k.draw(out);
      k.tag('psi', C.tagAt(cur));
      k.say(`Born rule for |ψ⟩: P(+1) = (1 + r·m)/2 = ${n3(p)},  P(−1) = ${n3(1 - p)}.  ${n ? `Fresh copies: ${plus} of ${n} gave +1 (frequency ${n3(plus / n)}).  ` : ''}${note}`);
    }
    function measureOnce() {
      const m = axis(), cur = collapsed || prepared(), p = (1 + vdot(cur, m)) / 2;
      const out = Math.random() < p ? 1 : -1, to = m.map(x => x * out);
      note = `Outcome ${out > 0 ? '+1' : '−1'}; the state is now the ${out > 0 ? 'first' : 'second'} basis vector of the measurement. Measuring again along the same axis repeats it with certainty.`;
      const from = cur;
      anim.start({ ms: 600, step: s => { shown = slerp(from, to, ease(s)); render(); }, done: () => { collapsed = to; shown = to; render(); } });
    }
    function many() {
      collapsed = null; shown = null; note = '';
      const p = (1 + vdot(prepared(), axis())) / 2;
      let done = 0;
      anim.start({ ms: 2500, step: s => {
        const target = Math.round(200 * s);
        for (; done < target; done++) Math.random() < p ? plus++ : minus++;
        render();
      } });
    }
    const fresh = () => { anim.stop(); collapsed = null; shown = null; plus = minus = 0; note = ''; render(); };
    ['theta', 'phi'].forEach(n => k.input(n).addEventListener('input', fresh));
    k.input('axis').addEventListener('change', () => { plus = minus = 0; note = collapsed ? 'The state is still the one left by the last measurement, along the old axis.' : ''; render(); });
    k.on('once', measureOnce); k.on('many', many); k.on('reset', fresh);
    render();
  }

  /* ---------- Chapter 7: precession and Rabi oscillation ---------- */
  const PLOT = [400, 80, 620, 320];
  function precession(fig) {
    const k = kit(fig), C = camera(fig);
    const anim = animator(fig, fig.querySelector('[data-action="play"]'));
    let phase = 0;
    function render() {
      const a = k.num('tilt') * RAD, n = [Math.sin(a), 0, Math.cos(a)], v0 = bvec(k.num('start'), 0);
      const [x0, y0, x1, y1] = PLOT, orbit = [], curve = [];
      let maxp = 0;
      for (let i = 0; i <= 120; i++) {
        const v = rotate(v0, n, 4 * Math.PI * i / 120);
        if (i <= 60) orbit.push(C(v));
        curve.push([x0 + (x1 - x0) * i / 120, y1 - (y1 - y0) * (1 - v[2]) / 2]);
        maxp = Math.max(maxp, (1 - v[2]) / 2);
      }
      const v = rotate(v0, n, phase), px = x0 + (x1 - x0) * phase / (4 * Math.PI), py = y1 - (y1 - y0) * (1 - v[2]) / 2;
      k.draw(line(C(n.map(x => -x)), C(n), 'qm-naxis') + dot(C(n), 5, 'qm-npole') + `<path class="qm-orbit" d="${path(orbit)}"/><path class="qm-curve" d="${path(curve)}"/>` +
        C.state(v) + line([px, y0], [px, y1], 'qm-now') + dot([px, py], 5, 'qm-tip qm-a'));
      k.tag('psi', C.tagAt(v)); k.tag('n', C.tagAt(n));
      k.say(`Axis n̂ = ${vstr(n)}.  t = ${(phase / (2 * Math.PI)).toFixed(2)} T,  p₁(t) = ${n3((1 - v[2]) / 2)},  largest p₁ on this orbit = ${n3(maxp)}.`);
    }
    fig.querySelectorAll('input').forEach(el => el.addEventListener('input', () => { phase = 0; render(); }));
    k.on('play', () => anim.running ? anim.stop() : anim.start({ step: (s, dt) => { phase = (phase + Math.PI * dt) % (4 * Math.PI); render(); } }));
    k.on('reset', () => { anim.stop(); phase = 0; render(); });
    render();
  }

  /* ---------- Chapter 8: two qubits ---------- */
  const TQ = [70, 70, 110], DISCS = [[490, 180], [596, 180]], DISC_R = 42;
  const TWO = { '00': [1, 0, 0, 0], '0+': [Math.SQRT1_2, Math.SQRT1_2, 0, 0], phi: [Math.SQRT1_2, 0, 0, Math.SQRT1_2], psi: [0, Math.SQRT1_2, -Math.SQRT1_2, 0], part: [Math.sqrt(3) / 2, 0, 0, 0.5] };
  function svd2(a, b, c, d) {
    const s1 = a * a + b * b + c * c + d * d, det = a * d - b * c, disc = Math.sqrt(Math.max(s1 * s1 / 4 - det * det, 0));
    return [Math.sqrt(s1 / 2 + disc), Math.sqrt(Math.max(s1 / 2 - disc, 0))];
  }
  function twoQubit(fig) {
    const k = kit(fig), anim = animator(fig), names = ['a00', 'a01', 'a10', 'a11'];
    let last = [1, 0, 0, 0];
    function render() {
      let amps = names.map(k.num), n = Math.hypot(...amps);
      if (n < 1e-6) amps = last; else { amps = amps.map(x => x / n); last = amps; }
      const [a, b, c, d] = amps, [x, y, s] = TQ;
      let out = '';
      [[0, 0, a], [0, 1, b], [1, 0, c], [1, 1, d]].forEach(([i, j, v]) => {
        const side = (s - 26) * Math.abs(v), cx = x + j * s + s / 2, cy = y + i * s + s / 2 - 6;
        out += `<rect class="qm-amp ${v >= 0 ? 'qm-a' : 'qm-b'}" x="${f(cx - side / 2)}" y="${f(cy - side / 2)}" width="${f(side)}" height="${f(side)}"/>`;
      });
      const [s1, s2] = svd2(a, b, c, d);
      [s1 * s1, s2 * s2].forEach((l, i) => { out += `<rect class="qm-bar qm-c" x="${330 + 60 * i}" y="${f(290 - 220 * l)}" width="30" height="${f(220 * l)}"/>`; });
      const rA = [2 * (a * c + b * d), a * a + b * b - c * c - d * d], rB = [2 * (a * b + c * d), a * a + c * c - b * b - d * d];
      for (const [[cx, cy], [rx, rz], cls] of [[DISCS[0], rA, 'qm-a'], [DISCS[1], rB, 'qm-b']])
        out += arrow(cx, cy, cx + DISC_R * rx, cy - DISC_R * rz, cls, 7) + dot([cx + DISC_R * rx, cy - DISC_R * rz], 3.5, `qm-tip ${cls}`);
      k.draw(out);
      const det = a * d - b * c, product = Math.abs(det) < 5e-3;
      k.say(`Normalised amplitudes (${amps.map(n3).join(', ')}).  a₀₀a₁₁ − a₀₁a₁₀ = ${n3(det)}: ${product ? 'a product state, one Schmidt weight' : 'entangled, two Schmidt weights'} (${n3(s1 * s1)}, ${n3(s2 * s2)}).  Each part's Bloch vector has length ${n3(Math.abs(s1 * s1 - s2 * s2))}.`);
    }
    names.forEach(nm => k.input(nm).addEventListener('input', () => { anim.stop(); render(); }));
    const setAll = v => names.forEach((nm, i) => k.set(nm, v[i].toFixed(2)));
    k.on('preset', ([key]) => { anim.stop(); setAll(TWO[key]); render(); });
    k.on('play', () => anim.start({ ms: 1800, step: s => { const t = ease(s) * Math.PI / 4; setAll([Math.cos(t), 0, 0, Math.sin(t)]); render(); } }));
    render();
  }

  /* ---------- Chapter 9: the Bloch ball ---------- */
  const RHO = [430, 70, 80];
  const cx = (re, im) => Math.abs(im) < 5e-4 ? n3(re) : `${n3(re)}${im < 0 ? '−' : '+'}${n3(Math.abs(im))}i`;
  function ball(fig) {
    const k = kit(fig), C = camera(fig), anim = animator(fig);
    function render() {
      const r1 = bvec(k.num('t1'), k.num('p1')), r2 = bvec(k.num('t2'), k.num('p2')), p = k.num('p');
      const m = [0, 1, 2].map(i => p * r1[i] + (1 - p) * r2[i]), A = C(r1), B = C(r2), M = C(m), n = vlen(m);
      let out = line(A, B, 'qm-chord');
      if (n > 1e-6) { const u = m.map(x => x / n), E = C(u), F = C(u.map(x => -x)); out += line(E, F, 'qm-eigenchord') + dot(E, 4, 'qm-antipode') + dot(F, 4, 'qm-antipode'); }
      out += dot(A, 5, 'qm-tip qm-a') + dot(B, 5, 'qm-tip qm-b') + arrow(...C.c, ...M, 'qm-c') + dot(M, 6, 'qm-mix');
      const [x, y, s] = RHO;
      [n3((1 + m[2]) / 2), cx(m[0] / 2, -m[1] / 2), cx(m[0] / 2, m[1] / 2), n3((1 - m[2]) / 2)].forEach((t, i) => {
        out += `<text class="qm-entry-text" x="${f(x + (i % 2) * s + s / 2)}" y="${f(y + Math.floor(i / 2) * s + s / 2 + 5)}" text-anchor="middle">${t}</text>`;
      });
      [(1 + n) / 2, (1 - n) / 2, (1 + n * n) / 2].forEach((val, i) => { out += `<rect class="qm-bar ${i < 2 ? 'qm-c' : 'qm-ink'}" x="${440 + 70 * i}" y="${f(350 - 90 * val)}" width="34" height="${f(90 * val)}"/>`; });
      k.draw(out);
      k.tag('r1', C.tagAt(r1)); k.tag('r2', C.tagAt(r2));
      k.say(`Mixture Bloch vector r = ${vstr(m)}, length ${n3(n)}.  Eigenvalues (1 ± |r|)/2 = ${n3((1 + n) / 2)}, ${n3((1 - n) / 2)}.  Purity tr ρ² = ${n3((1 + n * n) / 2)}.`);
    }
    fig.querySelectorAll('input').forEach(el => el.addEventListener('input', () => { anim.stop(); render(); }));
    k.on('play', () => anim.start({ ms: 3000, step: s => { k.set('p', (0.5 - 0.5 * Math.cos(2 * Math.PI * s)).toFixed(2)); render(); } }));
    render();
  }

  /* ---------- Chapter 10: channels deform the ball ---------- */
  function channelMap(kind, p, [x, y, z]) {
    if (kind === 'dephasing') return [(1 - p) * x, (1 - p) * y, z];
    if (kind === 'depolarizing') return [(1 - p) * x, (1 - p) * y, (1 - p) * z];
    const s = Math.sqrt(1 - p); return [s * x, s * y, p + (1 - p) * z];
  }
  function hull(points) {
    const pts = [...new Map(points.map(([x, y]) => [`${x.toFixed(1)},${y.toFixed(1)}`, [+x.toFixed(1), +y.toFixed(1)]])).values()].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    if (pts.length < 3) return pts;
    const cross = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
    const lower = [], upper = [];
    for (const p of pts) { while (lower.length >= 2 && cross(lower.at(-2), lower.at(-1), p) <= 0) lower.pop(); lower.push(p); }
    for (const p of pts.slice().reverse()) { while (upper.length >= 2 && cross(upper.at(-2), upper.at(-1), p) <= 0) upper.pop(); upper.push(p); }
    return lower.slice(0, -1).concat(upper.slice(0, -1));
  }
  const FORMULA = { dephasing: '(x, y, z) ↦ ((1 − p)x, (1 − p)y, z)', depolarizing: '(x, y, z) ↦ (1 − p)(x, y, z)', damping: '(x, y, z) ↦ (√(1 − p) x, √(1 − p) y, p + (1 − p)z)' };
  function channel(fig) {
    const k = kit(fig), C = camera(fig), anim = animator(fig);
    function render() {
      const kind = k.input('kind').value, p = k.num('p'), sample = [];
      for (let t = 0; t <= 180; t += 10) for (let ph = 0; ph < 360; ph += 15) sample.push(C(channelMap(kind, p, bvec(t, ph))));
      let out = `<polygon class="qm-image-body" points="${hull(sample).map(q => q.join(',')).join(' ')}"/>`;
      for (const curve of [t => [Math.cos(t), Math.sin(t), 0], t => [Math.sin(t), 0, Math.cos(t)], t => [0, Math.sin(t), Math.cos(t)]]) {
        const pts = []; for (let i = 0; i <= 72; i++) pts.push(C(channelMap(kind, p, curve(2 * Math.PI * i / 72))));
        out += `<path class="qm-image-line" d="${path(pts)}"/>`;
      }
      const v = bvec(60, 30), w = channelMap(kind, p, v);
      k.draw(out + C.state(v, 'qm-faint', false) + C.state(w, 'qm-c'));
      k.say(`${FORMULA[kind]} with p = ${p.toFixed(2)}.  The sample state ${vstr(v)} goes to ${vstr(w)}, length ${n3(vlen(w))}.`);
    }
    fig.addEventListener('input', () => { anim.stop(); render(); });
    k.on('play', () => anim.start({ ms: 2500, step: s => { k.set('p', s.toFixed(2)); render(); } }));
    render();
  }

  const KINDS = { phasor, combination, projection, gram, matrix: matrixMap, eigen, bloch: blochFig, measure, precession, 'two-qubit': twoQubit, ball, channel };
  const start = () => {
    for (const fig of document.querySelectorAll('figure[data-qm]')) {
      const run = KINDS[fig.dataset.qm];
      if (run) { fig.classList.add('qm-live'); run(fig); }
    }
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
