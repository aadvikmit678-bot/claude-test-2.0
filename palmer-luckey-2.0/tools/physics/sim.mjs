// S9 "sucks": the row of 8 headset clones is knocked out of frame. Rigid bodies (cannon-es), fixed 240 Hz
// steps, sampled at the render rate (node sim.mjs 60 -> ../s9_physics60.json; no argument: 24 fps, ../s9_physics.json),
// written as per-frame CSS transforms. Deterministic: same input, same output.
import * as CANNON from 'cannon-es';
import fs from 'fs';
const FPS = Number(process.argv[2] || 24), N = 8, PX = 100, FRAMES = Math.round(18 * FPS / 24), SUB = 240 / FPS;
const world = new CANNON.World({ gravity: new CANNON.Vec3(0, -42, 0) });
world.broadphase = new CANNON.SAPBroadphase(world);
world.solver.iterations = 12;
const mat = new CANNON.Material('card');
world.addContactMaterial(new CANNON.ContactMaterial(mat, mat, { friction: 0.3, restitution: 0.25 }));
const bodies = [];
const W = 2.1, H = 2.35, D = 0.25, GAP = 2.25;   // a clone is 210 x 235 px, 225 px apart
for (let i = 0; i < N; i++) {
  const b = new CANNON.Body({ mass: 1, material: mat, shape: new CANNON.Box(new CANNON.Vec3(W / 2, H / 2, D / 2)),
    position: new CANNON.Vec3((i - (N - 1) / 2) * GAP, 0, 0), linearDamping: 0.02, angularDamping: 0.05 });
  // the hit comes from the word landing in the middle: each card is thrown up and away from the centre
  const side = (i - (N - 1) / 2) / ((N - 1) / 2);              // -1 .. 1
  const k = ((i * 37) % 11) / 11;                               // fixed per-card variation
  b.velocity.set(side * (6 + 3 * k), 7 + 5 * (1 - Math.abs(side)) + 2 * k, (k - 0.5) * 6);
  b.angularVelocity.set((k - 0.5) * 9, (0.5 - k) * 7, -side * (5 + 6 * k));
  world.addBody(b); bodies.push(b);
}
const out = { fps: FPS, px: PX, frames: [] };
for (let f = 0; f < FRAMES; f++) {
  out.frames.push(bodies.map((b, i) => {
    const e = new CANNON.Vec3(); b.quaternion.toEuler(e);
    const x0 = (i - (N - 1) / 2) * GAP;
    return { x: +((b.position.x - x0) * PX).toFixed(1), y: +(-b.position.y * PX).toFixed(1),
             z: +(b.position.z * PX).toFixed(1), rx: +(e.x * 180 / Math.PI).toFixed(1),
             ry: +(e.y * 180 / Math.PI).toFixed(1), rz: +(-e.z * 180 / Math.PI).toFixed(1) };
  }));
  for (let s = 0; s < SUB; s++) world.step(1 / (FPS * SUB));
}
fs.writeFileSync(FPS === 24 ? '../s9_physics.json' : `../s9_physics${FPS}.json`, JSON.stringify(out));
console.log('frames', out.frames.length, 'last', JSON.stringify(out.frames[FRAMES - 1][0]), JSON.stringify(out.frames[FRAMES - 1][7]));
