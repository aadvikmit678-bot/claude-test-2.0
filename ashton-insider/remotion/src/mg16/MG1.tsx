// MG1, film frames 533-773 (local frame t = film - 533):
//   "he's been so early to generational companies"  the full-frame CNBC interview closes into a rounded card, and
//                                                   from "so" the camera pulls straight back in one smooth move
//                                                   (v6: no hold, no push-in, no sideways tilt) while the polaroids
//                                                   fly in around it; "to generational companies" is set in the wall
//   "it almost feels like insider trading"          the words set in the wall, the camera drifting
//   "Skype, Spotify, Uber, Airbnb"                  the camera swoops onto each company's polaroid as it is named,
//                                                   the name under it (the reel's "looking forward.")
// Real motion blur comes from the render (scripts/render16.mjs averages many sub-frame samples), not from CSS.
import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, staticFile, useCurrentFrame} from 'remotion';
import {Cam, E, F, ID, INK, MINT, T, clamp01, grainOffset, lerp, on, place, ramp, rng} from './common16';

export const MG1_START = 533;
export const MG1_FRAMES = 241;
const L = (t: number) => on(t) - MG1_START;
const WD = {
  hes: L(T.hes2), been: L(T.been), so: L(T.so), early: L(T.early), to: L(T.to), gen: L(T.generational),
  comp: L(T.companies), it: L(T.it), almost: L(T.almost), feels: L(T.feels), like: L(T.like),
  insider: L(T.insider), trading: L(T.trading), skype: L(T.skype), spotify: L(T.spotify), uber: L(T.uber),
  airbnb: L(T.airbnb),
};

// ------------------------------------------------------------------ the polaroid (the reference's aged-paper frame)
const PW = 735.5;
const PH = 887.6;
const PHOTO = {x: 46.5, y: 41.65, w: 644, h: 657.5};
const CLOVER = {x: 570.4, y: 736.5, w: 100, h: 99};

// the wall as the camera first sees it: a plane at this distance is drawn at S_WALL
const WALL: Cam = {cx: 0, cy: -20, cz: 3500, roll: 0};
const S_WALL = F / WALL.cz;
const world = (sx: number, sy: number) => ({x: (sx - 960) / S_WALL + WALL.cx, y: (sy - 540) / S_WALL + WALL.cy});

