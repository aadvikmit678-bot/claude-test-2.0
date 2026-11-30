// 16:9 copy of ashton-insider/shared/scene.js (classic script; exposes window.AKWALL).
// "Insider trading" polaroid camera move: the whole scene as a pure function of the frame number.
// Every number here is the brief's (README.md): a pinhole camera flying through a world of flat planes.
// Both renderers (hyperframes/ and remotion/) import this file and only turn its output into pixels.
//
// World: x right, y down, z forward (away from the viewer), lengths in px.
// Camera: position C, rotation R (camera-to-world), Euler XYZ in degrees, R = Rz*Ry*Rx (fixed axes).
// A world point X projects as Xc = R^T (X - C), u = 540 + F*Xc.x/Xc.z, v = 960 + F*Xc.y/Xc.z.

if (!window.AKWALL) (function () {
const W = 1920, H = 1080, FPS = 30, FRAMES = 240;
const LENS = 0.8;                             // 16:9: 80 % of the brief's focal length
const FOCAL = 2626.88 * LENS, PPX = 710, PPY = 620;   // lens shifted: the landed polaroid sits left of centre, its name on the right
const BLUR_SAMPLES = 8;                 // 360-degree shutter: the frame's whole interval, sampled 8 times
const NEAR = 50;                        // a plane hides while any corner is less than this in front

const D2R = Math.PI / 180;

// ------------------------------------------------------------------ small linear algebra (row-major 3x3)
function eulerXYZ([rx, ry, rz]) {
  const cx = Math.cos(rx * D2R), sx = Math.sin(rx * D2R);
  const cy = Math.cos(ry * D2R), sy = Math.sin(ry * D2R);
  const cz = Math.cos(rz * D2R), sz = Math.sin(rz * D2R);
  return [
    cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx,
    sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx,
    -sy, cy * sx, cy * cx,
  ];
}
const mulMV = (m, v) => [m[0] * v[0] + m[1] * v[1] + m[2] * v[2], m[3] * v[0] + m[4] * v[1] + m[5] * v[2],
  m[6] * v[0] + m[7] * v[1] + m[8] * v[2]];
const mulTV = (m, v) => [m[0] * v[0] + m[3] * v[1] + m[6] * v[2], m[1] * v[0] + m[4] * v[1] + m[7] * v[2],
  m[2] * v[0] + m[5] * v[1] + m[8] * v[2]];          // m^T v
const mulMM = (a, b) => {
  const o = new Array(9);
  for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++)
    o[r * 3 + c] = a[r * 3] * b[c] + a[r * 3 + 1] * b[3 + c] + a[r * 3 + 2] * b[6 + c];
  return o;
};
const transpose = (m) => [m[0], m[3], m[6], m[1], m[4], m[7], m[2], m[5], m[8]];
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const scale = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
const clamp01 = (x) => Math.min(1, Math.max(0, x));
const IDENT = [1, 0, 0, 0, 1, 0, 0, 0, 1];

function quatFromMat(m) {
  const [m00, m01, m02, m10, m11, m12, m20, m21, m22] = m;
  const tr = m00 + m11 + m22;
  let w, x, y, z;
  if (tr > 0) {
    const s = Math.sqrt(tr + 1) * 2;
    w = 0.25 * s; x = (m21 - m12) / s; y = (m02 - m20) / s; z = (m10 - m01) / s;
  } else if (m00 > m11 && m00 > m22) {
    const s = Math.sqrt(1 + m00 - m11 - m22) * 2;
    w = (m21 - m12) / s; x = 0.25 * s; y = (m01 + m10) / s; z = (m02 + m20) / s;
  } else if (m11 > m22) {
    const s = Math.sqrt(1 + m11 - m00 - m22) * 2;
    w = (m02 - m20) / s; x = (m01 + m10) / s; y = 0.25 * s; z = (m12 + m21) / s;
  } else {
    const s = Math.sqrt(1 + m22 - m00 - m11) * 2;
    w = (m10 - m01) / s; x = (m02 + m20) / s; y = (m12 + m21) / s; z = 0.25 * s;
  }
  return [w, x, y, z];
}
function matFromQuat([w, x, y, z]) {
  const n = Math.hypot(w, x, y, z); w /= n; x /= n; y /= n; z /= n;
  return [
    1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y),
    2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x),
    2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y),
  ];
}
// slerp on the short arc; t may run a little past 1 (the whip's ease overshoots)
function slerp(ma, mb, t) {
  const a = quatFromMat(ma); let b = quatFromMat(mb);
  let d = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3];
  if (d < 0) { b = b.map((v) => -v); d = -d; }
  if (d > 0.99995) return matFromQuat(a.map((v, i) => v + (b[i] - v) * t));
  const th = Math.acos(Math.min(1, d)), s = Math.sin(th);
  const ka = Math.sin((1 - t) * th) / s, kb = Math.sin(t * th) / s;
  return matFromQuat(a.map((v, i) => ka * v + kb * b[i]));
}

