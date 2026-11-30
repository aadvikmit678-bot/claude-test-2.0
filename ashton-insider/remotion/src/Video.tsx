// The edit, 0-25.8 s of the voiceover ("This Hollywood actor ..." to "... Airbnb"), 1080 x 1920 at 30 fps.
// Each scene cuts on its line's first word.
//
// Motion blur is done outside the browser: the AshtonSub composition shows the film at any list of fractional frame
// times, and scripts/render.mjs renders each moving frame at many times across its interval (a 360-degree shutter)
// and averages them in full precision. (Remotion's CameraMotionBlur sums its samples in 8 bits, which crushes the
// darks once there are enough samples for a smooth smear.)
import React from 'react';
import {AbsoluteFill, Freeze, Html5Audio, Img, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {Hollywood} from './scenes/S1Hollywood';
import {Bet} from './scenes/S2Bet';
import {Name} from './scenes/S3Name';
import {Kelso} from './scenes/S4Kelso';
import {Show} from './scenes/S5Show';
import {RealLife, Tech} from './scenes/S6Investor';
import {Early} from './scenes/S7Early';
import {Insider} from './scenes/S8Insider';
import {Wall} from './scenes/S9Wall';
import {INK, S} from './theme';

export const Film: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: INK}}>
    {/* the big words' fill is a CSS background: load it with the page so no frame paints before it arrives */}
    <Img src={staticFile('img/tex_mint.jpg')} style={{position: 'absolute', width: 4, height: 4, opacity: 0}} />

    <Sequence name="1 hollywood" from={S.hollywood} durationInFrames={S.bet - S.hollywood}>
      <Hollywood />
    </Sequence>
    <Sequence name="2 bet" from={S.bet} durationInFrames={S.name - S.bet}>
      <Bet />
    </Sequence>
    <Sequence name="3 name" from={S.name} durationInFrames={S.kelso - S.name}>
      <Name />
    </Sequence>
    <Sequence name="4 kelso" from={S.kelso} durationInFrames={S.show - S.kelso}>
      <Kelso />
    </Sequence>
    <Sequence name="5 show" from={S.show} durationInFrames={S.real - S.show}>
      <Show />
    </Sequence>
    <Sequence name="6 real life" from={S.real} durationInFrames={S.tech - S.real}>
      <RealLife />
    </Sequence>
    <Sequence name="6 tech" from={S.tech} durationInFrames={S.early - S.tech}>
      <Tech />
    </Sequence>

    {/* overlapping from here: the wall under the trading floor under the card */}
    <Sequence name="9 wall" from={S.wall} durationInFrames={S.end - S.wall}>
      <Wall />
    </Sequence>
    <Sequence name="8 insider" from={S.insider} durationInFrames={673 - S.insider}>
      <Insider />
    </Sequence>
    <Sequence name="7 early" from={S.early} durationInFrames={611 - S.early}>
      <Early />
    </Sequence>
  </AbsoluteFill>
);

// for the Studio preview: the film with its voice
export const Video: React.FC = () => (
  <AbsoluteFill>
    <Html5Audio src={staticFile('audio/vo_edit.wav')} />
    <Film />
  </AbsoluteFill>
);

// frame i shows the film at times[i] (in film frames, fractional)
export const SubFilm: React.FC<{times: number[]}> = ({times}) => {
  const i = useCurrentFrame();
  return (
    <Freeze frame={times[Math.min(i, times.length - 1)] ?? 0}>
      <Film />
    </Freeze>
  );
};
