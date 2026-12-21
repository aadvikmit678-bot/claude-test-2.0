// Download every clip in a public Frame.io share (next.frame.io) into footage/raw/<key>.mp4,
// using Frame.io's own H.264 transcode (1080p when it exists, else the largest below it).
// The share's file list loads as the page scrolls, so this scrolls it, then asks the share's
// GraphQL API (the same calls the page makes) for any asset it still lacks.
// usage (from pulkit-broll/):  NODE_PATH=$(npm root -g) node tools/fetch_frameio.js https://f.io/rcEbOQEn
const { chromium } = require("playwright");
const fs = require("fs"); const path = require("path"); const { execFileSync } = require("child_process");
const url = process.argv[2] || "https://f.io/rcEbOQEn";
const OUT = "footage/raw"; fs.mkdirSync(OUT, { recursive: true });
const key = (n) => n.replace(/\.[^.]+$/, "").replace(/[^A-Za-z0-9]+/g, "_").replace(/^_|_$/g, "");
const PREF = ["h264_1080_best", "h264_720", "h264_540", "h264_360", "video_h264_180"];
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1600, height: 1000 } });
  const bodies = [], reqs = [];
  p.on("request", (r) => { if (r.url().includes("api.frame.io/graphql") && r.method() === "POST") reqs.push({ body: r.postData(), headers: r.headers() }); });
  p.on("response", async (r) => { if (r.url().includes("api.frame.io/graphql")) { try { bodies.push(await r.text()); } catch (e) {} } });
  await p.goto(url, { waitUntil: "networkidle", timeout: 90000 }); await p.waitForTimeout(3000);
  for (let i = 0; i < 40; i++) {
    await p.mouse.move(800, 600); await p.mouse.wheel(0, 1500);
    await p.evaluate(() => document.querySelectorAll("*").forEach((e) => { if (e.scrollHeight > e.clientHeight + 50 && /auto|scroll/.test(getComputedStyle(e).overflowY)) e.scrollTop += 1500; }));
    await p.waitForTimeout(700);
  }
  await p.waitForTimeout(3000);
  const assets = {}; let ids = [];
  const take = (t) => { let d; try { d = JSON.parse(t); } catch (e) { return; } const s = (d.data || {}).share || {};
    ((s.collectionAssets || {}).nodes || []).forEach((n) => ids.push(n.id));
    ((s.assets || {}).nodes || []).forEach((n) => { const a = (assets[n.id] = assets[n.id] || {}); if (n.name) a.name = n.name;
      const m = n.media || {}; if (m.videoTranscodes) a.tx = Object.fromEntries(m.videoTranscodes.map((t) => [t.key, t.downloadUrl])); }); };
  bodies.forEach(take); ids = [...new Set(ids)];
  const missing = ids.filter((i) => !(assets[i] && assets[i].tx && assets[i].name));
  if (missing.length) for (const r of reqs) {
    const j = JSON.parse(r.body); if (!/videoTranscodes/.test(j.query || "")) continue;
    const v = { ...(j.variables || {}) }; let hit = false;
    for (const k of Object.keys(v)) if (Array.isArray(v[k]) && typeof v[k][0] === "string") { v[k] = missing; hit = true; }
    if (!hit) continue; const h = { ...r.headers }; delete h["content-length"];
    take(await (await p.request.post("https://api.frame.io/graphql", { headers: h, data: JSON.stringify({ ...j, variables: v }) })).text());
  }
  await b.close();
  const list = Object.values(assets).filter((a) => a.tx && a.name);
  console.log(`${ids.length} in share, ${list.length} with downloads`);
  for (const a of list) {
    const k = PREF.find((x) => a.tx[x]); const dst = path.join(OUT, key(a.name) + ".mp4");
    if (fs.existsSync(dst) && fs.statSync(dst).size > 100000) { console.log("have", dst); continue; }
    execFileSync("curl", ["-sSL", "--retry", "3", "-m", "900", "-o", dst, a.tx[k]]); console.log(k, dst);
  }
})();