// CSS cubic-bezier(x1, y1, x2, y2) evaluated at x (solve x(s) = x by Newton, then bisection)
function bezier(x1, y1, x2, y2) {
  const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx;
  const cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
  const X = (s) => ((ax * s + bx) * s + cx) * s, Y = (s) => ((ay * s + by) * s + cy) * s;
  const dX = (s) => (3 * ax * s + 2 * bx) * s + cx;
  return (x) => {
    if (x <= 0) return 0;
    if (x >= 1) return 1;
    let s = x;
    for (let i = 0; i < 8; i++) {
      const e = X(s) - x, d = dX(s);
      if (Math.abs(e) < 1e-7) return Y(s);
      if (Math.abs(d) < 1e-6) break;
      s -= e / d;
    }
    let lo = 0, hi = 1; s = x;
    for (let i = 0; i < 60; i++) { if (X(s) < x) lo = s; else hi = s; s = (lo + hi) / 2; }
    return Y(s);
  };
}
const sineInOut = (t) => -(Math.cos(Math.PI * clamp01(t)) - 1) / 2;

// ------------------------------------------------------------------ the camera (section 7 of the brief)
const CAM = {
  d0: 2626.88, d1: 2562.8,                    // f0 -> f62: 2.5 % push-in on the card
  whip: { f0: 62, f1: 83, ease: [0.7079, 0.083, 0.1884, 1.0816], dEnd: 7050.1, euler: [5.05, 1.166, 0.152],
    target: [0.2, 6.07, 0] },
  hold: { f0: 83, f1: 127.5, close: 0.022 },   // the collage: 2.2 % closer
  swoop: { len: 28, starts: [127.5, 149.1, 178.8, 198.3], ease: [0.7526, 0.0349, 0.196, 0.9821] },
  land: [
    { id: "skype", C: [720.7, 251.8, -5741.6], euler: [-25.88, -24.18, 9.44] },
    { id: "spotify", C: [-618.3, 1463.1, -5408.5], euler: [-49.44, -4.60, -11.89] },
    { id: "uber", C: [506.6, 2834.3, -5216.2], euler: [-82.22, -11.53, 14.39] },
    { id: "airbnb", C: [-542.3, 4030.6, -6132.6], euler: [-103.83, -17.75, -14.25] },
  ],
  landDist: 2497.6,
  push: { f0: 214, f1: 240, amount: 0.012 },  // a last slow push, 1.2 % closer
};
const whipEase = bezier(...CAM.whip.ease);
const swoopEase = bezier(...CAM.swoop.ease);
const R_WHIP = eulerXYZ(CAM.whip.euler);
const LAND = CAM.land.map((p) => ({ C: p.C, R: eulerXYZ(p.euler) }));
const fwd = (R) => [R[2], R[5], R[8]];       // R * z-hat: where the camera looks

function holdPose(f) {
  const k = sineInOut((f - CAM.hold.f0) / (CAM.hold.f1 - CAM.hold.f0));
  const d = CAM.whip.dEnd * (1 - CAM.hold.close * k);
  return { C: sub(CAM.whip.target, scale(fwd(R_WHIP), d)), R: R_WHIP };
}
const HOLD_END = holdPose(CAM.hold.f1);

