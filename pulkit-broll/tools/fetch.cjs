// Download Pulkit's B-roll from the Frame.io share into a work folder, one <key>.mp4 per source in
// catalogue/sources.json (the 1080x1920 H.264 copy Frame.io makes, or the original where it made none).
//
//   node tools/fetch.cjs [OUT_DIR] [--only p03,p05] [--original] [--list]      (default OUT_DIR: work/sources)
//
//   --only      just these keys
//   --original  the camera file instead of the 1080p copy (often 4K and 10-bit: use it when a shot is
//               cropped, pushed in on, or graded hard; put it in its own folder)
//   --list      print what each file is and how big, download nothing
//
// It opens the share page in the pre-installed headless Chromium, replays the page's own queries to get
// fresh signed download links (they expire), and downloads with curl, four at a time. Files already there
// are skipped. Needs: playwright (pre-installed), curl.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const { execFile } = require('child_process');

const ROOT = path.join(__dirname, '..');
const cfg = JSON.parse(fs.readFileSync(path.join(ROOT, 'catalogue', 'sources.json'), 'utf8'));
const args = process.argv.slice(2);
const flag = (n) => { const i = args.indexOf(n); if (i < 0) return false; args.splice(i, 1); return true; };
const ORIGINAL = flag('--original'), LIST = flag('--list');
const oi = args.indexOf('--only');
const ONLY = oi < 0 ? null : args.splice(oi, 2)[1].split(',').map((x) => x.trim());
const OUT = path.resolve(args[0] || path.join(ROOT, 'work', ORIGINAL ? 'originals' : 'sources'));
if (!LIST) fs.mkdirSync(OUT, { recursive: true });
if (ONLY) cfg.sources = cfg.sources.filter((s) => ONLY.includes(s.key));

function findConn(o) {
  if (o && typeof o === 'object') {
    if (Array.isArray(o.nodes)) return o;
    for (const v of Object.values(o)) { const r = findConn(v); if (r) return r; }
  }
  return null;
}

(async () => {
  const browser = await chromium.launch();
  const page = await (await browser.newContext()).newPage();
  const ops = {}; let headers = null;
  page.on('request', (r) => {
    if (!r.url().includes('api.frame.io/graphql')) return;
    try { const b = JSON.parse(r.postData()); ops[b.operationName] = b.query; headers = r.headers(); } catch (_) {}
  });
  await page.goto(cfg.share_page, { waitUntil: 'domcontentloaded', timeout: 60000 });
  await page.waitForTimeout(10000);
  if (!headers || !ops.HydrateSettledShareAssets || !ops.GetShareCollectionAssets) {
    console.error('The share page did not load its data. Is the share still public? ' + cfg.share);
    process.exit(1);
  }
  const keep = {};
  for (const [k, v] of Object.entries(headers)) if (/^(x-|content-type|accept|apollographql)/i.test(k)) keep[k] = v;
  const gql = async (op, variables) => {
    const r = await page.request.post('https://api.frame.io/graphql', {
      headers: { ...keep, 'x-gql-op': op, origin: 'https://next.frame.io', referer: 'https://next.frame.io/' },
      data: JSON.stringify({ operationName: op, query: ops[op], variables }),
    });
    return r.json();
  };
  const ids = cfg.sources.map((s) => s.frameio_id);
  const urls = {}, info = {};
  for (let i = 0; i < ids.length; i += 25) {
    const res = await gql('HydrateSettledShareAssets', { shareId: cfg.share_id, ids: ids.slice(i, i + 25), page: { first: 25 } });
    const conn = findConn(res);
    for (const n of (conn ? conn.nodes : [])) {
      const m = n.media || {};
      const t = (m.videoTranscodes || []).find((x) => x.key === 'h264_1080_best' && x.downloadUrl);
      const o = m.original && m.original.downloadUrl ? m.original : null;
      urls[n.id] = ORIGINAL ? (o || t || {}).downloadUrl : (t || o || {}).downloadUrl;
      info[n.id] = { original: o && Object.fromEntries(Object.entries(o).filter(([k]) => !/url/i.test(k))), copies: (m.videoTranscodes || []).map((x) => x.key) };
    }
  }
  await browser.close();
  if (LIST) { for (const s of cfg.sources) console.log(s.key, s.name, JSON.stringify(info[s.frameio_id] || 'not in the share')); return; }
  const jobs = cfg.sources.filter((s) => urls[s.frameio_id]).map((s) => ({ key: s.key, url: urls[s.frameio_id], name: s.name }));
  const missing = cfg.sources.filter((s) => !urls[s.frameio_id]).map((s) => s.name);
  if (missing.length) console.error('Not in the share any more:', missing.join(', '));
  let next = 0, done = 0, failed = 0;
  const one = () => new Promise((resolve) => {
    const j = jobs[next++];
    if (!j) return resolve(false);
    const dst = path.join(OUT, j.key + '.mp4');
    if (fs.existsSync(dst) && fs.statSync(dst).size > 0) { done++; return resolve(true); }
    execFile('curl', ['-sS', '-L', '-m', '900', '--retry', '3', '-o', dst + '.part', j.url], (err) => {
      if (err) { failed++; console.error('FAILED', j.key, j.name, String(err).slice(0, 200)); }
      else { fs.renameSync(dst + '.part', dst); done++; }
      resolve(true);
    });
  });
  const worker = async () => { while (await one()) { /* next */ } };
  await Promise.all([worker(), worker(), worker(), worker()]);
  console.log(JSON.stringify({ ok: failed === 0, out: OUT, downloaded_or_present: done, failed, missing: missing.length }));
})();
