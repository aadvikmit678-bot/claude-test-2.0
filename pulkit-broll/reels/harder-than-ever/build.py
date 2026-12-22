"""Build the HyperFrames project for 'harder-than-ever' (a horizontal lyric reel with Pulkit's B-roll).
Every time is a frame number at 30 fps, measured from the reference reel frame by frame. Writes index.html and
compositions/lyrics.html, then grades every clip through `hyperframes media-treatment`.
usage (from this folder): python3 -I build.py"""
import json, subprocess, html

FPS = 30
def t(f): return f"{int(f * 1_000_000 / FPS) / 1_000_000:.6f}".rstrip("0").rstrip(".") if f else "0"

# shots: (id, clip file, first frame, last frame inclusive, media start s, grade)
SHOTS = [
    ("v01a", "s01-desk",    0,   8,   0.0,      "red"),
    ("v01b", "s01-desk",    9,   12,  0.3,      "grey"),
    # "harder than ever": cut to the gym on the word "harder"; the reel's red/grey flicker keeps its frames (16, 24)
    ("v01c", "s01b-gym",    13,  15,  0.0,      "grey"),
    ("v01d", "s01b-gym",    16,  23,  0.1,      "red"),
    ("v01e", "s01b-gym",    24,  31,  0.366666, "grey"),
    ("v02",  "s02-lounge",  32,  73,  0.0, "cine"),
    ("v03",  "s03-ferry",   74,  93,  0.0, "cine"),
    ("v04",  "s04-focus",   94,  123, 0.0, "cine"),
    ("v05a", "s05a-screen", 124, 126, 0.0, "cine"),
    ("v05b", "s05b-mic",    127, 129, 0.0, "cine"),
    ("v05c", "s05c-typing", 130, 131, 0.0, "cine"),
    ("v05d", "s05d-pov",    132, 134, 0.0, "cine"),
    ("v06",  "s06-office",  135, 159, 0.0, "cine"),
    ("v07",  "s07-deck",    160, 186, 0.0, "cine"),
    ("v08",  "s08-drive",   187, 202, 0.0, "cine"),
    ("v09",  "s09-neon",    203, 230, 0.0, "cine"),
    ("v10",  "s10-wheel",   231, 241, 0.0, "cine"),
    ("v11",  "s11-stand",   242, 265, 0.0, "cine"),
    ("v12",  "s12-seated",  266, 299, 0.0, "cine"),
]
# words: (text, first frame, last frame inclusive, style, frames switched off)
W = [("I’ve",0,1,"s"),("been",2,7,"s"),("going",8,12,"s"),("harder",13,19,"harder"),("than",20,25,"s"),("ever",26,31,"s"),
     ("I",32,34,"s"),("don’t",35,42,"s"),("have",43,50,"s"),("time",51,58,"s"),("to",59,65,"s"),("sit",66,69,"s"),("and",70,73,"s"),
     ("relax",74,93,"relax",[78,79]),("I’ve",94,102,"s"),("been",103,107,"s"),("putting",108,113,"s"),("in",114,117,"s"),
     ("countless",118,134,"countless",[121,125,127,128]),("hours",135,143,"s"),("I",144,146,"s"),("still",147,152,"s"),
     ("not",153,158,"s"),("near",159,163,"s"),("where",164,167,"s"),("I",168,170,"s"),("wanna",171,175,"s"),("be",176,181,"s"),
     ("at",182,186,"s"),("this",203,206,"s"),("year",207,210,"s"),("I’ma",211,218,"s"),("prove",219,225,"s"),("them",226,230,"s"),
     ("wrong",231,241,"wrong",[233,235]),("they",242,244,"s"),("said",245,249,"s"),("that",250,254,"s"),("I",255,258,"s"),
     ("can’t",259,268,"s"),("but",269,271,"s"),("I",272,273,"s"),("know",274,278,"s"),("that",279,282,"s"),("I",283,286,"s"),
     ("can",287,299,"can")]
TOTAL = 300

# grading payloads (validated by the CLI when applied)
GRADES = {
  "cine": {"intensity": 1, "adjust": {"exposure": -0.16, "contrast": 0.24, "highlights": -0.2, "shadows": -0.06, "blacks": -0.1,
           "saturation": -0.18, "vibrance": -0.05, "temperature": -0.05},
           "wheels": {"shadows": {"hue": 190, "amount": 0.2, "level": 0}, "highlights": {"hue": 30, "amount": 0.08, "level": 0}},
           "details": {"vignette": 0.3, "grain": 0.08, "grainSize": 0.25}},
  "red":  {"intensity": 1, "adjust": {"exposure": -0.25, "contrast": 0.2, "highlights": -0.2, "blacks": -0.12, "saturation": -1},
           "curves": {"master": [[0, 0], [0.3, 0.14], [0.7, 0.58], [1, 0.92]],
                      "green": [[0, 0], [0.5, 0.04], [0.85, 0.16], [1, 0.42]], "blue": [[0, 0], [0.5, 0.05], [0.85, 0.17], [1, 0.44]]},
           "details": {"vignette": 0.4, "grain": 0.08, "grainSize": 0.25}},
  "grey": {"intensity": 1, "adjust": {"exposure": -0.08, "contrast": 0.16, "saturation": -0.85, "temperature": -0.08},
           "wheels": {"shadows": {"hue": 200, "amount": 0.08, "level": 0}},
           "details": {"vignette": 0.3, "grain": 0.08, "grainSize": 0.25}},
}

