// Drive the quantum map in headless Chrome: screenshots for checking by eye, and the render benchmark.
//   node tests/js/quantum_map_browser.js [--root DIR] [--size 1400x900] [--dark] [--reduced]
//        [--view x,y,z --shot out.png]... [--bench FROM_X,FROM_Y,FROM_Z:TO_X,TO_Y,TO_Z] [--throttle 4]
//        [--eval 'async function body']... [--hash '#place=id'] [--snap out.png] [--interact]
//   node tests/js/quantum_map_browser.js --url quantum-map/places/ID.html [--eval …] [--snap out.png]   any site page,
//        screenshot at full height once MathJax (if any) has typeset
//   node tests/js/quantum_map_browser.js --daemon   one Chrome for many runs: each stdin line is a JSON array of the
//        arguments above; each run gets a fresh browser context (no shared storage) and answers with one stdout line,
//        {"code", "stdout", "stderr"}, as the run would have exited and printed on its own. Ends when stdin closes.
// DIR defaults to the repository (build it first); for the 50,000-place benchmark world use
//   python3 quantum-map/build.py synthetic /tmp/qmap-bench && node tests/js/quantum_map_browser.js --root /tmp/qmap-bench --bench …
'use strict';
const {spawn} = require('child_process');
const fs = require('fs');
const http = require('http');
const net = require('net');
const os = require('os');
const path = require('path');
const readline = require('readline');

const TYPES = {'.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml'};
const sleep = ms => new Promise(r => setTimeout(r, ms));
const freePort = () => new Promise(r => { const s = net.createServer().listen(0, () => { const p = s.address().port; s.close(() => r(p)); }); });

function serve(root) {
  const server = http.createServer((req, res) => {
    let file = path.join(root, decodeURIComponent(new URL(req.url, 'http://x').pathname));
    if (!file.startsWith(root)) { res.writeHead(403); return res.end(); }
    if (fs.existsSync(file) && fs.statSync(file).isDirectory()) file = path.join(file, 'index.html');
    fs.readFile(file, (err, body) => {
      if (err) { res.writeHead(404); return res.end(); }
      res.writeHead(200, {'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream'});
      res.end(body);
    });
  });
  return new Promise(r => server.listen(0, '127.0.0.1', () => r(server)));
}

// One Chrome, spoken to over its browser-level DevTools socket; pages are reached through flattened sessions.
async function launch() {
  const port = await freePort();
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'qmap-chrome-'));
  const chrome = spawn(process.env.CHROME || 'google-chrome', ['--headless=new', `--remote-debugging-port=${port}`,
    `--user-data-dir=${profile}`, '--no-first-run', '--hide-scrollbars',
    ...(process.env.CI ? ['--no-sandbox'] : []), 'about:blank'],  // CI runners restrict the user namespaces Chrome's sandbox needs
    {stdio: 'ignore'});
  let url;
  for (let i = 0; i < 50 && !url; i++) {
    await sleep(200);
    try { url = (await (await fetch(`http://127.0.0.1:${port}/json/version`)).json()).webSocketDebuggerUrl; } catch {}
  }
  if (!url) { chrome.kill(); throw new Error('Chrome did not start'); }
  const ws = new WebSocket(url);
  await new Promise((resolve, reject) => { ws.addEventListener('open', resolve); ws.addEventListener('error', reject); });
  let id = 0;
  const calls = new Map(), sessions = new Map();
  ws.addEventListener('message', m => {
    const msg = JSON.parse(m.data);
    if (msg.id && calls.has(msg.id)) { calls.get(msg.id)(msg); calls.delete(msg.id); }
    else if (msg.sessionId && sessions.has(msg.sessionId)) sessions.get(msg.sessionId)(msg);
  });
  const send = (method, params = {}, sessionId) => new Promise((resolve, reject) => {
    calls.set(++id, msg => msg.error ? reject(new Error(`${method}: ${msg.error.message}`)) : resolve(msg.result));
    ws.send(JSON.stringify({id, method, params, ...(sessionId ? {sessionId} : {})}));
  });
  const close = async () => {
    ws.close();
    await new Promise(r => { chrome.on('exit', r); chrome.kill(); });
    await sleep(500);  // Chrome's helper processes outlive the main one
    try { fs.rmSync(profile, {recursive: true, force: true, maxRetries: 5, retryDelay: 200}); } catch {}
  };
  return {send, sessions, close};
}

