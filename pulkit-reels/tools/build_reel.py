#!/usr/bin/env python3
"""Remake an Instagram reel on Pulkit's own B-roll: one folder per reel, one plan.json each, this one builder.

    python3 tools/build_reel.py 5-rules               conform the clips, write index.html, treat, check, render
    python3 tools/build_reel.py 5-rules --no-render   everything but the render

<reel>/plan.json holds the reference (url, frame rate, cut frames), the title and one entry per shot:
    src      file name of the original (looked up in $PULKIT_RAW, then ../pulkit-broll/.cache/originals)
    t        where the shot starts in it, seconds;  speed: 0.8 plays it at 80 %
    z yc px  crop: zoom, then the vertical and horizontal centre of the frame kept (yc 1 = keep the bottom edge)
    nits     HDR originals only: the level taken as white when converting to SDR. Higher is darker and keeps more sky
    grading  SDR originals: a HyperFrames media-treatment patch (exposure, temperature ...)
    soften   boxes to blur, e.g. someone else's face on a call: x, y, w, h in output pixels, vx, vy in pixels a second
Cuts land on the reference's own frames, the title is the reference's own lettering (tools/lift_title.py), and the
music is the reference's own sound, copied without re-encoding. Clips, music and renders stay out of git.
"""
import json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BROLL = os.path.join(os.path.dirname(HERE), "pulkit-broll")
sys.path.insert(0, os.path.join(BROLL, "tools"))
import make_video as mv                                     # hf_cmd

RAWS = [p for p in (os.environ.get("PULKIT_RAW"), os.path.join(BROLL, ".cache", "originals")) if p]
HANDLE = 0.1                                                # seconds of extra footage before each in point


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        sys.exit(f"failed: {' '.join(cmd[:7])} ...\n{r.stdout[-800:]}{r.stderr[-1200:]}")
    return r


def source(name):
    for d in RAWS:
        if os.path.exists(os.path.join(d, name)):
            return os.path.join(d, name)
    sys.exit(f"{name} not found in {RAWS}: download it from the B-roll share first")


def probe(src):
    v = json.loads(run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-print_format", "json", "-show_streams", src]).stdout)["streams"][0]
    rot = next((abs(s["rotation"]) for s in v.get("side_data_list", []) if "rotation" in s), 0)
    w, h = (v["height"], v["width"]) if rot in (90, 270) else (v["width"], v["height"])
    return dict(w=w, h=h, hlg=v.get("color_transfer") == "arib-std-b67")


def conform(s, dur, out, W, H, fps):
    """The shot as a W x H, SDR, constant-frame-rate clip with a short handle before the in point."""
    src, z, speed = source(s["src"]), s.get("z", 1.0), s.get("speed", 1.0)
    m, lead = probe(src), min(HANDLE, s["t"] / speed)
    cw = min(m["w"], m["h"] * W / H) / z
    ch = cw * H / W
    x = min(max(s.get("px", 0.5) * m["w"] - cw / 2, 0), m["w"] - cw)
    y = min(max(s.get("yc", 0.5) * m["h"] - ch / 2, 0), m["h"] - ch)
    cw, ch, x, y = (int(v) // 2 * 2 for v in (cw, ch, x, y))
    vf = [f"setpts=(PTS-STARTPTS)/{speed}", f"fps={fps}", f"crop={cw}:{ch}:{x}:{y}", f"scale={W}:{H}:flags=lanczos"]
    if m["hlg"]:
        vf.append(f"zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl={s.get('nits', 203)},format=gbrpf32le,"
                  f"zscale=p=bt709,tonemap=tonemap={s.get('curve', 'hable')}:desat=0,zscale=t=bt709:m=bt709:r=tv")
    vf = ",".join(vf + ["format=yuv420p"])
    for i, b in enumerate(s.get("soften", [])):
        at = lambda k: f"{b[k]}+({b.get('v' + k, 0)})*(t-{lead:.4f})"
        vf += (f",split[a{i}][b{i}];[b{i}]crop={b['w']}:{b['h']}:'{at('x')}':'{at('y')}',gblur=sigma={b.get('sigma', 8)}[c{i}];"
               f"[a{i}][c{i}]overlay='{at('x')}':'{at('y')}'")
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['t'] - lead * speed:.4f}", "-t", f"{(dur + lead + 0.3) * speed:.4f}", "-i", src,
         "-an", "-filter_complex", f"[0:v]{vf},format=yuv420p[v]", "-map", "[v]", "-c:v", "libx264", "-preset", "medium", "-crf", "14",
         "-r", str(fps), "-g", str(fps // 2), "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
         "-movflags", "+faststart", "-map_metadata", "-1", out])
    return lead


