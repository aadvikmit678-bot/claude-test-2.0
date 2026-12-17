// wiggle: the minimal shake from reel DcbRA_hhCVE, as a HyperFrames-safe function of time.
//
// In After Effects: an adjustment layer over the edit, Effect > Distort > Transform, Position, Alt-click the
// stopwatch, expression `wiggle(3, 12)`: 3 moves a second, up to 12 px. Here the same idea is a seeded,
// smooth random path (no Math.random, no timers), so every render and every seek gives the same frame.
//
// Use it inside a composition's script, after the timeline is made:
//   wiggleLayer(tl, "#scene-wg", [[0, 21], [49, 95]], f0, dur);
// - sel:    the layer that floats (a full-frame wrapper around the scene's content)
// - ranges: local frames [from, to) where it floats; outside them it rests at x 0, y 0, scale 1
// - f0:     the scene's first frame in the film, so the path continues from scene to scene
// - dur:    the scene's length in frames
// Put data-motion-blur="off" on the wrapper (the page motion blur otherwise mis-draws text inside a slowly
// moving layer) and give the wrapper its own full-frame background as its first child, so blend-mode type and
// backdrop-filter patches inside it still see the page colour.
function wiggleLayer(tl, sel, ranges, f0, dur, opts) {
  const o = Object.assign({freq: 3, amp: 12, scale: 1.03, fps: 30, seed: 7}, opts || {});
  const rnd = (s) => () => {
    s |= 0; s = (s + 0x6D2B79F5) | 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  const knots = (seed, n) => { const r = rnd(seed); return Array.from({length: n}, () => r() * 2 - 1); };
  const kx = knots(o.seed, 400), ky = knots(o.seed + 12, 400);     // 400 knots = 133 s at 3 a second
  const cr = (k, x) => {                                             // Catmull-Rom through the knots
    const i = Math.floor(x), f = x - i, p = (j) => k[Math.max(0, Math.min(k.length - 1, j))];
    const a = p(i - 1), b = p(i), c = p(i + 1), d = p(i + 2);
    return 0.5 * (2 * b + (-a + c) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (-a + 3 * b - 3 * c + d) * f * f * f);
  };
  const st = {k: 0};
  const apply = () => {
    const k = st.k, kf = Math.floor(k);
    if (!ranges.some(([a, b]) => kf >= a && kf < b)) { gsap.set(sel, {x: 0, y: 0, scale: 1}); return; }
    const t = (f0 + k) / o.fps;
    gsap.set(sel, {x: o.amp * cr(kx, t * o.freq + 1), y: o.amp * cr(ky, t * o.freq + 1), scale: o.scale});
  };
  tl.set(st, {k: 0, onUpdate: apply}, 0);
  tl.to(st, {k: dur, duration: dur / o.fps, ease: "none", onUpdate: apply}, 0);
}
