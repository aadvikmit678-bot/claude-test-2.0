# last-quarter: remake of instagram.com/reel/DfTqLK_MDM8

**The reel:** one locked-off night desk shot in phone time-lapse (its wall clock moves about 4 minutes in 15.6 s, so 15x), a flat dark dim, and seven static lines of white caps. No cuts. Music: the opening of "No Church in the Wild".

- **Text:** same seven lines, colour `#fcfbfb`, first baseline y 730.7, a line every 84 px. Every line is within 2 px of the reel in width and position.
- **Font:** `LastQuarterCaps.ttf`, cut for this from TeX Gyre Heros Bold (GUST licence) with `make_font.py`: letter widths and spacing solved from the reel, its Q and R redrawn.
- **Picture:** Pulkit alone in the airport lounge (`19`, 4K, 16.9-29.7 s), time-lapsed by `tools/timelapse.py`: about 7x, resting 20% of the frames, one stand-up-and-sit-down at 8.2 s.
  The lounge sign (it read THE beside the text) and one ceiling light are painted out.
- **Look:** average colour 52/47/35 against the reel's 52/47/40; the room light drifts with the reel's own wall brightness.
- **Sound:** the reel's own track, 0 ms offset.

Rebuild: `python3 make_font.py`; from `pulkit-broll/`, `python3 tools/timelapse.py reels/last-quarter/timelapse.json`; the reel at `assets/reference.mp4`; `hyperframes render --fps 30`.