// One run of the arguments described at the top, in a fresh browser context; returns what it would print and exit with.
async function run(browser, args) {
  const opt = (name, fallback) => { const i = args.indexOf(name); return i < 0 ? fallback : args[i + 1]; };
  const root = path.resolve(opt('--root', path.join(__dirname, '../..')));
  const [width, height] = opt('--size', '1400x900').split('x').map(Number);
  const shots = [];
  args.forEach((a, i) => { if (a === '--view') shots.push({view: args[i + 1].split(',').map(Number), out: args[args.indexOf('--shot', i) + 1]}); });
  const bench = opt('--bench');
  const out = [], log = line => out.push(line), errors = [];

  const server = await serve(root), base = `http://127.0.0.1:${server.address().port}`;
  const {browserContextId} = await browser.send('Target.createBrowserContext');
  try {
    const {targetId} = await browser.send('Target.createTarget', {url: 'about:blank', browserContextId, width, height});
    const {sessionId} = await browser.send('Target.attachToTarget', {targetId, flatten: true});
    browser.sessions.set(sessionId, msg => {
      if (msg.method === 'Runtime.exceptionThrown') errors.push(msg.params.exceptionDetails.exception?.description);
      if (msg.method === 'Runtime.consoleAPICalled' && msg.params.type === 'error') errors.push(msg.params.args.map(a => a.value).join(' '));
    });
    const send = (method, params = {}) => browser.send(method, params, sessionId);
    const evaluate = async expr => {
      const r = await send('Runtime.evaluate', {expression: expr, awaitPromise: true, returnByValue: true});
      if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || 'evaluation failed');
      return r.result.value;
    };
    const evals = async () => {
      // An async function body run in the page; its JSON result is printed on one line prefixed "eval:".
      for (let i = 0; i < args.length; i++) if (args[i] === '--eval') log('eval: ' + JSON.stringify(await evaluate(`(async () => { ${args[i + 1]} })()`)));
    };
    await send('Runtime.enable');
    await send('Emulation.setDeviceMetricsOverride', {width, height, deviceScaleFactor: 1, mobile: false});
    const media = [];
    if (args.includes('--reduced')) media.push({name: 'prefers-reduced-motion', value: 'reduce'});
    if (media.length) await send('Emulation.setEmulatedMedia', {features: media});
    if (opt('--throttle')) await send('Emulation.setCPUThrottlingRate', {rate: Number(opt('--throttle'))});
    await send('Page.enable');

    if (opt('--url')) {
      await send('Page.navigate', {url: `${base}/${opt('--url')}`});
      for (let i = 0; i < 100; i++) {
        await sleep(100);
        if (await evaluate("document.readyState === 'complete'")) break;
      }
      // MathJax 3 resolves startup.promise once the first typeset is done; give up after 10 s rather than hang.
      await evaluate(`window.MathJax && MathJax.startup && MathJax.startup.promise
        ? Promise.race([MathJax.startup.promise.then(() => true), new Promise(r => setTimeout(() => r(false), 10000))]) : true`);
      await sleep(300);
      await evals();
      if (opt('--snap')) {
        const h = await evaluate('document.documentElement.scrollHeight');
        await send('Emulation.setDeviceMetricsOverride', {width, height: h, deviceScaleFactor: 1, mobile: false});
        await sleep(200);
        const png = await send('Page.captureScreenshot', {format: 'png'});
        fs.writeFileSync(opt('--snap'), Buffer.from(png.data, 'base64'));
        log(`${opt('--snap')}: ${h}px`);
      }
    } else {
      // The site's map is its landing page; a synthetic test world (--root) keeps it in quantum-map/.
      const atRoot = /id="map-data"/.test(fs.existsSync(path.join(root, 'index.html')) ? fs.readFileSync(path.join(root, 'index.html'), 'utf8') : '');
      await send('Page.navigate', {url: `${base}/${atRoot ? '' : 'quantum-map/'}${opt('--hash', '')}`});
      for (let i = 0; i < 50; i++) { await sleep(100); if (await evaluate('!!window.quantumMap')) break; }
      if (args.includes('--dark')) await evaluate("document.documentElement.dataset.theme = 'dark'");
      await evaluate('quantumMap.idle()');
      for (const shot of shots) {
        await evaluate(`quantumMap.setView(${shot.view.join(',')}); quantumMap.idle()`);
        const png = await send('Page.captureScreenshot', {format: 'png'});
        fs.writeFileSync(shot.out, Buffer.from(png.data, 'base64'));
        log(`${shot.out}: ${JSON.stringify(await evaluate('quantumMap.stats()'))}`);
      }
      await evals();
      if (opt('--snap')) {  // the view as the URL and the evals left it
        await evaluate('quantumMap.idle()');
        const png = await send('Page.captureScreenshot', {format: 'png'});
        fs.writeFileSync(opt('--snap'), Buffer.from(png.data, 'base64'));
        log(`${opt('--snap')}: ${JSON.stringify(await evaluate('quantumMap.stats()'))}`);
      }
      if (args.includes('--interact')) log(JSON.stringify(await interact(send, evaluate)));
      if (bench) {
        const [from, to] = bench.split(':').map(v => { const [x, y, z] = v.split(',').map(Number); return {x, y, z}; });
        log(JSON.stringify(await evaluate(`quantumMap.bench(${JSON.stringify({from, to})})`)));
      }
    }
    browser.sessions.delete(sessionId);
  } finally {
    await browser.send('Target.disposeBrowserContext', {browserContextId}).catch(() => {});
    server.close();
  }
  const stdout = out.map(l => l + '\n').join('');
  return errors.length ? {code: 1, stdout, stderr: 'Page errors:\n' + errors.join('\n') + '\n'} : {code: 0, stdout, stderr: ''};
}