vids = []
for i, (vid, clip, f0, f1, ms, g) in enumerate(SHOTS):
    vids.append(f'      <video id="{vid}" class="clip" src="assets/clips/{clip}.mp4" data-start="{t(f0)}" data-duration="{t(f1 + 1 - f0)}"'
                f' data-media-start="{ms}" data-track-index="1" muted playsinline\n'
                f'        style="position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:cover;z-index:{i + 2}"></video>')

index = f'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1920px; height: 1080px; overflow: hidden; background: #000; }}
      #ground {{ position: absolute; inset: 0; background: #000; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{t(TOTAL)}" data-fps="30" data-width="1920" data-height="1080">
      <div id="ground"></div>
{chr(10).join(vids)}
      <div id="lyrics" data-composition-id="lyrics" data-composition-src="compositions/lyrics.html" data-start="0"
        data-duration="{t(TOTAL)}" data-track-index="2" data-track-kind="graphics" data-width="1920" data-height="1080"
        style="z-index:60"></div>
      <audio id="music" src="assets/reference.mp4" data-start="0" data-duration="{t(TOTAL)}" data-track-index="3" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
'''
open("index.html", "w").write(index)

# word styles: font-size and the top of a line-height:1 box that puts the baseline where the reel's is
# sans: Inter Tight 700 116px (ascent .97, descent .24 em -> baseline .865 em below the box top); reel baseline y=599
# script: Satisfy (ascent .93, descent .49 -> baseline .72 em); sizes from the reel's ink widths
STY = {"s": (116, 599 - round(0.865 * 116)), "harder": (192, 620 - round(0.72 * 192)), "relax": (233, 610 - round(0.72 * 233)),
       "countless": (251, 640 - round(0.72 * 251)), "wrong": (332, 595 - round(0.72 * 332)), "can": (395, 615 - round(0.72 * 395))}
words, sets = [], []
for n, w in enumerate(W, 1):
    txt, f0, f1, sty = w[:4]; off = sorted(w[4]) if len(w) > 4 else []
    size, top = STY[sty]; cls = "sans" if sty == "s" else f"script {sty}"
    words.append(f'    <div id="w{n:02d}" class="clip word {cls}" data-start="{t(f0)}" data-duration="{t(f1 + 1 - f0)}"'
                 f' style="top:{top}px;font-size:{size}px"><span class="ink">{html.escape(txt)}</span></div>')
    runs = []                      # the reel blinks these words off for single frames: merge consecutive frames
    for f in off:
        if runs and f == runs[-1][1] + 1: runs[-1][1] = f
        else: runs.append([f, f])
    for a, b in runs:
        sets.append(f'    tl.set("#w{n:02d} .ink", {{ opacity: 0 }}, {t(a)});')
        sets.append(f'    tl.set("#w{n:02d} .ink", {{ opacity: 1 }}, {t(b + 1)});')

lyrics = f'''<template>
  <style>
    @font-face {{ font-family: "Inter Tight"; src: url("assets/fonts/InterTight.ttf") format("truetype"); font-weight: 100 900; }}
    @font-face {{ font-family: "Satisfy"; src: url("assets/fonts/Satisfy-Regular.ttf") format("truetype"); font-weight: 400; }}
    #root {{ position: absolute; inset: 0; }}
    .word {{ position: absolute; left: 0; width: 1920px; line-height: 1; text-align: center; white-space: nowrap; color: #fff; }}
    .word .ink {{ display: inline-block; }}
    .sans {{ font-family: "Inter Tight", sans-serif; font-weight: 700; letter-spacing: -0.035em; }}
    .script {{ font-family: "Satisfy", cursive; font-weight: 400; }}
    /* chrome-filled script words, as in the reel: the texture sits inside the letters */
    .relax .ink, .wrong .ink, .countless .ink {{
      background-image: url("assets/tex/chrome.png"); background-size: 100% 100%; background-position: center;
      -webkit-background-clip: text; background-clip: text; color: transparent; padding: 0 0.12em; }}
    .countless .ink {{ background-image: url("assets/tex/chrome-grey.png"); opacity: 0.88; }}
    .wrong .ink {{ background-position: 30% 50%; }}
    /* "can": white that thins out across the last letter */
    .can .ink {{ background: linear-gradient(90deg, #fff 0%, #fff 56%, rgba(244, 222, 240, 0.62) 74%, rgba(236, 210, 232, 0.4) 100%);
      -webkit-background-clip: text; background-clip: text; color: transparent; padding: 0 0.1em; }}
  </style>
  <div id="root" data-composition-id="lyrics" data-width="1920" data-height="1080">
{chr(10).join(words)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(sets)}
    window.__timelines["lyrics"] = tl;
  </script>
</template>
'''
open("compositions/lyrics.html", "w").write(lyrics)

def hf(*a):
    return subprocess.run(["npx", "--yes", "hyperframes@0.10.15", *a], capture_output=True, text=True)
for vid, *_rest in SHOTS:
    g = _rest[-1]
    r = hf("media-treatment", "--project", ".", "--file", "index.html", "--selector", f"#{vid}", "--grading", json.dumps(GRADES[g]), "--apply", "--json")
    if r.returncode: raise SystemExit(f"grade failed on #{vid}: {r.stdout[-800:]} {r.stderr[-400:]}")
print(f"{len(SHOTS)} clips, {len(W)} words, {TOTAL / FPS:.2f}s")
