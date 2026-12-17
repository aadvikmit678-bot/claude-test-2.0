// Opens the studio page in a headless browser with a stand-in for the page's saved data, so a change
// can be looked at before it is published. Nothing here is part of the published page.
//
//   node studio/dev/preview.cjs --state STATE.json --files FILES.json --out DIR [--theme dark] [--script steps.js]
//
// STATE.json: {collection: {id: document}} (library.py state). FILES.json: {key: local path} (library.py files);
// a document's "/_blob/<key>" url is served from that path.
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const arg = (name, def) => { const i = process.argv.indexOf(`--${name}`); return i > 0 ? process.argv[i + 1] : def; };
const APP = path.join(__dirname, '..', 'app');
const out = arg('out', path.join(process.cwd(), 'studio-preview'));
const state = JSON.parse(fs.readFileSync(arg('state'), 'utf8'));
const files = arg('files') ? JSON.parse(fs.readFileSync(arg('files'), 'utf8')) : {};
const theme = arg('theme', 'light');
const TYPES = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.mp4': 'video/mp4', '.jpg': 'image/jpeg', '.png': 'image/png', '.json': 'application/json' };

// The stand-in: the same calls the page makes (collection().onSnapshot, doc().set/delete, assets.upload).
const MOCK = `(() => {
  const seed = __SEED__;
  const store = {}, subs = {};
  for (const [col, docs] of Object.entries(seed)) store[col] = new Map(Object.entries(docs));
  const snap = (col) => ({ docs: [...(store[col] || new Map()).entries()].sort((a, b) => a[0] < b[0] ? -1 : 1).map(([id, data]) => ({ id, exists: true, data: () => data, metadata: { fromCache: false, hasPendingWrites: false } })), metadata: { fromCache: false, hasPendingWrites: false } });
  const fire = (col) => (subs[col] || []).forEach((fn) => setTimeout(() => fn(snap(col)), 0));
  window.__writes = [];
  const db = {
    collection: (col) => ({ onSnapshot: (next) => { (subs[col] = subs[col] || new Set()).add(next); setTimeout(() => next(snap(col)), 20); return () => subs[col].delete(next); } }),
    doc: (p) => { const [col, id] = p.split('/'); return {
      set: async (data) => { window.__writes.push(['set', p]); (store[col] = store[col] || new Map()).set(id, JSON.parse(JSON.stringify(data))); fire(col); },
      delete: async () => { window.__writes.push(['delete', p]); if (store[col]) store[col].delete(id); fire(col); } }; },
  };
  const assets = { upload: async (blob) => ({ id: 'up' + Math.random().toString(36).slice(2), url: URL.createObjectURL(blob) }), list: async () => ({ assets: [], usage: {} }), delete: async () => {} };
  window.__store = store;
  window.claude = { use: async (name) => (name === 'db' ? db : name === 'assets' ? assets : null) };
})();`;

(async () => {
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1, colorScheme: theme === 'dark' ? 'dark' : 'light' });
  const page = await ctx.newPage();
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text().slice(0, 300)); });
  page.on('pageerror', (e) => errors.push('uncaught: ' + String(e.stack || e).slice(0, 500)));
  await page.addInitScript(MOCK.replace('__SEED__', JSON.stringify(state).replace(/</g, '\\u003c')));
  await page.route('http://studio.test/**', async (route) => {
    const url = new URL(route.request().url());
    let file;
    if (url.pathname.startsWith('/_blob/')) file = files[decodeURIComponent(url.pathname.slice(7))];
    else file = path.join(APP, url.pathname === '/' ? 'index.html' : url.pathname);
    if (!file || !fs.existsSync(file)) return route.fulfill({ status: 404, body: 'not found' });
    const type = TYPES[path.extname(file)] || 'application/octet-stream';
    const size = fs.statSync(file).size;
    const range = /bytes=(\d+)-(\d*)/.exec(route.request().headers().range || '');
    if (range) {
      const start = Number(range[1]);
      const end = Math.min(range[2] ? Number(range[2]) : start + 4 * 1024 * 1024 - 1, size - 1);
      const buf = Buffer.alloc(end - start + 1);
      const fd = fs.openSync(file, 'r'); fs.readSync(fd, buf, 0, buf.length, start); fs.closeSync(fd);
      return route.fulfill({ status: 206, headers: { 'Content-Type': type, 'Content-Range': `bytes ${start}-${end}/${size}`, 'Accept-Ranges': 'bytes' }, body: buf });
    }
    return route.fulfill({ status: 200, headers: { 'Content-Type': type, 'Accept-Ranges': 'bytes' }, body: fs.readFileSync(file) });
  });
  const shot = async (name) => { await page.screenshot({ path: path.join(out, `${name}.png`) }); };
  const open = async (view, wait = 1500) => { await page.goto(`http://studio.test/index.html#${view}`); await page.waitForTimeout(wait); };
  const script = arg('script');
  if (script) {
    await require(path.resolve(script))({ page, shot, open, out, errors });
  } else {
    for (const view of ['board', 'references', 'presets', 'review', 'rules']) { await open(view, view === 'board' ? 1800 : 2500); await shot(`${theme}-${view}`); }
  }
  console.log(JSON.stringify({ out, errors }, null, 1));
  await browser.close();
})();