// the camera at frame f (any real f, so motion-blur samples can fall between frames)
function cameraAt(f) {
  let pose;
  if (f < CAM.whip.f0) {
    const d = lerp(CAM.d0, CAM.d1, sineInOut(f / CAM.whip.f0));
    pose = { C: [0, 0, -d], R: IDENT };
  } else if (f < CAM.whip.f1) {
    const u = whipEase((f - CAM.whip.f0) / (CAM.whip.f1 - CAM.whip.f0));
    const d = Math.exp(lerp(Math.log(CAM.d1), Math.log(CAM.whip.dEnd), u));
    const R = slerp(IDENT, R_WHIP, u);
    const T = scale(CAM.whip.target, u);
    pose = { C: sub(T, scale(fwd(R), d)), R };
  } else if (f < CAM.hold.f1) {
    pose = holdPose(f);
  } else {
    const s = CAM.swoop.starts.reduce((acc, f0) => acc + swoopEase((f - f0) / CAM.swoop.len), 0);
    const poses = [HOLD_END, ...LAND];
    const seg = Math.min(3, Math.floor(s)), t = s - seg;
    pose = { C: lerp3(poses[seg].C, poses[seg + 1].C, t), R: slerp(poses[seg].R, poses[seg + 1].R, t) };
  }
  if (f > CAM.push.f0) {
    const k = sineInOut((f - CAM.push.f0) / (CAM.push.f1 - CAM.push.f0));
    pose = { C: add(pose.C, scale(fwd(pose.R), CAM.landDist * CAM.push.amount * k)), R: pose.R };
  }
  return pose;
}

// ------------------------------------------------------------------ the world (section 4)
// A polaroid's local plane: x right, y down, origin at the photo window's centre.
const POLAROID = {
  window: [-316, -322.75, 632, 645.5],         // the photo window
  photo: [-322, -328.75, 644, 657.5],          // the photo, 6 px under the frame all round so no seam shows
  frame: [-368.5, -370.4, 735.5, 887.6],       // the aged-paper frame PNG
  clover: [201.9, 366.1, 100, 99],             // the grey four-leaf clover stamp
};
const CARD = { rect: [-464.355, -398.01, 928.71, 796.02], radius: 46 };

const OBJECTS = [
  { id: "card", kind: "card", P: [0, 0, 0], euler: [0, 0, 0] },
  { id: "pTL", kind: "polaroid", P: [-491.6, -379.4, -2955.3], euler: [19.86, -21.19, -2.11], photo: "p_disrupt_closeup" },
  { id: "pTR", kind: "polaroid", P: [417.1, -992.8, -2173.0], euler: [35.48, 31.83, 16.66], photo: "p_plaid_jacket" },
  { id: "pR", kind: "polaroid", P: [506.9, 222.1, -2850.2], euler: [35.74, 24.31, 7.29], photo: "p_yc_stage" },
  { id: "pBR", kind: "polaroid", P: [646.0, 1416.3, -369.9], euler: [-16.92, 18.86, -2.08], photo: "p_with_arrington" },
  { id: "skype", kind: "polaroid", P: [-367.7, 1117.6, -3666.8], euler: [-24.44, -24.88, 9.69], photo: "tile_skype" },
  { id: "spotify", kind: "polaroid", P: [-388.2, 3239.1, -3664.3], euler: [-47.94, -5.16, -11.40], photo: "tile_spotify" },
  { id: "uber", kind: "polaroid", P: [-199.7, 5180.8, -4721.9], euler: [-80.83, -11.73, 15.11], photo: "tile_uber" },
  { id: "airbnb", kind: "polaroid", P: [191.6, 6384.5, -6544.7], euler: [-102.53, -17.67, -13.49], photo: "tile_airbnb" },
  { id: "pass1", kind: "polaroid", P: [-1562.0, 4266.4, -3461.2], euler: [-23.80, 2.33, -22.93], photo: "p_fedora" },
  { id: "pass2", kind: "polaroid", P: [755.5, 6291.3, -4630.2], euler: [-85.18, -9.89, 30.68], photo: "p_with_oseary" },
  { id: "pass3", kind: "polaroid", P: [-603.7, 7331.4, -7335.3], euler: [-83.17, -10.11, -25.32], photo: "p_omr_stage" },
].map((o) => ({ ...o, R: eulerXYZ(o.euler) }));

