# Ashton Kutcher, 0–25.8 s (Remotion)

The first 25.8 s of the voiceover, "This Hollywood actor just turned a $435 million bet on Anthropic into $7.5 billion
dollars ... Skype, Spotify, Uber, Airbnb", cut in the style of reel DAUZEZkvW5R, in Raw Canvas colours (near-black
`#080808`, mint `#C9F9B8`). 1080 × 1920, 30 fps, 774 frames. Renders go to `renders/`, which git ignores.

| Frames | Line | Scene |
| --- | --- | --- |
| 0–48 | this hollywood actor just turned | Rounded talking-head card (A Lot Like Love) with white captions; whips up |
| 48–237 | a $435 million bet on anthropic into $7.5 billion dollars | Mint page with a black position card: the money counts, the line shoots up after "into", ▲ 17.2× |
| 237–303 | his name is ashton kutcher | Stack of black-and-white prints slapped down; dive into his face |
| 303–358 | you might know him as michael kelso | Glowing CRT playing That '70s Show, words bent on arcs |
| 358–432 | the dim-witted guy from that '70s show | Cinemascope strip on mint, labels #001–#003 |
| 432–533 | but in real life he's one of the smartest investors in tech | Full-screen stage photos; mint-filled words, stacked condensed caps |
| 533–611 | he's been so early to generational companies | The CNBC card, which then whips away |
| 599–673 | it almost feels like insider trading | Trading floor in mint with a ticker; it shrinks back into the polaroid wall |
| 648–774 | skype, spotify, uber, airbnb | The polaroid-wall camera (`shared/scene.js`) swoops onto each company as it is named |

Every word cuts on one frame before it is heard. The voice was force-aligned with wav2vec2; the onsets are in
`remotion/src/theme.ts`.

## Layout

- `remotion/`: the Remotion project. Scenes are in `src/scenes/`; media, fonts and the voice are in `public/`.
- `shared/scene.js`: the polaroid wall's camera and world, as a pure function of the frame (copied to
  `remotion/src/lib/`).
- `tools/`: scripts that made the media from the Drive sources (`clips.py`, `edit_assets.py`, `polaroid.py`,
  `assets.py`, `texture.py`, `metrics.py`), plus `accumulate.py` for the render.

## Preview and render

```bash
cd remotion && npm install && npx remotion studio
```

The render does its own motion blur. Remotion's `CameraMotionBlur` adds its samples in 8 bits, so it crushes the
darks once there are enough samples for a smooth smear. Instead, `scripts/render.mjs` renders each moving frame at
12–40 times across its interval (a 360° shutter) and `tools/accumulate.py` averages them in float.

```bash
cd remotion
PYTHON=python3 node scripts/render.mjs ../renders/frames 0 400
PYTHON=python3 node scripts/render.mjs ../renders/frames 400 774
ffmpeg -framerate 30 -i ../renders/frames/f%04d.jpg -i public/audio/vo_edit.wav -map 0:v -map 1:a \
  -vf "format=rgb24,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset slow -crf 14 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 320k -ar 48000 \
  -movflags +faststart -shortest ../renders/ashton_insider_v1.mp4
```

`accumulate.py` needs `numpy` and `opencv-python`.
