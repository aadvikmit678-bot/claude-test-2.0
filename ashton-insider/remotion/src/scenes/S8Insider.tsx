// 599-672 "it almost feels like insider trading": the trading floor in mint, a ticker of his companies running across
// it, the two words slammed in big. Then the floor shrinks back into a card in the middle of the polaroid wall (the
// reel's whip back into its wall of prints) while the words hang on, and fly off upwards as the camera dives.
import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {E, mix, ramp, Up} from '../components/fx';
import {INTER_BASE} from '../components/Words';
import {CARD, cameraAt, OBJECTS, project} from '../lib/scene.js';
import {COND, MINT, on, S, T, WHITE, XB} from '../theme';

// where the wall's centre card sits on screen when the camera has pulled back (the brief's frame 127.5)
const HOLD_END = 127.5;
const OFFSET = 533.4; // film frame of the brief's frame 0
const Q = (() => {
  const cam = cameraAt(HOLD_END);
  const [x0, y0, w, h] = CARD.rect;
  const p = [[x0, y0], [x0 + w, y0], [x0 + w, y0 + h], [x0, y0 + h]].map((c) => project(cam, OBJECTS[0], c));
  const d = (a: number[], b: number[]) => Math.hypot(a[0] - b[0], a[1] - b[1]);
  return {
    cx: (p[0][0] + p[1][0] + p[2][0] + p[3][0]) / 4,
    cy: (p[0][1] + p[1][1] + p[2][1] + p[3][1]) / 4,
    w: (d(p[0], p[1]) + d(p[3], p[2])) / 2,
    h: (d(p[0], p[3]) + d(p[1], p[2])) / 2,
  };
})();
const SHRINK = [647, Math.round(HOLD_END + OFFSET)] as const; // ends as the camera starts its first swoop (661)
const PUSH_END = 1.1;

const TICKER = ['SKYPE', 'SPOTIFY', 'UBER', 'AIRBNB', 'ANTHROPIC'];

export const Insider: React.FC = () => {
  const g = useCurrentFrame() + S.insider;

  // the floor: arrives pulled back (the card in front recedes faster), drifts in, then shrinks into the wall
  const push =
    g < S.insider + 16
      ? mix(1.5, 1.06, ramp(g, S.insider, S.insider + 16, E.outCubic))
      : mix(1.06, PUSH_END, ramp(g, S.insider + 16, SHRINK[0]));
  const u = ramp(g, SHRINK[0], SHRINK[1], E.inOutCubic);
  const kEnd = Q.w / (1080 * PUSH_END);
  const k = Math.pow(kEnd, u);
  const cx = mix(540, Q.cx, u);
  const cy = mix(960, Q.cy, u);
  const cw = Math.min(1080, 1080 * push * k);
  const ch = 1920 * Math.pow(Q.h / 1920, u);
  const r = ((46 * cw) / 928.71) * ramp(u, 0, 0.3);
  const clip = `inset(${Math.max(0, cy - ch / 2)}px ${Math.max(0, 1080 - cx - cw / 2)}px ${Math.max(0, 1920 - cy - ch / 2)}px ${Math.max(0, cx - cw / 2)}px round ${r}px)`;

  // the words: hang on through the shrink, then leave upwards with the camera's dive
  const leave = ramp(g, SHRINK[1], SHRINK[1] + 11, E.inCubic);
  const slam = (at: number) => mix(1.25, 1, ramp(g, at, at + 5, E.outCubic));
  const vis = (at: number): React.CSSProperties => ({visibility: g >= at ? 'visible' : 'hidden'});
  const big = (text: string, at: number, baseline: number) => (
    <div
      style={{
        position: 'absolute',
        left: 72,
        top: baseline - 0.924 * 290,
        fontFamily: COND,
        fontSize: 290,
        lineHeight: 1,
        letterSpacing: '0.01em',
        color: MINT,
        textShadow: '0 0 44px rgba(201,249,184,0.5), 0 0 14px rgba(201,249,184,0.35), 0 10px 30px rgba(0,0,0,0.55)',
        transform: `skewX(-8deg) scale(${slam(at)})`,
        transformOrigin: '0% 100%',
        ...vis(at),
      }}
    >
      {text}
    </div>
  );

  return (
    <AbsoluteFill>
      {g < SHRINK[1] ? (
        <AbsoluteFill style={{clipPath: clip, opacity: ramp(g, S.insider, S.insider + 4)}}>
          <AbsoluteFill style={{transform: `translate(${cx - 540}px, ${cy - 960}px) scale(${k})`, transformOrigin: '540px 960px'}}>
            {/* the photo and its shade (gone by the end, so it lands exactly as the wall's card) */}
            <AbsoluteFill style={{transform: `scale(${push})`}}>
              <Img src={staticFile('img/nyse_mint.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
              <AbsoluteFill
                style={{background: 'linear-gradient(180deg, rgba(8,8,8,0.74) 0%, rgba(8,8,8,0.4) 40%, rgba(8,8,8,0) 62%)', opacity: 1 - u}}
              />
            </AbsoluteFill>
            {/* the ticker */}
            <div
              style={{
                position: 'absolute',
                left: -210,
                top: 1460 - 48,
                width: 1500,
                height: 96,
                transform: 'rotate(-5deg)',
                backgroundColor: 'rgba(8,8,8,0.92)',
                borderTop: '2px solid rgba(201,249,184,0.5)',
                borderBottom: '2px solid rgba(201,249,184,0.5)',
                overflow: 'hidden',
                opacity: 1 - ramp(u, 0, 0.6),
              }}
            >
              <div
                style={{
                  position: 'absolute',
                  left: 0,
                  top: 0,
                  height: 92,
                  display: 'flex',
                  alignItems: 'center',
                  whiteSpace: 'pre',
                  transform: `translateX(${-(g - S.insider) * 9}px)`,
                  fontFamily: XB,
                  fontWeight: 800,
                  fontSize: 46,
                  letterSpacing: '0.02em',
                  color: MINT,
                }}
              >
                {Array.from({length: 4}).flatMap((_, rep) =>
                  TICKER.map((name) => (
                    <span key={`${rep}${name}`} style={{display: 'inline-flex', alignItems: 'center', gap: 16, marginRight: 40}}>
                      {name}
                      <Up size={30} color={MINT} />
                    </span>
                  )),
                )}
              </div>
            </div>
          </AbsoluteFill>
        </AbsoluteFill>
      ) : null}

      <AbsoluteFill style={{transform: `translateY(${-760 * leave}px)`, opacity: 1 - ramp(g, SHRINK[1] + 3, SHRINK[1] + 11)}}>
        <div
          style={{
            position: 'absolute',
            left: 80,
            top: 330 - INTER_BASE * 64,
            fontFamily: XB,
            fontWeight: 800,
            fontSize: 64,
            lineHeight: 1,
            letterSpacing: '-0.03em',
            color: WHITE,
            textShadow: '0 0 22px rgba(0,0,0,0.5)',
            whiteSpace: 'pre',
          }}
        >
          <span style={vis(on(T.it))}>it</span>
          <span style={vis(on(T.almost))}> almost</span>
          <span style={vis(on(T.feels))}> feels</span>
          <span style={vis(on(T.like))}> like</span>
        </div>
        {big('INSIDER', on(T.insider), 601)}
        {big('TRADING', on(T.trading), 868)}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
