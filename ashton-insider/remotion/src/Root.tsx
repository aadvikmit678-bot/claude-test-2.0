import React from 'react';
import {Composition, Freeze, useCurrentFrame} from 'remotion';
import {MG1, MG1_FRAMES} from './mg16/MG1';
import {MG2, MG2_FRAMES} from './mg16/MG2';
import {DURATION, FPS, HEIGHT, WIDTH} from './theme';
import {SubFilm, Video} from './Video';

// the 16:9 motion graphics at any list of fractional frame times (scripts/render16.mjs averages them: motion blur)
const sub = (C: React.FC): React.FC<{times: number[]}> => {
  const S: React.FC<{times: number[]}> = ({times}) => {
    const i = useCurrentFrame();
    return (
      <Freeze frame={times[Math.min(i, times.length - 1)] ?? 0}>
        <C />
      </Freeze>
    );
  };
  return S;
};
const MG1Sub = sub(MG1);
const MG2Sub = sub(MG2);

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="AshtonInsider" component={Video} durationInFrames={DURATION} fps={FPS} width={WIDTH} height={HEIGHT} />
    {/* the render's sub-frames (scripts/render.mjs passes the times) */}
    <Composition
      id="AshtonSub"
      component={SubFilm}
      durationInFrames={1}
      fps={FPS}
      width={WIDTH}
      height={HEIGHT}
      defaultProps={{times: [0.5]}}
      calculateMetadata={({props}) => ({durationInFrames: props.times.length})}
    />
    {/* the 16:9 edit's motion graphics (ashton-16x9 plays them as clips): 533-773 and 1168-1259 of that film */}
    <Composition id="MG1" component={MG1} durationInFrames={MG1_FRAMES} fps={30} width={1920} height={1080} />
    <Composition id="MG2" component={MG2} durationInFrames={MG2_FRAMES} fps={30} width={1920} height={1080} />
    <Composition
      id="MG1Sub"
      component={MG1Sub}
      durationInFrames={1}
      fps={30}
      width={1920}
      height={1080}
      defaultProps={{times: [0.5]}}
      calculateMetadata={({props}) => ({durationInFrames: props.times.length})}
    />
    <Composition
      id="MG2Sub"
      component={MG2Sub}
      durationInFrames={1}
      fps={30}
      width={1920}
      height={1080}
      defaultProps={{times: [0.5]}}
      calculateMetadata={({props}) => ({durationInFrames: props.times.length})}
    />
  </>
);
