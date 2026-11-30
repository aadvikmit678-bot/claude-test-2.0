// 0-48 "this hollywood actor just turned": the reel's opening card (rounded talking-head card, white captions),
// young Ashton walking at the camera (A Lot Like Love). A 2.5 % push, then the card whips up out of frame.
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Card} from '../components/Card';
import {E, mix, ramp} from '../components/fx';
import {INK, on, S, T} from '../theme';

const CHUNKS = [
  [{text: 'this', at: on(T.this)}, {text: 'hollywood', at: on(T.hollywood)}],
  [{text: 'actor', at: on(T.actor)}],
  [{text: 'just', at: on(T.just)}, {text: 'turned', at: on(T.turned)}],
];

export const Hollywood: React.FC = () => {
  const g = useCurrentFrame() + S.hollywood;
  const push = mix(1, 1.025, ramp(g, 0, 44, E.inOutSine));
  const whip = ramp(g, 40, 48, E.inQuad); // leaves at ~240 px/frame, the speed the next scene arrives at
  return (
    <AbsoluteFill style={{backgroundColor: INK}}>
      <Card
        src="clips/s1_hollywood.mp4"
        chunks={CHUNKS}
        frame={g}
        style={{transform: `translateY(${-980 * whip}px) scale(${push * mix(1, 0.92, whip)})`}}
      />
    </AbsoluteFill>
  );
};
