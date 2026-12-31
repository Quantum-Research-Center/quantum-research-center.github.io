// Pinned local MathJax bundle: no CDN is needed when presenting.
window.MathJax = {
  tex: {
    inlineMath: [['\\(', '\\)']],
    displayMath: [['\\[', '\\]']],
    packages: ['base', 'ams', 'newcommand', 'configmacros'],
    macros: {
      ket: ['\\lvert #1\\rangle', 1],
      bra: ['\\langle #1\\rvert', 1],
      NP: '\\mathsf{NP}', BPP: '\\mathsf{BPP}', BQP: '\\mathsf{BQP}',
      braket: ['\\langle #1\\vert #2\\rangle', 2],
      ketbra: ['\\lvert #1\\rangle\\!\\langle #2\\rvert', 2],
      tr: '\\operatorname{tr}'
    }
  },
  svg: { fontCache: 'local' },
  options: { enableMenu: false },
  startup: {
    pageReady: async () => {
      await MathJax.startup.defaultPageReady();
      // An inline formula cannot break, so one wider than its column would widen the whole page on a phone: it scrolls
      // within its own line instead. Widths are all read before any formula is changed.
      const wide = [...document.querySelectorAll('mjx-container:not([display="true"])')].filter(math => {
        let block = math.parentElement;
        while (block && getComputedStyle(block).display.startsWith('inline')) block = block.parentElement;
        return block && !math.closest('svg') && block.clientWidth && math.getBoundingClientRect().width > block.clientWidth;
      });
      wide.forEach(math => math.classList.add('wide-inline'));
      // SVG text cannot contain HTML math containers. Convert its TeX to native
      // MathJax SVG and retain the existing label's position and baseline.
      const namespace = 'http://www.w3.org/2000/svg';
      // Prose pieces keep the label's look; typeset groups keep its class and data
      // attributes, so scripts and CSS that address the label still find it.
      const PRESENTATION = ['fill', 'font-size', 'font-weight', 'font-style', 'font-family', 'letter-spacing', 'paint-order', 'stroke', 'stroke-width', 'stroke-linejoin'];
      // A label drawn with a halo (paint-order="stroke") gets the same halo on its
      // typeset math, so lines behind the label do not show through the glyphs.
      const halo = (label, math, scale) => {
        if (!/stroke/.test(label.getAttribute('paint-order') || '') || !label.getAttribute('stroke')) return;
        const width = Number(label.getAttribute('stroke-width') || 3) / scale;
        for (const node of [math, ...math.querySelectorAll('[stroke-width], [stroke]')]) {
          node.setAttribute('stroke', label.getAttribute('stroke'));
          node.setAttribute('stroke-width', width);
          node.setAttribute('stroke-linejoin', 'round');
          node.setAttribute('paint-order', 'stroke');
        }
      };
      const keepHooks = (label, target) => {
        const cls = label.getAttribute('class');
        if (cls) target.setAttribute('class', [target.getAttribute('class'), cls].filter(Boolean).join(' '));
        for (const attr of label.attributes) if (attr.name.startsWith('data-') && !['data-tex', 'data-math', 'data-max-width'].includes(attr.name)) target.setAttribute(attr.name, attr.value);
      };
      for (const label of document.querySelectorAll('svg text[data-tex]')) {
        const rendered = await MathJax.tex2svgPromise(label.dataset.tex, { display: false });
        const equation = rendered.querySelector('svg');
        const [, , width] = equation.getAttribute('viewBox').split(/\s+/).map(Number);
        const style = getComputedStyle(label);
        // Labels may declare the room they have; shrink wide equations to fit it.
        const limit = Number(label.dataset.maxWidth);
        const scale = Math.min(parseFloat(style.fontSize) / 1000, limit ? limit / width : Infinity);
        const x = Number(label.getAttribute('x'));
        const y = Number(label.getAttribute('y'));
        const anchor = label.getAttribute('text-anchor');
        const offset = anchor === 'middle' ? width * scale / 2 : anchor === 'end' ? width * scale : 0;
        const group = document.createElementNS(namespace, 'g');
        group.setAttribute('class', 'diagram-math');
        group.style.color = style.fill;
        group.setAttribute('transform', `translate(${x - offset} ${y}) scale(${scale})`);
        group.setAttribute('role', 'img');
        group.setAttribute('aria-label', label.textContent);
        group.dataset.tex = label.dataset.tex;
        keepHooks(label, group);
        const title = document.createElementNS(namespace, 'title');
        title.textContent = label.textContent;
        group.append(title, ...equation.childNodes);
        halo(label, group, scale);
        label.replaceWith(group);
      }
      // Labels mixing prose and \(...\) keep the prose as SVG text in the label's
      // own font, typeset only the math, and set the pieces side by side.
      for (const label of document.querySelectorAll('svg text[data-math]')) {
        const style = getComputedStyle(label);
        const size = parseFloat(style.fontSize) / 1000;
        const line = document.createElementNS(namespace, 'g');
        line.setAttribute('role', 'img');
        line.setAttribute('aria-label', label.textContent);
        const title = document.createElementNS(namespace, 'title');
        title.textContent = label.textContent;
        line.append(title);
        label.before(line);
        let advance = 0;
        for (const part of label.dataset.math.split(/(\\\(.*?\\\))/s).filter(Boolean)) {
          if (part.startsWith('\\(')) {
            const rendered = await MathJax.tex2svgPromise(part.slice(2, -2), { display: false });
            const equation = rendered.querySelector('svg');
            const [, , width] = equation.getAttribute('viewBox').split(/\s+/).map(Number);
            const math = document.createElementNS(namespace, 'g');
            math.setAttribute('class', 'diagram-math');
            math.style.color = style.fill;
            math.setAttribute('transform', `translate(${advance} 0) scale(${size})`);
            math.append(...equation.childNodes);
            halo(label, math, size);
            line.append(math);
            advance += width * size;
          } else {
            const prose = document.createElementNS(namespace, 'text');
            if (label.getAttribute('class')) prose.setAttribute('class', label.getAttribute('class'));
            if (label.getAttribute('style')) prose.setAttribute('style', label.getAttribute('style'));
            for (const name of PRESENTATION) if (label.hasAttribute(name)) prose.setAttribute(name, label.getAttribute(name));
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
        const offset = anchor === 'middle' ? advance * scale / 2 : anchor === 'end' ? advance * scale : 0;
        line.setAttribute('transform', `translate(${Number(label.getAttribute('x')) - offset} ${Number(label.getAttribute('y'))}) scale(${scale})`);
        line.dataset.math = label.dataset.math;
        keepHooks(label, line);
        label.remove();
      }
      document.documentElement.dataset.mathReady = 'true';
    }
  }
};
