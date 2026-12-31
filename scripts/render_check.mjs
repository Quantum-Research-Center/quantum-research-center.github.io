#!/usr/bin/env node
// Render built pages in headless Chrome and report, as text, what a reader would see broken:
// script errors, MathJax errors, a page wider than the screen, figure labels outside their figure,
// and labels that overlap. Screenshots are written only when --shots is given, so most checks
// cost a few lines of text instead of images.
//
//   node scripts/render_check.mjs education/qubit-mechanics/05-qubit-states.html
//   node scripts/render_check.mjs research/papers/2612.45339/index.html --widths 390 --themes dark
//   node scripts/render_check.mjs education/qubit-mechanics/*.html --act --shots /tmp/shots
//
// Options: --widths 1300,390 (390 uses phone emulation), --themes light,dark, --act (press every
// figure's play/run/next button first), --shots DIR (one PNG per figure and view), --figures SEL
// (the elements to check and photograph; default "figure"), --wait MS (extra settle time).
// Needs Node 22+ (built-in WebSocket) and google-chrome or chromium on PATH (or $CHROME).
import {spawn, execFileSync} from 'node:child_process';
import {mkdtemp, mkdir, rm, writeFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import path from 'node:path';

const args = process.argv.slice(2);
const opt = (name, fallback) => { const i = args.indexOf(name); if (i < 0) return fallback; const v = args[i + 1]; args.splice(i, 2); return v; };
const flag = name => { const i = args.indexOf(name); if (i < 0) return false; args.splice(i, 1); return true; };
const widths = opt('--widths', '1300,390').split(',').map(Number);
const themes = opt('--themes', 'light,dark').split(',');
const shots = opt('--shots', null);
const selector = opt('--figures', 'figure');
const settle = Number(opt('--wait', '300'));
const act = flag('--act');
const pages = args.filter(a => !a.startsWith('--'));
if (!pages.length) { console.error('usage: node scripts/render_check.mjs PAGE.html ... [--widths 1300,390] [--themes light,dark] [--act] [--shots DIR]'); process.exit(2); }
if (shots) await mkdir(shots, {recursive: true});

const browser = process.env.CHROME || ['google-chrome', 'chromium', 'chromium-browser'].find(b => { try { execFileSync('which', [b], {stdio: 'ignore'}); return true; } catch { return false; } });
if (!browser) { console.error('No Chrome or Chromium found; set $CHROME.'); process.exit(2); }
const profile = await mkdtemp(path.join(tmpdir(), 'render-check-'));
const chrome = spawn(browser, ['--headless', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--allow-file-access-from-files'], {stdio: ['ignore', 'ignore', 'pipe']});
const endpoint = await new Promise((ok, fail) => { let log = ''; chrome.stderr.on('data', b => { log += b; const m = log.match(/DevTools listening on (ws:\/\/\S+)/); if (m) ok(m[1]); }); chrome.on('exit', () => fail(new Error('Chrome exited: ' + log.slice(-500)))); });
const ws = new WebSocket(endpoint);
await new Promise(ok => ws.addEventListener('open', ok, {once: true}));
let id = 0; const pending = new Map(); let errors = [];
ws.addEventListener('message', e => {
  const m = JSON.parse(e.data);
  if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
  if (m.method === 'Runtime.exceptionThrown') errors.push((m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text).split('\n')[0].slice(0, 200));
  if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push(m.params.args.map(a => a.value ?? a.description).join(' ').slice(0, 200));
  if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error' && !/favicon/.test(m.params.entry.url || '')) errors.push((m.params.entry.text + ' ' + (m.params.entry.url || '')).slice(0, 200));
});
const call = (method, params = {}, sessionId) => new Promise(ok => { const n = ++id; pending.set(n, ok); ws.send(JSON.stringify({id: n, method, params, ...(sessionId ? {sessionId} : {})})); });
const {result: {targetId}} = await call('Target.createTarget', {url: 'about:blank'});
const {result: {sessionId}} = await call('Target.attachToTarget', {targetId, flatten: true});
const tab = (m, p) => call(m, p, sessionId);
await tab('Page.enable'); await tab('Runtime.enable'); await tab('Log.enable');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const evaluate = async expr => { const r = await tab('Runtime.evaluate', {expression: expr, awaitPromise: true, returnByValue: true}); if (r.result?.exceptionDetails) throw new Error(r.result.exceptionDetails.exception?.description || 'evaluation failed'); return r.result?.result?.value; };
const loaded = () => new Promise(ok => { const listener = e => { const m = JSON.parse(e.data); if (m.method === 'Page.loadEventFired') { ws.removeEventListener('message', listener); ok(); } }; ws.addEventListener('message', listener); });

// Runs in the page: wait for MathJax, optionally press play buttons, then measure.
const READY = `(async () => {
  const wait = ms => new Promise(r => setTimeout(r, ms));
  if (document.querySelector('script[src*="mathjax"]')) {
    for (let i = 0; i < 100 && !(window.MathJax && MathJax.startup && MathJax.startup.promise); i++) await wait(100);
    if (window.MathJax && MathJax.startup) await MathJax.startup.promise;
  }
  await document.fonts.ready; await wait(${settle}); return 1; })()`;
const ACT = `(async () => {
  const buttons = [...document.querySelectorAll('${selector} button')].filter(b => /play|run|next|animate|measure|start|step/i.test((b.dataset.action || '') + ' ' + b.textContent) && !b.disabled);
  for (const b of buttons) b.click();
  await new Promise(r => setTimeout(r, 1500)); return buttons.length; })()`;
const MEASURE = width => `(() => {
  const W = ${width};
  const name = el => { const t = (el.textContent || el.getAttribute('aria-label') || '').trim().replace(/\\s+/g, ' ').slice(0, 24); return el.tagName.toLowerCase() + (t ? ' "' + t + '"' : ''); };
  const out = [];
  const mj = [...document.querySelectorAll('[data-mjx-error], mjx-merror, .MathJax merror')];
  for (const m of mj.slice(0, 5)) out.push('MathJax error: ' + (m.getAttribute('data-mjx-error') || m.textContent).slice(0, 120));
  // Inline math cannot wrap or scroll, so a long inline formula widens the whole page on a phone.
  const tex = new Map(); try { for (const m of MathJax.startup.document.math) tex.set(m.typesetRoot, m.math); } catch {}
  for (const m of document.querySelectorAll('mjx-container:not([display="true"])')) {
    const r = m.getBoundingClientRect();
    if (r.width && r.right > W + 1 && !m.closest('[style*="overflow"], .drawing-scroll, pre, .table-scroll'))
      out.push('inline formula ' + Math.round(r.width) + ' px wide runs off the screen (set it as display math): ' + (tex.get(m) || m.textContent).replace(/\\s+/g, ' ').trim().slice(0, 140));
  }
  // MathJax's hidden MathML copy (for screen readers) can poke a few pixels past the edge; measure without it.
  const hide = document.createElement('style'); hide.textContent = 'mjx-assistive-mml{display:none!important}'; document.head.append(hide);
  const pageWidth = document.documentElement.scrollWidth;
  if (pageWidth > W + 1) {
    const over = el => { const r = el.getBoundingClientRect(); return r.width && r.right > W + 1 && getComputedStyle(el).position !== 'fixed'; };
    const wide = [...document.querySelectorAll('body *')]
      .filter(el => !el.closest('mjx-container, [style*="overflow"], .drawing-scroll, pre, .table-scroll') && over(el) && ![...el.children].some(over));
    out.push('page is ' + pageWidth + ' px wide in a ' + W + ' px screen' + (wide.length ? '; overflowing: ' + wide.slice(0, 3).map(name).join(', ') : ''));
  }
  hide.remove();
  for (const img of document.images) if (img.complete && !img.naturalWidth) out.push('broken image ' + img.getAttribute('src'));
  const figures = [...document.querySelectorAll('${selector}')];
  figures.forEach((fig, i) => {
    const label = fig.id || 'figure ' + (i + 1);
    for (const svg of fig.querySelectorAll('svg')) {
      if (svg.closest('mjx-container') || svg.parentElement.closest('svg')) continue;
      const box = svg.getBoundingClientRect(); if (!box.width) continue;
      const marks = [...svg.querySelectorAll('text, foreignObject, mjx-container, g[data-tag], g[data-tex], g[data-math]')]
        .filter(el => !el.parentElement.closest('text, foreignObject, mjx-container, g[data-tag], g[data-tex], g[data-math]'))
        // A foreignObject's own box is its declared size; what the reader sees is the content inside it.
        .map(el => { if (el.tagName !== 'foreignObject') return {el, r: el.getBoundingClientRect()}; const range = document.createRange(); range.selectNodeContents(el); return {el, r: range.getBoundingClientRect()}; }).filter(m => m.r.width > 1 && m.r.height > 1 && getComputedStyle(m.el).visibility !== 'hidden' && getComputedStyle(m.el).opacity !== '0');
      for (const m of marks) if (m.r.left < box.left - 2 || m.r.right > box.right + 2 || m.r.top < box.top - 2 || m.r.bottom > box.bottom + 2) out.push(label + ': label outside its figure: ' + name(m.el));
      for (let a = 0; a < marks.length; a++) for (let b = a + 1; b < marks.length; b++) {
        const p = marks[a].r, q = marks[b].r;
        const w = Math.min(p.right, q.right) - Math.max(p.left, q.left), h = Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top);
        if (w > 3 && h > 3 && w * h > 0.25 * Math.min(p.width * p.height, q.width * q.height)) out.push(label + ': labels overlap: ' + name(marks[a].el) + ' / ' + name(marks[b].el));
      }
    }
  });
  return {out, figures: figures.map((f, i) => { const r = f.getBoundingClientRect(); return {id: f.id || 'figure-' + (i + 1), x: r.left + scrollX, y: r.top + scrollY, w: r.width, h: r.height}; })};
})()`;

let problems = 0, views = 0;
for (const page of pages) {
  const url = /^https?:/.test(page) ? page : 'file://' + path.resolve(page);
  for (const width of widths) for (const theme of themes) {
    views++; errors = [];
    await tab('Emulation.setDeviceMetricsOverride', {width, height: 900, deviceScaleFactor: 1, mobile: width < 700});
    await tab('Emulation.setEmulatedMedia', {features: [{name: 'prefers-color-scheme', value: theme}]});
    await tab('Page.addScriptToEvaluateOnNewDocument', {source: `try { localStorage.setItem('qrc-theme', '${theme}'); } catch {}`});
    const done = loaded(); await tab('Page.navigate', {url}); await Promise.race([done, sleep(15000)]);
    let result;
    try {
      await evaluate(READY);
      if (act) await evaluate(ACT);
      result = await evaluate(MEASURE(width));
    } catch (e) { result = {out: ['could not measure: ' + e.message.split('\n')[0]], figures: []}; }
    const lines = [...new Set([...errors.map(e => 'script error: ' + e), ...result.out])];
    const shown = path.relative(process.cwd(), page);
    const where = `${shown && !shown.startsWith('..') ? shown : page} @${width} ${theme}`;
    for (const line of lines) console.log(`${where}: ${line}`);
    problems += lines.length;
    if (shots) for (const f of result.figures) {
      if (!f.w || !f.h) continue;
      const shot = await tab('Page.captureScreenshot', {format: 'png', captureBeyondViewport: true, clip: {x: f.x, y: f.y, width: f.w, height: f.h, scale: 1}});
      const file = path.join(shots, `${path.basename(page, '.html')}-${f.id}-${width}-${theme}${act ? '-act' : ''}.png`.replace(/[^\w.-]+/g, '_'));
      await writeFile(file, Buffer.from(shot.result.data, 'base64'));
    }
  }
}
console.log(`${pages.length} page(s), ${views} view(s): ${problems ? problems + ' problem(s)' : 'no problems found'}${shots ? '; figures saved in ' + shots : ''}.`);
chrome.kill(); await rm(profile, {recursive: true, force: true}).catch(() => {});
process.exit(problems ? 1 : 0);
