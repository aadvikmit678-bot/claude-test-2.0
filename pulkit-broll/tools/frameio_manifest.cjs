// CommonJS on purpose (.cjs): the repo package.json says "type": "module".
// List every asset in a public Frame.io share (id, name, duration, size, a fresh signed download link).
// usage: node tools/frameio_manifest.cjs <share-url> <out.json>
// The share page is opened in headless Chromium; its own GraphQL calls give the asset ids and the query the
// page uses for full asset details, which is then replayed for all ids in batches of 20.
const { chromium } = require('playwright');
const fs = require('fs');
const [url, out] = process.argv.slice(2);

async function attempt(browser) {
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const page = await ctx.newPage();
  let settledReq = null, ids = null;
  page.on('request', async (req) => {
    if (!req.url().includes('/graphql') || settledReq) return;
    const pd = req.postData() || '';
    if (pd.includes('HydrateSettledShareAssets')) settledReq = { headers: await req.allHeaders(), post: JSON.parse(pd) };
  });
  page.on('response', async (res) => {
    if (!res.url().includes('/graphql')) return;
    const pd = res.request().postData() || '';
    if (pd.includes('GetShareCollectionAssets') && pd.includes('"FILE"')) {
      try { const j = await res.json(); ids = j.data.share.collectionAssets.nodes.map(n => n.id); } catch (e) {}
    }
  });
  await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 90000 });
  for (let i = 0; i < 120 && !(settledReq && ids); i++) {
    await page.waitForTimeout(500);
    if (i % 10 === 9) { try { await page.mouse.move(700, 500); await page.mouse.wheel(0, 600); } catch (e) {} }
  }
  if (!settledReq || !ids) { await ctx.close(); return null; }
  const headers = {};
  for (const [k, v] of Object.entries(settledReq.headers)) if (!k.startsWith(':') && !['content-length', 'host'].includes(k)) headers[k] = v;
  const byId = {};
  for (let i = 0; i < ids.length; i += 20) {
    const body = JSON.parse(JSON.stringify(settledReq.post));
    body.variables.ids = ids.slice(i, i + 20);
    const res = await ctx.request.post('https://api.frame.io/graphql', { headers, data: body });
    const j = await res.json();
    if (!j.data) throw new Error('graphql error: ' + JSON.stringify(j).slice(0, 400));
    for (const n of j.data.share.assets.nodes) byId[n.id] = n;
  }
  await ctx.close();
  return ids.filter(id => byId[id]).map((id, i) => {
    const n = byId[id], m = n.media || {};
    return {
      order: i + 1, id: n.id, name: n.name, type: n.__typename, duration: m.duration,
      width: m.metadata && m.metadata.originalWidth, height: m.metadata && m.metadata.originalHeight,
      bytes: m.original && m.original.filesizeInBytes, original: m.original && m.original.downloadUrl,
    };
  });
}

(async () => {
  const browser = await chromium.launch();
  let assets = null;
  for (let tries = 0; tries < 3 && !assets; tries++) assets = await attempt(browser);
  await browser.close();
  if (!assets) throw new Error('the share did not list its assets after 3 tries (link changed, passphrase, or a Frame.io layout change)');
  fs.writeFileSync(out, JSON.stringify({ share: url, fetchedAt: new Date().toISOString(), assets }, null, 1));
  console.log('assets', assets.length);
})().catch(e => { console.error('ERR', e.message); process.exit(1); });
