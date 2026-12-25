// Interactive and animated figures for Quantum Programming chapters.
// Every figure renders a complete static state without JS and starts paused
// until the reader presses Play or steps through manually.
(() => {
  const SVG_NS = 'http://www.w3.org/2000/svg';
  const PRESENTATION = ['fill', 'font-size', 'font-weight', 'font-style', 'font-family', 'letter-spacing'];

  function whenMathJax(fn) {
    if (window.MathJax && window.MathJax.startup && window.MathJax.startup.promise) {
      window.MathJax.startup.promise.then(fn).catch(() => {});
    } else {
      window.addEventListener('load', () => {
        if (window.MathJax && window.MathJax.startup && window.MathJax.startup.promise) {
          window.MathJax.startup.promise.then(fn).catch(() => {});
        }
      }, { once: true });
    }
  }

  function typesetStatus(el, text) {
    if (!el) return;
    el.textContent = text;
    if (text.includes('\\(')) {
      whenMathJax(() => {
        if (window.MathJax.typesetClear) window.MathJax.typesetClear([el]);
        if (window.MathJax.typesetPromise) return window.MathJax.typesetPromise([el]);
      });
    }
  }

  // Typeset mixed prose + \(...\) SVG labels inside panels/beats once visible,
  // avoiding getComputedTextLength() on display:none elements.
  function typesetVisibleSvgMath(root) {
    if (!root) return;
    const labels = [...root.querySelectorAll('text[data-qp-math]')];
    if (!labels.length) return;
    whenMathJax(async () => {
      for (const label of labels) {
        if (!label.isConnected || label.dataset.qpMathDone) continue;
        label.dataset.qpMathDone = '1';
        const style = getComputedStyle(label);
        const size = parseFloat(style.fontSize) / 1000;
        const line = document.createElementNS(SVG_NS, 'g');
        line.setAttribute('role', 'img');
        line.setAttribute('aria-label', label.textContent);
        const title = document.createElementNS(SVG_NS, 'title');
        title.textContent = label.textContent;
        line.append(title);
        label.before(line);
        let advance = 0;
        for (const part of label.dataset.qpMath.split(/(\\\(.*?\\\))/s).filter(Boolean)) {
          if (part.startsWith('\\(')) {
            const rendered = await window.MathJax.tex2svgPromise(part.slice(2, -2), { display: false });
            const eq = rendered.querySelector('svg');
            const [, , width] = eq.getAttribute('viewBox').split(/\s+/).map(Number);
            const math = document.createElementNS(SVG_NS, 'g');
            math.setAttribute('class', 'diagram-math');
            math.style.color = style.fill;
            math.setAttribute('transform', `translate(${advance} 0) scale(${size})`);
            math.append(...eq.childNodes);
            line.append(math);
            advance += width * size;
          } else {
            const prose = document.createElementNS(SVG_NS, 'text');
            for (const name of PRESENTATION) {
              if (label.hasAttribute(name)) prose.setAttribute(name, label.getAttribute(name));
            }
            prose.setAttribute('x', advance);
            prose.setAttribute('y', 0);
            prose.style.whiteSpace = 'pre';
            prose.setAttribute('aria-hidden', 'true');
            prose.textContent = part;
            line.append(prose);
            advance += prose.getComputedTextLength();
          }
        }
        const limit = Number(label.dataset.maxWidth);
        const scale = limit && advance > limit ? limit / advance : 1;
        const anchor = label.getAttribute('text-anchor');
        const offset = anchor === 'middle' ? (advance * scale) / 2 : anchor === 'end' ? advance * scale : 0;
        line.setAttribute('transform', `translate(${Number(label.getAttribute('x')) - offset} ${Number(label.getAttribute('y'))}) scale(${scale})`);
        label.remove();
      }
    });
  }

  function makeToggle(fig, onTick, intervalMs) {
    let timer = null;
    const btn = fig.querySelector('[data-qp-toggle]');
    const setRunning = (running) => {
      fig.classList.toggle('qp-running', running);
      if (btn) btn.textContent = running ? 'Pause' : 'Play';
    };
    const stop = () => {
      if (timer !== null) {
        clearInterval(timer);
        timer = null;
      }
      setRunning(false);
    };
    const start = () => {
      stop();
      setRunning(true);
      timer = setInterval(onTick, intervalMs);
    };
    if (btn) {
      btn.addEventListener('click', () => (timer !== null ? stop() : start()));
    }
    document.addEventListener('visibilitychange', () => {
      if (document.hidden && timer !== null) stop();
    });
    return { start, stop, isRunning: () => timer !== null };
  }

  // Generic tabbed 2-beat SVG animator (used by 1.1 Classical Elements and 1.2 Quantum Contrast)
  function initTabbedBeats(selector, notes, intervalMs) {
    document.querySelectorAll(selector).forEach((fig) => {
      const bar = fig.querySelector('.qp-anim-bar');
      if (bar) bar.hidden = false;
      const tabs = [...fig.querySelectorAll('[data-tab]')];
      const panels = [...fig.querySelectorAll('[data-panel]')];
      const status = fig.querySelector('[data-qp-status]');
      const stepBtn = fig.querySelector('[data-qp-step]');
      let panelIdx = 0;
      let phase = 0;

      const renderBeat = () => {
        const p = panels[panelIdx];
        if (!p) return;
        p.querySelectorAll('[data-beat]').forEach((el) => {
          const on = Number(el.dataset.beat) === phase;
          el.style.display = on ? '' : 'none';
          el.setAttribute('opacity', on ? '1' : '0');
          if (on) typesetVisibleSvgMath(el);
        });
      };

      const renderPanel = () => {
        tabs.forEach((t, i) => {
          const active = i === panelIdx;
          t.classList.toggle('is-active', active);
          t.setAttribute('aria-selected', String(active));
        });
        panels.forEach((p, i) => {
          p.style.display = i === panelIdx ? '' : 'none';
        });
        typesetStatus(status, notes[panelIdx] || '');
        typesetVisibleSvgMath(panels[panelIdx]);
        renderBeat();
      };

      const tick = () => {
        if (phase === 0) {
          phase = 1;
          renderBeat();
        } else {
          phase = 0;
          panelIdx = (panelIdx + 1) % panels.length;
          renderPanel();
        }
      };

      const ctrl = makeToggle(fig, tick, intervalMs);
      tabs.forEach((t, i) => {
        t.addEventListener('click', () => {
          ctrl.stop();
          panelIdx = i;
          phase = 1;
          renderPanel();
        });
      });
      if (stepBtn) {
        stepBtn.addEventListener('click', () => {
          ctrl.stop();
          tick();
        });
      }
      renderPanel();
    });
  }

  // 1.1: Six core elements of a classical programming language
  initTabbedBeats(
    '[data-qp-anim="classical-elements"]',
    [
      '1. Variables: Named memory slots hold one definite bitstring that can be read anytime without disturbing it.',
      '2. Assignment: y = x copies a value freely; x = 0 overwrites the previous value irreversibly.',
      '3. Conditionals: if / else inspects a variable and executes exactly one branch.',
      '4. Loops: A runtime condition repeats a block of instructions until the counter finishes.',
      '5. Functions: Subroutines compute using temporary local scratch memory, return a value, and discard scratch.',
      '6. Data structures: Arrays and tables in RAM provide direct \\(O(1)\\) random access to any stored element.',
    ],
    2200
  );

  // 1.2: Six core elements contrasted with quantum programming
  initTabbedBeats(
    '[data-qp-anim="quantum-contrast"]',
    [
      '1. Variables → Qubits: A classical variable holds one definite bitstring that can be read freely; a quantum register holds \\(2^n\\) complex amplitudes that collapse when measured.',
      '2. Assignment → Unitary gates: Classical assignment freely copies (y = x) and overwrites (x = 0); quantum evolution is reversible (\\(U\\)) and forbids cloning an unknown state \\(\\ket{\\psi}\\).',
      '3. Conditionals → Controlled gates: Classical if/else inspects a bit and follows one branch; a controlled gate acts coherently on both \\(\\ket{0}\\) and \\(\\ket{1}\\) branches in superposition.',
      '4. Loops → Circuit unrolling & shots: Classical loops repeat until a runtime condition halts; quantum programs unroll \\(k\\) fixed gate layers on the host and repeat shots to sample the output.',
      '5. Functions → Unitary subcircuits: Classical functions discard local scratch memory on return; quantum subroutines \\(U\\) must uncompute scratch ancillas via \\(U^\\dagger\\) back to \\(\\ket{0}\\).',
      '6. Data structures → State encoding & oracles: Classical arrays give direct \\(O(1)\\) RAM lookup; quantum data lives in \\(2^n\\) amplitudes or coherent oracles whose loading costs circuit depth.',
    ],
    2500
  );

  // 1.3: Types of quantum programming languages & SDKs
  initTabbedBeats(
    '[data-qp-anim="language-types"]',
    [
      '1. Imperative languages (Ket, Q#, Silq): Keep sequential control flow while adding quantum-safe rules—such as Q# adjoints and Silq’s automatic uncomputation of scratch qubits via \\(U^\\dagger\\) back to \\(\\ket{0}\\).',
      '2. Functional languages (Quipper, QPL, QML): Use linear type systems so every qubit \\(\\ket{\\psi}\\) is consumed once—catching no-cloning violations at compile time.',
      '3. Host SDKs (Qiskit, Cirq, QDK, PennyLane, Braket): Embed circuit building inside a classical host (Python or Q#) that assembles circuits, transpiles for hardware, and executes shots on simulators or QPUs.',
    ],
    2600
  );

  // 1.4: Four-stage Qiskit workflow (Ideal circuit -> Transpile -> Execute -> Analyze)
  initTabbedBeats(
    '[data-qp-anim="qiskit-workflow"]',
    [
      '1. Ideal circuit: Construct a 2-qubit QuantumCircuit and apply h(0) (putting \\(q_0\\) in superposition) followed by cx(0, 1) (entangling \\(q_1\\) with \\(q_0\\)) to prepare the Bell state \\(\\ket{\\Phi^+} = \\frac{1}{\\sqrt{2}}(\\ket{00}+\\ket{11})\\) without hardware constraints.',
      '2. Transpile: Run generate_preset_pass_manager for FakeBelemV2 to decompose abstract gates like \\(H\\) into native basis gates (RZ, SX, CX) and map logical qubits onto connected physical wires, producing an ISA circuit.',
      '3. Execute: Define six Pauli observables (IZ, IX, ZI, XI, ZZ, XX), align them to the transpiled qubits via apply_layout, and submit one PUB to Estimator to estimate \\(\\bra{\\Phi^+}O\\ket{\\Phi^+}\\) across thousands of shots.',
      '4. Analyze: Plot pub_result.data.evs across the six observables. Single-qubit marginals (IZ, IX, ZI, XI) sit near \\(0\\) (each qubit alone looks random), while two-qubit correlations (ZZ, XX) sit near \\(+1\\)—damped slightly below \\(1\\) by simulated gate and readout noise.',
    ],
    2600
  );

  // 1.6: Four postulates of quantum mechanics (die intuition -> formal postulate)
  initTabbedBeats(
    '[data-qp-anim="four-postulates"]',
    [
      'Postulate 1 (State space): An isolated system is a unit vector \\(\\ket{\\psi}\\) in a complex Hilbert space \\(\\mathcal{H}\\) (\\(\\|\\ket{\\psi}\\| = 1\\)). A die lives in \\(6\\)-D space; \\(n\\) qubits live in \\(2^n\\)-D space—replacing classical variables.',
      'Postulate 2 (Evolution): Isolated evolution is a unitary operator \\(U\\) (\\(U^\\dagger U = I\\)) that rotates \\(\\ket{\\psi}\\) while preserving length. Every ideal gate is reversible, enforcing no-cloning and ancilla uncomputation.',
      'Postulate 3 (Measurement): Measuring an observable projects \\(\\ket{\\psi}\\) onto an eigenspace with probability \\(|\\text{amplitude}|^2\\) (Born rule). Readout collapses state, ruling out mid-circuit print and requiring shot loops.',
      'Postulate 4 (Composite systems): Combined systems live in the tensor product \\(\\mathcal{H}_1 \\otimes \\mathcal{H}_2\\) (dimension \\(6\\times 6 = 36\\) for two dice; \\(2^n\\) for \\(n\\) qubits), enabling coherent controlled gates and entanglement.',
    ],
    2600
  );

  // 1.5: Quantum dice live roll & collapse animation (with actual pip faces)
  const DIE_PIPS = {
    1: [[0, 0]],
    2: [[-10, -10], [10, 10]],
    3: [[-10, -10], [0, 0], [10, 10]],
    4: [[-10, -10], [10, -10], [-10, 10], [10, 10]],
    5: [[-10, -10], [10, -10], [0, 0], [-10, 10], [10, 10]],
    6: [[-10, -10], [10, -10], [-10, 0], [10, 0], [-10, 10], [10, 10]],
  };

  function drawDieFace(group, face, color) {
    if (!group) return;
    const cx = Number(group.dataset.cx);
    const cy = Number(group.dataset.cy);
    const box = group.querySelector('rect');
    group.querySelectorAll('.die-pip, .die-q').forEach((n) => n.remove());
    if (face === 0) {
      if (box) {
        box.setAttribute('stroke-dasharray', '4 3');
        box.setAttribute('fill', '#f7f9fa');
      }
      const q = document.createElementNS(SVG_NS, 'text');
      q.setAttribute('class', 'die-q');
      q.setAttribute('x', String(cx));
      q.setAttribute('y', String(cy + 6));
      q.setAttribute('text-anchor', 'middle');
      q.setAttribute('font-family', 'var(--sans, system-ui, sans-serif)');
      q.setAttribute('font-size', '18');
      q.setAttribute('font-weight', '700');
      q.setAttribute('fill', color);
      q.textContent = '?';
      group.appendChild(q);
    } else {
      if (box) {
        box.removeAttribute('stroke-dasharray');
        box.setAttribute('fill', '#ffffff');
      }
      (DIE_PIPS[face] || []).forEach(([dx, dy]) => {
        const dot = document.createElementNS(SVG_NS, 'circle');
        dot.setAttribute('class', 'die-pip');
        dot.setAttribute('cx', String(cx + dx));
        dot.setAttribute('cy', String(cy + dy));
        dot.setAttribute('r', '3.4');
        dot.setAttribute('fill', color);
        group.appendChild(dot);
      });
    }
  }

  document.querySelectorAll('[data-qp-anim="quantum-dice"]').forEach((fig) => {
    const bar = fig.querySelector('.qp-anim-bar');
    if (bar) bar.hidden = false;
    const status = fig.querySelector('[data-qp-status]');
    const rollBtn = fig.querySelector('[data-dice-roll]');
    const faces = [2, 3, 4, 5];
    let step = 1;
    let outcome = 4;

    const render = () => {
      const col = outcome - 1;
      const dInd1 = fig.querySelector('[data-die="ind-1"]');
      const dInd2 = fig.querySelector('[data-die="ind-2"]');
      const dEnt1 = fig.querySelector('[data-die="ent-1"]');
      const dEnt2 = fig.querySelector('[data-die="ent-2"]');
      if (step === 0) {
        drawDieFace(dInd1, 0, 'var(--accent, #225c66)');
        drawDieFace(dInd2, 0, 'var(--accent, #225c66)');
        drawDieFace(dEnt1, 0, '#b27142');
        drawDieFace(dEnt2, 0, '#b27142');
      } else {
        drawDieFace(dInd1, 0, 'var(--accent, #225c66)');
        drawDieFace(dInd2, outcome, 'var(--accent, #225c66)');
        drawDieFace(dEnt1, outcome, '#8a4a20');
        drawDieFace(dEnt2, outcome, '#8a4a20');
      }
      fig.querySelectorAll('[data-ind-cell]').forEach((rect) => {
        const c = Number(rect.dataset.col);
        if (step === 0) {
          rect.setAttribute('fill', 'rgba(34,92,102,0.16)');
          rect.setAttribute('stroke', 'var(--line, #c8d2ce)');
          rect.setAttribute('stroke-width', '0.9');
        } else if (c === col) {
          rect.setAttribute('fill', 'rgba(34,92,102,0.48)');
          rect.setAttribute('stroke', 'var(--accent, #225c66)');
          rect.setAttribute('stroke-width', '1.5');
        } else {
          rect.setAttribute('fill', 'rgba(34,92,102,0.05)');
          rect.setAttribute('stroke', 'var(--line, #e2e5e3)');
          rect.setAttribute('stroke-width', '0.8');
        }
      });
      const colBox = fig.querySelector('[data-ind-colbox]');
      if (colBox) {
        colBox.setAttribute('opacity', step === 1 ? '1' : '0');
        colBox.setAttribute('x', String(76 + col * 28));
      }
      fig.querySelectorAll('[data-ent-cell]').forEach((rect) => {
        const r = Number(rect.dataset.row);
        if (step === 0) {
          rect.setAttribute('fill', 'rgba(178,113,66,0.34)');
          rect.setAttribute('stroke', '#b27142');
          rect.setAttribute('stroke-width', '1.3');
        } else if (r === col) {
          rect.setAttribute('fill', 'rgba(178,113,66,0.78)');
          rect.setAttribute('stroke', '#8a4a20');
          rect.setAttribute('stroke-width', '2.2');
        } else {
          rect.setAttribute('fill', 'rgba(178,113,66,0.08)');
          rect.setAttribute('stroke', 'var(--line, #e2e5e3)');
          rect.setAttribute('stroke-width', '0.9');
        }
      });
      const leftLabel = fig.querySelector('[data-ind-label]');
      const rightLabel = fig.querySelector('[data-ent-label]');
      if (step === 0) {
        if (leftLabel) leftLabel.textContent = 'Superposition: all 36 pairs active';
        if (rightLabel) rightLabel.textContent = 'Superposition: 4 diagonal pairs active';
        typesetStatus(status, 'Both pairs of dice are rolling in superposition before measurement.');
      } else {
        if (leftLabel) leftLabel.textContent = `Die 2 = ${outcome}: Die 1 still spans 1–6`;
        if (rightLabel) rightLabel.textContent = `Die 2 = ${outcome}: Die 1 collapses to ${outcome}`;
        typesetStatus(status, `Die 2 landed on \\(\\ket{${outcome}}\\). Independent Die 1 stays uncollapsed; connected Die 1 immediately locks to \\(\\ket{${outcome}${outcome}}\\).`);
      }
    };

    const tick = () => {
      if (step === 0) {
        outcome = faces[(faces.indexOf(outcome) + 1) % faces.length];
        step = 1;
      } else {
        step = 0;
      }
      render();
    };

    const ctrl = makeToggle(fig, tick, 2100);
    if (rollBtn) {
      rollBtn.addEventListener('click', () => {
        ctrl.stop();
        outcome = faces[Math.floor(Math.random() * faces.length)];
        step = 1;
        render();
      });
    }
    render();
  });

  // 1.5: Interactive random quantum-modeling practice generator
  document.querySelectorAll('[data-qp-practice="quantum-model"]').forEach((fig) => {
    const bar = fig.querySelector('.qp-anim-bar');
    if (bar) bar.hidden = false;
    const tagEl = fig.querySelector('[data-pr-tag]');
    const promptEl = fig.querySelector('[data-pr-prompt]');
    const qEl = fig.querySelector('[data-pr-question]');
    const choicesEl = fig.querySelector('[data-pr-choices]');
    const fbEl = fig.querySelector('[data-pr-feedback]');
    const hintBox = fig.querySelector('[data-pr-hint]');
    const solBox = fig.querySelector('[data-pr-solution]');
    const hintBtn = fig.querySelector('[data-pr-toggle-hint]');
    const solBtn = fig.querySelector('[data-pr-toggle-sol]');
    const newBtn = fig.querySelector('[data-pr-new]');
    const catBtns = [...fig.querySelectorAll('[data-pr-cat]')];

    const pick = (arr) => arr[Math.floor(Math.random() * arr.length)];
    const shuffle = (arr) => {
      const a = [...arr];
      for (let i = a.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [a[i], a[j]] = [a[j], a[i]];
      }
      return a;
    };

    function genSingle() {
      const systems = [
        { name: 'an 8-sided quantum die', d: 8, states: ['1','2','3','4','5','6','7','8'], sample: '5' },
        { name: 'a 4-sided tetrahedral quantum die', d: 4, states: ['1','2','3','4'], sample: '3' },
        { name: 'a 12-sided quantum die', d: 12, states: ['1','2','\\dots','12'], sample: '7' },
        { name: 'a quantum spinner with 5 equal sectors', d: 5, states: ['1','2','3','4','5'], sample: '2' },
        { name: 'a quantum traffic light', d: 3, states: ['R','Y','G'], sample: 'G' },
        { name: 'a quantum compass with 4 cardinal directions', d: 4, states: ['N','E','S','W'], sample: 'E' },
        { name: 'a quantum card suit selector', d: 4, states: ['\\spadesuit','\\heartsuit','\\diamondsuit','\\clubsuit'], sample: '\\heartsuit' },
      ];
      const s = pick(systems);
      const ketList = s.states.map((x) => (x === '\\dots' ? '\\dots' : `\\ket{${x}}`)).join(' + ');
      return {
        tag: 'Single system · Superposition',
        prompt: `Model ${s.name} in an equal superposition of all ${s.d} outcomes before measurement.`,
        question: `What is the normalized state \\(\\ket{\\psi}\\) and the probability of measuring \\(\\ket{${s.sample}}\\)?`,
        choices: shuffle([
          { label: `\\(\\ket{\\psi} = \\frac{1}{\\sqrt{${s.d}}}(${ketList}),\\; P = \\frac{1}{${s.d}}\\)`, ok: true },
          { label: `\\(\\ket{\\psi} = \\frac{1}{${s.d}}(${ketList}),\\; P = \\frac{1}{${s.d}}\\)`, ok: false },
          { label: `\\(\\ket{\\psi} = \\frac{1}{\\sqrt{${s.d}}}(${ketList}),\\; P = \\frac{1}{\\sqrt{${s.d}}}\\)`, ok: false },
          { label: `\\(\\ket{\\psi} = ${s.d}(${ketList}),\\; P = \\frac{1}{${s.d * s.d}}\\)`, ok: false },
        ]),
        hint: `For ${s.d} equally likely basis states, each amplitude is \\(\\frac{1}{\\sqrt{${s.d}}}\\) so that \\(\\sum_{k=1}^{${s.d}} \\left|\\frac{1}{\\sqrt{${s.d}}}\\right|^2 = 1\\).`,
        solution: `The Hilbert space has dimension \\(${s.d}\\). The equal superposition is \\(\\ket{\\psi} = \\frac{1}{\\sqrt{${s.d}}}(${ketList})\\). By the Born rule, measuring \\(\\ket{${s.sample}}\\) occurs with probability \\(\\left|\\frac{1}{\\sqrt{${s.d}}}\\right|^2 = \\frac{1}{${s.d}}\\).`,
      };
    }

    function genIndependent() {
      const pairs = [
        { a: 'a quantum coin (\\(\\ket{H},\\ket{T}\\))', d1: 2, s1: '\\ket{H}+\\ket{T}', b: 'a 4-sided quantum die', d2: 4, s2: '\\ket{1}+\\dots+\\ket{4}', m: '3' },
        { a: 'a 3-sector quantum spinner', d1: 3, s1: '\\ket{1}+\\ket{2}+\\ket{3}', b: 'a quantum coin (\\(\\ket{H},\\ket{T}\\))', d2: 2, s2: '\\ket{H}+\\ket{T}', m: 'H' },
        { a: 'a 4-sided quantum die', d1: 4, s1: '\\ket{1}+\\dots+\\ket{4}', b: 'a 6-sided quantum die', d2: 6, s2: '\\ket{1}+\\dots+\\ket{6}', m: '5' },
        { a: 'a quantum traffic light (\\(\\ket{R},\\ket{Y},\\ket{G}\\))', d1: 3, s1: '\\ket{R}+\\ket{Y}+\\ket{G}', b: 'a 4-direction compass', d2: 4, s2: '\\ket{N}+\\ket{E}+\\ket{S}+\\ket{W}', m: 'N' },
      ];
      const p = pick(pairs);
      const dim = p.d1 * p.d2;
      return {
        tag: 'Independent pair · Tensor product',
        prompt: `Combine ${p.a} and ${p.b} independently, each in an equal superposition. Suppose the second system is measured and lands on \\(\\ket{${p.m}}\\).`,
        question: `What is the composite Hilbert-space dimension, and what is the state after measuring system 2?`,
        choices: shuffle([
          { label: `Dim \\(${dim}\\); state \\(\\frac{1}{\\sqrt{${p.d1}}}(${p.s1}) \\otimes \\ket{${p.m}}\\)`, ok: true },
          { label: `Dim \\(${p.d1 + p.d2}\\); state \\(\\frac{1}{\\sqrt{${p.d1}}}(${p.s1}) \\otimes \\ket{${p.m}}\\)`, ok: false },
          { label: `Dim \\(${dim}\\); state collapses completely to \\(\\ket{${p.m}${p.m}}\\)`, ok: false },
          { label: `Dim \\(${dim}\\); state \\(\\frac{1}{\\sqrt{${dim}}}(${p.s1}) \\otimes \\ket{${p.m}}\\)`, ok: false },
        ]),
        hint: `Tensor product dimensions multiply (\\(${p.d1} \\times ${p.d2}\\)). Measuring one half of a product state collapses only that half.`,
        solution: `The composite space \\(\\mathcal{H}_1 \\otimes \\mathcal{H}_2\\) has dimension \\(${p.d1} \\times ${p.d2} = ${dim}\\). Because the two systems are independent (product state), measuring system 2 as \\(\\ket{${p.m}}\\) leaves system 1 completely uncollapsed: \\(\\frac{1}{\\sqrt{${p.d1}}}(${p.s1}) \\otimes \\ket{${p.m}}\\).`,
      };
    }

    function genEntangled() {
      const cases = [
        { desc: 'Two quantum coins are locked so they always land on opposite faces', terms: ['HT','TH'], k: 2, m2: 'T', out: 'HT' },
        { desc: 'Two quantum switches are wired to always match (both 0 or both 1)', terms: ['00','11'], k: 2, m2: '1', out: '11' },
        { desc: 'Two 4-sided dice are glued so only matching pairs \\((1,1), (2,2), (3,3)\\) occur', terms: ['11','22','33'], k: 3, m2: '2', out: '22' },
        { desc: 'Two compasses are locked antiparallel (N–S, S–N, E–W, W–E)', terms: ['NS','SN','EW','WE'], k: 4, m2: 'W', out: 'EW' },
        { desc: 'Two traffic lights are coupled so one is Red whenever the other is Green', terms: ['RG','GR'], k: 2, m2: 'R', out: 'GR' },
      ];
      const c = pick(cases);
      const sum = c.terms.map((t) => `\\ket{${t}}`).join(' + ');
      return {
        tag: 'Connected pair · Entanglement',
        prompt: `${c.desc}, forming an equal superposition over the ${c.k} allowed pairs.`,
        question: `Write \\(\\ket{\\psi}\\), classify it, and give the state if system 2 is measured as \\(\\ket{${c.m2}}\\).`,
        choices: shuffle([
          { label: `\\(\\frac{1}{\\sqrt{${c.k}}}(${sum})\\), entangled → collapses to \\(\\ket{${c.out}}\\)`, ok: true },
          { label: `\\(\\frac{1}{\\sqrt{${c.k}}}(${sum})\\), separable → system 1 stays in superposition`, ok: false },
          { label: `\\(\\frac{1}{${c.k}}(${sum})\\), entangled → collapses to \\(\\ket{${c.out}}\\)`, ok: false },
          { label: `\\(\\frac{1}{\\sqrt{${c.k}}}(${sum})\\), entangled → probability of \\(\\ket{${c.out}}\\) is \\(1\\) before measuring`, ok: false },
        ]),
        hint: `Normalize over the ${c.k} allowed joint terms with \\(\\frac{1}{\\sqrt{${c.k}}}\\). Ask whether the sum can be factored as \\(\\ket{\\psi_1}\\otimes\\ket{\\psi_2}\\).`,
        solution: `The normalized state is \\(\\ket{\\psi} = \\frac{1}{\\sqrt{${c.k}}}(${sum})\\). It cannot be written as \\(\\ket{\\psi_1}\\otimes\\ket{\\psi_2}\\), so it is entangled. Measuring system 2 as \\(\\ket{${c.m2}}\\) leaves only the term \\(\\ket{${c.out}}\\), immediately fixing system 1.`,
      };
    }

    function genWeighted() {
      const cases = [
        { name: 'a biased quantum coin', labels: ['H','T'], w: [1, 2], targetIdx: 1 },
        { name: 'a 2-level qubit', labels: ['0','1'], w: [3, 4], targetIdx: 0 },
        { name: 'a weighted 3-sector spinner', labels: ['1','2','3'], w: [1, 1, 2], targetIdx: 2 },
        { name: 'a biased 3-color signal', labels: ['R','Y','G'], w: [2, 1, 2], targetIdx: 0 },
      ];
      const c = pick(cases);
      const normSq = c.w.reduce((acc, v) => acc + v * v, 0);
      const tVal = c.w[c.targetIdx];
      const tLbl = c.labels[c.targetIdx];
      const raw = c.w.map((v, i) => `${v === 1 ? '' : v}\\ket{${c.labels[i]}}`).join(' + ');
      return {
        tag: 'Weighted amplitudes · Born rule',
        prompt: `Before normalization, ${c.name} has unnormalized state \\(${raw}\\).`,
        question: `What is the normalization factor and the probability of measuring \\(\\ket{${tLbl}}\\)?`,
        choices: shuffle([
          { label: `Factor \\(\\frac{1}{\\sqrt{${normSq}}}\\), \\(P(\\ket{${tLbl}}) = \\frac{${tVal * tVal}}{${normSq}}\\)`, ok: true },
          { label: `Factor \\(\\frac{1}{${c.w.reduce((a, b) => a + b, 0)}}\\), \\(P(\\ket{${tLbl}}) = \\frac{${tVal}}{${c.w.reduce((a, b) => a + b, 0)}}\\)`, ok: false },
          { label: `Factor \\(\\frac{1}{\\sqrt{${normSq}}}\\), \\(P(\\ket{${tLbl}}) = \\frac{${tVal}}{${normSq}}\\)`, ok: false },
          { label: `Factor \\(\\frac{1}{${normSq}}\\), \\(P(\\ket{${tLbl}}) = \\frac{${tVal * tVal}}{${normSq}}\\)`, ok: false },
        ]),
        hint: `Sum the squares of the weights: \\(${c.w.map((v) => `${v}^2`).join(' + ')} = ${normSq}\\), then divide by \\(\\sqrt{${normSq}}\\).`,
        solution: `The squared norm is \\(${c.w.map((v) => `${v}^2`).join(' + ')} = ${normSq}\\), so the normalized state is \\(\\ket{\\psi} = \\frac{1}{\\sqrt{${normSq}}}(${raw})\\). The probability of \\(\\ket{${tLbl}}\\) is \\(\\left|\\frac{${tVal}}{\\sqrt{${normSq}}}\\right|^2 = \\frac{${tVal * tVal}}{${normSq}}\\).`,
      };
    }

    const generators = { single: genSingle, independent: genIndependent, entangled: genEntangled, weighted: genWeighted };
    let category = 'any';

    function loadProblem() {
      const key = category === 'any' ? pick(['single', 'independent', 'entangled', 'weighted']) : category;
      const prob = generators[key]();
      if (tagEl) tagEl.textContent = prob.tag;
      if (promptEl) promptEl.innerHTML = prob.prompt;
      if (qEl) qEl.innerHTML = prob.question;
      if (fbEl) {
        fbEl.textContent = '';
        fbEl.className = 'qp-practice-feedback';
      }
      if (hintBox) {
        hintBox.hidden = true;
        hintBox.innerHTML = `<p><strong>Hint:</strong> ${prob.hint}</p>`;
      }
      if (solBox) {
        solBox.hidden = true;
        solBox.innerHTML = `<p><strong>Solution:</strong> ${prob.solution}</p>`;
      }
      if (hintBtn) hintBtn.textContent = 'Show hint';
      if (solBtn) solBtn.textContent = 'Reveal solution';
      if (choicesEl) {
        choicesEl.innerHTML = '';
        prob.choices.forEach((ch) => {
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.innerHTML = ch.label;
          btn.addEventListener('click', () => {
            choicesEl.querySelectorAll('button').forEach((b) => b.classList.remove('is-correct', 'is-wrong'));
            if (ch.ok) {
              btn.classList.add('is-correct');
              if (fbEl) {
                fbEl.textContent = 'Correct.';
                fbEl.className = 'qp-practice-feedback ok';
              }
            } else {
              btn.classList.add('is-wrong');
              if (fbEl) {
                fbEl.textContent = 'Not quite — check normalization or entanglement and try again.';
                fbEl.className = 'qp-practice-feedback no';
              }
            }
          });
          choicesEl.appendChild(btn);
        });
      }
      whenMathJax(() => {
        if (window.MathJax.typesetClear) window.MathJax.typesetClear([fig]);
        if (window.MathJax.typesetPromise) return window.MathJax.typesetPromise([fig]);
      });
    }

    catBtns.forEach((btn) => {
      btn.addEventListener('click', () => {
        category = btn.dataset.prCat;
        catBtns.forEach((b) => {
          const on = b === btn;
          b.classList.toggle('is-active', on);
          b.setAttribute('aria-pressed', String(on));
        });
        loadProblem();
      });
    });
    if (newBtn) newBtn.addEventListener('click', loadProblem);
    if (hintBtn && hintBox) {
      hintBtn.addEventListener('click', () => {
        hintBox.hidden = !hintBox.hidden;
        hintBtn.textContent = hintBox.hidden ? 'Show hint' : 'Hide hint';
      });
    }
    if (solBtn && solBox) {
      solBtn.addEventListener('click', () => {
        solBox.hidden = !solBox.hidden;
        solBtn.textContent = solBox.hidden ? 'Reveal solution' : 'Hide solution';
      });
    }
    loadProblem();
  });

  // 1.7: Interactive clickable history timeline dots
  document.querySelectorAll('[data-qp-history="timeline"]').forEach((fig) => {
    const bar = fig.querySelector('.qp-anim-bar');
    if (bar) bar.hidden = false;
    const dots = [...fig.querySelectorAll('[data-hist-idx]')];
    const caption = fig.querySelector('[data-qp-status]');
    const prevBtn = fig.querySelector('[data-hist-prev]');
    const nextBtn = fig.querySelector('[data-hist-next]');
    let current = 0;

    const select = (idx) => {
      current = (idx + dots.length) % dots.length;
      dots.forEach((d, i) => {
        const on = i === current;
        d.classList.toggle('is-active', on);
        d.setAttribute('aria-pressed', String(on));
      });
      const detail = dots[current]?.dataset.histDetail || '';
      typesetStatus(caption, detail);
    };

    dots.forEach((d, i) => {
      d.addEventListener('click', () => select(i));
      d.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          select(i);
        }
      });
    });
    if (prevBtn) prevBtn.addEventListener('click', () => select(current - 1));
    if (nextBtn) nextBtn.addEventListener('click', () => select(current + 1));
    select(0);
  });
})();