// Real input events through Chrome; returns the view after each so tests can check the response.
async function interact(send, evaluate) {
  const v = () => evaluate('quantumMap.view()');
  const box = await evaluate("(() => { const r = document.querySelector('#quantum-map canvas').getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; })()");
  const cx = box[0] + box[2] / 2, cy = box[1] + box[3] / 2;
  const mouse = (type, x, y, extra = {}) => send('Input.dispatchMouseEvent', {type, x, y, button: 'left', buttons: type === 'mouseReleased' ? 0 : 1, clickCount: 1, ...extra});
  const key = k => send('Input.dispatchKeyEvent', {type: 'keyDown', key: k, code: k === '+' ? 'Equal' : k, windowsVirtualKeyCode: {'+': 187, Home: 36, ArrowRight: 39, Escape: 27}[k]})
    .then(() => send('Input.dispatchKeyEvent', {type: 'keyUp', key: k}));
  const out = {};
  await evaluate('quantumMap.setView(30500, 14500, 4); quantumMap.idle()');
  out.start = await v();
  await mouse('mousePressed', cx, cy);
  for (let i = 1; i <= 10; i++) { await mouse('mouseMoved', cx + 20 * i, cy); await sleep(16); }
  await sleep(120);  // pause before release: no momentum
  await mouse('mouseReleased', cx + 200, cy);
  out.drag = await v();
  await evaluate('quantumMap.setView(30500, 14500, 4); quantumMap.idle()');
  await send('Input.dispatchMouseEvent', {type: 'mouseWheel', x: cx + 300, y: cy, deltaX: 0, deltaY: -250});
  await sleep(100);
  out.wheel = await v();
  out.wheelAnchor = [cx + 300 - box[0], cy - box[1]];
  await evaluate('quantumMap.setView(30500, 14500, 4); quantumMap.idle()');
  await evaluate("document.querySelector('#quantum-map canvas').focus()");
  await key('+');
  out.keyPlusAtOnce = await v();
  await sleep(500);
  out.keyPlus = await v();
  await key('ArrowRight');
  out.arrow = await v();
  await key('Home');
  await sleep(500);
  out.home = await v();
  await evaluate('quantumMap.setView(30500, 14500, 4); quantumMap.idle()');
  await mouse('mousePressed', cx, cy); await mouse('mouseReleased', cx, cy);
  await mouse('mousePressed', cx, cy, {clickCount: 2}); await mouse('mouseReleased', cx, cy, {clickCount: 2});
  await sleep(500);
  out.dblclick = await v();
  await evaluate('quantumMap.setView(30500, 14500, 4); quantumMap.idle()');
  await send('Emulation.setTouchEmulationEnabled', {enabled: true});
  const touch = (type, pts) => send('Input.dispatchTouchEvent', {type, touchPoints: pts.map(([x, y], id) => ({x, y, id}))});
  await touch('touchStart', [[cx - 50, cy], [cx + 50, cy]]);
  for (let i = 1; i <= 10; i++) { await touch('touchMove', [[cx - 50 - 10 * i, cy], [cx + 50 + 10 * i, cy]]); await sleep(16); }
  await touch('touchEnd', []);
  await sleep(100);
  out.pinch = await v();
  await send('Emulation.setTouchEmulationEnabled', {enabled: false});
  // Click a place to select it, Esc to close; click open sea to clear.
  // Look the place up rather than hard-coding where it stands: a re-survey (§B8) moves it.
const registry = "Promise.all(Object.keys(JSON.parse(document.getElementById('map-data').textContent).search).map(c => fetch((document.getElementById('quantum-map').dataset.base || '') + 'search/' + c + '.json').then(r => r.json()))).then(parts => parts.flat())";
  const [sx, sy] = await evaluate(registry + ".then(rows => rows.find(r => r[0] === 'surface-code').slice(6, 8))");
  await evaluate(`quantumMap.setView(${sx}, ${sy}, 5); quantumMap.idle()`);
  await evaluate(registry + ".then(() => document.getElementById('qmap-q').dispatchEvent(new Event('focus')))");
  await sleep(300);
  const pt = await evaluate("quantumMap.screenOf('surface-code')");
  await mouse('mousePressed', box[0] + pt[0], box[1] + pt[1]); await mouse('mouseReleased', box[0] + pt[0], box[1] + pt[1]);
  await sleep(400);
  out.clicked = await evaluate('quantumMap.selected()');
  out.cardTitle = await evaluate("document.getElementById('qmap-card-title')?.textContent");
  await key('Escape');
  await sleep(100);
  out.afterEscape = await evaluate('quantumMap.selected()');
  out.cardHidden = await evaluate("document.getElementById('qmap-card').hidden");
  return out;
}

async function main() {
  const args = process.argv.slice(2);
  const browser = await launch();
  try {
    if (args.includes('--daemon')) {
      for await (const line of readline.createInterface({input: process.stdin})) {
        if (!line.trim()) continue;
        let result;
        try { result = await run(browser, JSON.parse(line)); }
        catch (e) { result = {code: 1, stdout: '', stderr: String(e && e.stack || e) + '\n'}; }
        process.stdout.write(JSON.stringify(result) + '\n');
      }
    } else {
      const {code, stdout, stderr} = await run(browser, args);
      process.stdout.write(stdout);
      process.stderr.write(stderr);
      process.exitCode = code;
    }
  } finally {
    await browser.close();
  }
}
main().catch(e => { console.error(e); process.exit(1); });
