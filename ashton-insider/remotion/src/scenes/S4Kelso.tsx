// 303-358 "you might know him as michael kelso": the reel's CRT (8.1-10.3 s, "YOU HAVE TO TRUST IN SOMETHING"):
// a glowing screen playing That '70s Show, the words bent over it on arcs. Arrives growing out of the dive.
import React, {useId} from 'react';
import {AbsoluteFill, OffthreadVideo, staticFile, useCurrentFrame} from 'remotion';
import {E, mix, ramp} from '../components/fx';
import {COND, INK, MINT, on, S, T, WHITE, XB} from '../theme';

const SW = 900;
const SH = 690;
const SX = 90;
const SY = 845; // the screen's top-left

// an arc through (540, yb) bulging upwards, radius R: text set on it bends down at both ends, like the reel's fisheye
const arc = (yb: number, R: number) => {
  const th = 0.75;
  const x0 = 540 - R * Math.sin(th);
  const x1 = 540 + R * Math.sin(th);
  const y = yb + R - R * Math.cos(th);
  return `M ${x0.toFixed(1)} ${y.toFixed(1)} A ${R} ${R} 0 0 1 ${x1.toFixed(1)} ${y.toFixed(1)}`;
};

export const Kelso: React.FC = () => {
  const g = useCurrentFrame() + S.kelso;
  const id = useId().replace(/[^a-zA-Z0-9_-]/g, '');
  const grow = mix(0.82, 1, ramp(g, S.kelso, S.kelso + 11, E.outCubic)); // carries on the dive's forward motion
  const push = mix(1, 1.03, ramp(g, S.kelso + 11, S.show, E.inOutSine));
  const flicker = 0.88 + 0.12 * Math.sin(g * 1.7) * Math.sin(g * 0.61);
  const vis = (at: number) => (g >= at ? 'visible' : 'hidden');

  const lead = [
    ['you', on(T.you)],
    ['might', on(T.might)],
    ['know', on(T.know)],
    ['him', on(T.him)],
    ['as', on(T.as)],
  ] as const;

  return (
    <AbsoluteFill style={{backgroundColor: INK, overflow: 'hidden'}}>
      <AbsoluteFill
        style={{
          transform: `scale(${grow * push})`,
          transformOrigin: '540px 1050px',
          background: 'radial-gradient(70% 45% at 50% 62%, #12301A 0%, #0A160D 45%, #080808 80%)',
        }}
      >
        {/* the screen */}
        <div
          style={{
            position: 'absolute',
            left: SX,
            top: SY,
            width: SW,
            height: SH,
            borderRadius: 70,
            overflow: 'hidden',
            boxShadow: `0 0 0 16px #0D0D0D, 0 0 0 18px #1F2A21, 0 0 ${120 * flicker}px rgba(201,249,184,${0.28 * flicker})`,
          }}
        >
          <OffthreadVideo
            src={staticFile('clips/s4_kelso.mp4')}
            muted
            style={{width: '100%', height: '100%', objectFit: 'cover', filter: 'saturate(0.9) contrast(1.08) brightness(1.04)'}}
          />
          <AbsoluteFill style={{background: 'repeating-linear-gradient(0deg, rgba(0,0,0,0.22) 0px, rgba(0,0,0,0.22) 2px, rgba(0,0,0,0) 2px, rgba(0,0,0,0) 5px)'}} />
          <AbsoluteFill style={{background: 'radial-gradient(85% 85% at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.6) 100%)'}} />
          <AbsoluteFill style={{background: 'linear-gradient(150deg, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0) 35%)', mixBlendMode: 'screen'}} />
          <AbsoluteFill style={{backgroundColor: MINT, opacity: 0.07, mixBlendMode: 'screen'}} />
        </div>

        {/* the words, bent */}
        <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
          <defs>
            <path id={`a1${id}`} d={arc(300, 1400)} />
            <path id={`a2${id}`} d={arc(505, 1250)} />
            <path id={`a3${id}`} d={arc(780, 1100)} />
            <linearGradient id={`g${id}`} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stopColor="#F2FFEC" />
              <stop offset="0.55" stopColor={MINT} />
              <stop offset="1" stopColor="#8EDB7C" />
            </linearGradient>
            <filter id={`f${id}`} x="-20%" y="-40%" width="140%" height="180%">
              <feGaussianBlur in="SourceGraphic" stdDeviation={16} result="b" />
              <feComponentTransfer in="b" result="bb">
                <feFuncA type="linear" slope={0.75 * flicker} />
              </feComponentTransfer>
              <feMerge>
                <feMergeNode in="bb" />
                <feMergeNode in="SourceGraphic" />
              </feMerge>
            </filter>
          </defs>
          <text fontFamily={XB} fontWeight={800} fontSize={54} letterSpacing={-1.6} fill={WHITE} style={{filter: 'drop-shadow(0 0 10px rgba(0,0,0,0.6))'}}>
            <textPath href={`#a1${id}`} startOffset="50%" textAnchor="middle">
              {lead.map(([w, at], i) => (
                <tspan key={w} visibility={vis(at)}>
                  {(i ? ' ' : '') + w}
                </tspan>
              ))}
            </textPath>
          </text>
          <g filter={`url(#f${id})`}>
            <text fontFamily={COND} fontSize={190} letterSpacing={2} fill={`url(#g${id})`} visibility={vis(on(T.michael))}>
              <textPath href={`#a2${id}`} startOffset="50%" textAnchor="middle">
                MICHAEL
              </textPath>
            </text>
            <text fontFamily={COND} fontSize={280} letterSpacing={3} fill={`url(#g${id})`} visibility={vis(on(T.kelso))}>
              <textPath href={`#a3${id}`} startOffset="50%" textAnchor="middle">
                KELSO
              </textPath>
            </text>
          </g>
        </svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
