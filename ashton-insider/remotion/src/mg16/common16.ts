// Shared by the 16:9 motion graphics (1920 x 1080, 30 fps) that the HyperFrames edit (ashton-16x9) plays as clips.
// Look: the reference reel DAUZEZkvW5R (a talking-head card, a wall of polaroids on a white page, bold words) on a
// textured paper page, type in Inter Display (upright only), Raw Canvas colours: near-black ink and mint.
import {loadFont} from '@remotion/fonts';
import {Easing, staticFile} from 'remotion';
import {T as T0} from '../theme';

export const W = 1920;
export const H = 1080;
export const FPS = 30;
export const F = 1600; // the camera's focal length in px: a plane F px away is drawn at scale 1

export const INK = '#0B0B0B';
export const MINT = '#C9F9B8';
export const ID = 'InterDisplay';

for (const [weight, name] of [
  ['400', 'Regular'],
  ['500', 'Medium'],
  ['600', 'SemiBold'],
  ['700', 'Bold'],
] as const) {
  loadFont({family: ID, url: staticFile(`mg16/InterDisplay-${name}.otf`), weight});
}

// a word shows from this film frame on: one frame before it is heard (the voice file's force-aligned onsets)
export const on = (t: number) => Math.round((t - 0.03) * FPS);
export const T = T0;

export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const ramp = (f: number, a: number, b: number, e: (t: number) => number = (t) => t) => e(clamp01((f - a) / (b - a)));

export const E = {
  inOutCubic: Easing.inOut(Easing.cubic),
  inOutSine: Easing.inOut(Easing.sin),
  inCubic: Easing.in(Easing.cubic),
  outCubic: Easing.out(Easing.cubic),
  outExpo: Easing.out(Easing.exp),
  outQuart: Easing.out(Easing.poly(4)),
  // the first version's polaroid swoop: slow out, very fast through the middle, slow in
  swoop: Easing.bezier(0.7526, 0.0349, 0.196, 0.9821),
};

// seeded randomness (mulberry32): everything is a function of the frame
export const rng = (seed: number) => () => {
  seed |= 0;
  seed = (seed + 0x6d2b79f5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};

// A pinhole camera over a world of flat planes. World: x right, y down, z toward the viewer, px. The camera sits at
// (cx, cy, cz) looking down -z, rolled by `roll` degrees; a plane at z = 0 is drawn at scale F / cz. Each object is
// projected on its own (the stage's perspective is F), so planes never cut into each other; paint order is by z.
export type Cam = {cx: number; cy: number; cz: number; roll: number};
export type Obj = {x: number; y: number; z: number; rx?: number; ry?: number; rz?: number; k?: number};

export const place = (cam: Cam, o: Obj) =>
  `translateZ(${F}px) rotate(${-cam.roll}deg) translate3d(${o.x - cam.cx}px, ${o.y - cam.cy}px, ${o.z - cam.cz}px) ` +
  `rotateZ(${o.rz ?? 0}deg) rotateY(${o.ry ?? 0}deg) rotateX(${o.rx ?? 0}deg) scale(${o.k ?? 1})`;

// the grain over the page: a new seeded offset every film frame (not every motion-blur sample, so it stays crisp)
export const grainOffset = (t: number) => {
  const r = rng(Math.floor(t) * 7919 + 13);
  return [Math.floor(r() * 512), Math.floor(r() * 512)];
};
