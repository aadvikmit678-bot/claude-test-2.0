#!/usr/bin/env python3
"""Pulkit "Flow State": a vertical 2026 recap on Pulkit's own footage, after @ethanjcoyne's reel
(https://www.instagram.com/reel/DhJ4DL9AIYn/) and @artzenmedia's (https://www.instagram.com/reel/DhNuUnWgc9H/).

    python3 tools/build.py               prepare the media, write index.html, grade, check, render renders/pulkit-flow.mp4
    python3 tools/build.py --no-render   everything but the render

Opening (0 - 6.93 s): IMG_7071 full frame (Pulkit at the kitchen counter, putting his headphones on). A burst of small
clips from his year pops in BEHIND him (he is cut out with `hyperframes remove-background`, assets/clips/cutout.webm):
each fades in over 0.1 s, the field zooms toward the camera and settles into a very slow drift, the bigger ones cross-fade
to another clip, and they thin out until about a dozen are left. "2026" sits dead centre; the plate and the cutout share
one very slow push; fine film grain and texture on the footage. On the music's build (6.93 s, the reference's own cut) it
cuts to seven B-roll shots of two beats each (0.84 s; the reference cuts every 0.1 s) under "Entering 2027 with Flow
State". Music: the track both references use. Render-time motion blur is on (root `data-motion-blur`).

Plan: tools/plan.json. Footage: ../pulkit-broll (catalogue, library clips for the tiles) and the original downloads
($PULKIT_RAW or ../pulkit-broll/.cache/originals) for the full-frame shots. Nothing under assets/ is in git.
"""
import json, math, os, random, shutil, subprocess, sys, zlib

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(HERE)
BROLL = os.path.join(REPO, "pulkit-broll")
sys.path.insert(0, os.path.join(BROLL, "tools"))
import make_video as mv                                     # hf_cmd, run

W, H, FPS = 1080, 1920, 60
RAW = os.environ.get("PULKIT_RAW", os.path.join(BROLL, ".cache", "originals"))
LIB = os.path.join(BROLL, "assets", "clips")
FONT_SRC = os.path.join(BROLL, "assets", "fonts")
REF_AUDIO = "assets/audio/bgm.m4a"                          # the references' shared track (12.84 s), from @ethanjcoyne's reel

# the film look (HyperFrames media treatment). Tone and colour come from per-channel curves fitted to the references
# (fit_rgb: our frames -> theirs, quantile by quantile, part of the way): lifted blacks, their green-teal balance, their
# contrast. On top: a little more saturation (theirs is about 30% richer), a light split tone, fine grain.
REF1, REF2 = ".cache/ref1.mp4", ".cache/ref2.mp4"           # @ethanjcoyne's and @artzenmedia's reels (fetched if missing)
REF_URLS = {REF1: "https://www.instagram.com/reel/DhJ4DL9AIYn/", REF2: "https://www.instagram.com/reel/DhNuUnWgc9H/"}
FIT_ALPHA = 0.6
OPEN_ALPHA, MONT_ALPHA = 0.85, 0.75                         # the opening goes most of the way to the desk reel's look
LOOK = {
    "adjust": {"saturation": 0.08, "vibrance": 0.04},
    "wheels": {"shadows": {"hue": 190, "amount": 0.06, "level": 0}, "midtones": {"hue": 0, "amount": 0, "level": 0},
               "highlights": {"hue": 38, "amount": 0.05, "level": 0}},
    "details": {"vignette": 0, "grain": 0.12, "grainSize": 0.25, "grainRoughness": 0.6},
}
OPEN_TEXTURE = {"details": {"grain": 0.2, "grainSize": 0.3, "grainRoughness": 0.65},
                "effects": {"filmArtifacts": 0.12}}        # the opening: cinematic grain and film texture, kept faint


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