// ------------------------------------------------------------------ type and timing (sections 5 and 6)
// Word times are the voiceover's force-aligned onsets (vo_scene.wav = the voice file from 17.78 s), one frame early;
// the brand labels keep the brief's times, which fall within a frame of the spoken brands.
const COLORS = { caption: "#FFFFFF", red: "#8F1B17" };
const TIMES = {
  captions: [                                  // chunk: words with their cut-on times (s)
    [["he’s", 0.011], ["been", 0.152], ["so", 0.432]],
    [["early", 0.733], ["to", 0.993]],
    [["generational", 1.134]],
    [["companies", 1.735]],
  ],
  captionFade: [2.367, 2.533],
  kicker: [["it", 2.337], ["almost", 2.557], ["feels", 2.858], ["like", 3.078], ["insider", 3.259], ["trading", 3.720]],
  labels: { skype: 4.65, spotify: 5.37, uber: 6.36, airbnb: 7.01 },
};
const onFrame = (t) => Math.round(t * FPS);   // a word shows from this frame on

// ------------------------------------------------------------------ projection
// The 3x3 homography taking a plane layer's own pixels (s, t) -- an element of size w x h whose top-left sits at
// local (x0, y0) -- to screen pixels. Returned as a CSS matrix3d (column-major 4x4), with the depth of each corner.
function layerMatrix(cam, obj, [x0, y0, w, h]) {
  const RT = transpose(cam.R);
  const M = mulMM(RT, obj.R);                          // plane axes in camera space
  const t = mulTV(cam.R, sub(obj.P, cam.C));          // plane origin in camera space
  const ex = [M[0], M[3], M[6]], ey = [M[1], M[4], M[7]];
  const o = add(add(scale(ex, x0), scale(ey, y0)), t);
  const K = (v) => [FOCAL * v[0] + PPX * v[2], FOCAL * v[1] + PPY * v[2], v[2]];
  const hs = K(ex), ht = K(ey), h1 = K(o);
  const corners = [[0, 0], [w, 0], [w, h], [0, h]].map(([s, q]) => o[2] + ex[2] * s + ey[2] * q);
  const n = 1 / h1[2];
  return {
    m: [hs[0] * n, hs[1] * n, 0, hs[2] * n, ht[0] * n, ht[1] * n, 0, ht[2] * n, 0, 0, 1, 0, h1[0] * n, h1[1] * n, 0, 1],
    zmin: Math.min(...corners),
  };
}
// screen position of a local point on a plane
function project(cam, obj, [x, y]) {
  const X = add(obj.P, mulMV(obj.R, [x, y, 0]));
  const c = mulTV(cam.R, sub(X, cam.C));
  return [PPX + (FOCAL * c[0]) / c[2], PPY + (FOCAL * c[1]) / c[2], c[2]];
}
const depthOf = (cam, obj) => mulTV(cam.R, sub(obj.P, cam.C))[2];

// One sample of the scene: for every object, its layers' matrices, whether it shows, and its paint rank.
// `textLayers` maps object id -> [{key, rect}] (the text layers' local rects, from text.json).
function sampleAt(f, textLayers = {}) {
  const cam = cameraAt(f);
  const objs = OBJECTS.map((o) => {
    const rects = o.kind === "card"
      ? { card: CARD.rect }
      : { photo: POLAROID.photo, frame: POLAROID.frame, clover: POLAROID.clover };
    for (const tl of textLayers[o.id] || []) rects[tl.key] = tl.rect;
    const layers = {};
    let zmin = Infinity;
    for (const [k, r] of Object.entries(rects)) {
      const L = layerMatrix(cam, o, r);
      layers[k] = L.m;
      zmin = Math.min(zmin, L.zmin);
    }
    return { id: o.id, layers, depth: depthOf(cam, o), visible: zmin >= NEAR };
  });
  const order = [...objs].sort((a, b) => b.depth - a.depth).map((o) => o.id);   // far to near
  return { cam, objs, order };
}
const css = (m) => `matrix3d(${m.map((v) => +v.toFixed(6)).join(",")})`;

window.AKWALL = { W, H, FOCAL, PPX, PPY, NEAR, CAM, POLAROID, CARD, OBJECTS, cameraAt, project, depthOf, sampleAt, css };
})();
