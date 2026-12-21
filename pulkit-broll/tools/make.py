"""Make one Pulkit B-roll text video from a line of text and a list of library clips.

usage (from pulkit-broll/):
  python3 -I tools/make.py --slug discipline --text "Nobody is coming to save you." --clips deck-bridge-fog
  python3 -I tools/make.py --slug montage-1 --text "..." --clips japan-oldtown-walk,ferry-rail-mountains@1.5,deck-bridge-fog
  add --render to render videos/<slug>/renders/<slug>.mp4 ; --grade <name from grades.json> to change the look.

A clip is id or id@start (seconds into the library clip). Length: --duration, else from the word count
(about 0.3 s a word + 2.5 s, 5-12 s), shared evenly between the clips. Cut is hard; text sits on screen
from frame 0 to the end. Footage comes from footage/lib (tools/prep.py)."""
import argparse, json, os, re, shutil, subprocess, sys, html, datetime

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("--slug", required=True); ap.add_argument("--text", required=True)
ap.add_argument("--clips", required=True); ap.add_argument("--duration", type=float)
ap.add_argument("--grade", default="aesthetic"); ap.add_argument("--render", action="store_true")
ap.add_argument("--hf", default="0.10.15", help="pinned hyperframes CLI version")
a = ap.parse_args()

lib = {c["id"]: c for c in json.load(open(f"{HERE}/library.json"))["clips"]}
grades = json.load(open(f"{HERE}/grades.json"))
if a.grade not in grades: sys.exit(f"unknown grade {a.grade}; have {list(grades)}")
text = a.text.replace("\\n", "\n").strip()
words = len(re.findall(r"\S+", text))
total = a.duration or round(min(12.0, max(5.0, words * 0.3 + 2.5)), 1)
clips = []
for tok in a.clips.split(","):
    cid, _, st = tok.strip().partition("@")
    if cid not in lib: sys.exit(f"unknown clip {cid}")
    clips.append((cid, float(st or 0)))
seg = round(total / len(clips), 3)
for cid, st in clips:
    have = lib[cid]["out"] - lib[cid]["in"] - st
    if have + 0.05 < seg: sys.exit(f"{cid} has {have:.1f}s from @{st}, needs {seg:.1f}s: shorten --duration or add clips")

out = f"{HERE}/videos/{a.slug}"
shutil.rmtree(f"{out}/assets/clips", ignore_errors=True); os.makedirs(f"{out}/assets/clips", exist_ok=True); os.makedirs(f"{out}/compositions", exist_ok=True)
shutil.copy(f"{HERE}/template/hyperframes.json", out)
json.dump({"id": a.slug, "name": a.slug, "createdAt": datetime.datetime(2026, 1, 1).isoformat() + "Z"}, open(f"{out}/meta.json", "w"), indent=2)
json.dump({"name": a.slug, "private": True, "type": "module", "scripts": {
    k: f"npx --yes hyperframes@{a.hf} {k}" for k in ("preview", "check", "render")}}, open(f"{out}/package.json", "w"), indent=2)
json.dump({"text": text, "clips": a.clips, "duration": total, "grade": a.grade}, open(f"{out}/spec.json", "w"), indent=2)
t = open(f"{HERE}/template/compositions/text.html").read()
open(f"{out}/compositions/text.html", "w").write(t.replace("__DUR__", str(total)).replace("__TEXT__", html.escape(text)))

vids = []
for i, (cid, st) in enumerate(clips):
    shutil.copy(f"{HERE}/footage/lib/{cid}.mp4", f"{out}/assets/clips/{cid}.mp4")
    s0 = round(i * seg, 3); d = round(total - s0, 3) if i == len(clips) - 1 else seg
    vids.append(f'''      <video id="v{i+1}" class="clip" src="assets/clips/{cid}.mp4" data-start="{s0}" data-duration="{d}"
        data-media-start="{st}" data-track-index="1" muted playsinline
        style="position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover;z-index:{i+2}"></video>''')
variables = json.dumps([{"id": "text", "type": "string", "label": "Text", "default": text}])
page = f'''<!doctype html>
<html lang="en" data-composition-variables='{html.escape(variables, quote=True)}'>
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
      #ground {{ position: absolute; inset: 0; background: #000; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1080" data-height="1920">
      <div id="ground"></div>
{chr(10).join(vids)}
      <div id="text" data-composition-id="text" data-composition-src="compositions/text.html" data-start="0"
        data-duration="{total}" data-track-index="2" data-track-kind="graphics" data-width="1080" data-height="1920"
        style="z-index:50"></div>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
'''
open(f"{out}/index.html", "w").write(page)

def hf(*args):
    r = subprocess.run(["npx", "--yes", f"hyperframes@{a.hf}", *args], cwd=out, capture_output=True, text=True)
    return r
g = json.dumps(grades[a.grade])
for i in range(len(clips)):
    r = hf("media-treatment", "--project", ".", "--file", "index.html", "--selector", f"#v{i+1}", "--grading", g, "--apply", "--json")
    if r.returncode: sys.exit(f"grade failed on #v{i+1}: {r.stdout[-600:]} {r.stderr[-600:]}")
print(f"{a.slug}: {total}s, {len(clips)} clip(s) x {seg}s, grade {a.grade} -> {out}")
if a.render:
    os.makedirs(f"{out}/renders", exist_ok=True)
    r = hf("render", "--output", f"renders/{a.slug}.mp4")
    print(r.stdout[-1500:], r.stderr[-1500:])
