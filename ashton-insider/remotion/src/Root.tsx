import React from 'react';
import {Composition} from 'remotion';
import {DURATION, FPS, HEIGHT, WIDTH} from './theme';
import {SubFilm, Video} from './Video';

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
  </>
);
