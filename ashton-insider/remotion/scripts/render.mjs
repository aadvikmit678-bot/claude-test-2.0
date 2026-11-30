// Render the edit with real motion blur: every film frame is rendered at N times across its interval [f, f+1)
// (a 360-degree shutter) through the AshtonSub composition, and tools/accumulate.py averages them in float.
// N is 1 where nothing moves fast and up to 40 where something crosses the screen quickly.
//
//   node scripts/render.mjs <out dir> <first film frame> <end film frame>   frames [first, end) -> <out dir>/f%04d.jpg
//   node scripts/render.mjs <out dir> list 44 52 262                        just those frames (for checking)
//   node scripts/render.mjs plan                                            print the sampling plan
//
// Then: ffmpeg -framerate 30 -i <out dir>/f%04d.jpg -i public/audio/vo_edit.wav ... (see README.md)
import {bundle} from '@remotion/bundler';
import {openBrowser, renderFrames, selectComposition} from '@remotion/renderer';
import {spawn} from 'node:child_process';
import path from 'node:path';
import {cameraAt, NEAR, OBJECTS, POLAROID, project} from '../src/lib/scene.js';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const PY = process.env.PYTHON || 'python3';
const FRAMES = 774;
const OFFSET = 533.4; // film frame of the camera module's frame 0
const WALL = 648;

// samples per film frame where something moves fast: [from, to, samples]
const WINDOWS = [
  [38, 48, 32], // the opening card whips up
  [48, 52, 32], // the money page arrives from below
  [52, 60, 16],
  ...Array.from({length: 9}, (_, i) => [
    [238 + 4 * i, 240 + 4 * i, 40], // a print flies onto the stack
    [240 + 4 * i, 242 + 4 * i, 12],
  ]).flat(),
  [286, 294, 12], // the dive into his face
  [294, 303, 32],
  [303, 315, 12], // the CRT grows in
  [594, 611, 32], // the card whips away, the floor arrives
  [611, 620, 12],
  [630, 637, 12], // INSIDER slams in
  [644, 647, 12], // TRADING slams in
  [647, 661, 24], // the floor shrinks into the wall
  [661, 673, 24], // the words leave upwards
];

// the wall: as many samples as its fastest polaroid corner moves, in px per frame / 7
const wallSamples = (f) => {
  const t0 = f + 0.5 - OFFSET;
  const c0 = cameraAt(t0);
  const c1 = cameraAt(t0 + 1);
  const [x0, y0, w, h] = POLAROID.frame;
  let v = 0;
  for (const o of OBJECTS) {
    for (const p of [[x0, y0], [x0 + w, y0], [x0 + w, y0 + h], [x0, y0 + h]]) {
      const a = project(c0, o, p);
      const b = project(c1, o, p);
      if (a[2] < NEAR || b[2] < NEAR) continue;
      const on = (q) => q[0] > -300 && q[0] < 1380 && q[1] > -300 && q[1] < 2220;
      if (!on(a) && !on(b)) continue;
      v = Math.max(v, Math.hypot(b[0] - a[0], b[1] - a[1]));
    }
  }
  return Math.min(40, Math.max(1, Math.ceil(v / 7)));
};

const samplesFor = (f) => {
  let n = 1;
  for (const [a, b, s] of WINDOWS) if (f >= a && f < b) n = Math.max(n, s);
  if (f >= WALL) n = Math.max(n, wallSamples(f));
  return n;
};

const N = Array.from({length: FRAMES}, (_, f) => samplesFor(f));
const start = [0];
for (const n of N) start.push(start[start.length - 1] + n);
const times = [];
const filmOf = [];
N.forEach((n, f) => {
  for (let k = 0; k < n; k++) {
    times.push(f + (k + 0.5) / n);
    filmOf.push(f);
  }
});

const [out, a, ...rest] = process.argv.slice(2);
if (out === 'plan') {
  console.log(`${times.length} samples for ${FRAMES} frames`);
  let line = '';
  N.forEach((n, f) => {
    if (n > 1) line += `${f}:${n} `;
  });
  console.log(line);
  process.exit(0);
}
const ranges = a === 'list' ? rest.map(Number).map((f) => [f, f + 1]) : [[Number(a), Number(rest[0])]];

const serveUrl = await bundle({entryPoint: path.join(ROOT, 'src/index.ts'), rspack: true});
const browser = await openBrowser('chrome');
const inputProps = {times};
const composition = await selectComposition({serveUrl, id: 'AshtonSub', inputProps, puppeteerInstance: browser});

const py = spawn(PY, ['-I', path.join(ROOT, '..', 'tools', 'accumulate.py'), out], {stdio: ['pipe', 'inherit', 'inherit']});
const send = (buf, i) =>
  new Promise((resolve) => {
    const head = Buffer.alloc(16);
    head.writeUInt32LE(i, 0);
    head.writeUInt32LE(filmOf[i], 4);
    head.writeUInt32LE(N[filmOf[i]], 8);
    head.writeUInt32LE(buf.length, 12);
    py.stdin.write(head);
    if (py.stdin.write(buf)) resolve();
    else py.stdin.once('drain', resolve);
  });

const t0 = performance.now();
for (const [f0, f1] of ranges) {
  const s0 = start[f0];
  const s1 = start[f1] - 1;
  let done = 0;
  await renderFrames({
    composition,
    serveUrl,
    inputProps,
    outputDir: null,
    onFrameBuffer: (buf, i) => send(buf, i),
    imageFormat: 'jpeg',
    jpegQuality: 100,
    frameRange: [s0, s1],
    concurrency: 4,
    puppeteerInstance: browser,
    onStart: () => {},
    onFrameUpdate: (n) => {
      done = n;
      if (n % 200 === 0) console.log(`  ${n}/${s1 - s0 + 1} samples  ${Math.round((performance.now() - t0) / 1000)} s`);
    },
  });
  console.log(`frames ${f0}-${f1 - 1}: ${done} samples, ${Math.round((performance.now() - t0) / 1000)} s`);
}
py.stdin.end();
await new Promise((resolve) => py.on('close', resolve));
await browser.close({silent: true});
