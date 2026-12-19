/* A figure whose parts select a panel. Markup:
     <div data-panels="prefix-">  … [data-select="id"] parts (one with .is-selected) …
       … [data-panel="id"] panels …
       optional [data-touches="id1 id2"] marks, given .is-near when either end is selected
     data-stack on the root: the width (px) below which the panel sits under the figure (default 760)
   Selecting a part shows its panel, hides the others and records #prefix-id in the address.
   Without this script every panel is shown in turn. */
(() => {
  'use strict';
  document.querySelectorAll('[data-panels]').forEach(root => {
    const prefix = root.dataset.panels;
    const panels = [...root.querySelectorAll('[data-panel]')];
    const parts = [...root.querySelectorAll('[data-select]')].filter(p => !p.matches('[data-panel]'));
    const marks = [...root.querySelectorAll('[data-touches]')];
    const stacked = window.matchMedia(`(max-width: ${Number(root.dataset.stack) || 760}px)`);
    if (!panels.length) return;
    root.classList.add('panels-ready');
    const show = id => {
      if (!panels.some(p => p.dataset.panel === id)) return false;
      panels.forEach(p => { p.hidden = p.dataset.panel !== id; });
      parts.forEach(p => p.classList.toggle('is-selected', p.dataset.select === id));
      marks.forEach(m => m.classList.toggle('is-near', m.dataset.touches.split(' ').includes(id)));
      return true;
    };
    root.addEventListener('click', e => {
      const part = e.target.closest('[data-select]');
      if (!part || !root.contains(part) || !show(part.dataset.select)) return;
      e.preventDefault();
      history.replaceState(null, '', '#' + prefix + part.dataset.select);
      const figure = root.querySelector('figure, svg');
      if (part.closest('[data-panel]') || stacked.matches)
        (part.closest('[data-panel]') ? figure : root.querySelector('[data-panel]:not([hidden])'))
          ?.scrollIntoView({behavior: 'smooth', block: 'start'});
    });
    const initial = parts.find(p => p.classList.contains('is-selected'))?.dataset.select || panels[0].dataset.panel;
    const fromHash = () => (location.hash.startsWith('#' + prefix) && show(location.hash.slice(prefix.length + 1))) || show(initial);
    window.addEventListener('hashchange', fromHash);
    fromHash();
  });
})();