def conform(src, t, dur, out, w, h, z=1.0, yc=0.5, px=0.5, crf=15, fps_cap=60, still=False):
    """A w x h SDR rendition of [t, t+dur) of `src`: cover-cropped to w:h, zoomed by z about (px, yc)."""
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
        vf += ",unsharp=5:5:0.35:5:5:0.0"
    if m["hlg"]:
        vf += (f",zscale=tin={m['tin']}:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,"
               f"zscale=p=bt709,tonemap=tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv")
    if still:
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", src, "-frames:v", "1", "-vf", vf, "-q:v", "3", out])
        return
    vf += ",format=yuv420p"
    fps = min(fps_cap, 60 if m["fps"] >= 45 else 30)
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", src, "-t", f"{dur:.3f}", "-map", "0:v:0", "-an", "-vf", vf,
         "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", "-fps_mode", "cfr", "-r", str(fps),
         "-g", str(max(2, fps // 2)), "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
         "-color_range", "tv", "-movflags", "+faststart", "-map_metadata", "-1", out])


def mean_luma(path, t=None):
    args = ["ffmpeg", "-v", "error"] + (["-ss", f"{t:.3f}"] if t is not None else []) + \
           ["-i", path, "-frames:v", "1", "-vf", "scale=64:-2,format=gray", "-f", "rawvideo", "-"]
    b = subprocess.run(args, capture_output=True).stdout
    return sum(b) / max(1, len(b))


def frames_rgb(path, times, w=270, h=480):
    import numpy as np
    out = []
    for t in times:
        b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-vf",
                            f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}", "-f", "rawvideo",
                            "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(b) == w * h * 3:
            out.append(np.frombuffer(b, dtype=np.uint8).reshape(-1, 3).astype(float) / 255)
    return np.concatenate(out)


def fit_rgb(ours, ref, alpha=FIT_ALPHA):
    """Per-channel tone curves taking our pixels part of the way to the reference's, quantile by quantile; monotone,
    slopes within [0.35, 2] so nothing bands; ends on the reference's own (lifted) black and white points."""
    import numpy as np
    Q = [0.01, 0.05, 0.15, 0.3, 0.5, 0.7, 0.85, 0.95, 0.99]
    curves = {"master": [[0, 0], [1, 1]]}
    for i, c in enumerate(("red", "green", "blue")):
        xs, ys = np.quantile(ours[:, i], Q), np.quantile(ref[:, i], Q)
        ys = xs + alpha * (ys - xs)
        pts = [(0.0, alpha * float(np.quantile(ref[:, i], 0.005)))]
        pts += [(float(x), float(y)) for x, y in zip(xs, ys) if 0.02 < x < 0.98]
        pts.append((1.0, 1 - alpha * (1 - float(np.quantile(ref[:, i], 0.998)))))
        out = [pts[0]]
        for x, y in pts[1:]:
            px, py = out[-1]
            if x - px < 0.02:
                continue
            out.append((x, min(max(y, py + 0.35 * (x - px)), py + 2.0 * (x - px), 1.0)))
        curves[c] = [[round(x, 4), round(y, 4)] for x, y in out]
    return curves


def look(curves=None, texture=False):
    g = json.loads(json.dumps(LOOK))
    if curves:
        g["curves"] = curves
    if texture:
        g["details"].update(OPEN_TEXTURE["details"])
        g["effects"] = dict(OPEN_TEXTURE["effects"])
    return g


