#!/usr/bin/env python3
"""Pulkit "Flow State" (v2, horizontal): a 2026 recap on Pulkit's own footage, after @artzenmedia's reel
(https://www.instagram.com/reel/DhNuUnWgc9H/: the editor at his desk with clip rectangles aligned around him) and
@ethanjcoyne's (https://www.instagram.com/reel/DhJ4DL9AIYn/: the clips popping in, the type, the cut to a montage).

    python3 tools/build.py               prepare the media, write index.html, add the grain, check, render renders/pulkit-flow.mp4
    python3 tools/build.py --no-render   everything but the render

Opening (0 - 6.93 s): IMG_7071 from 20.5 s (headphones on, typing at the counter) as a 16:9 slice of the 4K portrait
frame. Fourteen clip rectangles from his year sit in fixed slots around him (tools/plan.json `slots`, laid out after the
desk reel: 200-420 px wide, plain or with a film-gate frame, one in front of him); each pops in over 0.1 s, then swaps
to another clip every 1.5-2.4 s with a quick cross-fade. Pulkit is cut out (`hyperframes remove-background`) so the
slots behind him stay behind him. One very slow push moves plate, clips and cutout together. "2026" across the middle.
On the music's build (6.93 s, the reference's own cut) it cuts to a montage, one clip a beat (0.42 s), under
"entering 2027 flow state" with "flow state" in italics. No colour grading: the footage as shot, with fine grain (and a
faint film texture on the opening) from the HyperFrames media treatment. Render-time motion blur is on.

Footage: ../pulkit-broll (catalogue; library clips for the slots) and the original downloads ($PULKIT_RAW or
../pulkit-broll/.cache/originals) for the full-frame shots. Nothing under assets/ is in git.
"""
import json, os, random, shutil, subprocess, sys, zlib

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(HERE)
BROLL = os.path.join(REPO, "pulkit-broll")
sys.path.insert(0, os.path.join(BROLL, "tools"))
import make_video as mv                                     # hf_cmd, run

FPS = 60
RAW = os.environ.get("PULKIT_RAW", os.path.join(BROLL, ".cache", "originals"))
LIB = os.path.join(BROLL, "assets", "clips")
FONT_DIRS = [os.path.join(HERE, "fonts"), os.path.join(BROLL, "assets", "fonts")]
REF_AUDIO = "assets/audio/bgm.m4a"                          # the references' shared track (12.84 s)
REF_URL = "https://www.instagram.com/reel/DhJ4DL9AIYn/"

GRAIN_OPEN = {"details": {"vignette": 0, "grain": 0.2, "grainSize": 0.3, "grainRoughness": 0.65},
              "effects": {"filmArtifacts": 0.12}}           # the opening: the grain and faint film texture the client liked
GRAIN_MONT = {"details": {"vignette": 0, "grain": 0.12, "grainSize": 0.25, "grainRoughness": 0.6}}


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        sys.exit(f"failed: {' '.join(cmd[:6])} ...\n{r.stderr[-1200:]}")
    return r


