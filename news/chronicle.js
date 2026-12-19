/* The news chronicle: selecting a mark shows its item in the panel; the kind buttons show or hide marks.
   Without this script every mark is a plain link to its item's page. */
(() => {
  'use strict';
  const root = document.querySelector('.news-chronicle-wrap');
  if (!root) return;
  const data = JSON.parse(document.getElementById('nc-data').textContent);
  const svg = root.querySelector('.news-chronicle');
  const panel = root.querySelector('.nc-panel');
  const marks = [...svg.querySelectorAll('.nc-mark')];
  const figures = new Map();
  const set = (sel, prop, value) => { const el = panel.querySelector(sel); if (el) el[prop] = value; };

  const figureFor = async url => {
    if (!figures.has(url)) figures.set(url, fetch(url).then(r => r.ok ? r.text() : '').then(text => {
      const page = new DOMParser().parseFromString(text, 'text/html');
      const art = page.querySelector('.article-banner svg, .article-figure svg');
      if (!art) return '';
      art.removeAttribute('role'); art.removeAttribute('aria-label');
      return '<div class="article-figure card-figure" aria-hidden="true">' + art.outerHTML + '</div>';
    }).catch(() => ''));
    return figures.get(url);
  };

  const show = async id => {
    const item = data[id];
    if (!item) return false;
    marks.forEach(m => m.classList.toggle('is-selected', m.dataset.select === id));
    panel.style.setProperty('--field', `var(${item.colour})`);
    set('.nc-kind', 'textContent', item.kind);
    panel.querySelector('.nc-meta').childNodes[1].textContent = ` · ${item.date} · `;
    set('.nc-field', 'textContent', item.field);
    set('.nc-title', 'textContent', item.title);
    set('.nc-title', 'href', item.url);
    set('.nc-open', 'href', item.url);
    set('.nc-label', 'textContent', item.label);
    set('.nc-text', 'textContent', item.text);
    const slot = panel.querySelector('.nc-figure');
    slot.innerHTML = '';
    panel.classList.toggle('has-figure', item.figure);
    if (item.figure) {
      const art = await figureFor(item.url);
      if (marks.find(m => m.classList.contains('is-selected'))?.dataset.select === id) slot.innerHTML = art;
    }
    if (window.MathJax?.typesetPromise) MathJax.typesetPromise([panel]).catch(() => {});
    return true;
  };

  svg.addEventListener('click', e => {
    const mark = e.target.closest('.nc-mark');
    if (!mark) return;
    e.preventDefault();
    show(mark.dataset.select);
    history.replaceState(null, '', '#item-' + mark.dataset.select);
    if (window.matchMedia('(max-width: 760px)').matches) panel.scrollIntoView({behavior: 'smooth', block: 'start'});
  });
  root.querySelectorAll('.nc-filter').forEach(b => b.addEventListener('click', () => {
    const on = b.getAttribute('aria-pressed') !== 'true';
    b.setAttribute('aria-pressed', String(on));
    svg.classList.toggle('hide-' + b.dataset.kind, !on);
  }));
  panel.classList.toggle('has-figure', !!panel.querySelector('.nc-figure svg'));
  const scroller = root.querySelector('.nc-scroll');
  scroller.scrollLeft = scroller.scrollWidth;   // on narrow screens, open on the latest weeks
  const fromHash = () => location.hash.startsWith('#item-') && show(location.hash.slice(6));
  window.addEventListener('hashchange', fromHash);
  fromHash();
})();
