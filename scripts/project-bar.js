/* The site's bar and breadcrumb on a research project's own pages; scripts/project_bar.py puts the bar's markup in and
   joins this file with theme.js and navigation.js, which then work here as on the site's own pages. */
(() => {
  const script = document.currentScript, site = new URL('..', script.src);
  const project = script.dataset.project;
  const folder = location.pathname.slice(site.pathname.length).split('/')[0];
  const home = new URL(`${folder}/`, site).href;
  const place = () => {
    if (!document.body || document.querySelector('header.site-bar')) return;
    const top = document.createElement('template');
    top.innerHTML = "{{BAR}}".replaceAll('{root}', site.href)
      + '<nav class="breadcrumbs project-crumbs" aria-label="Breadcrumb"><ol><li><a></a></li><li></li></ol></nav>';
    const [first, last] = top.content.querySelectorAll('.project-crumbs li');
    Object.assign(first.firstChild, {href: new URL('research/index.html', site).href, textContent: 'Research'});
    const front = /^(index\.html)?$/.test(location.pathname.slice(new URL(home).pathname.length));
    const here = document.createElement(front ? 'span' : 'a');
    here.textContent = project;
    if (front) here.setAttribute('aria-current', 'page'); else here.href = home;
    last.append(here);
    document.body.prepend(top.content);
  };
  // As soon as the body exists, so that the page is first painted with its bar.
  const watcher = new MutationObserver(() => { place(); if (document.body) watcher.disconnect(); });
  watcher.observe(document.documentElement, {childList: true});
  document.addEventListener('DOMContentLoaded', place);
})();
