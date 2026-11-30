import React from 'react';
import {Easing} from 'remotion';

export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const mix = (a: number, b: number, t: number) => a + (b - a) * t;
// 0 -> 1 between frames a and b, through an ease
export const ramp = (f: number, a: number, b: number, ease: (t: number) => number = (t) => t) =>
  ease(clamp01((f - a) / (b - a)));

export const E = {
  outCubic: Easing.out(Easing.cubic),
  inCubic: Easing.in(Easing.cubic),
  inQuad: Easing.in(Easing.quad),
  inOutCubic: Easing.inOut(Easing.cubic),
  inOutSine: Easing.inOut(Easing.sin),
  outBack: Easing.out(Easing.back(1.7)),
};

// a solid triangle for the tickers (neither font has U+25B2)
export const Up: React.FC<{size: number; color: string; style?: React.CSSProperties}> = ({size, color, style}) => (
  <svg width={size} height={size * 0.88} viewBox="0 0 100 88" style={{display: 'inline-block', ...style}}>
    <path d="M50 0 L100 88 L0 88 Z" fill={color} />
  </svg>
);
