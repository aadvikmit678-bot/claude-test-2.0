// Render the 16:9 motion graphics with real motion blur, as the first version's render.mjs does: every frame is
// rendered at N times across its interval [f, f+1) (a 360-degree shutter) through MG1Sub / MG2Sub, and
// ../tools/accumulate.py averages them in float. N is small where things drift and up to 32 where they whip.
//
//   node scripts/render16.mjs MG1 <out dir>              all frames -> <out dir>/f%04d.jpg
//   node scripts/render16.mjs MG1 <out dir> list 75 135  just those frames (for checking)
//   node scripts/render16.mjs MG1 plan                   print the sampling plan
import {bundle} from '@remotion/bundler';
import {openBrowser, renderFrames, selectComposition} from '@remotion/renderer';
import {spawn} from 'node:child_process';
import os from 'node:os';
import path from 'node:path';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const PY = process.env.PYTHON || 'python3';

// [from, to, samples]: local frames
const PLANS = {
  MG1: {
    frames: 241,
    base: 2,
    // v6: one smooth pull-back from the card (16-74) while the polaroids fly in; the swoops get a longer shutter
    // (1.8 frames: more blur, as the user asked)
    windows: [
      [3, 18, 20], // the full frame closes into the card
      [12, 56, 24], // the pull-back (v6.2: faster), the polaroids flying in
      [127, 141, 40, 1.8], // swoop to Skype
      [148, 162, 40, 1.8], // swoop to Spotify
      [179, 193, 40, 1.8], // swoop to Uber
      [197, 211, 40, 1.8], // swoop to Airbnb
    ],
  },
  MG2: {
    frames: 92,
    base: 6,
    windows: [
      [2, 30, 28], // the logos fly in
      [58, 72, 32], // the burst on "stupid"
      [72, 92, 10],
    ],
  },
};

const [comp, out, mode, ...rest] = process.argv.slice(2);
const plan = PLANS[comp];
if (!plan) throw new Error(`unknown composition ${comp}`);
const N = Array.from({length: plan.frames}, (_, f) => {
  let n = plan.base;
  for (const [a, b, s] of plan.windows) if (f >= a && f < b) n = Math.max(n, s);
  return n;
});
// the shutter, in frames: 1 is a 360-degree shutter centred on the frame's interval; more spreads the samples wider
const SH = Array.from({length: plan.frames}, (_, f) => {
  let k = 1;
  for (const [a, b, , sh] of plan.windows) if (f >= a && f < b && sh) k = Math.max(k, sh);
  return k;
});
const start = [0];
for (const n of N) start.push(start[start.length - 1] + n);
const times = [];
const filmOf = [];
N.forEach((n, f) => {
  for (let k = 0; k < n; k++) {
    times.push(f + SH[f] * ((k + 0.5) / n) - (SH[f] - 1) / 2);
    filmOf.push(f);
  }
});
if (out === 'plan') {
  console.log(`${comp}: ${times.length} samples for ${plan.frames} frames`);
  process.exit(0);
}
const ranges = mode === 'list' ? rest.map(Number).map((f) => [f, f + 1]) : [[0, plan.frames]];

const serveUrl = await bundle({entryPoint: path.join(ROOT, 'src/index.ts'), rspack: true});
const browser = await openBrowser('chrome');
const inputProps = {times};
const composition = await selectComposition({serveUrl, id: `${comp}Sub`, inputProps, puppeteerInstance: browser});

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
    concurrency: Math.max(2, Math.min(6, os.cpus().length - 1)),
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
