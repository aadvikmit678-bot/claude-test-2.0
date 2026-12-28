#!/usr/bin/env python3
"""Write a reel's HyperFrames project from its shots.json: every cut, line, flash and push-in on the reel's own frames.

    python3 -I tools/build.py REEL_FOLDER [--check] [--render]

Writes index.html and compositions/text.html, puts each shot's look on with `hyperframes media-treatment`,
then (--check) runs the project check and (--render) renders renders/NAME.mp4 plus a silent copy.
The music is assets/bgm.m4a. shots.json, besides the shots that tools/cut.py explains:
  looks   {name: grade}; a shot names one in "look", or changes it part-way with "looks": [[from_frame, name], ...]
  text    font, weight, size, tracking, color, middle (y of the line's middle) and lines [{id, from, to, text}]
  flash   [[frame, how white 0-1], ...]     one entry per frame
  push    {shot, scale: [a, b], origin, ease}
"""
import argparse, html, json, math, os, shutil, subprocess, sys
from pathlib import Path

HF = ["node", os.path.expanduser("~/.claude/skills/hyperframes/scripts/plugin-cli.mjs")]
TOOLS = Path(__file__).resolve().parent


def run(cmd, cwd, **kw):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, **kw)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("reel", type=Path)
    ap.add_argument("--check", action="store_true"); ap.add_argument("--render", action="store_true"); a = ap.parse_args()
    reel = a.reel.resolve(); c = json.loads((reel / "shots.json").read_text()); w, h = c["size"]; fps = c["fps"]
    t = lambda f: f"{math.floor(f / fps * 1e6) / 1e6:.6f}"            # rounded down, so a cut never lands a frame late
    span = lambda x, y: f'data-start="{t(x)}" data-duration="{math.floor((y - x) / fps * 1e6) / 1e6:.6f}"'
    total = t(c["frames"]); push = c.get("push"); clips = []; used = []
    for s in c["shots"]:
        parts = s.get("looks") or [[s["from"], s.get("look", next(iter(c["looks"])))]]
        for k, (start, look) in enumerate(parts):
            end = parts[k + 1][0] if k + 1 < len(parts) else s["to"]; used.append(look)
            vid = s["id"] + ("" if len(parts) == 1 else "abcdefgh"[k])
            tag = (f'<video id="{vid}" class="clip look-{look}" src="assets/clips/{s["id"]}.mp4" {span(start, end)} '
                   f'data-media-start="{t(start - s["from"])}" data-track-index="0" muted playsinline></video>')
            if push and push["shot"] == s["id"]: tag = f'<div id="{vid}-move" class="move">{tag}</div>'
            clips.append("      " + tag)
    flash = c.get("flash") or []; moves = []
    if push:
        s = next(x for x in c["shots"] if x["id"] == push["shot"])
        moves.append(f'tl.fromTo("#{s["id"]}-move", {{ scale: {push["scale"][0]} }}, {{ scale: {push["scale"][1]}, transformOrigin: "{push["origin"]}", '
                     f'duration: {(s["to"] - s["from"]) / fps:.6f}, ease: "{push["ease"]}" }}, {t(s["from"])});')
    for k, (f, v) in enumerate(flash): clips.append(f'      <div id="flash{k + 1}" class="clip flash" {span(f, f + 1)} data-track-index="1" style="background: rgba(255, 255, 255, {v})"></div>')
    page = f'''<!DOCTYPE html>
<!-- Written by tools/build.py from shots.json. The same cuts as {c["reference"]}, with Pulkit's footage. -->
<html lang="en">
  <head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width={w}, height={h}">
    <script src="vendor/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {w}px; height: {h}px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: {w}px; height: {h}px; overflow: hidden; background: #000; }}
      .clip, .move {{ position: absolute; left: 0; top: 0; width: {w}px; height: {h}px; }}
      video {{ object-fit: cover; }}
      .flash {{ z-index: 5; }}
      #text {{ position: absolute; left: 0; top: 0; width: {w}px; height: {h}px; z-index: 10; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-fps="{fps}" data-width="{w}" data-height="{h}">
{chr(10).join(clips)}
      <div id="text" data-composition-id="text" data-composition-src="compositions/text.html" data-start="0" data-duration="{total}" data-track-index="2" data-track-kind="graphics" data-width="{w}" data-height="{h}"></div>
      <audio id="bgm" src="assets/bgm.m4a" data-start="0" data-duration="{total}" data-track-index="3" data-timeline-role="music" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      {(chr(10) + "      ").join(moves + [f'tl.set({{}}, {{}}, {total});'])}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
    x = c["text"]; face = x.get("file"); lines = []
    for l in x["lines"]:
        lines.append(f'    <div id="{l["id"]}" class="clip line" {span(l["from"], l["to"])} data-track-index="2"><p id="{l["id"]}-text">{html.escape(l["text"])}</p></div>')
    font = f'@font-face {{ font-family: "{x["font"]}"; src: url("assets/fonts/{face}") format("woff2"); font-weight: {x["weight"]}; }}\n    ' if face else ""
    text = f'''<template>
  <style>
    {font}#root {{ position: absolute; inset: 0; }}
    #root .line {{ position: absolute; left: 0; top: {x["middle"] - 100}px; width: {w}px; height: 200px; display: flex; align-items: center; justify-content: center; }}
    #root .line p {{ white-space: nowrap; color: {x["color"]}; font-family: "{x["font"]}", "Helvetica Neue", Helvetica, Arial, sans-serif; font-weight: {x["weight"]};
                    font-size: {x["size"]}px; line-height: 1; letter-spacing: {x["tracking"]}; }}
  </style>
  <div id="root" data-composition-id="text" data-width="{w}" data-height="{h}">
{chr(10).join(lines)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.set({{}}, {{}}, {total});
    window.__timelines["text"] = tl;
  </script>
</template>
'''
    (reel / "compositions").mkdir(exist_ok=True); (reel / "vendor").mkdir(exist_ok=True); (reel / "renders").mkdir(exist_ok=True)
    (reel / "index.html").write_text(page); (reel / "compositions/text.html").write_text(text)
    gsap = TOOLS.parent.parent / "pulkit-broll/vendor/gsap.min.js"
    if not (reel / "vendor/gsap.min.js").exists(): shutil.copy(gsap, reel / "vendor/gsap.min.js")
    if not (reel / "hyperframes.json").exists():
        shutil.copy(TOOLS.parent.parent / "pulkit-broll/hyperframes.json", reel / "hyperframes.json")
        (reel / "meta.json").write_text(json.dumps({"id": reel.name, "name": reel.name}, indent=2) + "\n")
    for look in dict.fromkeys(used):
        r = run([*HF, "media-treatment", "--selector", f".look-{look}", "--grading", json.dumps(c["looks"][look]), "--apply", "--json"], reel)
        if r.returncode: sys.exit(f"look {look}: {(r.stdout + r.stderr)[-500:]}")
    print("built", reel.name, len(clips), "clips")
    if a.check or a.render:
        r = run([*HF, "check", "--json"], reel, timeout=300); rep, _ = json.JSONDecoder().raw_decode(r.stdout, r.stdout.index("{")); err = 0
        for part, v in rep.items():
            for f in (v.get("findings") or []) if isinstance(v, dict) else []:
                sev = f.get("severity", "?"); err += sev == "error"
                if sev in ("error", "warning"): print(f"  {sev} {part}: {f.get('code', '')} {str(f.get('message', ''))[:220]}")
        print("check:", "ok" if rep.get("ok") and not err else "NOT ok", "| errors", err)
        if err or not rep.get("ok"): sys.exit(1)
    if a.render:
        out = reel / "renders" / f"{reel.name}.mp4"
        r = run([*HF, "render", "--output", str(out), "--fps", str(fps), "--quality", "high"], reel, timeout=1800)
        if r.returncode or not out.exists(): sys.exit("render failed: " + (r.stdout + r.stderr)[-1200:])
        silent = out.with_name(f"{reel.name}-no-music.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-c", "copy", "-an", str(silent)], reel)
        print("rendered", out, silent.name)


if __name__ == "__main__":
    main()