type P = {id: string; src: string; sx: number; sy: number; k: number; rz: number};
// positions as seen in that first view (px on the 1920 x 1080 frame); the four companies are where the camera lands
const PS: P[] = [
  {id: 'skype', src: 'c_skype', sx: 300, sy: 600, k: 0.95, rz: -7},
  {id: 'spotify', src: 'c_spotify', sx: 1650, sy: 290, k: 0.95, rz: 6},
  {id: 'uber', src: 'c_uber', sx: 530, sy: 965, k: 0.9, rz: 5},
  {id: 'airbnb', src: 'c_airbnb', sx: 1470, sy: 950, k: 0.95, rz: -6},
  // in view
  {id: 'a1', src: 'p03', sx: 95, sy: 175, k: 0.95, rz: -9},
  {id: 'a2', src: 'p13', sx: 470, sy: 165, k: 0.8, rz: 5},
  {id: 'a3', src: 'p02', sx: 1330, sy: 125, k: 0.75, rz: -4},
  {id: 'a4', src: 'p04', sx: 1880, sy: 640, k: 1.0, rz: 9},
  {id: 'a5', src: 'p15', sx: 1850, sy: 1030, k: 0.95, rz: -5},
  {id: 'a6', src: 'p06', sx: 70, sy: 1010, k: 0.95, rz: 6},
  {id: 'a7', src: 'p01', sx: -70, sy: 590, k: 1.05, rz: 10},
  {id: 'a8', src: 'p12', sx: 960, sy: -150, k: 0.9, rz: 3},
  {id: 'a9', src: 'p19', sx: 980, sy: 1190, k: 0.85, rz: -3},
  {id: 'a10', src: 'p05', sx: 1990, sy: 60, k: 0.9, rz: 9},
  {id: 'a11', src: 'p07', sx: 1180, sy: 1060, k: 0.8, rz: 6},
  {id: 'a12', src: 'p10', sx: 760, sy: 1110, k: 0.8, rz: -7},
  // around the edges: what the camera passes over and what frames each company it lands on
  {id: 'b1', src: 'p08', sx: -420, sy: 260, k: 1.0, rz: -6},
  {id: 'b2', src: 'p09', sx: -430, sy: 880, k: 1.0, rz: 7},
  {id: 'b3', src: 'p11', sx: 2350, sy: 300, k: 1.0, rz: -8},
  {id: 'b4', src: 'p14', sx: 2340, sy: 860, k: 1.0, rz: 6},
  {id: 'b5', src: 'p17', sx: 330, sy: -330, k: 0.95, rz: 4},
  {id: 'b6', src: 'p18', sx: 1640, sy: -310, k: 0.95, rz: -5},
  {id: 'b7', src: 'p20', sx: 300, sy: 1400, k: 0.95, rz: -4},
  {id: 'b8', src: 'p16', sx: 1660, sy: 1420, k: 0.95, rz: 5},
  {id: 'b9', src: 'p09', sx: -330, sy: 1380, k: 0.9, rz: 8},
  {id: 'b10', src: 'p01', sx: 2260, sy: 1380, k: 0.9, rz: -7},
  {id: 'b11', src: 'p17', sx: 2240, sy: -260, k: 0.9, rz: 6},
  {id: 'b12', src: 'p13', sx: -300, sy: -260, k: 0.9, rz: -6},
  {id: 'b13', src: 'p20', sx: 1000, sy: 1500, k: 0.9, rz: 4},
  {id: 'b14', src: 'p11', sx: 980, sy: -460, k: 0.9, rz: -4},
];

// each polaroid's depth, tilt and fly-in, seeded
const OBJS = PS.map((p, i) => {
  const r = rng(1009 + i * 31);
  const w = world(p.sx, p.sy);
  const company = ['skype', 'spotify', 'uber', 'airbnb'].includes(p.id);
  const dx = w.x - WALL.cx;
  const dy = w.y - WALL.cy;
  const n = Math.hypot(dx, dy) || 1;
  return {
    ...p,
    x: w.x,
    y: w.y,
    z: company ? -30 - i * 4 : -60 - r() * 260,
    rx: company ? 2 : (r() - 0.5) * 18,
    ry: company ? -3 : (r() - 0.5) * 22,
    fly: {
      start: 18 + Math.floor(r() * 18),
      dx: (dx / n) * (2400 + r() * 900),
      dy: (dy / n) * (2400 + r() * 900) + (r() - 0.5) * 600,
      dz: 600 + r() * 900,
      drz: (r() - 0.5) * 80,
    },
  };
});
const byId = (id: string) => OBJS.find((o) => o.id === id)!;

// ------------------------------------------------------------------ the camera
const CARD = {x: 0, y: -350};
const CARD_W = 1120;
const CARD_H = 800;
const CARD_POSE: Cam = {cx: CARD.x, cy: CARD.y, cz: F, roll: 0};
const DRIFT_END: Cam = {cx: 50, cy: -50, cz: 3050, roll: 0.8};

const mixCam = (a: Cam, b: Cam, u: number, hop = 0): Cam => ({
  cx: lerp(a.cx, b.cx, u),
  cy: lerp(a.cy, b.cy, u),
  cz: Math.exp(lerp(Math.log(a.cz), Math.log(b.cz), u)) * (1 + hop * Math.sin(Math.PI * u)),
  roll: lerp(a.roll, b.roll, u),
});