def probe(src):
    p = json.loads(run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", src]).stdout)
    v = next(s for s in p["streams"] if s["codec_type"] == "video")
    w, h, rot = v["width"], v["height"], 0
    for sd in v.get("side_data_list", []):
        rot = sd.get("rotation", rot)
    if abs(rot) in (90, 270):
        w, h = h, w
    n, d = v["avg_frame_rate"].split("/")
    tr = v.get("color_transfer")
    return dict(w=w, h=h, fps=float(n) / float(d), hlg=tr in ("arib-std-b67", "smpte2084"),
                tin="arib-std-b67" if tr == "arib-std-b67" else "smpte2084",
                full=v.get("pix_fmt", "").startswith("yuvj") or v.get("color_range") == "pc")


def source_for(clip):
    """The original download when there is one (4K HLG for most), else the library clip."""
    stem = os.path.splitext(clip)[0]
    if os.path.isdir(RAW):
        for f in sorted(os.listdir(RAW)):
            if os.path.splitext(f)[0] == stem:
                return os.path.join(RAW, f)
    return os.path.join(LIB, clip)


def conform(src, t, dur, out, w, h, z=1.0, yc=0.5, px=0.5, crf=15, fps_cap=60):
    """A w x h SDR rendition of [t, t+dur) of `src`: the w:h slice of the frame at (px, yc), zoomed by z."""
    m = probe(src)
    ar = w / h
    if m["w"] / m["h"] > ar:
        ch = m["h"] / z
        cw = ch * ar
    else:
        cw = m["w"] / z
        ch = cw / ar
    x0 = min(max(px * m["w"] - cw / 2, 0), m["w"] - cw)
    y0 = min(max(yc * m["h"] - ch / 2, 0), m["h"] - ch)
    cw, ch, x0, y0 = int(cw) // 2 * 2, int(ch) // 2 * 2, int(x0) // 2 * 2, int(y0) // 2 * 2
    rng = ":in_range=full:out_range=tv" if (m["full"] and not m["hlg"]) else ""
    vf = f"crop={cw}:{ch}:{x0}:{y0},scale={w}:{h}:flags=lanczos{rng}"
    if w / cw > 1.15:
        vf += ",unsharp=5:5:0.35:5:5:0.0"                  # a light lift for slices upscaled from 1080p sources
    if m["hlg"]:
        vf += (f",zscale=tin={m['tin']}:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,"
               f"zscale=p=bt709,tonemap=tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv")
    vf += ",format=yuv420p"
    fps = min(fps_cap, 60 if m["fps"] >= 45 else 30)
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", src, "-t", f"{dur:.3f}", "-map", "0:v:0", "-an", "-vf", vf,
         "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", "-fps_mode", "cfr", "-r", str(fps),
         "-g", str(max(2, fps // 2)), "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
         "-color_range", "tv", "-movflags", "+faststart", "-map_metadata", "-1", out])


def cached(name, key, make):
    """Rebuild `name` (in .cache/media.json) only when its parameters change."""
    cache_p = os.path.join(HERE, ".cache", "media.json")
    cache = json.load(open(cache_p)) if os.path.exists(cache_p) else {}
    out = os.path.join(HERE, "assets", name)
    if cache.get(name) != key or not os.path.exists(out):
        make(out)
        cache[name] = key
        json.dump(cache, open(cache_p, "w"), indent=0)
        return True
    return False


def font_path(name):
    for d in FONT_DIRS:
        if os.path.exists(os.path.join(d, name)):
            return os.path.join(d, name)
    sys.exit(f"font {name} not found in {FONT_DIRS}")


# ---------------------------------------------------------------- the clip slots
def plan_slots(P, segs, used):
    """Each slot's clips: popped in at a seeded time, then swapped every 1.5-2.4 s until the cut. Clips are drawn
    from the library without repeats (the opening plate's own scene and the montage's moments are left out)."""
    T, CUT = P["tiles"], P["cut"]
    rnd = random.Random(T["seed"])
    pool = [s for s in segs if s["id"] not in used and not s["id"].startswith("kitchen-podcast") and s["out"] - s["in"] >= 2.0]
    rnd.shuffle(pool)
    slots = [dict(s) for s in P["slots"]]
    order = list(range(len(slots)))
    rnd.shuffle(order)
    n = len(slots)
    for rank, i in enumerate(order):                        # pop times: spread over pop_from..pop_to in a shuffled order
        slots[i]["pop"] = round(T["pop_from"] + (T["pop_to"] - T["pop_from"]) * (rank + rnd.random() * 0.6) / n, 4)
    k = 0
    for s in slots:
        times, t = [s["pop"]], max(T["first_swap"], s["pop"] + 1.0) + rnd.uniform(0, 0.8)
        while t < CUT - 0.5:
            times.append(round(t, 4))
            t += rnd.uniform(*T["swap_every"])
        s["clips"] = []
        for j, start in enumerate(times):
            end = times[j + 1] + T["swap_fade"] if j + 1 < len(times) else CUT
            seg = pool[k % len(pool)]
            k += 1
            s["clips"].append(dict(seg=seg, start=start, end=round(end, 4)))
    return slots


def main():
    P = json.load(open(os.path.join(HERE, "tools", "plan.json")))
    segs = json.load(open(os.path.join(BROLL, "catalog", "segments.json")))["segments"]
    S = {s["id"]: s for s in segs}
    W, H = P["size"]
    TOTAL, CUT, BEAT = P["total"], P["cut"], P["beat"]
    for sub in ("assets/clips", "assets/tiles", "assets/fonts", "assets/audio", "renders", ".cache"):
        os.makedirs(os.path.join(HERE, sub), exist_ok=True)

    # --- the opening plate (16:9 slice of IMG_7071) and its cutout
    b = P["base"]
    made = cached("clips/base_h.mp4", json.dumps([b["clip"], b["t"], b["dur"], b["yc"], W, H]),
                  lambda out: conform(source_for(b["clip"] + ".mov"), b["t"], b["dur"], out, W, H, yc=b["yc"], crf=14, fps_cap=30))
    cut_p = os.path.join(HERE, "assets", "clips", "cutout_h.webm")
    if made or not os.path.exists(cut_p):
        r = mv.run(mv.hf_cmd() + ["remove-background", os.path.join(HERE, "assets", "clips", "base_h.mp4"), "-o", cut_p,
                                  "--quality", "best", "--json"], cwd=HERE)
        if r.returncode:
            sys.exit("remove-background failed:\n" + r.stdout[-1500:] + r.stderr[-800:])
        print("  cutout made")

    # --- the montage: one clip a beat from the cut, the last one holds to the end
    shots, t = [], CUT
    for k, m in enumerate(P["montage"], 1):
        end = TOTAL if k == len(P["montage"]) else round(CUT + k * P["montage_beats"] * BEAT, 4)
        seg = S[m["seg"]]
        name = f"clips/m{k:02d}.mp4"
        if cached(name, json.dumps([seg["clip"], m["t"], round(end - t, 3), m.get("z", 1), m.get("yc", 0.5), m.get("px", 0.5), W, H]),
                  lambda out: conform(source_for(seg["clip"]), m["t"] - 0.1, end - t + 0.3, out, W, H, z=m.get("z", 1.0),
                                      yc=m.get("yc", 0.5), px=m.get("px", 0.5))):
            print(f"  conformed {name}  {m['seg']}")
        shots.append(dict(k=k, name=name, seg=m["seg"], start=round(t, 4), dur=round(end - t, 4)))
        t = end

    # --- the clip slots
    used = {"kitchen-podcast-session"} | {m["seg"] for m in P["montage"]}
    slots = plan_slots(P, segs, used)
    gs = P["tiles"]["grain_scale"]
    for s in slots:
        for j, c in enumerate(s["clips"]):
            seg = c["seg"]
            dur = c["end"] - c["start"] + 0.2
            span = max(0.0, seg["out"] - seg["in"] - dur)
            off = seg["in"] + (zlib.crc32(f"{seg['id']}|{s['id']}|{j}".encode()) % 1000) / 1000 * span
            w2, h2 = round(s["w"] * gs / 2) * 2, round(s["h"] * gs / 2) * 2
            c["file"] = f"tiles/{s['id']}_{j}.mp4"
            cached(c["file"], json.dumps([seg["clip"], round(off, 3), round(dur, 3), w2, h2]),
                   lambda out: conform(os.path.join(LIB, seg["clip"]), off, dur, out, w2, h2, yc=0.42, crf=20, fps_cap=30))
    json.dump([{**s, "clips": [{**c, "seg": c["seg"]["id"]} for c in s["clips"]]} for s in slots],
              open(os.path.join(HERE, ".cache", "slots_plan.json"), "w"), indent=0)
    print(f"  slots: {len(slots)}, clips: {sum(len(s['clips']) for s in slots)}")

    # --- fonts and music
    ty = P["type"]
    for f in (ty["font"], ty["italic_font"]):
        shutil.copyfile(font_path(f), os.path.join(HERE, "assets", "fonts", f))
    if not os.path.exists(os.path.join(HERE, REF_AUDIO)):
        ref = os.path.join(HERE, ".cache", "ref1.mp4")
        if not os.path.exists(ref):
            run(["yt-dlp", "-q", "-o", ref, "-f", "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b", "--merge-output-format", "mp4", REF_URL])
        run(["ffmpeg", "-v", "error", "-y", "-i", ref, "-vn", "-c:a", "copy", os.path.join(HERE, REF_AUDIO)])

    # --- markup
    T = P["tiles"]
    back, front, tl = [], [], []
    for s in slots:
        media = []
        for j, c in enumerate(s["clips"]):
            vid = f'<video id="{s["id"]}v{j}" class="clip tile-media" src="assets/{c["file"]}" data-start="{c["start"]:.4f}" ' \
                  f'data-duration="{c["end"] - c["start"]:.4f}" data-media-start="0" muted playsinline></video>'
            media.append(vid if j == 0 else f'<div id="{s["id"]}w{j}" class="swap">{vid}</div>')
            if j:
                tl.append(f'      tl.fromTo("#{s["id"]}w{j}", {{ opacity: 0 }}, {{ opacity: 1, duration: {T["swap_fade"]}, ease: "none", '
                          f'immediateRender: true }}, {c["start"]:.4f});')
        gate = '<div class="gate"></div>' if s["style"] == "gate" else ""
        html = (f'        <div id="{s["id"]}" class="tile {s["style"]}" style="left:{s["x"]}px; top:{s["y"]}px; width:{s["w"]}px; '
                f'height:{s["h"]}px;">{"".join(media)}{gate}</div>')
        (front if s.get("front") else back).append(html)
        tl.append(f'      tl.fromTo("#{s["id"]}", {{ opacity: 0, scale: 0.92 }}, {{ opacity: 1, scale: 1, duration: {T["pop_dur"]}, '
                  f'ease: "power2.out", immediateRender: true }}, {s["pop"]:.4f});')
    Z = P["zoom"]
    tl.append(f'      tl.fromTo("#world", {{ scale: 1 }}, {{ scale: {Z["to"]}, duration: {CUT:.4f}, ease: "sine.inOut" }}, 0);')

    mont = "\n".join(
        f'      <video id="m{s["k"]:02d}" class="clip full" src="assets/{s["name"]}" data-start="{s["start"]:.4f}" '
        f'data-duration="{s["dur"]:.4f}" data-media-start="0.1" muted playsinline></video>' for s in shots)
    ot, et = P["open_text"], P["end_text"]
    index = f"""<!doctype html>
<html lang="en" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "heros"; src: url("assets/fonts/{ty['font']}"); }}
      @font-face {{ font-family: "heros-bi"; src: url("assets/fonts/{ty['italic_font']}"); }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: #000; }}
      #world {{ position: absolute; inset: 0; transform-origin: {Z['origin'][0] * 100:.0f}% {Z['origin'][1] * 100:.0f}%; z-index: 1; }}
      .full {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
      #base {{ z-index: 1; }}
      #back {{ position: absolute; inset: 0; z-index: 2; }}
      #cutout {{ z-index: 3; }}
      #front {{ position: absolute; inset: 0; z-index: 4; }}
      .tile {{ position: absolute; overflow: hidden; box-shadow: 0 10px 26px rgba(0,0,0,0.38), 0 2px 6px rgba(0,0,0,0.3); }}
      .tile.plain {{ outline: 1px solid rgba(0,0,0,0.35); }}
      .tile.gate {{ border-radius: 12px; }}
      .tile .gate {{ position: absolute; inset: 0; border-radius: 12px; pointer-events: none;
                     box-shadow: inset 0 0 0 4px rgba(8,8,8,0.92), inset 0 0 26px rgba(0,0,0,0.55); }}
      .swap {{ position: absolute; inset: 0; }}
      .tile-media {{ position: absolute; left: 0; top: 0; width: 100%; height: 100%; object-fit: cover; }}
      #montage {{ position: absolute; inset: 0; z-index: 5; }}
      .word {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; z-index: 6; pointer-events: none; }}
      .word span {{ position: absolute; left: 50%; transform: translate(-50%, -50%); font-family: heros; font-size: {ty['size']}px;
                    letter-spacing: {ty['track']}em; line-height: 1; color: #fff; white-space: nowrap;
                    text-shadow: 0 2px 18px rgba(0,0,0,0.34), 0 0 3px rgba(0,0,0,0.22); }}
      .word i {{ font-family: heros-bi; font-style: normal; }}
    </style>
  </head>
  <body>
    <!-- Pulkit "Flow State" v2 (written by tools/build.py from tools/plan.json). {W}x{H}, {FPS} fps, {TOTAL:.2f} s. -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.4f}" data-width="{W}" data-height="{H}"
         data-fps="{FPS}" data-motion-blur="on">
      <div id="world">
        <video id="base" class="clip full" src="assets/clips/base_h.mp4" data-start="0" data-duration="{CUT:.4f}" data-media-start="0" muted playsinline></video>
        <div id="back" data-layout-allow-overlap data-layout-allow-overflow>
{chr(10).join(back)}
        </div>
        <video id="cutout" class="clip full" src="assets/clips/cutout_h.webm" data-start="0" data-duration="{CUT:.4f}" data-media-start="0"
               muted playsinline data-layout-allow-occlusion></video>
        <div id="front" data-layout-allow-overlap data-layout-allow-overflow>
{chr(10).join(front)}
        </div>
      </div>
      <div id="open-text" class="clip word" data-start="0" data-duration="{CUT:.4f}"><span style="top:{ot['y']}px">{ot['text']}</span></div>
      <div id="montage">
{mont}
      </div>
      <div id="end-text" class="clip word" data-start="{CUT:.4f}" data-duration="{TOTAL - CUT:.4f}"><span style="top:{et['y']}px">{et['plain']}<i>{et['italic']}</i></span></div>
      <audio id="bgm" src="{REF_AUDIO}" data-start="0" data-duration="{TOTAL:.4f}" data-track-index="9" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(tl)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(index)
    json.dump({"id": "pulkit-flow", "name": "pulkit-flow"}, open(os.path.join(HERE, "meta.json"), "w"))
    print(f"project written: {len(shots)} montage shots, {len(slots)} slots")

    # --- grain only (HyperFrames media treatment): no colour grading
    hf = mv.hf_cmd()
    jobs = [("#base", GRAIN_OPEN), ("#cutout", GRAIN_OPEN), (".tile-media", GRAIN_OPEN)]
    jobs += [(f"#m{s['k']:02d}", GRAIN_MONT) for s in shots]
    for sel, g in jobs:
        r = mv.run(hf + ["media-treatment", "--selector", sel, "--grading", json.dumps(g), "--apply", "--json"], cwd=HERE)
        if r.returncode:
            sys.exit(f"grain on {sel} failed:\n{r.stdout[-800:]}{r.stderr[-800:]}")
    print("grain on", len(jobs), "selections")

    r = mv.run(hf + ["check", "--json"], cwd=HERE)
    try:
        chk = json.loads(r.stdout)
        print("check ok:", chk.get("ok"))
        for f in (chk.get("findings") or chk.get("errors") or [])[:12]:
            print("   ", str(f)[:240])
    except Exception:
        print("check output:", r.stdout[-1500:], r.stderr[-500:])

    if "--no-render" in sys.argv:
        return
    out = os.path.join(HERE, "renders", "pulkit-flow.mp4")
    r = mv.run(hf + ["render", "--quality", "looks", "-o", out], cwd=HERE)
    if r.returncode or not os.path.exists(out):
        sys.exit("render failed:\n" + r.stdout[-2000:] + r.stderr[-1000:])
    print("rendered", out)


if __name__ == "__main__":
    main()
