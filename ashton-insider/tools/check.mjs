// The brief's checks (section 9), run on the camera math alone: node tools/check.mjs [--json out.json]
import { writeFileSync } from "node:fs";
import { cameraAt, OBJECTS, POLAROID, CARD, project, depthOf, NEAR, W, H, FRAMES } from "../shared/scene.js";

const rectCorners = ([x, y, w, h]) => [[x, y], [x + w, y], [x + w, y + h], [x, y + h]];
function box(cam, obj, rect) {
  const p = rectCorners(rect).map((c) => project(cam, obj, c));
  const xs = p.map((q) => q[0]), ys = p.map((q) => q[1]);
  return { pts: p.map(([u, v]) => [+u.toFixed(1), +v.toFixed(1)]), x0: Math.min(...xs), x1: Math.max(...xs),
    y0: Math.min(...ys), y1: Math.max(...ys), zmin: Math.min(...p.map((q) => q[2])) };
}
const onScreen = (b) => b.zmin >= NEAR && b.x1 > 0 && b.x0 < W && b.y1 > 0 && b.y0 < H;
const fmt = (b) => `${b.x0.toFixed(1)}-${b.x1.toFixed(1)} x ${b.y0.toFixed(1)}-${b.y1.toFixed(1)}  (${(b.x1 - b.x0).toFixed(1)} x ${(b.y1 - b.y0).toFixed(1)})`;
const card = OBJECTS.find((o) => o.id === "card");

function report(f, note) {
  const cam = cameraAt(f);
  const lines = [`f${f} ${note}`];
  for (const o of OBJECTS) {
    const b = box(cam, o, o.kind === "card" ? CARD.rect : POLAROID.frame);
    if (!onScreen(b)) continue;
    let extra = "";
    if (o.kind === "polaroid") {
      const wdw = box(cam, o, POLAROID.window);
      const [a, bb, , d] = wdw.pts;
      const tiltTop = Math.atan2(bb[1] - a[1], bb[0] - a[0]) * 180 / Math.PI;
      const tiltLeft = Math.atan2(d[0] - a[0], d[1] - a[1]) * 180 / Math.PI;
      const cx = (wdw.x0 + wdw.x1) / 2, cy = (wdw.y0 + wdw.y1) / 2;
      extra = ` window ${(wdw.x1 - wdw.x0).toFixed(1)} wide, centre (${cx.toFixed(1)}, ${cy.toFixed(1)}), top edge ${tiltTop.toFixed(2)} deg, left edge ${tiltLeft.toFixed(2)} deg`;
    }
    lines.push(`   ${o.id.padEnd(8)} depth ${depthOf(cam, o).toFixed(1).padStart(8)}  frame ${fmt(b)}${extra}`);
  }
  console.log(lines.join("\n"));
}

report(0, "(card at 75-1004 x 562-1358)");
report(62, "(the whip starts)");
report(83, "(collage settled; card about 349 x 299 at the centre; Skype bottom-left, tilted)");
report(127, "(end of the hold)");
for (const [f, id] of [[156, "skype"], [177, "spotify"], [206, "uber"], [226, "airbnb"]])
  report(f, `(${id} flat and centred, its label below, nothing else in frame)`);
report(239, "(last frame)");

// camera speed per frame (px of the card centre's motion is not meaningful later; use camera position + rotation)
const speeds = [];
for (let f = 0; f < FRAMES - 1; f++) {
  const a = cameraAt(f), b = cameraAt(f + 1);
  const dC = Math.hypot(b.C[0] - a.C[0], b.C[1] - a.C[1], b.C[2] - a.C[2]);
  speeds.push([f, dC]);
}
const top = [...speeds].sort((p, q) => q[1] - p[1]).slice(0, 8).map(([f, v]) => `f${f}:${v.toFixed(0)}`);
console.log("fastest camera moves (px per frame):", top.join(" "));

const out = process.argv.indexOf("--json");
if (out > 0) {
  const frames = {};
  for (const f of [0, 62, 65, 69, 73, 76, 79, 83, 152, 177, 202.25, 226.2]) {
    const cam = cameraAt(f);
    frames[f] = OBJECTS.map((o) => ({ id: o.id,
      frame: box(cam, o, o.kind === "card" ? CARD.rect : POLAROID.frame),
      window: o.kind === "card" ? null : box(cam, o, POLAROID.window) }));
  }
  writeFileSync(process.argv[out + 1], JSON.stringify(frames));
}