// landing on a company: its polaroid about 640 px tall, a little left of the name below it, the camera rolled with it
const land = (id: string): Cam => {
  const o = byId(id);
  const s = 640 / (PH * o.k);
  return {cx: o.x, cy: o.y + 150 * o.k, cz: F / s, roll: o.rz * 0.8};
};
const STOPS = [
  {id: 'skype', a: WD.skype - 10, b: WD.skype, e: WD.spotify - 10},
  {id: 'spotify', a: WD.spotify - 10, b: WD.spotify, e: WD.uber - 10},
  {id: 'uber', a: WD.uber - 10, b: WD.uber, e: WD.airbnb - 10},
  {id: 'airbnb', a: WD.airbnb - 10, b: WD.airbnb, e: 241},
];

const PULL_A = 12;
const PULL_B = 52;   // v6.2, the user: the pull-back felt slow; done by frame 52, then a gentle push-in
export const camAt = (t: number): Cam => {
  if (t < PULL_A) return CARD_POSE;
  if (t < PULL_B) {
    // one smooth move straight back from the card to the wall: no hold, no push-in, no sideways swing
    const u = ramp(t, PULL_A, PULL_B, E.inOutSine);
    return {
      cx: lerp(CARD.x, WALL.cx, u),
      cy: lerp(CARD.y, WALL.cy, u),
      cz: Math.exp(lerp(Math.log(F), Math.log(WALL.cz), u)),
      roll: -2.4 * Math.sin(Math.PI * u),
    };
  }
  if (t < STOPS[0].a) return mixCam(WALL, DRIFT_END, ramp(t, PULL_B, STOPS[0].a, E.inOutSine));
  let prev = DRIFT_END;
  for (const s of STOPS) {
    const l0 = land(s.id);
    const l1 = {...l0, cz: l0.cz * 0.975};
    if (t < s.b) return mixCam(prev, l0, E.swoop(clamp01((t - s.a) / (s.b - s.a))), 0.22);
    if (t < s.e) return mixCam(l0, l1, ramp(t, s.b, s.e, E.inOutSine));
    prev = l1;
  }
  return prev;
};

// ------------------------------------------------------------------ pieces
const CAPTION: React.CSSProperties = {
  fontFamily: ID,
  fontWeight: 700,
  fontSize: 96,
  lineHeight: 1,
  letterSpacing: '-0.02em',
  color: '#FFFFFF',
  // a soft white glow (the user's call: no black shadow on white type)
  textShadow: '0 0 18px rgba(255,255,255,0.5), 0 0 44px rgba(255,255,255,0.26), 0 0 3px rgba(255,255,255,0.4)',
  whiteSpace: 'nowrap',
};
const CHUNKS: [string, number][][] = [[['he’s', WD.hes], ['been', WD.been], ['so', WD.so], ['early', WD.early]]];

const fadeIn = (t: number, at: number, n = 3) => clamp01((t - at + 1) / n);
// reel DfMw6OWiKAF: a word arrives 42% seen and 0.3 em to the right of its place, then 80% and 0.08 em, then in
// place, one step every 2.5 frames (the reel runs at about 12 fps); before its frame it is not there
const step = (t: number, at: number) => {
  const d = t - at;
  if (d < 0) return {o: 0, dx: 0.3};
  const q = Math.floor(d / 2.5);
  return q === 0 ? {o: 0.42, dx: 0.3} : q === 1 ? {o: 0.8, dx: 0.08} : {o: 1, dx: 0};
};

