// The edit's look and clock. Look: the reference reel (DAUZEZkvW5R) in Raw Canvas's colours -- near-black #080808
// and mint #C9F9B8 (rawcanvas.co) in place of the reel's white and dark red; captions white, bold, lowercase.
// Clock: the voiceover file itself (public/audio/vo_edit.wav is the voice file from 0 to 25.8 s).
import {loadFont} from '@remotion/fonts';
import type React from 'react';
import {staticFile} from 'remotion';

export const FPS = 30;
export const WIDTH = 1080;
export const HEIGHT = 1920;
export const DURATION = 774; // 25.8 s: just after "Airbnb"

export const INK = '#080808';
export const MINT = '#C9F9B8';
export const WHITE = '#FFFFFF';

export const XB = 'InterXB';     // Inter ExtraBold: every caption and headline
export const COND = 'AntonXB';   // Anton: the condensed statements (the reel's "THE DOTS WILL SOMEHOW")

loadFont({family: XB, url: staticFile('fonts/Inter-ExtraBold.woff2'), weight: '800'});
loadFont({family: COND, url: staticFile('fonts/Anton.woff2'), weight: '400'});

// Every spoken word's onset in the voice file (s), force-aligned (wav2vec2 + torchaudio forced_align).
export const T = {
  this: 0.10, hollywood: 0.32, actor: 0.80, just: 1.121, turned: 1.341, a: 1.641, four: 1.801, million: 3.242,
  bet: 3.942, on: 4.202, anthropic: 4.302, into: 5.183, seven: 5.503, billion: 6.744, dollars: 7.224,
  his: 8.245, name: 8.425, is: 8.845, ashton: 9.085, kutcher: 9.385,
  you: 10.246, might: 10.366, know: 10.546, him: 10.686, as: 10.806, michael: 10.966, kelso: 11.326,
  the1: 11.967, dim: 12.187, guy: 12.667, from: 12.907, that: 13.067, seventy: 13.267, show: 13.668,
  but: 14.428, in1: 14.568, real: 14.688, life: 14.908,
  hes1: 15.369, one: 15.549, of: 15.649, the2: 15.729, smartest: 15.929, investors: 16.389, in2: 16.890, tech: 17.010,
  hes2: 17.821, been: 17.962, so: 18.242, early: 18.543, to: 18.803, generational: 18.944, companies: 19.545,
  it: 20.147, almost: 20.367, feels: 20.668, like: 20.888, insider: 21.069, trading: 21.530,
  skype: 22.432, spotify: 23.133, uber: 24.176, airbnb: 24.777,
};

// a word shows from this frame on: one frame before it is heard
export const on = (t: number) => Math.round((t - 0.03) * FPS);

// scene starts (global frames); each cut lands on its line's first word
export const S = {
  hollywood: 0,      // "this hollywood actor just turned"
  bet: 48,           // "a $435 million bet on anthropic into $7.5 billion dollars"
  name: 237,         // "his name is ashton kutcher"
  kelso: 303,        // "you might know him as michael kelso"
  show: 358,         // "the dim-witted guy from that '70s show"
  real: 432,         // "but in real life"
  tech: 460,         // "he's one of the smartest investors in tech"
  early: 533,        // "he's been so early to generational companies"   (the card whips away from 596)
  insider: 599,      // "it almost feels like insider trading"           (shrinks into the wall from 647)
  wall: 648,         // "skype, spotify, uber, airbnb"                   (the polaroid wall, under the shrinking floor)
  end: DURATION,
};

// the reel's caption shadow: soft and dark, no outline
export const CAPTION_SHADOW = '0 0 22px rgba(0,0,0,0.38), 0 3px 8px rgba(0,0,0,0.28)';

// the reel fills its big words with a soft cloudy picture ("leads"); ours is mint cloud (tools/texture.py)
export const TEX: React.CSSProperties = {
  backgroundImage: `url(${staticFile('img/tex_mint.jpg')})`,
  backgroundSize: '1080px 1920px',
  backgroundPosition: '50% 40%',
  WebkitBackgroundClip: 'text',
  backgroundClip: 'text',
  color: 'transparent',
  WebkitTextFillColor: 'transparent',
};
