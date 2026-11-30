// 237-303 "his name is ashton kutcher": the reel's shuffling stack of black-and-white prints (4.6-5.6 s) on black,
// a new print slapped on top every 4 frames, then the camera dives into the last one (his face) with a zoom blur.
import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {E, mix, ramp} from '../components/fx';
import {INTER_BASE} from '../components/Words';
import {INK, MINT, on, S, T, TEX, XB} from '../theme';

const PRINTS = ['beanie', 'floral', 'saopaulo', 'whitecap', 'usaf', 'dog', 'sunglasses', 'shankbone', 'eu'];
// where each lands: offset from the stack's centre (px) and rotation (deg)
const POSE: [number, number, number][] = [
  [-34, 14, -7], [28, -22, 5], [-12, 26, -3], [38, -8, 8], [-42, 18, -9], [16, -28, 3], [-22, 6, -5], [30, -16, 6], [0, 0, -2],
];
const PW = 600;
const PH = 741.8; // the prints are 804 x 994 (4:5 plus a white border)
const CX = 540;
const CY = 990;
const FIRST = 238;
const EVERY = 4;
const DIVE = [289, 303] as const; // into the last print's face
const FACE = [540, 886]; // the last print's face, where the dive aims

export const Name: React.FC = () => {
  const g = useCurrentFrame() + S.name;
  const zoom = Math.pow(3.4, ramp(g, DIVE[0], DIVE[1], E.inCubic));
  const small: React.CSSProperties = {fontFamily: XB, fontWeight: 800, fontSize: 60, letterSpacing: '-0.03em', lineHeight: 1, color: MINT};
  const big: React.CSSProperties = {
    ...TEX,
    fontFamily: XB,
    fontWeight: 800,
    fontSize: 205,
    letterSpacing: '-0.05em',
    lineHeight: 1.1,
    paddingBottom: 12,
  };
  const word = (text: string, at: number, style: React.CSSProperties) => (
    <span style={{visibility: g >= at ? 'visible' : 'hidden', ...style}}>{text}</span>
  );

  return (
    <AbsoluteFill style={{backgroundColor: INK, overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `scale(${zoom})`, transformOrigin: `${FACE[0]}px ${FACE[1]}px`}}>
        {PRINTS.map((name, i) => {
          const t0 = FIRST + EVERY * i;
          if (g < t0) return null;
          const k = ramp(g, t0, t0 + 4, E.outCubic);
          const side = i % 2 ? 1 : -1;
          const [dx, dy, r] = POSE[i];
          const x = mix(dx + side * 300, dx, k);
          const y = mix(dy + 420, dy, k);
          const rot = mix(r + side * 12, r, k);
          return (
            <Img
              key={name}
              src={staticFile(`img/print_${name}.jpg`)}
              style={{
                position: 'absolute',
                left: CX - PW / 2,
                top: CY - PH / 2,
                width: PW,
                height: PH,
                transform: `translate(${x}px, ${y}px) rotate(${rot}deg)`,
                boxShadow: '0 26px 60px rgba(0,0,0,0.65)',
              }}
            />
          );
        })}
        <div style={{position: 'absolute', left: 90, top: 330 - INTER_BASE * 60, whiteSpace: 'pre'}}>
          {word('his', on(T.his), small)}
          {word(' name', on(T.name), small)}
          {word(' is', on(T.is), small)}
        </div>
        <div style={{position: 'absolute', left: 80, top: 560 - INTER_BASE * 205 - 0.05 * 205, filter: 'drop-shadow(0 10px 30px rgba(0,0,0,0.6))'}}>
          {word('ashton', on(T.ashton), big)}
        </div>
        <div style={{position: 'absolute', right: 80, top: 1650 - INTER_BASE * 205 - 0.05 * 205, filter: 'drop-shadow(0 10px 30px rgba(0,0,0,0.6))'}}>
          {word('kutcher', on(T.kutcher), big)}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