const Card: React.FC<{t: number; cam: Cam}> = ({t, cam}) => {
  const u = ramp(t, 3, 17, E.inOutCubic);
  const w = lerp(1920, CARD_W, u);
  const h = lerp(1080, CARD_H, u);
  let cur = -1;
  CHUNKS.forEach((c, i) => {
    if (t >= c[0][1]) cur = i;
  });
  return (
    <div
      style={{
        position: 'absolute',
        left: 960 - w / 2,
        top: 540 - h / 2,
        width: w,
        height: h,
        borderRadius: lerp(0, 46, u),
        overflow: 'hidden',
        backgroundColor: '#111',
        transform: place(cam, {x: CARD.x, y: CARD.y, z: 0}),
        boxShadow: `0 ${lerp(0, 34, u)}px ${lerp(0, 90, u)}px rgba(0,0,0,${lerp(0, 0.34, u)})`,
        zIndex: 5000,
      }}
    >
      <OffthreadVideo src={staticFile('mg16/cnbc.mp4')} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      {cur >= 0 && t < WD.to ? (
        <div style={{position: 'absolute', left: 0, right: 0, bottom: 84, textAlign: 'center', ...CAPTION}}>
          {CHUNKS[cur].map(([w_, at], i) => {
            const st = step(t, at);
            return (
              <span key={w_} style={{display: 'inline-block', opacity: st.o, transform: `translateX(${st.dx}em)`, marginLeft: i ? '0.24em' : 0}}>
                {w_}
              </span>
            );
          })}
        </div>
      ) : null}
    </div>
  );
};

const Polaroid: React.FC<{o: (typeof OBJS)[number]; t: number; cam: Cam}> = ({o, t, cam}) => {
  const f = o.fly;
  const left = 1 - ramp(t, f.start, f.start + 16, E.outExpo); // the share of its fly-in still to go
  if (t < f.start - 0.001) return null;
  const obj = {
    x: o.x + f.dx * left,
    y: o.y + f.dy * left,
    z: o.z + f.dz * left,
    rx: o.rx,
    ry: o.ry,
    rz: o.rz + f.drz * left,
    k: o.k,
  };
  return (
    <div
      style={{
        position: 'absolute',
        left: 960 - PW / 2,
        top: 540 - PH / 2,
        width: PW,
        height: PH,
        transform: place(cam, obj),
        boxShadow: '0 22px 48px rgba(0,0,0,0.26), 0 4px 10px rgba(0,0,0,0.18)',
        zIndex: 2000 + Math.round(o.z),
      }}
    >
      <Img
        src={staticFile(`mg16/${o.src}.jpg`)}
        style={{position: 'absolute', left: PHOTO.x, top: PHOTO.y, width: PHOTO.w, height: PHOTO.h, objectFit: 'cover'}}
      />
      <Img src={staticFile('mg16/polaroid_frame.png')} style={{position: 'absolute', left: 0, top: 0, width: PW, height: PH}} />
      <Img src={staticFile('mg16/clover.png')} style={{position: 'absolute', left: CLOVER.x, top: CLOVER.y, width: CLOVER.w, height: CLOVER.h}} />
    </div>
  );
};

// the company's name under its polaroid, in the polaroid's own plane, from the frame it is said until the camera
// has left for the next one (so a passed name never crowds the next landing)
const Label: React.FC<{id: string; at: number; until: number; t: number; cam: Cam}> = ({id, at, until, t, cam}) => {
  const o = byId(id);
  const a = fadeIn(t, at, 4) * (1 - ramp(t, until, until + 5));
  if (a <= 0) return null;
  return (
    <div
      style={{
        position: 'absolute',
        left: 960 - PW / 2,
        top: 540 - PH / 2,
        width: PW,
        height: PH,
        transform: place(cam, {x: o.x, y: o.y, z: o.z + 1, rx: o.rx, ry: o.ry, rz: o.rz, k: o.k}),
        zIndex: 9000,
      }}
    >
      <div
        style={{
          position: 'absolute',
          left: -400,
          right: -400,
          top: PH + 26 + 40 * (1 - E.outCubic(a)),
          textAlign: 'center',
          fontFamily: ID,
          fontWeight: 700,
          fontSize: 170,
          lineHeight: 1,
          letterSpacing: '-0.03em',
          color: INK,
          opacity: a,
        }}
      >
        {id}
      </div>
    </div>
  );
};

