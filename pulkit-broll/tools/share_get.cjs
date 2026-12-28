// List or download originals, by name, from a public Frame.io share with folders (CommonJS on purpose: the repo is "type": "module").
//   node pulkit-broll/tools/share_get.cjs <share-url>                                list every file: folder | name | seconds | size
//   node pulkit-broll/tools/share_get.cjs <share-url> <out-dir> IMG_0934.MOV ...     download those (a name's start is enough)
// The page's own GraphQL calls are captured once in headless Chromium, then replayed folder by folder. The download
// links are signed and expire: nothing here writes them to disk.
const { chromium } = require('playwright');
const { execFile } = require('child_process');
const fs = require('fs'), path = require('path');
const [url, dir, ...names] = process.argv.slice(2);
const API = 'https://api.frame.io/graphql';
(async () => {
  const b = await chromium.launch(), ctx = await b.newContext({ viewport: { width: 1440, height: 900 } }), p = await ctx.newPage();
  const q = {};
  p.on('request', async (r) => {
    if (!r.url().includes('/graphql')) return;
    let j; try { j = JSON.parse(r.postData() || ''); } catch (e) { return; }
    if (['GetShareCollectionAssets', 'HydrateSettledShareAssets'].includes(j.operationName) && !q[j.operationName]) {
      const h = Object.fromEntries(Object.entries(await r.allHeaders()).filter(([k]) => !k.startsWith(':') && !['content-length', 'host'].includes(k)));
      q[j.operationName] = { h, j };
    }
  });
  await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 90000 });
  for (let i = 0; i < 180 && Object.keys(q).length < 2; i++) await p.waitForTimeout(500);
  if (Object.keys(q).length < 2) throw new Error('the share page did not load its file list');
  const ask = async (op, vars) => {
    const body = JSON.parse(JSON.stringify(q[op].j)); Object.assign(body.variables, vars);
    const j = await (await ctx.request.post(API, { headers: q[op].h, data: body })).json();
    if (!j.data) throw new Error(JSON.stringify(j).slice(0, 300)); return j.data.share;
  };
  const list = async (folderId, assetType) => (await ask('GetShareCollectionAssets', { folderId, assetType, page: { first: 200 } })).collectionAssets.nodes.map(n => n.id);
  const full = async (ids) => { const o = []; for (let i = 0; i < ids.length; i += 20) o.push(...(await ask('HydrateSettledShareAssets', { ids: ids.slice(i, i + 20) })).assets.nodes); return o; };
  const files = [];
  const walk = async (id, at) => {
    const [sub, fl] = await Promise.all([list(id, 'FOLDER'), list(id, 'FILE')]);
    for (const n of await full(fl)) files.push({ at, n });
    for (const n of await full(sub)) await walk(n.id, at + '/' + n.name);
  };
  await walk(q.GetShareCollectionAssets.j.variables.folderId, '');
  await b.close();
  const row = ({ at, n }) => { const m = n.media || {}, d = m.metadata || {}; return `${at || '/'} | ${n.name} | ${Math.round(m.duration || 0)} s | ${d.originalWidth || '?'}x${d.originalHeight || '?'}`; };
  if (!dir) return console.log(files.map(row).join('\n'));
  fs.mkdirSync(dir, { recursive: true });
  await Promise.all(names.map((w) => new Promise((ok) => {
    const f = files.find((x) => x.n.name === w) || files.find((x) => x.n.name.startsWith(w));
    if (!f || !f.n.media || !f.n.media.original) { console.log('not found:', w); return ok(); }
    const out = path.join(dir, f.n.name.replace(/[^\w.]+/g, '_'));
    execFile('curl', ['-sfL', '--max-time', '600', '-o', out, f.n.media.original.downloadUrl], (e) => { console.log(e ? `failed: ${w}` : `${out}  <-  ${row(f)}`); ok(); });
  })));
})().catch((e) => { console.error(String(e.message || e)); process.exit(1); });
