#!/usr/bin/env python3
"""Pulkit's day: the "POV You're 20 and Building A Media Empire" reel rebuilt on his own B-roll.

    python3 tools/build.py            write the project, grade, check, render renders/pulkit-day.mp4 (+ a muted copy)
    python3 tools/build.py --no-render

Reference: https://www.instagram.com/reel/Dg0wv-dRKNz/ (1080x1920, 30 fps, 19.33 s). Every cut and text change
lands on the reference's own frame (tools/shotlist.json, `from`), so the steps sit on the same beats of its music.
The look: footage in a 1040x962 card with 26 px corners on black, a small time over a bold label, both Inter Display
SemiBold, white, centred, cut in with no animation. Footage and grade come from ../pulkit-broll (its catalogue, its
library, its house grade without the vignette: no vignettes is a house rule).
"""
import json, math, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(HERE)
BROLL = os.path.join(REPO, "pulkit-broll")
sys.path.insert(0, os.path.join(BROLL, "tools"))
import make_video as mv                                    # shot_grade, hf_cmd, run

W, H, FPS = 1080, 1920, 30


def ft(frame):
    """Frame -> seconds, rounded DOWN to the microsecond, so a clip can never start a hair after its frame."""
    return math.floor(frame / FPS * 1e6) / 1e6
CARD = (20, 479, 1040, 962, 26)                            # x, y, w, h, corner radius (measured on the reference)
TIME_BASE, LABEL_BASE = 930, 992                           # baselines (px from the top of the frame)
TITLE_BASES = (905, 960)
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf"
REF_URL = "https://www.instagram.com/reel/Dg0wv-dRKNz/"