// "it almost feels like" over "insider trading", set in the wall in front of the polaroids; a mint marker wipes
// under each big word as it is said
const Words: React.FC<{t: number; cam: Cam}> = ({t, cam}) => {
  const first = t < WD.it;
  const small: [string, number][] = first ? [['to', WD.to], ['generational', WD.gen]] : [['it', WD.it], ['almost', WD.almost], ['feels', WD.feels], ['like', WD.like]];
  const big: [string, number][] = first ? [['companies', WD.comp]] : [['insider', WD.insider], ['trading', WD.trading]];
  const ys = world(960, 622).y;
  const yb = world(960, 768).y;
  // the words leave as the camera sets off for Skype
  const keep = 1 - ramp(t, STOPS[0].a + 1, STOPS[0].a + 6);
  if (keep <= 0) return null;
  const line = (y: number, z: number): React.CSSProperties => ({
    opacity: keep,
    position: 'absolute',
    left: 960 - 2400,
    top: 540 - 200,
    width: 4800,
    height: 400,
    display: 'flex',
    justifyContent: 'center',
    alignItems: 'center',
    transform: place(cam, {x: 0, y, z}),
    zIndex: 8000,
    fontFamily: ID,
    whiteSpace: 'nowrap',
    color: INK,
  });
  return (
    <>
      <div style={{...line(ys, 210), fontWeight: 600, fontSize: 200, letterSpacing: '-0.02em'}}>
        {small.map(([w_, at], i) => {
          const st = step(t, at);
          return (
            <span key={w_} style={{opacity: st.o, marginLeft: i ? '0.26em' : 0, transform: `translateX(${st.dx}em)`, display: 'inline-block'}}>
              {w_}
            </span>
          );
        })}
      </div>
      <div style={{...line(yb, 220), fontWeight: 700, fontSize: 340, letterSpacing: '-0.035em'}}>
        {big.map(([w_, at], i) => {
          const st = step(t, at);
          const m = ramp(t, at, at + 6, E.outCubic);
          return (
            <span key={w_} style={{position: 'relative', display: 'inline-block', marginLeft: i ? '0.22em' : 0}}>
              {first ? null : (
                <span
                  style={{
                    position: 'absolute',
                    left: '-0.06em',
                    right: '-0.06em',
                    top: '0.2em',
                    bottom: '0.06em',
                    backgroundColor: MINT,
                    transformOrigin: '0 50%',
                    transform: `scaleX(${m})`,
                  }}
                />
              )}
              <span style={{position: 'relative', opacity: st.o, display: 'inline-block', transform: `translateX(${st.dx}em)`}}>{w_}</span>
            </span>
          );
        })}
      </div>
    </>
  );
};

export const MG1: React.FC<{t?: number}> = ({t: tProp}) => {
  const frame = useCurrentFrame();
  const t = tProp ?? frame;
  const cam = camAt(t);
  const [gx, gy] = grainOffset(t);
  return (
    <AbsoluteFill style={{backgroundColor: '#F1F0EB'}}>
      <Img src={staticFile('mg16/paper.jpg')} style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080}} />
      <div style={{position: 'absolute', inset: 0, perspective: F, perspectiveOrigin: '960px 540px', overflow: 'hidden'}}>
        {OBJS.map((o) => (
          <Polaroid key={o.id} o={o} t={t} cam={cam} />
        ))}
        <Card t={t} cam={cam} />
        {t >= WD.to - 1 ? <Words t={t} cam={cam} /> : null}
        {STOPS.map((s, i) => (
          <Label key={s.id} id={s.id} at={s.b} until={i + 1 < STOPS.length ? STOPS[i + 1].a + 1 : 999} t={t} cam={cam} />
        ))}
      </div>
      {/* the page's texture: film grain (a new pattern every frame) and a soft vignette */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundImage: `url(${staticFile('mg16/grain.png')})`,
          backgroundPosition: `${-gx}px ${-gy}px`,
          mixBlendMode: 'overlay',
          opacity: 0.3,
        }}
      />
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(120% 95% at 50% 48%, rgba(0,0,0,0) 52%, rgba(0,0,0,0.2) 100%)'}} />
    </AbsoluteFill>
  );
};
