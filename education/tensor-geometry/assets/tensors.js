/* Interactive figures for Tensor Geometry and Entanglement.
   Each figure is a <figure data-tg="kind">; the text around it explains the same content without scripts.
   Readouts are plain text (not typeset); labels inside SVGs that need TeX carry data-tex. */
(() => {
  const NS = 'http://www.w3.org/2000/svg';
  const el = (name, attrs = {}, text) => {
    const node = document.createElementNS(NS, name);
    for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
    if (text !== undefined) node.textContent = text;
    return node;
  };

  /* ---------- Tensors as {dims, entries: Map "a,b,c" -> value} ---------- */
  const tensor = (dims, list) => ({ dims, entries: new Map(list.map(([idx, v]) => [idx.join(','), v])) });
  const TENSORS = {
    ghz: { name: 'shared bit', t: tensor([2, 2, 2], [[[0, 0, 0], 1], [[1, 1, 1], 1]]) },
    wire: { name: 'wire A–B', t: tensor([2, 2, 1], [[[0, 0, 0], 1], [[1, 1, 0], 1]]) },
    w: { name: 'W', t: tensor([2, 2, 2], [[[1, 0, 0], 1], [[0, 1, 0], 1], [[0, 0, 1], 1]]) },
    t2: { name: 'matrix tensor for 2×2 matrices', t: (() => {
      const list = [];
      for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) for (let k = 0; k < 2; k++) list.push([[2 * i + j, 2 * j + k, 2 * k + i], 1]);
      return tensor([4, 4, 4], list);
    })() },
  };
  const PARTY = ['A', 'B', 'C'];

  // Flatten across the cut that isolates party p: rows = p's index, columns = the other two (cyclic order).
  function flatten({ dims, entries }, p) {
    const q = (p + 1) % 3, r = (p + 2) % 3;
    const M = Array.from({ length: dims[p] }, () => new Array(dims[q] * dims[r]).fill(0));
    for (const [key, v] of entries) {
      const idx = key.split(',').map(Number);
      M[idx[p]][idx[q] * dims[r] + idx[r]] = v;
    }
    return { M, cols: [q, r], dims };
  }

  function rank(M) {
    const A = M.map(row => row.slice());
    let r = 0;
    for (let c = 0; c < (A[0] || []).length && r < A.length; c++) {
      let pivot = r;
      for (let i = r + 1; i < A.length; i++) if (Math.abs(A[i][c]) > Math.abs(A[pivot][c])) pivot = i;
      if (Math.abs(A[pivot][c]) < 1e-9) continue;
      [A[r], A[pivot]] = [A[pivot], A[r]];
      for (let i = 0; i < A.length; i++) if (i !== r) {
        const f = A[i][c] / A[r][c];
        for (let j = c; j < A[i].length; j++) A[i][j] -= f * A[r][j];
      }
      r++;
    }
    return r;
  }

  /* ---------- Figure 1.3: select an entry of T_2 ---------- */
  function slices(fig) {
    const readout = fig.querySelector('[data-tg-readout]');
    const cells = [...fig.querySelectorAll('[data-ijk]')];
    const choose = cell => {
      cells.forEach(c => c.classList.toggle('tg-picked', c === cell));
      const [i, j, k] = cell.dataset.ijk;
      readout.textContent = `i=${i}, j=${j}, k=${k}: A holds (i,j)=(${i},${j}), B holds (j,k)=(${j},${k}), C holds (k,i)=(${k},${i})`;
    };
    for (const cell of cells) {
      cell.addEventListener('click', () => choose(cell));
      cell.addEventListener('keydown', ev => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); choose(cell); } });
    }
  }

  /* ---------- Figure 2.2: the cut explorer ---------- */
  function cuts(fig) {
    const svg = fig.querySelector('[data-tg-canvas]');
    const status = fig.querySelector('[data-tg-status]');
    const pickT = fig.querySelector('[data-tg-tensor]');
    const pickC = fig.querySelector('[data-tg-cut]');
    const pts = [[60, 180], [200, 180], [130, 60]];
    function draw() {
      const { name, t } = TENSORS[pickT.value];
      const p = Number(pickC.value);
      svg.replaceChildren();
      // Wires or hull under the static sites, then the cut around the isolated party.
      const [q, r] = [(p + 1) % 3, (p + 2) % 3];
      if (pickT.value === 'wire') svg.append(el('line', { class: 'tg-wire', x1: pts[0][0], y1: pts[0][1], x2: pts[1][0], y2: pts[1][1] }));
      else if (pickT.value === 't2') for (const [a, b] of [[0, 1], [1, 2], [2, 0]]) svg.append(el('line', { class: 'tg-wire', x1: pts[a][0], y1: pts[a][1], x2: pts[b][0], y2: pts[b][1] }));
      else svg.append(el('polygon', { class: 'tg-hull', points: pts.map(x => x.join(',')).join(' ') }));
      const mid = (a, b, s) => [pts[a][0] + s * (pts[b][0] - pts[a][0]), pts[a][1] + s * (pts[b][1] - pts[a][1])];
      const [u, v] = [mid(p, q, 0.5), mid(p, r, 0.5)];
      const dx = v[0] - u[0], dy = v[1] - u[1];
      svg.append(el('line', { class: 'tg-cut', x1: u[0] - 0.35 * dx, y1: u[1] - 0.35 * dy, x2: v[0] + 0.35 * dx, y2: v[1] + 0.35 * dy }));
      fig.querySelectorAll('[data-tg-site]').forEach(c => c.classList.toggle('tg-isolated', Number(c.dataset.tgSite) === p));
      // Flattening grid.
      const { M, cols, dims } = flatten(t, p);
      const rows = M.length, ncol = M[0].length;
      const cell = Math.min(34, Math.floor(360 / ncol));
      const x0 = 260, y0 = 50;
      svg.append(el('text', { class: 'tg-tiny', x: x0, y: 22 }, `rows: ${PARTY[p]}   columns: ${PARTY[cols[0]]}${PARTY[cols[1]]}`));
      for (let a = 0; a < rows; a++) for (let b = 0; b < ncol; b++) {
        svg.append(el('rect', { class: 'tg-cell' + (M[a][b] ? ' tg-on' : ''), x: x0 + b * cell, y: y0 + a * cell, width: cell, height: cell }));
      }
      if (ncol <= 16) for (let b = 0; b < ncol; b++) {
        const label = `${Math.floor(b / dims[cols[1]]) + 1}${(b % dims[cols[1]]) + 1}`;
        svg.append(el('text', { class: 'tg-tiny', x: x0 + b * cell + cell / 2, y: y0 - 6, 'text-anchor': 'middle' }, label));
      }
      const rk = rank(M);
      svg.append(el('text', { class: 'tg-tiny', x: x0, y: y0 + rows * cell + 30 }, `rank ${rk}`));
      status.textContent = `${name}, cut ${PARTY[p]} | ${PARTY[cols[0]]}${PARTY[cols[1]]}: a ${rows} × ${ncol} flattening of rank ${rk}.`;
    }
    pickT.addEventListener('change', draw);
    pickC.addEventListener('change', draw);
    draw();
  }

  /* ---------- Figure 2.3: approximating W by two product terms ---------- */
  function border(fig) {
    const svg = fig.querySelector('[data-tg-canvas]');
    const status = fig.querySelector('[data-tg-status]');
    const slider = fig.querySelector('[data-tg-eps]');
    const out = fig.querySelector('[data-tg-eps-out]');
    const labels = ['111', '211', '121', '112', '221', '212', '122', '222'];
    const target = [0, 1, 1, 1, 0, 0, 0, 0];
    const H = 150, base = 180, x0 = 70, step = 66, scale = H / 1.2;
    const STEPS = [1, 0.5, 0.2, 0.1, 0.05, 0.02, 0.01];
    function draw() {
      const eps = STEPS[Number(slider.value)];
      out.textContent = String(eps);
      const coeff = labels.map(l => {
        const twos = [...l].filter(c => c === '2').length;
        // ((e1 + eps e2)^{x3} - e1^{x3}) / eps has coefficient eps^(twos-1) for twos >= 1, and 0 at 111.
        return twos === 0 ? 0 : Math.pow(eps, twos - 1);
      });
      svg.replaceChildren();
      svg.append(el('line', { class: 'tg-axis', x1: x0 - 20, y1: base, x2: x0 + step * 8 - 20, y2: base }));
      svg.append(el('text', { class: 'tg-tiny', x: x0 - 26, y: base - scale + 4, 'text-anchor': 'end' }, '1'));
      svg.append(el('line', { class: 'tg-grid', x1: x0 - 20, y1: base - scale, x2: x0 + step * 8 - 20, y2: base - scale }));
      labels.forEach((l, i) => {
        const x = x0 + i * step;
        const h = Math.min(coeff[i], 1.2) * scale;
        svg.append(el('rect', { class: 'tg-bar', x: x - 14, y: base - h, width: 28, height: Math.max(h, 0.5) }));
        if (target[i]) svg.append(el('rect', { class: 'tg-target', x: x - 18, y: base - scale, width: 36, height: scale }));
        svg.append(el('text', { class: 'tg-tiny', x, y: base + 18, 'text-anchor': 'middle' }, l));
      });
      svg.append(el('text', { class: 'tg-small', x: x0 - 20, y: 24 }, 'coefficients of the two-term approximation at each position (A,B,C); outlines show W'));
      status.textContent = `ε = ${eps}: largest error ${eps}, each of the two product terms has size 1/ε = ${Math.round(1 / eps)}.`;
    }
    slider.addEventListener('input', draw);
    draw();
  }

  /* ---------- Figure 5.1: the width of a triangle ---------- */
  function widths(fig) {
    const g = fig.querySelector('[data-tg-canvas]');
    const status = fig.querySelector('[data-tg-status]');
    const slider = fig.querySelector('[data-tg-angle]');
    const out = fig.querySelector('[data-tg-angle-out]');
    const pts = [[0, 0], [4, 0], [0, 3]];            // A, B, C in units; sides 4, 5, 3
    const S = 30, cx = 180, cy = 130, gx = 4 / 3, gy = 1;
    const screen = ([x, y]) => [cx + S * (x - gx), cy - S * (y - gy)];
    const f = v => v.toFixed(2);
    function draw() {
      const deg = Number(slider.value), phi = deg * Math.PI / 180;
      out.textContent = `${deg}°`;
      const u = [Math.cos(phi), Math.sin(phi)];
      const proj = pts.map(([x, y]) => x * u[0] + y * u[1]);
      const lo = Math.min(...proj), hi = Math.max(...proj), range = hi - lo;
      const sides = [[0, 1], [1, 2], [2, 0]].map(([i, j]) => Math.abs(proj[i] - proj[j]));
      g.replaceChildren();
      // Projection axis: direction u, offset 95 px from the centroid along the normal.
      const us = [u[0], -u[1]], ms = [u[1], u[0]];
      const qx = cx + 95 * ms[0], qy = cy + 95 * ms[1];
      const at = t => [qx + S * (t - (gx * u[0] + gy * u[1])) * us[0], qy + S * (t - (gx * u[0] + gy * u[1])) * us[1]];
      const [x1, y1] = at(lo - 0.6), [x2, y2] = at(hi + 0.6);
      g.append(el('line', { class: 'tg-axis', x1, y1, x2, y2 }));
      const [r1x, r1y] = at(lo), [r2x, r2y] = at(hi);
      g.append(el('line', { class: 'tg-range', x1: r1x, y1: r1y, x2: r2x, y2: r2y }));
      pts.forEach((p, i) => {
        const [sx, sy] = screen(p), [fx, fy] = at(proj[i]);
        g.append(el('line', { class: 'tg-grid', x1: sx, y1: sy, x2: fx, y2: fy }));
        g.append(el('circle', { class: 'tg-dot', cx: fx, cy: fy, r: 4 }));
      });
      // Right panel: projected sides end to end, and the range twice.
      const B = 20, x0 = 400;
      let x = x0;
      sides.forEach((len, i) => {
        g.append(el('rect', { class: i % 2 ? 'tg-bar tg-bar-alt' : 'tg-bar', x, y: 96, width: Math.max(B * len, 0.5), height: 18 }));
        x += B * len;
      });
      g.append(el('rect', { class: 'tg-range-bar', x: x0, y: 176, width: B * range, height: 18 }));
      g.append(el('rect', { class: 'tg-range-bar tg-bar-alt', x: x0 + B * range, y: 176, width: B * range, height: 18 }));
      status.textContent = `${deg}°: projected sides ${f(sides[0])} + ${f(sides[1])} + ${f(sides[2])} = ${f(2 * range)} = 2 × range ${f(range)}. Averaged over all directions, the width is 6 = half the perimeter.`;
    }
    slider.addEventListener('input', draw);
    draw();
  }

  /* ---------- Figure 6.1: the ratio that bounds omega ---------- */
  function ratio(fig) {
    const g = fig.querySelector('[data-tg-canvas]');
    const status = fig.querySelector('[data-tg-status]');
    const slider = fig.querySelector('[data-tg-delta]');
    const out = fig.querySelector('[data-tg-delta-out]');
    function draw() {
      const delta = Number(slider.value) / 300, r = 6 / delta, x = 330 + (delta - 2) * 280;
      out.textContent = delta.toFixed(2);
      g.replaceChildren();
      g.append(el('line', { class: 'tg-range', x1: x, y1: 112, x2: x, y2: 160 }));
      g.append(el('circle', { class: 'tg-limit', cx: x, cy: 160, r: 7 }));
      g.append(el('text', { class: 'tg-tiny', x, y: 104, 'text-anchor': x > 560 ? 'end' : 'middle' }, `ratio ${r.toFixed(3)}`));
      const note = delta < 8 / 3 - 1e-9 ? 'excluded: it would prove ω > 9/4, against the established upper bound'
        : delta > 3 - 1e-9 ? 'the Euclidean and quantum value: the shared bit costs the whole tripod'
        : Math.abs(delta - 8 / 3) < 1e-9 ? 'the announced extreme point: 8/9 of the tripod'
        : 'allowed by the upper bound';
      status.textContent = `shared bit ${delta.toFixed(3)}: perimeter 6 / ${delta.toFixed(3)} = ${r.toFixed(3)}, a lower bound on ω (${note}).`;
    }
    slider.addEventListener('input', draw);
    draw();
  }

  // Section 8.3, equation (1.1), specialized to the binary diagonal on a unit triangle.
  function stability(fig) {
    const inputs = [...fig.querySelectorAll('input')];
    const status = fig.querySelector('[data-tg-status]');
    const bound = fig.querySelector('[data-bound]');
    const bar = fig.querySelector('[data-fill]');
    function draw() {
      const values = {};
      for (const input of inputs) {
        values[input.name] = input.valueAsNumber;
        input.closest('label').querySelector('output').value = input.value;
      }
      const {copies, error, bits, power, choices} = values;
      const eta = Math.log2(1 + 3 * error / 100) + bits / (bits + power);
      const sumLoss = 1.5 * choices / copies;
      const info = 'Combined error parameter ' + eta.toFixed(3) + '. ';
      const applicable = eta < 1;
      const loss = applicable ? (3 * eta + 1.5 * Math.log2(3) / copies) / (1 - eta) : 0;
      const minimum = applicable ? Math.max(0, 1.5 - loss - sumLoss) : 0;
      bar.style.width = (100 * minimum / 1.5) + '%';
      bound.textContent = applicable ? minimum.toFixed(3) : 'N/A';
      status.textContent = info + (applicable
        ? 'Loss from estimate ' + loss.toFixed(3) + ', from ' + (choices === 0 ? 'one summand ' : (2 ** choices) + ' summands ') + sumLoss.toFixed(3) + '. Bound per copy ' + minimum.toFixed(3) + '.'
        : 'The estimate requires a combined parameter below one.');
    }
    fig.addEventListener('input', draw);
    draw();
  }

  function detour(fig) {
    const height = fig.querySelector('[name="height"]');
    const polygon = fig.querySelector('polygon');
    const route = fig.querySelector('.tg-range');
    const site = fig.querySelector('circle:last-child');
    const status = fig.querySelector('[data-tg-status]');
    function draw() {
      const h = Math.sqrt(3) / 2 * height.valueAsNumber / 100;
      const y = 150 - 100 * h;
      const via = 2 * Math.hypot(0.5, h);
      const extra = (via - 1) / 2;
      polygon.setAttribute('points', '50,150 100,' + y + ' 150,150');
      route.setAttribute('d', 'M50 150L100 ' + y + 'L150 150');
      site.setAttribute('cy', y);
      fig.querySelector('output').value = height.value;
      fig.querySelector('[data-via]').textContent = via.toFixed(3);
      fig.querySelector('[data-extra]').textContent = extra.toFixed(3);
      status.textContent = 'Height ' + h.toFixed(3) + '. Extra price ' + extra.toFixed(3) +
        ' per bit. Total price ' + (1 + extra).toFixed(3) + '.';
    }
    height.addEventListener('input', draw);
    draw();
  }

  const KINDS = { slices, cuts, border, widths, ratio, stability, detour };
  const start = () => {
    for (const fig of document.querySelectorAll('figure[data-tg]')) {
      const run = KINDS[fig.dataset.tg];
      if (run) { fig.classList.add('tg-live'); run(fig); }
    }
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
