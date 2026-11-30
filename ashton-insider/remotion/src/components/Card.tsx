import React from 'react';
import {OffthreadVideo, staticFile} from 'remotion';
import {CAPTION_SHADOW, WHITE, XB} from '../theme';
import {INTER_BASE, Word, Words} from './Words';

// The reel's talking-head card: 928.71 x 796.02, radius 46, centred; the caption's baseline 596.9 px below its top,
// white Inter ExtraBold 87 px, tracking -0.03 em. Each chunk is laid out whole and its words cut on in place.
export const CARD_W = 928.71;
export const CARD_H = 796.02;
export const CARD_R = 46;

export const Card: React.FC<{src: string; chunks: Word[][]; frame: number; style?: React.CSSProperties}> = ({
  src,
  chunks,
  frame,
  style,
}) => {
  let cur = -1;
  chunks.forEach((c, i) => {
    if (frame >= c[0].at) cur = i;
  });
  return (
    <div
      style={{
        position: 'absolute',
        left: 540 - CARD_W / 2,
        top: 960 - CARD_H / 2,
        width: CARD_W,
        height: CARD_H,
        borderRadius: CARD_R,
        overflow: 'hidden',
        backgroundColor: '#111',
        ...style,
      }}
    >
      <OffthreadVideo src={staticFile(src)} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      {cur >= 0 ? (
        <Words
          words={chunks[cur]}
          frame={frame}
          style={{
            position: 'absolute',
            left: 0,
            width: CARD_W,
            top: 596.9 - INTER_BASE * 87,
            textAlign: 'center',
            fontFamily: XB,
            fontWeight: 800,
            fontSize: 87,
            lineHeight: 1,
            letterSpacing: '-0.03em',
            color: WHITE,
            textShadow: CAPTION_SHADOW,
          }}
        />
      ) : null}
    </div>
  );
};
