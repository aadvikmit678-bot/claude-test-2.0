// 358-432 "the dim-witted guy from that '70s show": the reel's cinemascope strip on a coloured page with numbered
// labels under it (10.5-13.5 s, "#001 GUT."), in mint and black; the clip changes with each label.
import React from 'react';
import {AbsoluteFill, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {E, mix, ramp} from '../components/fx';
import {INTER_BASE} from '../components/Words';
import {INK, MINT, on, S, T, XB} from '../theme';

const X = 30;
const Y = 763;
const W = 1020;
const H = 434;
const B = on(T.guy); // second clip
const C = on(T.that); // third clip

export const Show: React.FC = () => {
  const g = useCurrentFrame() + S.show;
  const push = mix(1, 1.025, ramp(g, S.show, S.real, E.inOutSine));
  const label: React.CSSProperties = {
    position: 'absolute',
    top: Y + H + 52 - INTER_BASE * 34,
    fontFamily: XB,
    fontWeight: 800,
    fontSize: 34,
    lineHeight: 1,
    letterSpacing: '0.01em',
    color: INK,
    whiteSpace: 'pre',
  };
  const vis = (at: number): React.CSSProperties => ({visibility: g >= at ? 'visible' : 'hidden'});
  const n = g < B ? '#001' : g < C ? '#002' : '#003';

  return (
    <AbsoluteFill style={{backgroundColor: MINT}}>
      <div style={{position: 'absolute', left: X, top: Y, width: W, height: H, overflow: 'hidden', backgroundColor: INK}}>
        <AbsoluteFill style={{transform: `scale(${push})`}}>
          <Sequence durationInFrames={B - S.show}>
            <OffthreadVideo src={staticFile('clips/s5_a.mp4')} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
          </Sequence>
          <Sequence from={B - S.show} durationInFrames={C - B}>
            <OffthreadVideo src={staticFile('clips/s5_b.mp4')} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
          </Sequence>
          <Sequence from={C - S.show}>
            <OffthreadVideo src={staticFile('clips/s5_c.mp4')} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
          </Sequence>
        </AbsoluteFill>
      </div>
      <div style={{...label, left: X}}>{n}</div>
      <div style={{...label, right: 1080 - (X + W)}}>
        {g < B ? (
          <span style={vis(on(T.dim))}>DIM-WITTED.</span>
        ) : g < C ? (
          <span>GUY.</span>
        ) : (
          <>
            <span>THAT</span>
            <span style={vis(on(T.seventy))}> ’70S</span>
            <span style={vis(on(T.show))}> SHOW.</span>
          </>
        )}
      </div>
    </AbsoluteFill>
  );
};
