// The arc between San Francisco and Connecticut, drawn with p5.brush's charcoal brush (the team's note: "use
// the p5.js brush library to make the line look better and not so basic"). The composition reveals it along
// its length with a cubic-bezier(0.22, 1, 0.36, 1) ease; this script only draws the finished stroke.
//
// Usage (from cal-ai/):  BRUSH_JS=<p5.brush standalone build, brush.js> node tools/make_arc.cjs
//   needs Playwright's Chromium (WebGL through SwiftShader)
// Reads tools/data/globe.json (the pins and the arc's control point), writes assets/img/arc_brush.png
// (1920x1080, white stroke on transparent).
const fs = require("fs");
const os = require("os");
const path = require("path");
const { chromium } = require("playwright");

const HERE = path.dirname(__dirname);
const BRUSH_JS = process.env.BRUSH_JS;
if (!BRUSH_JS) throw new Error("set BRUSH_JS to the p5.brush standalone build");
const g = JSON.parse(fs.readFileSync(path.join(HERE, "tools", "data", "globe.json"), "utf8")).us;

// the quadratic curve, sampled; p5.brush's standalone canvas has its origin at the centre
const pts = [];
for (let i = 0; i <= 40; i++) {
  const t = i / 40, u = 1 - t;
  const x = u * u * g.sf[0] + 2 * u * t * g.ctrl[0] + t * t * g.ct[0];
  const y = u * u * g.sf[1] + 2 * u * t * g.ctrl[1] + t * t * g.ct[1];
  pts.push([+(x - 960).toFixed(2), +(y - 540).toFixed(2)]);
}
const dir = fs.mkdtempSync(path.join(os.tmpdir(), "arc-"));
fs.copyFileSync(BRUSH_JS, path.join(dir, "brush.js"));
fs.writeFileSync(path.join(dir, "arc.html"), `<!doctype html><html><body style="margin:0;background:transparent">
<script src="brush.js"></script>
<script>
  brush.createCanvas(1920, 1080);
  brush.seed(26); brush.noiseSeed(26);
  brush.set("charcoal", "#FBF8EC", 2.6);
  brush.spline(${JSON.stringify(pts)}, 0);
  brush.set("charcoal", "#FBF8EC", 1.2);       // a second, lighter pass: the line reads drawn, not plotted
  brush.spline(${JSON.stringify(pts.map(([x, y], i) => [x, y + 2.5 * Math.sin(i / 3)]))}, 0);
  brush.render();
  window.__done = true;
</script></body></html>`);

(async () => {
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  p.on("pageerror", (e) => console.log("pageerror:", e.message));
  await p.goto("file://" + path.join(dir, "arc.html"));
  await p.waitForFunction(() => window.__done === true);
  await p.waitForTimeout(500);
  await p.screenshot({ path: path.join(HERE, "assets", "img", "arc_brush.png"), omitBackground: true });
  await b.close();
  console.log("wrote assets/img/arc_brush.png");
})();
