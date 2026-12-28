"""Write index.html and compositions/text.html for 'creative-agency' from shots.json (cuts = running sum of each shot's frames).
usage: python3 build.py   then grade: python3 build.py --grade  (applies grade.json to every shot through hyperframes media-treatment)"""
import json, re, subprocess, sys
sp = json.load(open("shots.json")); FPS = sp["fps"]; W, H = sp["size"]
t = lambda f: f"{int(f * 1_000_000 / FPS) / 1_000_000:.6f}".rstrip("0").rstrip(".") if f else "0"
TOTAL = sum(s["n"] for s in sp["shots"]); f = 0; v = []
for i, s in enumerate(sp["shots"]):
    v.append(f'      <!-- {s["id"]}: {s["is"]} -->\n      <video id="s{s["id"]}" class="clip" src="assets/clips/{s["id"]}.mp4" data-start="{t(f)}" data-duration="{t(s["n"])}" data-media-start="0" data-track-index="1" muted playsinline style="z-index:{i + 2}"></video>'); f += s["n"]
open("index.html", "w").write(f'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      #ground {{ position: absolute; inset: 0; background: #000; }}
      video {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{t(TOTAL)}" data-fps="{FPS}" data-width="{W}" data-height="{H}">
      <div id="ground"></div>
{chr(10).join(v)}
      <div id="text" data-composition-id="text" data-composition-src="compositions/text.html" data-start="0" data-duration="{t(TOTAL)}" data-track-index="2" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:60"></div>
      <audio id="music" src="assets/reference.mp4" data-start="0" data-duration="{t(TOTAL)}" data-track-index="3" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
''')
open("compositions/text.html", "w").write(f'''<template>
  <style>
    @font-face {{ font-family: "Heros"; src: url("assets/fonts/TeXGyreHeros-Bold.otf") format("opentype"); font-weight: 700; }}
    #root {{ position: absolute; inset: 0; }}
    /* measured from the reel: 34.8px Helvetica Bold, tracking -0.058em, cream, one line in the exact centre, no shadow or box */
    #line {{ position: absolute; left: 0; width: {W}px; top: 943px; margin: 0; color: #e5e1d4; font-family: "Heros", sans-serif; font-weight: 700; font-size: 34.8px; line-height: 1; letter-spacing: -0.058em; text-align: center; white-space: nowrap; }}
  </style>
  <div id="root" data-composition-id="text" data-width="{W}" data-height="{H}">
    <p id="line" class="clip" data-start="0" data-duration="{t(TOTAL)}">Building a creative agency in my 20s</p>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.set("#line", {{ opacity: 1 }}, 0);
    window.__timelines["text"] = tl;
  </script>
</template>
''')
if "--grade" in sys.argv:
    g = json.load(open("grade.json")); ids = [f's{s["id"]}' for s in sp["shots"]]; over = g.pop("_shots", {})
    def payload(i): 
        p = json.loads(json.dumps(g)); 
        for k, x in over.get(i[1:], {}).items(): p.setdefault("adjust", {})[k] = x
        return p
    done = {}
    for i in ids:                                    # identical payloads are normalised once by the CLI, then copied to the other shots
        key = json.dumps(payload(i), sort_keys=True)
        if key not in done:
            r = subprocess.run(["hyperframes", "media-treatment", "--project", ".", "--file", "index.html", "--selector", f"#{i}", "--grading", key, "--apply", "--json"], capture_output=True, text=True)
            if r.returncode: sys.exit(r.stdout[-900:] + r.stderr[-300:])
            h = open("index.html").read(); tag = re.search(rf'<video[^>]*id="{i}"[^>]*>', h).group(0); done[key] = re.search(r'data-color-grading="[^"]*"', tag).group(0)
        else:
            h = open("index.html").read(); open("index.html", "w").write(re.sub(rf'<video (?=[^>]*id="{i}")', "<video " + done[key].replace("\\", "\\\\") + " ", h, count=1))
print(len(sp["shots"]), "shots", TOTAL, "frames", TOTAL / FPS, "s")
