// MG2, film frames 1168-1259 (local frame t = film - 1168): "and backed the ideas everyone else called stupid".
// The six companies' logos fly in on curved paths (one every two or three frames), settle into a ring around the
// words and keep orbiting; on "stupid" the ring bursts outward and comes back wider around the word. Upright Inter
// Display only, ink on the textured page. Real motion blur comes from the render (scripts/render16.mjs).
import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {E, ID, INK, MINT, clamp01, grainOffset, lerp, ramp} from './common16';

export const MG2_START = 1168;
export const MG2_FRAMES = 92;
// the voice's word frames (film), from the 16:9 edit's force-aligned list (scenes_next.py W2)
const WD = {and: 0, backed: 1172 - 1168, the: 1177 - 1168, ideas: 1180 - 1168, everyone: 1197 - 1168, else: 1211 - 1168, called: 1217 - 1168, stupid: 1228 - 1168};

const LOGOS = [
  {src: 'n_uber.png', fit: 0.7},
  {src: 'n_airbnb.png', fit: 0.5},
  {src: 'n_spotify.png', fit: 0.58},
  {src: 'n_skype.png', fit: 0.58},
  {src: 'c_icon.png', fit: 0.5},
  {src: 'n_openai.png', fit: 0.56},
];
const TILE = 236;
const RX = 790;
const RY = 365;
const SPIN = 0.85; // degrees of orbit per frame

const fadeIn = (t: number, at: number, n = 3) => clamp01((t - at + 1) / n);

// where logo i sits on the ring at frame t (before the burst), its tilt, and its fly-in
const ringAngle = (i: number, t: number) => -90 + 30 + i * 60 + SPIN * t;
const logoAt = (i: number, t: number) => {
  const start = 2 + i * 2.5;
  const u = ramp(t, start, start + 13, E.outExpo);
  const ang = (ringAngle(i, t) * Math.PI) / 180;
  // the burst on "stupid": out past the edges, then back to a wider ring
  const out = ramp(t, WD.stupid - 1, WD.stupid + 6, E.outCubic);
  const back = ramp(t, WD.stupid + 6, WD.stupid + 20, E.inOutSine);
  const grow = 1 + 0.3 * out - 0.2 * back; // out to the frame's edges, never past them, then a little wider than before
  const rx = RX * grow;
  const ry = RY * grow;
  const ex = 960 + Math.cos(ang) * rx;
  const ey = 540 + Math.sin(ang) * ry;
  // the fly-in: from far outside along its ray, bowed sideways (a quadratic curve), spinning down to its tilt
  const sx = 960 + Math.cos(ang) * 2300;
  const sy = 540 + Math.sin(ang) * 1500;
  const side = i % 2 ? 1 : -1;
  const mx = (sx + ex) / 2 - Math.sin(ang) * 520 * side;
  const my = (sy + ey) / 2 + Math.cos(ang) * 520 * side;
  const a = 1 - u;
  const x = a * a * sx + 2 * a * u * mx + u * u * ex;
  const y = a * a * sy + 2 * a * u * my + u * u * ey;
  const tilt = (i % 3 === 0 ? -6 : i % 3 === 1 ? 5 : -3) + side * 140 * (1 - u) + 28 * out * side - 28 * back * side;
  const k = lerp(0.45, 1, u) * (1 + 0.16 * out - 0.08 * back);
  return {x, y, tilt, k, visible: t >= start - 0.001};
};

const Line: React.FC<{words: [string, number][]; t: number; size: number; out?: number}> = ({words, t, size, out = 1}) => (
  <div
    style={{
      position: 'absolute',
      left: 0,
      right: 0,
      top: 540 - size * 0.62,
      textAlign: 'center',
      fontFamily: ID,
      fontWeight: 700,
      fontSize: size,
      lineHeight: 1.2,
      letterSpacing: '-0.03em',
      color: INK,
      whiteSpace: 'nowrap',
      opacity: out,
      zIndex: 50,
    }}
  >
    {words.map(([w, at], i) => {
      const a = fadeIn(t, at, 3);
      return (
        <span key={w} style={{display: 'inline-block', marginLeft: i ? '0.24em' : 0, opacity: a, transform: `translateY(${22 * (1 - a)}px)`}}>
          {w}
        </span>
      );
    })}
  </div>
);

export const MG2: React.FC = () => {
  const t = useCurrentFrame();
  const [gx, gy] = grainOffset(t + 400);
  // each line is replaced on its first word's frame: a cut, no cross-fade (so two lines never show at once)
  const s = fadeIn(t, WD.stupid, 2);
  const slam = 1 + 0.07 * (1 - ramp(t, WD.stupid, WD.stupid + 5, E.outCubic));
  return (
    <AbsoluteFill style={{backgroundColor: '#F1F0EB'}}>
      <Img src={staticFile('mg16/paper.jpg')} style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080}} />
      {LOGOS.map((l, i) => {
        const p = logoAt(i, t);
        if (!p.visible) return null;
        return (
          <div
            key={l.src}
            style={{
              position: 'absolute',
              left: p.x - TILE / 2,
              top: p.y - TILE / 2,
              width: TILE,
              height: TILE,
              borderRadius: 56,
              backgroundColor: '#FFFFFF',
              boxShadow: '0 22px 46px rgba(0,0,0,0.22), 0 4px 10px rgba(0,0,0,0.14)',
              transform: `rotate(${p.tilt}deg) scale(${p.k})`,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              zIndex: 20 + i,
            }}
          >
            <Img src={staticFile(`mg16/${l.src}`)} style={{width: TILE * l.fit, height: TILE * l.fit, objectFit: 'contain'}} />
          </div>
        );
      })}
      {t < WD.everyone ? (
        <Line words={[['backed', WD.backed], ['the', WD.the], ['ideas', WD.ideas]]} t={t} size={112} />
      ) : null}
      {t >= WD.everyone && t < WD.stupid ? (
        <Line words={[['everyone', WD.everyone], ['else', WD.else], ['called', WD.called]]} t={t} size={112} />
      ) : null}
      {t >= WD.stupid - 0.001 ? (
        <div style={{position: 'absolute', left: 0, right: 0, top: 540 - 190, textAlign: 'center', zIndex: 60}}>
          <span style={{position: 'relative', display: 'inline-block', transform: `scale(${slam})`}}>
            {t < WD.stupid + 2 ? (
              <span style={{position: 'absolute', left: '-0.08em', right: '-0.08em', top: '0.12em', bottom: '0.02em', backgroundColor: MINT}} />
            ) : null}
            <span style={{position: 'relative', fontFamily: ID, fontWeight: 700, fontSize: 320, lineHeight: 1.1, letterSpacing: '-0.04em', color: INK, opacity: s}}>
              stupid
            </span>
          </span>
        </div>
      ) : null}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundImage: `url(${staticFile('mg16/grain.png')})`,
          backgroundPosition: `${-gx}px ${-gy}px`,
          mixBlendMode: 'overlay',
          opacity: 0.2,
          zIndex: 90,
        }}
      />
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(120% 95% at 50% 48%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.16) 100%)', zIndex: 91}} />
    </AbsoluteFill>
  );
};
