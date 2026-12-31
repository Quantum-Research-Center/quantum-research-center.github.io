/* Primary navigation is rendered as text by the shared Python template; every page of every part loads this script
   from the site's root. It gives utility controls their icons while the document is being parsed, and then adds two
   quiet things to the site bar: a search of the whole site (a magnifier, or Ctrl K / ⌘K) and a menu of each section's
   main pages, opened by hovering the section's name (or Down arrow from it). Each part of the site publishes part.json
   at <mount>/part.json when it deploys (its pages and the places they concern, and its menu), and the site's own pages
   are in assets/site-index.json (scripts/site_index.py); both are read here in the reader's browser, so a part's new
   pages reach the bar without a build of the site. The landing page reads the same files (window.qrcPart). Without
   JavaScript the bar is plain links. */
(() => {
  if (window.__qrcNavigation) return;
  window.__qrcNavigation = true;
  const paths = {
    theme: '<g class="icon-sun"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5 19 19M5 19l1.5-1.5M17.5 6.5 19 5"/></g><path class="icon-moon" d="M20 15a9 9 0 0 1-11-11 9 9 0 1 0 11 11Z"/>',
    print: '<path d="M7 8V3h10v5M7 17H4V9h16v8h-3"/><path class="icon-paper" d="M7 14h10v7H7zM10 17h4"/><circle cx="17" cy="11" r=".5" fill="currentColor"/>',
    search: '<g class="icon-lens"><circle cx="10" cy="10" r="6"/><path d="m14.5 14.5 6 6"/></g>',
    close: '<path d="m6 6 12 12M6 18 18 6"/>',

    menu: '<path class="icon-detail" d="M4 6h16M4 12h16M4 18h16"/>',
    type: '<path d="m3 19 5-14 5 14M5 14h6M15 12h6M18 12v7"/>'
  };
  function decorate(element, kind, label) {
    element.classList.add('icon-nav', `icon-nav-${kind}`);
    element.setAttribute('aria-label', label);
    element.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">${paths[kind]}</svg><span class="nav-tooltip" aria-hidden="true"></span>`;
    const tip = element.querySelector('.nav-tooltip');
    tip.textContent = label;
    new MutationObserver(() => { tip.textContent = element.getAttribute('aria-label'); }).observe(element, {attributes:true,attributeFilter:['aria-label']});
  }
  // An element is finished once the parser has moved past it (some later node exists) or the document is parsed.
  const finished = element => {
    if (document.readyState !== 'loading' || element.hasAttribute('data-theme-toggle')) return true;
    for (let node = element; node; node = node.parentNode) if (node.nextSibling) return true;
    return false;
  };
  const buttons = {'print-chapter': 'print', 'search-open': 'search', 'search-close': 'close'};
  function scan() {
    // Pages whose scripts enable printing mark the button with data-print; show it now so it does not
    // appear (and shift the toolbar) when those deferred scripts run. They still attach the click handler.
    const print = document.querySelector('#print-chapter[data-print][hidden]');
    if (print) print.hidden = false;
    document.querySelectorAll('[data-theme-toggle]:not(.icon-nav), #print-chapter:not(.icon-nav), #search-open:not(.icon-nav), #search-close:not(.icon-nav)').forEach(button => {
      if (!finished(button)) return;
      const theme = button.hasAttribute('data-theme-toggle');
      const label = (theme && button.title) || button.getAttribute('aria-label') || button.textContent.trim();
      decorate(button, theme ? 'theme' : buttons[button.id], label);
      if (theme) new MutationObserver(() => button.setAttribute('aria-label', button.title)).observe(button, {attributes: true, attributeFilter: ['title']});
    });
    // Reserve reader controls before deferred handlers run, avoiding a late header shift.
    document.querySelectorAll('.reader #menu-toggle[hidden], .reader #font-toggle[hidden]').forEach(button => {
      if (finished(button)) button.hidden = false;
    });
    const menu = document.getElementById('menu-toggle');
    if (menu && !menu.classList.contains('icon-nav') && finished(menu)) decorate(menu, 'menu', 'Toggle contents');
    const type = document.getElementById('font-toggle');
    if (type && !type.classList.contains('icon-nav') && finished(type)) decorate(type, 'type', type.getAttribute('aria-label') || 'Increase text size');
  }
  if (document.readyState === 'loading') {
    const observer = new MutationObserver(scan);
    observer.observe(document.documentElement, {childList: true, subtree: true});
    document.addEventListener('DOMContentLoaded', () => { observer.disconnect(); scan(); });
  }
  scan();
  // Warm only explicitly indicated navigation destinations; never intercept clicks.
  const warmed = new Set();
  function warmDestination(event) {
    if (event.type === 'pointerover' && event.pointerType !== 'mouse') return;
    const connection = navigator.connection;
    if (connection?.saveData || /(^|-)2g$/.test(connection?.effectiveType || '')) return;
    const link = event.target.closest?.('nav.primary-nav a, .page-navigation a');
    if (!link || link.hasAttribute('download') || (link.target && link.target !== '_self')) return;
    const url = new URL(link.href, location.href);
    if (!/^https?:$/.test(url.protocol) || url.origin !== location.origin || url.search ||
        !(/\.html$/.test(url.pathname) || url.pathname.endsWith('/'))) return;
    url.hash = '';
    if (url.href === location.href.split('#')[0] || warmed.has(url.href) || warmed.size >= 6) return;
    const hint = document.createElement('link');
    if (!hint.relList?.supports('prefetch')) return;
    hint.rel = 'prefetch';
    hint.href = url.href;
    warmed.add(url.href);
    document.head.append(hint);
  }
  document.addEventListener('pointerover', warmDestination, {passive: true});
  document.addEventListener('focusin', warmDestination);

  // The site bar: search and section menus -----------------------------------------------------------------
  const here = document.currentScript && document.currentScript.src;
  if (!here) return;
  const root = new URL(document.currentScript.dataset.siteRoot || '.', here);  // navigation.js sits at the site's root
  const url = path => new URL(path, root).href;
  // The bar's sections and the parts that publish them. A part's file is revalidated on each page load (no-cache), so
  // a deploy of the part is seen at once; an unchanged file costs a 304.
  const PART_OF = {map: 'map', courses: 'education', news: 'news', research: 'research', tools: 'software'};
  const getJSON = path => fetch(url(path), {cache: 'no-cache'}).then(r => r.ok ? r.json() : null).catch(() => null);
  const parts = {};
  const part = name => parts[name] || (parts[name] = getJSON(`${name}/part.json`));
  window.qrcPart = part;
  // Everything the search reads: the site's own pages and every part's, each place of the map from the map's file, and
  // each page's field, the field most of its places belong to.
  let index;
  const load = () => index || (index = Promise.all([getJSON('assets/site-index.json'), ...Object.values(PART_OF).map(part)]).then(([own, ...got]) => {
    if (!own && !got.some(Boolean)) return null;
    const map = got[0] || {};
    const fields = map.fields || [], at = Object.fromEntries(fields.map((f, i) => [f[0], i]));
    const places = map.places || {};
    const fieldOf = ids => {
      const tally = {};
      for (const id of ids || []) { const f = id in at ? at[id] : places[id] ? places[id][1] : -1; if (f >= 0) tally[f] = (tally[f] || 0) + 1; }
      let best = -1, most = 0;
      for (const f in tally) if (tally[f] > most) { most = tally[f]; best = +f; }
      return best;
    };
    const pages = [...((own && own.pages) || []), ...got.flatMap(p => (p && p.pages) || []),
      ...Object.entries(places).map(([id, p]) => [p[0], `map/places/${id}.html`, 'Map', (fields[p[1]] || [])[1] || '', [id]])];
    return {fields, fieldOf, pages, places, at, projects: ((got[3] || {}).projects || []).flatMap(([, list]) => list)};
  }));
  const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
  const fold = s => s.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase();

  function enhance() {
    const bar = document.querySelector('header.site-bar');
    const nav = bar && bar.querySelector('nav.primary-nav');
    if (!nav || bar.dataset.enhanced) return;
    bar.dataset.enhanced = '1';
    sectionMenus(bar, nav);
    search(bar);
  }

  // Each section's name links to its front page; hovering it (or Down arrow from it) opens a menu of its main pages.
  let openMenu = null, timer = 0;
  const closeMenu = (focus) => {
    clearTimeout(timer);
    if (!openMenu) return;
    const [link, panel] = openMenu;
    panel.hidden = true; link.setAttribute('aria-expanded', 'false'); openMenu = null;
    if (focus) link.focus();
  };
  function sectionMenus(bar, nav) {
    const sectionOf = a => a.dataset.section || (/map\/index\.html$/.test(a.getAttribute('href') || '') ? 'map' : null);
    [...nav.querySelectorAll(':scope > a')].forEach(link => {
      const section = sectionOf(link);
      if (!section) return;
      const id = `bar-menu-${section}`;
      const panel = el('div', {id, className: 'bar-menu', hidden: true});
      link.after(panel);
      link.setAttribute('aria-controls', id);
      link.setAttribute('aria-expanded', 'false');
      const open = async (focusFirst) => {
        if (openMenu && openMenu[0] === link) return;
        closeMenu();
        closeSearch();
        const data = await part(PART_OF[section]);
        const rows = (data && data.menu) || [];
        const last = rows[rows.length - 1];
        panel.replaceChildren(
          el('ul', {}, ...rows.slice(0, -1).map(([label, path, note, colour]) =>
            el('li', {}, el('a', {href: url(path)}, el('span', {}, ...(colour ? [el('i', {className: 'dot', style: `background:var(${colour})`})] : []), label),
               ...(note ? [el('small', {textContent: note})] : []))))),
          ...(last ? [el('a', {className: 'bar-menu-all', href: url(last[1]), textContent: `${last[0]} →`})] : []));
        const barBox = bar.getBoundingClientRect(), box = link.getBoundingClientRect();
        panel.hidden = false;
        panel.style.left = `${Math.max(8, Math.min(box.left - barBox.left - 16, barBox.width - panel.offsetWidth - 8))}px`;
        link.setAttribute('aria-expanded', 'true');
        openMenu = [link, panel];
        if (focusFirst) panel.querySelector('a')?.focus();
      };
      const later = (f, ms) => { clearTimeout(timer); timer = setTimeout(f, ms); };
      link.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') later(() => open(false), 120); });  // a tap follows the link
      link.addEventListener('pointerleave', () => later(() => { if (!panel.matches(':hover')) closeMenu(); }, 250));
      panel.addEventListener('pointerenter', () => clearTimeout(timer));
      panel.addEventListener('pointerleave', () => later(() => { if (!link.matches(':hover')) closeMenu(); }, 250));
      link.addEventListener('keydown', e => { if (e.key === 'ArrowDown') { e.preventDefault(); open(true); } });
      panel.addEventListener('keydown', e => {
        const items = [...panel.querySelectorAll('a')], i = items.indexOf(document.activeElement);
        if (e.key === 'ArrowDown') { e.preventDefault(); items[(i + 1) % items.length]?.focus(); }
        else if (e.key === 'ArrowUp') { e.preventDefault(); if (i <= 0) closeMenu(true); else items[i - 1].focus(); }
      });
      panel.addEventListener('focusout', e => { if (!panel.contains(e.relatedTarget) && e.relatedTarget !== link) closeMenu(); });
    });
    document.addEventListener('click', e => { if (openMenu && !openMenu[1].contains(e.target) && !openMenu[0].contains(e.target)) closeMenu(); });
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && openMenu) closeMenu(true); });
  }

  // A search of every page of the site: map places, courses and chapters, articles and papers, research, tools.
  let closeSearch = () => {};
  function search(bar) {
    const button = el('button', {type: 'button', className: 'bar-search'});
    decorate(button, 'search', 'Search the site');   // the bar's own icon style, as the print and theme buttons
    button.setAttribute('aria-haspopup', 'dialog');
    const input = el('input', {type: 'search', placeholder: 'Search places, courses, news, research and tools', autocomplete: 'off', spellcheck: false});
    input.setAttribute('aria-label', 'Search the site');
    input.setAttribute('role', 'combobox');
    input.setAttribute('aria-controls', 'bar-results');
    input.setAttribute('aria-expanded', 'false');
    const list = el('ul', {id: 'bar-results', role: 'listbox'});
    const status = el('p', {className: 'bar-search-status', role: 'status'});
    const panel = el('div', {className: 'bar-search-panel', hidden: true, role: 'dialog'}, input, status, list);
    panel.setAttribute('aria-label', 'Search the site');
    const theme = bar.querySelector('[data-theme-toggle]');
    // A page with its own search (a course's book search) keeps its one magnifier; Ctrl K still opens this one.
    if (!document.getElementById('search-open')) bar.insertBefore(button, theme || null);
    bar.prepend(panel);  // positioned on its own; the theme button stays the bar's last item
    let active = -1, results = [];
    const order = {'Course': 0, 'Map': 1, 'Chapter': 2, 'Course section': 3, 'Research question': 4, 'Tool': 5, 'Game': 5, 'Article': 6, 'Paper': 7};
    const show = async () => {
      const data = await load();
      const q = fold(input.value.trim());
      list.replaceChildren(); active = -1; results = [];
      if (!q || !data) { status.textContent = data ? '' : 'The search index could not be loaded.'; input.setAttribute('aria-expanded', 'false'); return; }
      const words = q.split(/\s+/);
      for (const page of data.pages) {
        const title = fold(page[0]), hay = title + ' ' + fold(page[3]);
        if (!words.every(w => hay.includes(w))) continue;
        const rank = title.startsWith(q) ? 0 : (' ' + title).includes(' ' + words[0]) ? 1 : 2;
        results.push([rank, order[page[2]] ?? 7, page[0].length, page]);
      }
      results.sort((a, b) => a[0] - b[0] || a[1] - b[1] || a[2] - b[2]);
      const shown = results.slice(0, 12).map(r => r[3]);
      status.textContent = results.length ? `${results.length} page${results.length > 1 ? 's' : ''}${results.length > 12 ? ', the first 12 shown' : ''}` : 'No page matches.';
      list.replaceChildren(...shown.map(([title, path, kind, context, ids], i) => {
        const field = data.fieldOf(ids);
        const colour = field >= 0 && data.fields[field] ? `var(${data.fields[field][2]})` : 'var(--muted)';
        const item = el('li', {role: 'option', id: `bar-result-${i}`},
          el('a', {href: url(path)}, el('span', {className: 'dot', style: `background:${colour}`}), el('span', {textContent: title}),
             el('small', {textContent: [kind, context].filter(Boolean).join(' · ')})));
        return item;
      }));
      input.setAttribute('aria-expanded', String(shown.length > 0));
    };
    const move = step => {
      const items = [...list.children];
      if (!items.length) return;
      items[active]?.removeAttribute('aria-selected');
      active = (active + step + items.length) % items.length;
      items[active].setAttribute('aria-selected', 'true');
      items[active].scrollIntoView({block: 'nearest'});
      input.setAttribute('aria-activedescendant', items[active].id);
    };
    const open = () => { closeMenu(); panel.hidden = false; button.setAttribute('aria-expanded', 'true'); input.focus(); input.select(); load(); };
    closeSearch = (focus) => { if (panel.hidden) return; panel.hidden = true; button.setAttribute('aria-expanded', 'false'); if (focus) button.focus(); };
    button.addEventListener('click', () => panel.hidden ? open() : closeSearch());
    input.addEventListener('input', show);
    input.addEventListener('keydown', e => {
      if (e.key === 'ArrowDown') { e.preventDefault(); move(1); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); move(-1); }
      else if (e.key === 'Enter') { const a = list.children[Math.max(active, 0)]?.querySelector('a'); if (a) { e.preventDefault(); location.href = a.href; } }
      else if (e.key === 'Escape') { e.preventDefault(); closeSearch(true); }
    });
    document.addEventListener('keydown', e => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); panel.hidden ? open() : closeSearch(true); }
    });
    document.addEventListener('click', e => { if (!panel.hidden && !panel.contains(e.target) && !button.contains(e.target)) closeSearch(); });
  }

  // The end of a page: the places of the map it concerns, and the pages of the site's other parts at those places, so
  // that no page is a dead end. The parts' files are read only when the reader nears the end of the page. A place weighs
  // less the more pages concern it, so a page at a broad topic does not crowd out one at the same narrow topic.
  const ROWS = [['Courses', ['Chapter', 'Course', 'Course section'], 2], ['Research', ['Research question', 'Project'], 2],
    ['Tools', ['Tool', 'Game'], 1], ['Papers', ['Paper'], 2], ['News', ['Article'], 2]];
  const pathOf = href => { const p = new URL(href, root).pathname.slice(root.pathname.length); return !p || p.endsWith('/') ? p + 'index.html' : p; };
  function onwardRows(data, here) {
    const project = p => [p[0], pathOf(p[1]), 'Project', '', p[4] || []];
    const pages = [...data.pages, ...data.projects.map(project)];
    const own = pages.filter(p => p[2] !== 'Map' && pathOf(p[1]) === here);
    // A page inside a project is about what the project is about.
    if (!own.length) own.push(...pages.filter(p => p[2] === 'Project' && here.startsWith(p[1].slice(0, -'index.html'.length))));
    const ids = [...new Set(own.flatMap(p => p[4] || []))];
    if (!ids.length) return null;
    const kinds = own.map(p => p[2]), count = {};
    for (const p of pages) if (p[2] !== 'Map') for (const id of p[4] || []) count[id] = (count[id] || 0) + 1;
    const rows = [['Map', ids.filter(id => data.places[id] || id in data.at).slice(0, 3)
      .map(id => [data.places[id] ? data.places[id][0] : data.fields[data.at[id]][1], `map/places/${id}.html`, ''])]];
    for (const [label, of, most] of ROWS) {
      if (of.some(kind => kinds.includes(kind))) continue;
      const found = pages.filter(p => of.includes(p[2]) && (window.MathJax || !p[0].includes('\\('))).map(  // a title with TeX only where it can be set
       (p, i) =>
        [(p[4] || []).reduce((sum, id) => sum + (ids.includes(id) ? 1 / count[id] : 0), 0) / Math.sqrt((p[4] || []).length || 1), i, p])
        .filter(r => r[0] > 0).sort((a, b) => b[0] - a[0] || a[1] - b[1]);
      const taken = new Set();
      rows.push([label, found.map(r => r[2]).filter(p => !taken.has(pathOf(p[1])) && taken.add(pathOf(p[1]))).slice(0, most)
        .map(p => [p[0], p[1], p[2] === 'Course section' || p[2] === 'Chapter' ? p[3] : ['Article', 'Paper', 'Project', 'Game'].includes(p[2]) ? [p[2], p[3]].filter(Boolean).join(', ') : ''])]);
    }
    return rows.filter(([, links]) => links.length);
  }
  function onward() {
    const main = document.querySelector('main') || document.body;   // some projects' front pages have no main element
    const here = pathOf(location.href);
    if (!window.IntersectionObserver || /^(index\.html$|map\/)/.test(here) || document.querySelector('.onward')) return;
    const end = el('div', {});
    end.setAttribute('aria-hidden', 'true');
    main.insertBefore(end, main === document.body ? document.querySelector('body>footer') : null);
    const watch = new IntersectionObserver(async ([entry]) => {
      if (!entry.isIntersecting) return;
      watch.disconnect();
      const data = await load();
      const linked = new Set([...main.querySelectorAll('a[href]')].map(a => new URL(a.getAttribute('href'), location.href).href.split('#')[0]));
      const rows = data && (onwardRows(data, here) || []).map(([label, links]) => [label, links.filter(l => !linked.has(url(l[1]).split('#')[0]))]).filter(([, links]) => links.length);
      if (!rows || !rows.length) { end.remove(); return; }
      const nav = el('nav', {className: 'onward'}, el('h2', {textContent: 'Related on this site'}),
        el('dl', {}, ...rows.flatMap(([label, links]) => [el('dt', {textContent: label}),
          el('dd', {}, el('ul', {}, ...links.map(([title, path, note]) => el('li', {}, el('a', {href: url(path), textContent: title}), ...(note ? [el('small', {textContent: note})] : [])))))])));
      nav.setAttribute('aria-label', 'Related on this site');
      end.replaceWith(nav);
      window.MathJax?.typesetPromise?.([nav]);
    }, {rootMargin: '0px 0px 900px 0px'});
    watch.observe(end);
  }

  const start = () => { enhance(); onward(); };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
