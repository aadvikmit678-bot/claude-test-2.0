// 533-611 "he's been so early to generational companies": the talking-head card again (the format of this line in the
// first build), Ashton on CNBC. It pushes in, then whips away -- shrinking, tilting, rising -- as the trading floor
// opens up behind it (the reel's whip back from its card, 0.6-0.8 s).
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Card} from '../components/Card';
import {E, mix, ramp} from '../components/fx';
import {on, S, T} from '../theme';

const CHUNKS = [
  [{text: 'he’s', at: on(T.hes2)}, {text: 'been', at: on(T.been)}, {text: 'so', at: on(T.so)}],
  [{text: 'early', at: on(T.early)}, {text: 'to', at: on(T.to)}],
  [{text: 'generational', at: on(T.generational)}],
  [{text: 'companies', at: on(T.companies)}],
];
const WHIP = [596, 611] as const;

export const Early: React.FC = () => {
  const g = useCurrentFrame() + S.early;
  const push = mix(1, 1.025, ramp(g, S.early, WHIP[0], E.inOutSine));
  const w = ramp(g, WHIP[0], WHIP[1], E.inCubic);
  const scale = push * Math.pow(0.12, w);
  return (
    <AbsoluteFill style={{perspective: 1800, perspectiveOrigin: '540px 960px'}}>
      <Card
        src="clips/card.mp4"
        chunks={CHUNKS}
        frame={g}
        style={{
          transform: `translateY(${-430 * w}px) rotateX(${12 * w}deg) rotateZ(${-4 * w}deg) scale(${scale})`,
          opacity: 1 - ramp(g, WHIP[1] - 3, WHIP[1]),
        }}
      />
    </AbsoluteFill>
  );
};