# ---------------------------------------------------------------- the tile field
def plan_tiles(P, segs, used):
    """Seeded layout of the popping clips: sizes, aspect ratios, places around (and partly behind) Pulkit, pop and fade
    times, which ones are video and which cross-fade to a second clip."""
    T = P["tiles"]
    rnd = random.Random(T["seed"])
    pool = [s for s in segs if s["id"] not in used and not s["id"].startswith("kitchen-podcast")
            and s["out"] - s["in"] >= 1.2]
    rnd.shuffle(pool)
    subject = (450, 540, 1010, 1080)                        # Pulkit at the counter (cutout bbox over the opening)
    face = (560, 540, 800, 740)
    text = (330, 880, 750, 1045)                            # keep "2026" on clean plate
    aspects = [(16, 9)] * 5 + [(9, 16)] * 3 + [(4, 3)] * 2 + [(1, 1)] + [(3, 4)]

    def inter(a, b):
        return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))

    tiles, n = [], T["count"]
    for i in range(n):
        for _ in range(4000):
            aw, ah = rnd.choice(aspects)
            if rnd.random() < T["big_share"]:
                w = rnd.uniform(T["max_w"], T["big_w"])
            else:
                w = math.exp(rnd.uniform(math.log(T["min_w"]), math.log(T["max_w"])))
            h = w * ah / aw
            if ah > aw:                                     # portrait tiles: keep them about as tall as wide ones
                w, h = w * 0.75, h * 0.75
            x = rnd.uniform(-0.18 * w, W - 0.82 * w)
            y = rnd.uniform(40, H - 60 - h)
            box = (x, y, x + w, y + h)
            area = w * h
            if inter(box, face) > 0 or inter(box, text) > 0:
                continue
            if inter(box, subject) > 0.45 * area:            # mostly hidden behind him: pointless
                continue
            if any(inter(box, (o["x"], o["y"], o["x"] + o["w"], o["y"] + o["h"])) > 0.55 * min(area, o["w"] * o["h"])
                   for o in tiles):
                continue
            break
        u = (i + rnd.random() * 0.9) / n
        t_pop = T["pop_from"] + (T["pop_to"] - T["pop_from"]) * u ** 1.7
        tiles.append(dict(i=i + 1, seg=pool[i % len(pool)], x=round(x), y=round(y), w=round(w), h=round(h),
                          aspect=(aw, ah), pop=round(t_pop, 4), video=w >= T["video_min_w"] or ah > aw and h >= 170))
    keep = set(rnd.sample(range(n), T["keep"]))
    order = [k for k in range(n) if k not in keep]
    rnd.shuffle(order)
    for j, k in enumerate(order):
        tiles[k]["out"] = round(T["fade_from"] + (T["fade_to"] - T["fade_from"]) * (j + rnd.random()) / len(order), 4)
    vids = [t for t in tiles if t["video"] and t.get("out", 99) - t["pop"] > 2.0]
    for t in rnd.sample(vids, min(T["switch"], len(vids))):
        end = t.get("out", P["cut"])
        t["switch"] = round(rnd.uniform(t["pop"] + 1.0, end - 0.6), 4)
        t["seg2"] = pool[(t["i"] + n) % len(pool)]
    return tiles


def tile_media(t, seg, start, dur, tag):
    """A tile's clip (video, 2x its size for the zoom) or still, cut from the library clip, cached by its parameters."""
    k = 2
    w, h = max(2, round(t["w"] * k / 2) * 2), max(2, round(t["h"] * k / 2) * 2)
    src = os.path.join(LIB, seg["clip"])
    span = max(0.0, seg["out"] - seg["in"] - dur)
    off = seg["in"] + (zlib.crc32(f"{seg['id']}|{tag}".encode()) % 1000) / 1000 * span if span > 0 else seg["in"]
    ext = "mp4" if t["video"] else "jpg"
    name = f"t{t['i']:02d}{tag}.{ext}"
    out = os.path.join(HERE, "assets", "tiles", name)
    key = json.dumps([seg["clip"], round(off, 3), round(dur, 3), w, h])
    cache_p = os.path.join(HERE, ".cache", "tiles.json")
    cache = json.load(open(cache_p)) if os.path.exists(cache_p) else {}
    if cache.get(name) != key or not os.path.exists(out):
        conform(src, off, dur, out, w, h, yc=0.45, crf=21, fps_cap=30, still=not t["video"])
        cache[name] = key
        json.dump(cache, open(cache_p, "w"), indent=0)
    return name


