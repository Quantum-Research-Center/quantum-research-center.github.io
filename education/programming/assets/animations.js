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
      '1. Ideal circuit: Map the problem to abstract, hardware-agnostic gates—here H and CNOT prepare the Bell state \\(\\ket{\\Phi^+} = \\frac{1}{\\sqrt{2}}(\\ket{00}+\\ket{11})\\) without chip constraints.',
      '2. Transpile: Rewrite the ideal circuit into an ISA circuit using only the backend’s native basis gates (RZ, SX, CX) and connected physical qubits.',
      '3. Execute: Submit a Primitive Unified Bloc (PUB) to Estimator, which runs thousands of shots to estimate \\(\\bra{\\Phi^+}O\\ket{\\Phi^+}\\) for each layout-mapped observable.',
      '4. Analyze: Single-qubit marginals (IZ, IX, ZI, XI) sit near \\(0\\), while two-qubit correlations (ZZ, XX) sit near \\(+1\\)—slightly damped below \\(1\\) by hardware noise.',
    ],
    2600
  );

  // 1.5: Quantum dice live roll & collapse animation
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
})();
