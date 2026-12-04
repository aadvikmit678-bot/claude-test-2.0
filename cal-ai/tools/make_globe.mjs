// The map for "from the other side of the country" and "in the Bay Area" (the team's notes: a plain screen
// rather than B-roll behind it, a globe, bigger pins, labels clear of the line).
//
// Usage (from cal-ai/):  GEO=<node_modules with d3-geo, topojson-client, world-atlas, us-atlas> node tools/make_globe.mjs
//   (npm i d3-geo@3.1.1 topojson-client@3.1.0 world-atlas@2.0.2 us-atlas@3.0.1)
// Writes:
//   assets/img/globe_us.svg    an orthographic globe turned to the United States, white line work on transparent;
//                              its canvas holds the whole sphere (globe.json "box" places it on the frame)
//   assets/img/globe_bay.svg   the same globe 3.4x closer, on San Francisco
//   tools/data/globe.json      where the pins and the arc sit on each plate (1920x1080 px)
// The brush stroke for the arc is drawn by tools/make_arc.cjs from globe.json.
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";

const GEO = process.env.GEO;
if (!GEO) throw new Error("set GEO to a node_modules folder with d3-geo, topojson-client, world-atlas and us-atlas");
const d3 = await import(pathToFileURL(path.join(GEO, "d3-geo/src/index.js")).href);
const topo = await import(pathToFileURL(path.join(GEO, "topojson-client/src/index.js")).href);
const HERE = path.dirname(path.dirname(new URL(import.meta.url).pathname));
const read = (p) => JSON.parse(fs.readFileSync(path.join(GEO, p), "utf8"));

const land = topo.feature(read("world-atlas/land-50m.json"), read("world-atlas/land-50m.json").objects.land);
const usT = read("us-atlas/states-10m.json");
const states = topo.feature(usT, usT.objects.states);
const borders = topo.mesh(usT, usT.objects.states, (a, b) => a !== b);
const nation = topo.feature(usT, usT.objects.nation);

const SF = [-122.42, 37.77];      // Seth: San Francisco
const CT = [-72.70, 41.60];       // his mom: Connecticut
const ROT = [96, -38, 0];         // the globe turned so the middle of the US faces the camera

function plate(name, scale, cx, cy, focus, full) {
  const proj = d3.geoOrthographic().rotate(ROT).scale(scale).translate([cx, cy]).clipAngle(90).precision(0.1);
  if (focus) {                     // move the plate so the focus point lands at (cx, cy)
    const [fx, fy] = proj(focus);
    proj.translate([cx + (cx - fx), cy + (cy - fy)]);
  }
  const p = d3.geoPath(proj);
  const grat = d3.geoGraticule().step([10, 10])();
  const [tx, ty] = proj.translate();
  const r = proj.scale();
  const hl = states.features.filter((f) => ["06", "09"].includes(f.id));   // California, Connecticut
  const d = (g) => p(g) || "";
  // full: the canvas takes in the whole sphere (plus its haze), so the camera can pull back to the whole globe;
  // the composition places it at box[0], box[1] so it lines up with the 1920x1080 frame
  const m = r / 20;
  const box = full ? [Math.floor(tx - r - m), Math.floor(ty - r - m), Math.ceil(2 * (r + m)), Math.ceil(2 * (r + m))] : [0, 0, 1920, 1080];
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${box[2]}" height="${box[3]}" viewBox="${box.join(" ")}">
  <defs>
    <radialGradient id="sph" cx="${tx}" cy="${ty}" r="${r}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.07"/><stop offset="0.82" stop-color="#ffffff" stop-opacity="0.025"/><stop offset="1" stop-color="#ffffff" stop-opacity="0.0"/>
    </radialGradient>
    <filter id="haze" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="${(r / 90).toFixed(1)}"/></filter>
  </defs>
  <circle cx="${tx.toFixed(1)}" cy="${ty.toFixed(1)}" r="${r.toFixed(1)}" fill="url(#sph)"/>
  <circle cx="${tx.toFixed(1)}" cy="${ty.toFixed(1)}" r="${r.toFixed(1)}" fill="none" stroke="#ffffff" stroke-opacity="0.5" stroke-width="${(r / 60).toFixed(1)}" filter="url(#haze)"/>
  <circle cx="${tx.toFixed(1)}" cy="${ty.toFixed(1)}" r="${r.toFixed(1)}" fill="none" stroke="#ffffff" stroke-opacity="0.55" stroke-width="1.6"/>
  <path d="${d(grat)}" fill="none" stroke="#ffffff" stroke-opacity="0.07" stroke-width="1"/>
  <path d="${d(land)}" fill="#ffffff" fill-opacity="0.06" stroke="#ffffff" stroke-opacity="0.5" stroke-width="1.3" stroke-linejoin="round"/>
  <path d="${d({ type: "FeatureCollection", features: hl })}" fill="#ffffff" fill-opacity="0.12"/>
  <path d="${d(borders)}" fill="none" stroke="#ffffff" stroke-opacity="0.2" stroke-width="0.9" stroke-linejoin="round"/>
  <path d="${d(nation)}" fill="none" stroke="#ffffff" stroke-opacity="0.62" stroke-width="1.5" stroke-linejoin="round"/>
</svg>
`;
  fs.writeFileSync(path.join(HERE, "assets", "img", name + ".svg"), svg);
  return { proj, size: svg.length, box };
}

const us = plate("globe_us", 1100, 960, 590, null, true);
const sf = us.proj(SF), ct = us.proj(CT);
// the arc: a quadratic curve from San Francisco up and over to Connecticut, its peak 22% of the span above the chord
const span = Math.hypot(ct[0] - sf[0], ct[1] - sf[1]);
const mid = [(sf[0] + ct[0]) / 2, (sf[1] + ct[1]) / 2];
const ctrl = [mid[0], mid[1] - 0.44 * span];
const bay = plate("globe_bay", 3400, 900, 600, SF);
const sfB = bay.proj(SF);
const out = {
  us: { sf: sf.map((v) => +v.toFixed(1)), ct: ct.map((v) => +v.toFixed(1)), ctrl: ctrl.map((v) => +v.toFixed(1)), box: us.box, centre: us.proj.translate().map((v) => +v.toFixed(1)), r: us.proj.scale() },
  bay: { sf: sfB.map((v) => +v.toFixed(1)) },
};
fs.writeFileSync(path.join(HERE, "tools", "data", "globe.json"), JSON.stringify(out, null, 1) + "\n");
console.log(JSON.stringify(out), "svg sizes", us.size, bay.size);