def main():
    slug = next(a for a in sys.argv[1:] if not a.startswith("-"))
    D = os.path.join(HERE, slug)
    P = json.load(open(os.path.join(D, "plan.json")))
    (W, H), fps, cuts = P["size"], P["fps"], P["cuts"]
    for sub in ("assets/clips", "assets/audio", "renders", ".cache"):
        os.makedirs(os.path.join(D, sub), exist_ok=True)

    # the reference's own sound, stream-copied
    bgm = os.path.join(D, "assets", "audio", "bgm.m4a")
    if not os.path.exists(bgm):
        ref = os.path.join(D, ".cache", "ref.mp4")
        if not os.path.exists(ref):
            run(["yt-dlp", "-q", "-o", ref, "-f", "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b", "--merge-output-format", "mp4", P["reference"]])
        run(["ffmpeg", "-v", "error", "-y", "-i", ref, "-vn", "-c:a", "copy", "-map_metadata", "-1", bgm])

    # the clips, rebuilt only when their entry changes
    cache_p = os.path.join(D, ".cache", "clips.json")
    cache = json.load(open(cache_p)) if os.path.exists(cache_p) else {}
    vids = []
    for i, (s, a, b) in enumerate(zip(P["shots"], cuts, cuts[1:]), 1):
        out, dur = os.path.join(D, "assets", "clips", f"s{i}.mp4"), (b - a) / fps
        key = json.dumps([{k: v for k, v in s.items() if k not in ("what", "grading")}, dur, W, H, fps])
        if cache.get(str(i), [None])[0] != key or not os.path.exists(out):
            cache[str(i)] = [key, conform(s, dur, out, W, H, fps)]
            json.dump(cache, open(cache_p, "w"))
            print(f"  s{i}: {s['src']} from {s['t']} s, {b - a} frames")
        vids.append(f'      <video id="s{i}" class="clip shot" src="assets/clips/s{i}.mp4" data-start="{a / fps:.6f}" data-duration="{dur:.6f}" '
                    f'data-media-start="{cache[str(i)][1]:.6f}" data-track-index="0" muted playsinline></video>')

    svg = open(os.path.join(D, "title.svg")).read().strip()
    total = cuts[-1] / fps
    svg = re.sub(r'<svg xmlns="[^"]+"', f'<svg id="title" class="clip" data-start="0" data-duration="{total:.6f}" data-track-index="1"', svg)
    html = f"""<!DOCTYPE html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width={W}, height={H}">
    <title>{P['name']}</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      .shot, #title {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; }}
      .shot {{ object-fit: cover; }}
      #title {{ z-index: 5; pointer-events: none; }}
    </style>
  </head>
  <body>
    <!-- {P['name']}, after {P['reference']} (built by ../tools/build_reel.py from plan.json).
         Hard cuts on the reference's frames {', '.join(map(str, cuts[1:-1]))}; one static title, traced from the reel. -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total:.6f}" data-width="{W}" data-height="{H}" data-fps="{fps}">
{chr(10).join(vids)}
      {svg}
      <audio id="bgm" src="assets/audio/bgm.m4a" data-start="0" data-duration="{total:.6f}" data-volume="1" data-track-index="2"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
    open(os.path.join(D, "index.html"), "w").write(html)
    json.dump({"id": P["id"], "name": P["name"]}, open(os.path.join(D, "meta.json"), "w"))
    hf = mv.hf_cmd()
    for i, s in enumerate(P["shots"], 1):
        if s.get("grading"):
            run(hf + ["media-treatment", "--selector", f"#s{i}", "--grading", json.dumps(s["grading"]), "--apply", "--json"], cwd=D)
    r = subprocess.run(hf + ["check", "--json"], cwd=D, capture_output=True, text=True)
    try:
        c = json.loads(r.stdout[r.stdout.index("{"):])
    except ValueError:
        sys.exit("check gave no report:\n" + r.stdout[-800:] + r.stderr[-800:])
    json.dump(c, open(os.path.join(D, ".cache", "check.json"), "w"), indent=1)
    print("  check ok:", c.get("ok"))
    if not c.get("ok"):
        sys.exit("check failed, see .cache/check.json")
    if "--no-render" not in sys.argv:
        out = os.path.join(D, "renders", P["file"])
        run(hf + ["render", "--quality", "looks", "-o", out], cwd=D)
        print("  rendered", out)


if __name__ == "__main__":
    main()
