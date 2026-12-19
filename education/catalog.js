/* The course map: selecting a course shows its panel and marks the arrows that touch it.
   Without this script every panel is shown in turn. */
(() => {
  'use strict';
  const figure = document.querySelector('.course-map-figure');
  const panels = [...document.querySelectorAll('.course-panel')];
  if (!figure || !panels.length) return;
  document.querySelector('.course-map').classList.add('js-courses');
  const nodes = [...figure.querySelectorAll('.cm-node')];
  const edges = [...figure.querySelectorAll('.cm-edge')];
  const show = id => {
    if (!panels.some(p => p.dataset.course === id)) return false;
    panels.forEach(p => { p.hidden = p.dataset.course !== id; });
    nodes.forEach(n => n.classList.toggle('is-selected', n.dataset.course === id));
    edges.forEach(e => e.classList.toggle('is-near', e.dataset.from === id || e.dataset.to === id));
    return true;
  };
  document.addEventListener('click', e => {
    const link = e.target.closest('[data-course]');
    if (!link || link.matches('.course-panel')) return;
    if (!show(link.dataset.course)) return;
    e.preventDefault();
    history.replaceState(null, '', '#course-' + link.dataset.course);
    if (link.closest('.course-panel') || window.matchMedia('(max-width: 760px)').matches)
      document.getElementById('course-map').scrollIntoView({behavior: 'smooth', block: 'start'});
  });
  const fromHash = () => show(location.hash.replace(/^#course-/, '')) ||
    show(nodes.find(n => n.classList.contains('is-selected')).dataset.course);
  window.addEventListener('hashchange', fromHash);
  fromHash();
})();