def main():
    P = json.load(open(os.path.join(HERE, "tools", "plan.json")))
    segs = json.load(open(os.path.join(BROLL, "catalog", "segments.json")))["segments"]
    S = {s["id"]: s for s in segs}
    for sub in ("assets/clips", "assets/tiles", "assets/fonts", "assets/audio", "renders", ".cache"):
        os.makedirs(os.path.join(HERE, sub), exist_ok=True)
    TOTAL, CUT, BEAT = P["total"], P["cut"], P["beat"]

    # --- the opening plate and its cutout (cutout: `hyperframes remove-background assets/clips/base.mp4`)
    base = os.path.join(HERE, "assets", "clips", "base.mp4")
    if not os.path.exists(base):
        b = P["base"]
        conform(source_for(b["clip"] + ".mov"), b["t"], b["dur"], base, W, H, fps_cap=30, crf=14)
    cut_p = os.path.join(HERE, "assets", "clips", "cutout.webm")
    if not os.path.exists(cut_p):
        r = mv.run(mv.hf_cmd() + ["remove-background", base, "-o", cut_p, "--quality", "best", "--json"], cwd=HERE)
        if r.returncode:
            sys.exit("remove-background failed:\n" + r.stdout[-1500:] + r.stderr[-800:])

    # --- the montage: two beats a shot from the cut
    shots, t = [], CUT
    for k, m in enumerate(P["montage"], 1):
        end = TOTAL if k == len(P["montage"]) else round(CUT + k * P["montage_beats"] * BEAT, 4)
        seg = S[m["seg"]]
        name = f"m{k}.mp4"
        out = os.path.join(HERE, "assets", "clips", name)
        key = json.dumps([seg["clip"], m["t"], round(end - t, 3), m.get("z", 1), m.get("yc", 0.5)])
        cache_p = os.path.join(HERE, ".cache", "montage.json")
        cache = json.load(open(cache_p)) if os.path.exists(cache_p) else {}
        if cache.get(name) != key or not os.path.exists(out):
            conform(source_for(seg["clip"]), m["t"] - 0.1, end - t + 0.3, out, W, H, z=m.get("z", 1.0), yc=m.get("yc", 0.5))
            cache[name] = key
            json.dump(cache, open(cache_p, "w"), indent=0)
            print(f"  conformed {name}  {m['seg']}")
        shots.append(dict(k=k, name=name, seg=m["seg"], start=round(t, 4), dur=round(end - t, 4)))
        t = end

    # --- the tile field
    used = {P["base"]["seg"]} | {m["seg"] for m in P["montage"]}
    tiles = plan_tiles(P, segs, used)
    for tl_ in tiles:
        end = tl_.get("out", CUT)
        first_end = tl_.get("switch", end) + 0.15
        tl_["file"] = tile_media(tl_, tl_["seg"], 0, first_end - tl_["pop"] + 0.2, "a")
        if "switch" in tl_:
            tl_["file2"] = tile_media(tl_, tl_["seg2"], 0, end - tl_["switch"] + 0.4, "b")
    json.dump([{k: (v["id"] if k in ("seg", "seg2") else v) for k, v in tl_.items()} for tl_ in tiles],
              open(os.path.join(HERE, ".cache", "tiles_plan.json"), "w"), indent=0)
    print(f"  tiles: {len(tiles)} ({sum(1 for x in tiles if x['video'])} video, {sum(1 for x in tiles if 'switch' in x)} switch)")

    # --- fonts and music
    shutil.copyfile(os.path.join(FONT_SRC, P["type"]["font"]), os.path.join(HERE, "assets", "fonts", P["type"]["font"]))
    if not os.path.exists(os.path.join(HERE, REF_AUDIO)):
        sys.exit(f"{REF_AUDIO} missing: extract the audio of https://www.instagram.com/reel/DhJ4DL9AIYn/ into it")

    # --- markup
    ty = P["type"]
    tile_html, tl = [], []
    for x in tiles:
        end = x.get("out", CUT)
        a_end = x.get("switch", end) + 0.15 if "switch" in x else end + (P["tiles"]["fade_dur"] if "out" in x else 0)
        inner = []
        if x["video"]:
            inner.append(f'<video id="tv{x["i"]:02d}a" class="clip tile-media" src="assets/tiles/{x["file"]}" data-start="{x["pop"]:.4f}" '
                         f'data-duration="{a_end - x["pop"]:.4f}" data-media-start="0" muted playsinline></video>')
        else:
            inner.append(f'<img id="tv{x["i"]:02d}a" class="clip tile-media" src="assets/tiles/{x["file"]}" data-start="{x["pop"]:.4f}" '
                         f'data-duration="{a_end - x["pop"]:.4f}" alt="" />')
        if "switch" in x:
            b_end = end + (P["tiles"]["fade_dur"] if "out" in x else 0)
            inner.append(f'<div id="tw{x["i"]:02d}b" class="tile-b"><video id="tv{x["i"]:02d}b" class="clip tile-media" '
                         f'src="assets/tiles/{x["file2"]}" data-start="{x["switch"]:.4f}" data-duration="{b_end - x["switch"]:.4f}" '
                         f'data-media-start="0" muted playsinline></video></div>')
        tile_html.append(f'        <div id="tw{x["i"]:02d}" class="tile" style="left:{x["x"]}px; top:{x["y"]}px; width:{x["w"]}px; '
                         f'height:{x["h"]}px;">{"".join(inner)}</div>')
        tl.append(f'      tl.fromTo("#tw{x["i"]:02d}", {{ opacity: 0, scale: 0.92 }}, {{ opacity: 1, scale: 1, duration: '
                  f'{P["tiles"]["pop_dur"]}, ease: "power2.out", immediateRender: true }}, {x["pop"]:.4f});')
        if "switch" in x:
            tl.append(f'      tl.fromTo("#tw{x["i"]:02d}b", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.13, ease: "none", '
                      f'immediateRender: true }}, {x["switch"]:.4f});')
        if "out" in x:
            tl.append(f'      tl.to("#tw{x["i"]:02d}", {{ opacity: 0, duration: {P["tiles"]["fade_dur"]}, ease: "power1.in" }}, {x["out"]:.4f});')

    Z = P["zoom"]
    tl.append(f'      tl.fromTo(["#plate", "#cut"], {{ scale: 1 }}, {{ scale: {Z["plate_to"]}, duration: {CUT:.4f}, ease: "sine.inOut" }}, 0);')
    steps = 70                                              # the tile field: fast settle + slow drift, sampled every 0.1 s

    def tz(s):
        return 1 + (Z["tiles_from"] - 1) * math.exp(-s / Z["tiles_settle"]) + Z["tiles_drift"] * s
    tl.append(f'      tl.set("#tiles", {{ scale: {tz(0):.5f} }}, 0);')
    for i in range(steps):
        a, b = CUT * i / steps, CUT * (i + 1) / steps
        tl.append(f'      tl.to("#tiles", {{ scale: {tz(b):.5f}, duration: {b - a:.5f}, ease: "none" }}, {a:.5f});')

    mont = "\n".join(
        f'      <video id="m{s["k"]}" class="clip full" src="assets/clips/{s["name"]}" data-start="{s["start"]:.4f}" '
        f'data-duration="{s["dur"]:.4f}" data-media-start="0.1" muted playsinline></video>' for s in shots)
    end_lines = "<br>".join(P["end_text"])
    index = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "heros"; src: url("assets/fonts/{ty['font']}"); }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: #000; }}
      .layer {{ position: absolute; inset: 0; transform-origin: 50% 46%; }}
      .full {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
      #tiles {{ z-index: 2; transform-origin: 62% 42%; }}
      #plate {{ z-index: 1; }}
      #cut {{ z-index: 3; }}
      .tile {{ position: absolute; overflow: hidden; }}
      .tile-b {{ position: absolute; inset: 0; }}
      .tile-media {{ position: absolute; left: 0; top: 0; width: 100%; height: 100%; object-fit: cover; }}
      .word {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; z-index: 6; pointer-events: none; }}
      .word span {{ position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%); font-family: heros;
                    font-size: {ty['size']}px; letter-spacing: {ty['track']}em; line-height: {ty['line']}; color: #fff;
                    text-align: center; white-space: nowrap; text-shadow: 0 2px 16px rgba(0,0,0,0.22); }}
      .mont {{ z-index: 4; }}
    </style>
  </head>
  <body>
    <!-- Pulkit "Flow State" (written by tools/build.py from tools/plan.json). 1080x1920, 60 fps, {TOTAL:.2f} s. -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.4f}" data-width="{W}" data-height="{H}"
         data-fps="{FPS}" data-motion-blur="on">
      <div id="plate" class="layer">
        <video id="base" class="clip full" src="assets/clips/base.mp4" data-start="0" data-duration="{CUT:.4f}" data-media-start="0" muted playsinline></video>
      </div>
      <div id="tiles" class="layer" data-layout-allow-overlap data-layout-allow-overflow>
{chr(10).join(tile_html)}
      </div>
      <div id="cut" class="layer">
        <video id="cutout" class="clip full" src="assets/clips/cutout.webm" data-start="0" data-duration="{CUT:.4f}" data-media-start="0"
               muted playsinline data-layout-allow-occlusion></video>
      </div>
      <div id="open-text" class="clip word" data-start="0" data-duration="{CUT:.4f}"><span>{P['open_text']}</span></div>
      <div id="montage" class="layer mont">
{mont}
      </div>
      <div id="end-text" class="clip word" data-start="{CUT:.4f}" data-duration="{TOTAL - CUT:.4f}"><span>{end_lines}</span></div>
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
    print(f"project written: {len(shots)} montage shots, {len(tiles)} tiles")

    # --- grade (HyperFrames media treatment): plate and cutout share one grade; each montage shot is balanced
    hf = mv.hf_cmd()
    import numpy as np
    for ref, url in REF_URLS.items():
        if not os.path.exists(os.path.join(HERE, ref)):
            run(["yt-dlp", "-q", "-o", os.path.join(HERE, ref), "-f", "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b",
                 "--merge-output-format", "mp4", url])
    r1, r2 = os.path.join(HERE, REF1), os.path.join(HERE, REF2)
    ref_open = frames_rgb(r2, (0.5, 2.5, 4.5, 6.5, 8.5, 10.5))     # an editor at his desk, indoors: the same kind of scene
    ref_mont = frames_rgb(r1, [7.0 + 0.35 * i for i in range(17)])
    base_curves = fit_rgb(frames_rgb(base, (0.5, 2.5, 4.5, 6.5)), ref_open, OPEN_ALPHA)
    jobs = [("#base", look(base_curves, texture=True)), ("#cutout", look(base_curves, texture=True))]
    pooled = []
    for s_ in shots:
        px = frames_rgb(os.path.join(HERE, "assets", "clips", s_["name"]), (0.15, 0.5, 0.85))
        pooled.append(px)
        jobs.append((f"#m{s_['k']}", look(fit_rgb(px, ref_mont, MONT_ALPHA))))
    jobs.append((".tile-media", look(fit_rgb(np.concatenate(pooled), ref_mont, MONT_ALPHA))))   # one call grades every tile
    json.dump({sel: g.get("curves") for sel, g in jobs}, open(os.path.join(HERE, ".cache", "curves.json"), "w"), indent=0)
    for sel, g in jobs:
        r = mv.run(hf + ["media-treatment", "--selector", sel, "--grading", json.dumps(g), "--apply", "--json"], cwd=HERE)
        if r.returncode:
            sys.exit(f"grading {sel} failed:\n{r.stdout[-800:]}{r.stderr[-800:]}")
    print("graded", len(jobs), "media")

    r = mv.run(hf + ["check", "--json"], cwd=HERE)
    try:
        chk = json.loads(r.stdout)
        print("check ok:", chk.get("ok"))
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
