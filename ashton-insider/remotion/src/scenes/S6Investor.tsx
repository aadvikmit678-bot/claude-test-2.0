// 432-460 "but in real life" and 460-533 "he's one of the smartest investors in tech": the reel's full-screen
// shots with a small lead line over a big filled word ("even when it / leads"), then its stacked condensed italic
// caps ("OFF THE / WELL WORN / PATH"). Both photos push in slowly.
import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {E, mix, ramp} from '../components/fx';
import {INTER_BASE} from '../components/Words';
import {CAPTION_SHADOW, COND, on, S, T, TEX, WHITE, XB} from '../theme';

export const RealLife: React.FC = () => {
  const g = useCurrentFrame() + S.real;
  const push = mix(1, 1.06, ramp(g, S.real, S.tech, E.inOutSine));
  const vis = (at: number): React.CSSProperties => ({visibility: g >= at ? 'visible' : 'hidden'});
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <Img
        src={staticFile('img/stage_closeup.jpg')}
        style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${push})`, transformOrigin: '50% 40%'}}
      />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(8,8,8,0) 50%, rgba(8,8,8,0.55) 100%)'}} />
      <div
        style={{
          position: 'absolute',
          left: 0,
          width: 1080,
          top: 1330 - INTER_BASE * 60,
          textAlign: 'center',
          fontFamily: XB,
          fontWeight: 800,
          fontSize: 60,
          lineHeight: 1,
          letterSpacing: '-0.03em',
          color: WHITE,
          textShadow: CAPTION_SHADOW,
          whiteSpace: 'pre',
        }}
      >
        <span style={vis(on(T.but))}>but</span>
        <span style={vis(on(T.in1))}> in</span>
      </div>
      <div
        style={{
          position: 'absolute',
          left: 0,
          width: 1080,
          top: 1500 - 0.914 * 190,
          textAlign: 'center',
          whiteSpace: 'pre',
          filter: 'drop-shadow(0 8px 26px rgba(0,0,0,0.5))',
        }}
      >
        <span style={{...TEX, ...vis(on(T.real)), fontFamily: XB, fontWeight: 800, fontSize: 190, lineHeight: 1.1, letterSpacing: '-0.05em'}}>
          real
        </span>
        <span style={{...TEX, ...vis(on(T.life)), fontFamily: XB, fontWeight: 800, fontSize: 190, lineHeight: 1.1, letterSpacing: '-0.05em'}}>
          {' life'}
        </span>
      </div>
    </AbsoluteFill>
  );
};

// Anton, leaned 8 degrees like the reel's condensed italic; each line's cap height is 0.859 of its size
const LINES = [
  {words: [['HE’S', 'hes1'], ['ONE', 'one'], ['OF', 'of'], ['THE', 'the2']], size: 84, fill: 'white'},
  {words: [['SMARTEST', 'smartest']], size: 240, fill: 'tex'},
  {words: [['INVESTORS', 'investors']], size: 232, fill: 'tex'},
  {words: [['IN', 'in2'], ['TECH', 'tech']], size: 150, fill: 'white'},
] as const;
const GAP = 18;

export const Tech: React.FC = () => {
  const g = useCurrentFrame() + S.tech;
  const push = mix(1.06, 1.11, ramp(g, S.tech, S.early, E.inOutSine));
  let base = 150; // the first line's cap top
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <Img
        src={staticFile('img/stage_tc50.jpg')}
        style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${push})`, transformOrigin: '50% 0%'}}
      />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(8,8,8,0.62) 0%, rgba(8,8,8,0.35) 38%, rgba(8,8,8,0) 58%)'}} />
      {LINES.map((ln, i) => {
        const cap = 0.859 * ln.size;
        const baseline = base + cap;
        base = baseline + GAP;
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: 80,
              // Anton: ascent 1.176 em, descent 0.329 em; with line-height 1 the baseline sits 0.924 em below the top
              top: baseline - 0.924 * ln.size,
              fontFamily: COND,
              fontSize: ln.size,
              lineHeight: 1,
              letterSpacing: '0.005em',
              whiteSpace: 'pre',
              transform: 'skewX(-8deg)',
              transformOrigin: '0% 100%',
              filter: 'drop-shadow(0 8px 24px rgba(0,0,0,0.45))',
            }}
          >
            {ln.words.map(([w, k], j) => (
              <span
                key={w}
                style={{
                  ...(ln.fill === 'tex' ? TEX : {color: WHITE}),
                  visibility: g >= on(T[k]) ? 'visible' : 'hidden',
                }}
              >
                {(j ? ' ' : '') + w}
              </span>
            ))}
          </div>
        );
      })}
    </AbsoluteFill>
  );
};