def main():
    sl = json.load(open(os.path.join(HERE, "tools", "shotlist.json")))
    segs = {s["id"]: s for s in json.load(open(os.path.join(BROLL, "catalog", "segments.json")))["segments"]}
    style = json.load(open(os.path.join(BROLL, "catalog", "style.json")))
    style["grade"]["details"]["vignette"] = 0.0             # house rule: no vignettes

    # --- shots: (start frame, end frame, segment, media start, framing)
    items = [dict(sl["title"], kind="title")] + [dict(s, kind="step") for s in sl["steps"]]
    ends = [s["from"] for s in sl["steps"]] + [sl["end_frame"]]
    shots = []
    for k, it in enumerate(items):
        seg = segs[it["segment"]]
        dur = ft(ends[k]) - ft(it["from"])
        ms = seg["in"] + it.get("start", 0.0)
        if ms + dur > seg["out"] + 0.05:
            sys.exit(f"{it['segment']}: needs {dur:.2f} s from {ms:.2f}, segment ends at {seg['out']}")
        shots.append({"k": k, "seg": seg, "t0": ft(it["from"]), "dur": dur, "ms": ms, "y": it["y"], "item": it})

    # --- assets: clips (hard links to the library), the font, the reference music
    for sub in ("assets/clips", "assets/fonts", "assets/audio", "compositions", "renders"):
        os.makedirs(os.path.join(HERE, sub), exist_ok=True)
    for c in {s["seg"]["clip"] for s in shots}:
        dst = os.path.join(HERE, "assets", "clips", c)
        if os.path.exists(dst):
            os.remove(dst)
        os.link(os.path.join(BROLL, "assets", "clips", c), dst)
    shutil.copyfile(FONT, os.path.join(HERE, "assets", "fonts", "InterDisplay-SemiBold.otf"))
    music = os.path.join(HERE, "assets", "audio", "day-ref.m4a")
    if not os.path.exists(music):                              # the reference reel's own music, fetched once
        ref = os.path.join(HERE, ".cache", "ref.mp4")
        os.makedirs(os.path.dirname(ref), exist_ok=True)
        if not os.path.exists(ref):
            subprocess.run(["yt-dlp", "-q", "-o", ref, "-f", "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b",
                            "--merge-output-format", "mp4", REF_URL], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ref, "-vn", "-c:a", "copy", music], check=True)

    total = sl["end_frame"] / FPS
    x, y, cw, ch, r = CARD
    vids = "\n".join(
        f'      <video id="shot-{s["k"]}" class="clip shot" src="assets/clips/{s["seg"]["clip"]}" data-start="{s["t0"]:.6f}"'
        f' data-duration="{s["dur"]:.6f}" data-media-start="{s["ms"]:.3f}" data-track-index="0" muted playsinline'
        f' style="object-position: 50% {s["y"]}%"></video>' for s in shots)
    first_step = ft(sl["steps"][0]["from"])
    index = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; background: #000; }}
      .shot {{ position: absolute; left: {x}px; top: {y}px; width: {cw}px; height: {ch}px; object-fit: cover; background: #000; }}
      #card-mask {{ position: absolute; left: {x}px; top: {y}px; width: {cw}px; height: {ch}px; border-radius: {r}px;
                   box-shadow: 0 0 0 1400px #000; z-index: 5; pointer-events: none; }}
    </style>
  </head>
  <body>
    <!-- Pulkit's day, after https://www.instagram.com/reel/Dg0wv-dRKNz/ (built by tools/build.py from tools/shotlist.json).
         1080x1920, 30 fps, {total:.3f} s. Footage in a {cw}x{ch} card with {r} px corners; every cut on the reference's frame. -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total:.4f}" data-width="{W}" data-height="{H}" data-fps="{FPS}">
{vids}
      <div id="card-mask" data-layout-ignore></div>
      <div id="title" data-composition-id="title" data-composition-src="compositions/title.html" data-start="0"
           data-duration="{first_step:.6f}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>
      <div id="steps" data-composition-id="steps" data-composition-src="compositions/steps.html" data-start="{first_step:.6f}"
           data-duration="{total - first_step:.6f}" data-track-index="2" data-track-kind="captions" data-width="{W}" data-height="{H}"></div>
      <audio id="music" src="assets/audio/day-ref.m4a" data-start="0" data-duration="{total:.4f}" data-track-index="3" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(index)

    font_face = ('@font-face { font-family: "Inter Display Day"; src: url("assets/fonts/InterDisplay-SemiBold.otf") '
                 'format("opentype"); font-weight: 600; font-style: normal; }')
    shadow = "text-shadow: 0 0 14px rgba(0, 0, 0, 0.32), 0 1px 3px rgba(0, 0, 0, 0.28);"

    def line_css(sel, size, track, base):
        # a line box whose baseline sits exactly at `base`: with line-height 1 the baseline is half the leading plus
        # the font's ascent below the box top (both from the font's own metrics)
        from PIL import ImageFont
        a, d = ImageFont.truetype(FONT, 1000).getmetrics()
        top = base - round(size * ((1000 - (a + d)) / 2 + a) / 1000)
        return (f"{sel} {{ position: absolute; left: 0; width: {W}px; top: {top}px; text-align: center; color: #fff;"
                f" font-family: 'Inter Display Day', 'Inter', sans-serif; font-weight: 600; font-size: {size}px;"
                f" line-height: 1; letter-spacing: {track}em; white-space: nowrap; {shadow} }}")

    t = sl["title"]
    title_html = f"""<template>
  <style>
    {font_face}
    #root {{ position: absolute; inset: 0; }}
    {line_css('#title-l1', 56, -0.04, TITLE_BASES[0])}
    {line_css('#title-l2', 56, -0.04, TITLE_BASES[1])}
  </style>
  <div id="root" data-composition-id="title" data-width="{W}" data-height="{H}">
    <div id="title-l1">{t['lines'][0]}</div>
    <div id="title-l2">{t['lines'][1]}</div>
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    window.__timelines["title"] = gsap.timeline({{ paused: true }});
  </script>
</template>
"""
    open(os.path.join(HERE, "compositions", "title.html"), "w").write(title_html)

    rows, css = [], [line_css(".step-time", 47, -0.03, TIME_BASE), line_css(".step-label", 60, -0.04, LABEL_BASE)]
    for k, st in enumerate(sl["steps"], 1):
        t0 = ft(st["from"] - sl["steps"][0]["from"])
        t1 = ft(ends[k] - sl["steps"][0]["from"])
        rows.append(f'    <div id="step-{k}" class="clip" data-start="{t0:.6f}" data-duration="{t1 - t0:.6f}">\n'
                    f'      <div class="step-time">{st["time"]}</div><div class="step-label">{st["label"]}</div>\n    </div>')
    steps_html = f"""<template>
  <style>
    {font_face}
    #root {{ position: absolute; inset: 0; }}
    {css[0]}
    {css[1]}
  </style>
  <div id="root" data-composition-id="steps" data-width="{W}" data-height="{H}">
{chr(10).join(rows)}
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    window.__timelines["steps"] = gsap.timeline({{ paused: true }});
  </script>
</template>
"""
    open(os.path.join(HERE, "compositions", "steps.html"), "w").write(steps_html)
    json.dump({"id": "pulkit-day", "name": "pulkit-day"}, open(os.path.join(HERE, "meta.json"), "w"))

    hf = mv.hf_cmd()
    for s in shots:
        g = mv.shot_grade(style, s["seg"], s["seg"].get("luma"))
        r = mv.run(hf + ["media-treatment", "--selector", f"#shot-{s['k']}", "--grading", json.dumps(g), "--apply", "--json"], cwd=HERE)
        if r.returncode:
            sys.exit(f"grading shot-{s['k']} failed:\n{r.stdout[-600:]}{r.stderr[-600:]}")
    print("project written, graded", len(shots), "shots")
    if "--no-render" in sys.argv:
        return
    out = os.path.join(HERE, "renders", "pulkit-day.mp4")
    r = mv.run(hf + ["render", "--quality", "looks", "-o", out], cwd=HERE)
    if r.returncode or not os.path.exists(out):
        sys.exit("render failed:\n" + r.stdout[-2000:] + r.stderr[-1000:])
    muted = os.path.join(HERE, "renders", "pulkit-day-muted.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-an", "-c:v", "copy", muted], check=True)
    print("rendered", out, "and", muted)


if __name__ == "__main__":
    main()
