import React from 'react';

export type Word = {text: string; at: number}; // at: the global frame it shows from

// A line laid out whole, each word switching on in its own place (the line never re-centres): the reel's captions.
export const Words: React.FC<{
  words: Word[];
  frame: number;
  style?: React.CSSProperties;
  wordStyle?: (i: number) => React.CSSProperties;
}> = ({words, frame, style, wordStyle}) => (
  <div style={{whiteSpace: 'pre', ...style}}>
    {words.map((w, i) => (
      <span key={i} style={{visibility: frame >= w.at ? 'visible' : 'hidden', ...(wordStyle ? wordStyle(i) : {})}}>
        {w.text}
        {i < words.length - 1 ? ' ' : ''}
      </span>
    ))}
  </div>
);

// Baseline placement for Inter: with line-height 1 the baseline sits 0.864 em below the box's top.
export const INTER_BASE = 0.864;
