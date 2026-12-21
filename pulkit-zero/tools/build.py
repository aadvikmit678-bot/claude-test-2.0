#!/usr/bin/env python3
"""Pulkit "Zero": the "if i lost it all ... I aint even Slept" reel rebuilt on Pulkit's own B-roll, horizontal.

    python3 tools/build.py               conform clips, write the project, grade, check, render renders/pulkit-zero.mp4 (+ muted)
    python3 tools/build.py --no-render   everything but the render
    python3 tools/build.py --long        the 10.7 s cut: one bar of the song's own intro before "if" (renders/pulkit-zero-10s.mp4)

Reference: https://www.instagram.com/reel/DgmZsFRs7nX/ (1916x1078, 24 fps, 177 frames). Every cut and every word lands on
the reference's own frame (tools/shotlist.json, `from` in 24 fps frames). The film renders at 1920x1080, 60 fps (house spec).

Footage: Pulkit's vertical B-roll (../pulkit-broll catalogue). Each shot is a 16:9 slice of the portrait frame, cut from the
ORIGINAL file (4K HLG where there is one, tone-mapped to SDR the same way as the library) so the slice stays sharp.
Originals are looked up in $PULKIT_RAW or ../pulkit-broll/.cache/originals (never in git).

Look (tools/grades.json): black and white until "Zero" (curves fitted to the reference shot by shot), the natural house
grade after it. "what would i do to become my best?" is four different B-rolls cut on hits of the music, with the
reference's 2-frame negative across "do"/"to" and a camera-flash pop on "become", "my best?" and the cut into "i'm". Type:
TeX Gyre Heros Bold (the house bold Helvetica) for the sans words, Pinyon Script ("Zero", "Slept") and Great Vibes ("I")
for the script words, which sit in difference blend so they cut black through the sans where they cross, as in the
reference. The end group settles from 110% to 100% about the frame centre on the reference's own curve.

Music: the reference reel's audio is the opening of "NOT DONE YET" by Tkandz. The 7.4 s cut uses the reel's own audio. The
--long cut (shotlist `intro`) plays the song from one bar earlier, from Apple's public 30 s preview of the track, at the
reel's level and with the reel's fade-out, and puts two black and white intro shots under that bar. Shutter clicks:
tools/sfx_cues.json, mixed into assets/audio/zero-ref-sfx.m4a (zero-long-sfx.m4a for --long) when that file exists.
"""
import json, math, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(HERE)
BROLL = os.path.join(REPO, "pulkit-broll")
sys.path.insert(0, os.path.join(BROLL, "tools"))
import make_video as mv                                     # hf_cmd, run

W, H, FPS = 1920, 1080, 60
REF_FPS = 24
REF_URL = "https://www.instagram.com/reel/DgmZsFRs7nX/"
RAW = os.environ.get("PULKIT_RAW", os.path.join(BROLL, ".cache", "originals"))
TOTAL = 7.40                                                # the reference's music runs 7.41 s; its last frame holds
SX, SY = W / 1916, H / 1078                                 # reference pixels -> ours
NEG = {"negative": True}                                    # a negative frame: the graded picture, inverted by its curves
LONG = "--long" in sys.argv                                 # the 10.7 s cut with the song's intro bar in front
OFF = 0                                                     # reference frames of intro before the reel's frame 0 (--long)
SONG_LOOKUP = "https://itunes.apple.com/lookup?id={}"       # public track lookup: its previewUrl is the 30 s preview


def ft(frame):
    """Reference frame -> seconds on our timeline, rounded DOWN to the microsecond, so nothing starts a hair after its frame."""
    return math.floor((frame + OFF) / REF_FPS * 1e6) / 1e6


def fs(frame):
    """Reference frame -> seconds on our timeline, exact (tween positions)."""
    return (frame + OFF) / REF_FPS


# ---------------------------------------------------------------- type (measured on the reference, in its 1916x1078 pixels)
FONTS = {"heros": ("texgyreheros-bold.otf", os.path.join(BROLL, "assets", "fonts", "texgyreheros-bold.otf")),
         "pinyon": ("PinyonScript-Regular.ttf", os.path.join(HERE, "fonts", "PinyonScript-Regular.ttf")),
         "vibes": ("GreatVibes-Regular.ttf", os.path.join(HERE, "fonts", "GreatVibes-Regular.ttf"))}
CENTRE = dict(size=97.3, track=-0.07, base=579, centre=959.5)   # ascender top 507, baseline 579, ink centred
CENTRE_WORDS = [  # word, first frame, end frame (exclusive), negative frame (black type over the inverted picture)
    ("if", 0, 5), ("i", 5, 9), ("lost", 9, 13), ("it", 13, 18), ("all", 18, 24), ("and i", 24, 28),
    ("what", 47, 52), ("would i", 52, 57), ("do", 57, 61), ("do", 61, 62, True), ("to", 62, 63, True), ("to", 63, 67),
    ("become", 67, 76), ("my", 76, 79), ("best?", 79, 90), ("i\u2019m", 90, 95), ("working", 95, 102),
    ("everyday", 102, 114), ("of the", 114, 119), ("week", 119, 124), ("for the", 124, 129), ("past", 129, 134),
    ("few", 134, 140), ("days", 140, 146)]
# words placed by their ink: left edge, and baseline (sans) or ink top/bottom (script); opacity ramps per reference frame
PLACED = [
    dict(id="started", text="started", font="heros", size=92.0, track=-0.065, ink_left=175, base=375, f0=27, f1=47,
         ramp=[(27, .29), (28, .56), (29, .78), (30, .95), (31, 1)]),
    dict(id="at", text="at", font="heros", size=92.0, track=-0.065, ink_left=471, base=375, f0=31, f1=47,
         ramp=[(31, .25), (32, .54), (33, .80), (34, .98), (35, 1)]),
    dict(id="zero", text="Zero", font="pinyon", size=205, track=0, ink_left=280, ink_top=368, f0=35, f1=47,
         ramp=[(35, .12), (36, .36), (37, .66), (38, 1)], blend=True),
    dict(id="ibig", text="I", font="vibes", size=148, track=0, ink_left=130, ink_bottom=542, f0=146, f1=None,
         ramp=[(146, .37), (147, .69), (148, 1)], blend=True, group=True),
    dict(id="aint", text="aint", font="heros", size=66, track=-0.06, ink_left=289, base=511, f0=147, f1=None,
         ramp=[(147, .26), (148, .51), (149, .76), (150, 1)], group=True),
    dict(id="even", text="even", font="heros", size=66, track=-0.06, ink_left=405, base=511, f0=150, f1=None,
         ramp=[(150, .2), (151, .4), (152, .6), (153, .8), (154, 1)], group=True),
    dict(id="slept", text="Slept", font="pinyon", size=162, track=0, ink_left=336, ink_bottom=664, f0=156, f1=None,
         ramp=[(156, .25), (157, .6), (158, 1)], blend=True, group=True),
]


def group_scale(f):
    """The end group's settle, fitted to the reference (the "I" moves from 72 px at frame 148 to 130 px at 176 as the
    group scales about the frame centre): a fast ease out plus a slow drift that lands on 100% at the last frame."""
    if f >= 176:
        return 1.0
    u = (f - 146) / 30
    return 1 + 0.08 * math.exp(-(f - 146) / 3.2) + 0.028 * (1 - u) ** 1.3


INK_JS = r"""
const { chromium } = require('playwright');
const [font, text, size, track, out] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1600, height: 800 } });
  await p.setContent(`<style>@font-face{font-family:F;src:url(file://${font})} body{margin:0;background:#000}
    #t{position:absolute;left:200px;top:200px;font-family:F;font-size:${size}px;letter-spacing:${track}em;line-height:1;color:#fff;white-space:nowrap}</style>
    <div id="t">${text}</div>`);
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(50);
  await p.screenshot({ path: out }); await b.close();
})();
"""


def measure_ink(font_key, text, size, track):
    """Ink box of `text` relative to its line box (line-height 1), from a Chromium render; cached."""
    from PIL import Image
    import numpy as np
    cache_p = os.path.join(HERE, ".cache", "ink.json")
    cache = json.load(open(cache_p)) if os.path.exists(cache_p) else {}
    key = f"{font_key}|{text}|{size}|{track}"
    if key not in cache:
        js, png = os.path.join(HERE, ".cache", "ink.cjs"), os.path.join(HERE, ".cache", "ink.png")
        open(js, "w").write(INK_JS)
        r = subprocess.run(["node", js, FONTS[font_key][1], text, str(size), str(track), png], capture_output=True, text=True)
        if r.returncode:
            sys.exit("ink measure failed: " + r.stderr[-800:])
        a = np.asarray(Image.open(png).convert("L"))
        ys, xs = np.where(a > 128)
        cache[key] = dict(left=int(xs.min()) - 200, right=int(xs.max()) + 1 - 200, top=int(ys.min()) - 200,
                          bottom=int(ys.max()) + 1 - 200)
        json.dump(cache, open(cache_p, "w"), indent=0)
    return cache[key]


# ---------------------------------------------------------------- footage
def original_for(clip):
    stem = os.path.splitext(clip)[0]
    if os.path.isdir(RAW):
        for f in sorted(os.listdir(RAW)):
            if os.path.splitext(f)[0] == stem:
                return os.path.join(RAW, f)
    sys.exit(f"original for {clip} not found in {RAW} (set PULKIT_RAW to the folder of original downloads)")


def probe(src):
    p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", src],
                                  capture_output=True, text=True).stdout)
    v = next(s for s in p["streams"] if s["codec_type"] == "video")
    w, h = v["width"], v["height"]
    rot = 0
    for sd in v.get("side_data_list", []):
        rot = sd.get("rotation", rot)
    if abs(rot) in (90, 270):
        w, h = h, w                                         # ffmpeg auto-rotates before the filters
    n, d = v["avg_frame_rate"].split("/")
    tr = v.get("color_transfer")
    return dict(w=w, h=h, fps=float(n) / float(d), hlg=tr in ("arib-std-b67", "smpte2084"),
                tin="arib-std-b67" if tr == "arib-std-b67" else "smpte2084",
                full=v.get("pix_fmt", "").startswith("yuvj") or v.get("color_range") == "pc")


def conform(shot, out):
    """A 1920x1080 SDR clip of one shot: the 16:9 slice of the portrait original, 0.3 s handles either side."""
    src = original_for(shot["clip"])
    m = probe(src)
    z, px, yc = shot.get("z", 1.0), shot.get("px", 0.5), shot["yc"]
    cw = m["w"] / z
    ch = cw * 9 / 16
    x0 = (m["w"] - cw) * px
    y0 = min(max(yc * m["h"] - ch / 2, 0), m["h"] - ch)
    cw, ch, x0, y0 = int(cw) // 2 * 2, int(ch) // 2 * 2, int(x0) // 2 * 2, int(y0) // 2 * 2
    up = W / cw
    rng = ":in_range=full:out_range=tv" if (m["full"] and not m["hlg"]) else ""
    vf = f"crop={cw}:{ch}:{x0}:{y0},scale={W}:{H}:flags=lanczos{rng}"
    if up > 1.15:
        vf += ",unsharp=5:5:0.35:5:5:0.0"                  # a light lift for slices upscaled from 1080p sources
    if m["hlg"]:
        vf += (f",zscale=tin={m['tin']}:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,"
               f"zscale=p=bt709,tonemap=tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv")
    vf += ",format=yuv420p"
    fps = 60 if m["fps"] >= 45 else 30
    pre = min(0.3, shot["t"])
    dur = shot["dur"] + pre + 0.3
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{shot['t'] - pre:.3f}", "-i", src, "-t", f"{dur:.3f}",
           "-map", "0:v:0", "-an", "-sn", "-dn", "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "15",
           "-pix_fmt", "yuv420p", "-fps_mode", "cfr", "-r", str(fps), "-g", str(fps // 2), "-keyint_min", str(fps // 2),
           "-sc_threshold", "0", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
           "-color_range", "tv", "-movflags", "+faststart", "-map_metadata", "-1", out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"conform {shot['clip']} failed: {r.stderr[-600:]}")
    return dict(pre=pre, upscale=round(up, 2), fps=fps)


# ---------------------------------------------------------------- grades
LIMITS = {"exposure": (-2, 2)}


def grade_for(look, tune, looks, extra):
    """One layer's grade. A shot matched to the reference (tools/calibrate.py --match) is graded by its own curves, which
    carry the reference shot's tone and colour; the look adds the black and white, its faint tint and the grain. A layer's
    extra makes a negative frame (the graded picture inverted, channel by channel) or a saturation dip (the end flicker)."""
    base, tune, extra = looks[look], tune or {}, extra or {}
    if look == "natural":                                     # the house B-roll grade, balanced for this shot only
        g = json.loads(json.dumps(base))
        adj = g.setdefault("adjust", {})
        for k in ("exposure", "highlights"):
            if k in tune:
                adj[k] = tune[k]
    elif "curves" in tune:
        g = {"adjust": {}, "curves": json.loads(json.dumps(tune["curves"])), "details": dict(base.get("details", {}))}
        if look == "bw":
            g["adjust"]["saturation"] = -1
            if "wheels" in base:
                g["wheels"] = base["wheels"]
        if tune.get("exposure"):
            g["adjust"]["exposure"] = tune["exposure"]
    else:
        g = json.loads(json.dumps(base))
        adj = g.setdefault("adjust", {})
        for k, v in tune.items():
            if k in ("exposure", "temperature", "tint", "saturation", "contrast"):
                lo, hi = LIMITS.get(k, (-1, 1))
                adj[k] = round(max(lo, min(hi, adj.get(k, 0.0) + v)), 3)
    if extra.get("negative"):
        cv = g.get("curves") or {"master": [[0, 0], [1, 1]]}
        g["curves"] = {c: [[x, round(1 - y, 4)] for x, y in pts] for c, pts in cv.items()}
    if "saturation" in extra:
        adj = g.setdefault("adjust", {})
        adj["saturation"] = round(max(-1, min(1, adj.get("saturation", 0.0) + extra["saturation"])), 3)
    return g


def song_intro_audio(song, out):
    """The --long soundtrack: the song from `OFF` reference frames before the reel's first frame, cut from the track's
    public 30 s preview (the reel's audio is that preview from song["hook_at"] s), at the reel's level and with its fade."""
    prev = os.path.join(HERE, ".cache", "song-preview.m4a")
    if not os.path.exists(prev):
        import urllib.request
        meta = json.load(urllib.request.urlopen(SONG_LOOKUP.format(song["itunes_id"])))
        urllib.request.urlretrieve(meta["results"][0]["previewUrl"], prev)
    start = song["hook_at"] - OFF / REF_FPS
    fade_st, fade_d = song["fade_out"]
    # trimmed by SAMPLE count (re-stamped from 0 first): the decoded preview's timestamps run ~36 ms ahead of its samples
    # (AAC priming), so a time-based seek or trim lands the hook 36 ms late against the picture
    af = (f"asetpts=N/SR/TB,atrim=start={start:.5f}:duration={TOTAL:.4f},asetpts=PTS-STARTPTS,volume={song['gain_db']}dB,"
          f"afade=t=in:st=0:d=0.005,afade=t=out:st={fade_st + OFF / REF_FPS:.4f}:d={fade_d}:curve=tri")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", prev, "-af", af, "-c:a", "aac", "-b:a", "256k", out], check=True)


def main():
    global OFF, TOTAL
    sl = json.load(open(os.path.join(HERE, "tools", "shotlist.json")))
    gr = json.load(open(os.path.join(HERE, "tools", "grades.json")))
    segs = {s["id"]: s for s in json.load(open(os.path.join(BROLL, "catalog", "segments.json")))["segments"]}
    main_shots, intro = sl["shots"], sl.get("intro", {})
    for k, s in enumerate(main_shots, 1):                  # the reel's shots keep their numbers (grades.json keys)
        s["key"], s["name"], s["lid"] = str(k), f"s{k:02d}", f"v{k:02d}"
    intro_shots = intro.get("shots", []) if LONG else []
    for j, s in enumerate(intro_shots, 1):                 # intro shots: `from` in frames before the reel's frame 0
        s["key"], s["name"], s["lid"] = f"i{j}", f"si{j}", f"vi{j}"
    if LONG:
        OFF, TOTAL = intro["frames"], intro["total"]
    shots = intro_shots + main_shots
    ends = [s["from"] for s in shots[1:]] + [sl["end_frame"]]
    for sub in ("assets/clips", "assets/fonts", "assets/audio", "renders", ".cache"):
        os.makedirs(os.path.join(HERE, sub), exist_ok=True)

    # --- conform every shot (redone only when its parameters change)
    conf_p = os.path.join(HERE, ".cache", "conform.json")
    conf = json.load(open(conf_p)) if os.path.exists(conf_p) else {}
    for k, (s, e) in enumerate(zip(shots, ends), 1):
        seg = segs[s["seg"]]
        s["clip"], s["end"] = seg["clip"], e
        s["dur"] = (e - s["from"]) / REF_FPS                # the last shot's hold to TOTAL plays from the 0.3 s tail handle
        if s["t"] < seg["in"] - 0.05 or s["t"] + s["dur"] > seg["out"] + 0.05:
            print(f"  note: shot {s['key']} ({s['seg']}) uses {s['t']:.2f}-{s['t'] + s['dur']:.2f} s; catalogue moment "
                  f"{seg['in']}-{seg['out']} s")
        key = json.dumps([s["clip"], s["t"], round(s["dur"], 4), s["yc"], s.get("z", 1), s.get("px", 0.5)])
        name = s["name"]
        out = os.path.join(HERE, "assets", "clips", name + ".mp4")
        if conf.get(name, {}).get("key") != key or not os.path.exists(out):
            conf[name] = dict(key=key, **conform(s, out))
            json.dump(conf, open(conf_p, "w"), indent=1)
            print(f"  conformed {name}  {s['seg']:26s} x{conf[name]['upscale']}  {conf[name]['fps']} fps")
        s["file"], s["pre"] = name + ".mp4", conf[name]["pre"]

    # --- fonts and the music (the reference reel's audio; --long: the song from one bar earlier)
    for fname, fpath in FONTS.values():
        shutil.copyfile(fpath, os.path.join(HERE, "assets", "fonts", fname))
    base = "zero-long" if LONG else "zero-ref"
    music = os.path.join(HERE, "assets", "audio", base + ".m4a")
    soundtrack = base + "-sfx.m4a" if os.path.exists(os.path.join(HERE, "assets", "audio", base + "-sfx.m4a")) else base + ".m4a"
    if LONG:
        song_intro_audio(intro["song"], music)
    elif not os.path.exists(music):
        ref = os.path.join(HERE, ".cache", "ref.mp4")
        if not os.path.exists(ref):
            subprocess.run(["yt-dlp", "-q", "-o", ref, "-f", "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b",
                            "--merge-output-format", "mp4", REF_URL], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ref, "-vn", "-c:a", "copy", music], check=True)

    # --- video layers: one per shot, split where the reference changes the picture inside a shot
    layers = []
    for k, s in enumerate(shots, 1):
        pieces = [(s["from"], s["end"], {})]
        if s.get("neg_tail"):
            pieces = [(s["from"], s["end"] - s["neg_tail"], {}), (s["end"] - s["neg_tail"], s["end"], NEG)]
        if s.get("neg_head"):
            pieces = [(s["from"], s["from"] + s["neg_head"], NEG), (s["from"] + s["neg_head"], s["end"], {})]
        if s.get("flicker"):
            cuts = [s["from"]] + [f for f, _ in s["flicker"]] + [s["end"]]
            sats = [0.0] + [d for _, d in s["flicker"]]
            pieces = [(cuts[i], cuts[i + 1], {"saturation": sats[i]} if sats[i] else {}) for i in range(len(sats))]
        for j, (a, b, extra) in enumerate(pieces):
            t0 = ft(a)
            t1 = TOTAL if (k == len(shots) and j == len(pieces) - 1) else ft(b)
            tune = dict(s.get("tune") or gr["shots"].get(s["key"], {}))   # intro shots carry their own tune
            if s.get("exp"):                                       # an exposure offset for this shot only
                tune["exposure"] = round(tune.get("exposure", 0.0) + s["exp"], 3)
            layers.append(dict(id=f"{s['lid']}{'abcdefgh'[j]}", shot=k, s=s, t0=t0, dur=t1 - t0, a=a, b=b,
                               ms=s["pre"] + (a - s["from"]) / REF_FPS, extra=extra,
                               grade=grade_for(s["look"], tune, gr["looks"], extra)))
    vids = "\n".join(
        f'      <video id="{L["id"]}" class="clip shot" src="assets/clips/{L["s"]["file"]}" data-start="{L["t0"]:.6f}" '
        f'data-duration="{L["dur"]:.6f}" data-media-start="{L["ms"]:.6f}" data-track-index="0" muted playsinline></video>'
        for L in layers)

    # --- type
    words, tl = [], []
    lost = measure_ink("heros", "lost", CENTRE["size"], CENTRE["track"])
    c_top = (CENTRE["base"] - lost["bottom"]) * SY                 # line box top that puts the baseline on the reference's
    for n, (w, a, b, *neg) in enumerate(CENTRE_WORDS, 1):
        ink = measure_ink("heros", w, CENTRE["size"], CENTRE["track"])
        left = (CENTRE["centre"] - (ink["left"] + ink["right"]) / 2) * SX   # centre the INK, not the line box
        colour = "#000" if neg else "#fff"
        words.append(f'      <div id="w{n:02d}" class="clip word" data-start="{ft(a):.6f}" data-duration="{ft(b) - ft(a):.6f}" '
                     f'data-track-index="1"><span class="sans" style="left:{left:.1f}px; top:{c_top:.1f}px; '
                     f'font-size:{CENTRE["size"] * SX:.2f}px; letter-spacing:{CENTRE["track"]}em; color:{colour}">{w}</span></div>')
    for p in PLACED:
        ink = measure_ink(p["font"], p["text"], p["size"], p["track"])
        left = (p["ink_left"] - ink["left"]) * SX
        if "base" in p:                                            # sans: baseline = ink bottom of a letter like x
            top = (p["base"] - measure_ink(p["font"], "x", p["size"], p["track"])["bottom"]) * SY
        elif "ink_top" in p:
            top = (p["ink_top"] - ink["top"]) * SY
        else:
            top = (p["ink_bottom"] - ink["bottom"]) * SY
        f1 = TOTAL if p["f1"] is None else ft(p["f1"])
        style = (f"left:{left:.1f}px; top:{top:.1f}px; font-family:{p['font']}; font-size:{p['size'] * SX:.2f}px; "
                 f"letter-spacing:{p['track']}em;")
        if p.get("blend"):
            style += " mix-blend-mode:difference;"
        if p.get("group"):                                         # scale about the frame centre, in the span's own box
            style += f" transform:scale(var(--gs)); transform-origin:{960 - left:.1f}px {540 - top:.1f}px;"
        words.append(f'      <div id="{p["id"]}" class="clip word" data-start="{ft(p["f0"]):.6f}" data-duration="{f1 - ft(p["f0"]):.6f}" '
                     f'data-track-index="2" data-layout-allow-overlap><span id="{p["id"]}-t" style="{style}">{p["text"]}</span></div>')
        ramp = p["ramp"]
        tl.append(f'      tl.set("#{p["id"]}-t", {{ opacity: {ramp[0][1]} }}, 0);')
        for (fa, va), (fb, vb) in zip(ramp, ramp[1:]):
            tl.append(f'      tl.to("#{p["id"]}-t", {{ opacity: {vb}, duration: {(fb - fa) / REF_FPS:.6f}, ease: "none" }}, {fs(fa):.6f});')
    # camera-flash pops on the music's hits (shotlist `flash`): the media treatment's own animatable exposure
    for L in layers:
        hits = [f for f in L["s"].get("flash", []) if L["a"] <= f < L["b"]]
        if not hits:
            continue
        base = L["grade"].get("adjust", {}).get("exposure", 0.0)
        tl.append(f'      tl.set("#{L["id"]}", {{ "--hf-color-grading-exposure": {base} }}, 0);')
        for f in hits:
            tl.append(f'      tl.fromTo("#{L["id"]}", {{ "--hf-color-grading-exposure": 2 }}, {{ "--hf-color-grading-exposure": {base}, '
                      f'duration: 0.1, ease: "power2.out", immediateRender: false }}, {ft(f):.6f});')
    # the end group's settle lives in a CSS variable on #root, so the script words keep blending with the footage
    tl.append(f'      tl.set("#root", {{ "--gs": {group_scale(146):.5f} }}, 0);')
    for f in range(146, 176):
        tl.append(f'      tl.to("#root", {{ "--gs": {group_scale(f + 1):.5f}, duration: {1 / REF_FPS:.6f}, ease: "none" }}, {fs(f):.6f});')

    fface = "\n".join(f'      @font-face {{ font-family: "{k}"; src: url("assets/fonts/{f}"); }}' for k, (f, _) in FONTS.items())
    index = f"""<!doctype html>
<html lang="en" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
{fface}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; background: #000; --gs: 1; }}
      .shot {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; background: #000; }}
      .word {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; pointer-events: none; }}
      .word span {{ position: absolute; white-space: nowrap; line-height: 1; color: #fff; }}
      .word .sans {{ font-family: heros; }}
    </style>
  </head>
  <body>
    <!-- Pulkit "Zero", after https://www.instagram.com/reel/DgmZsFRs7nX/ (written by tools/build.py{" --long" if LONG else ""} from tools/shotlist.json).
         1920x1080, 60 fps, {TOTAL:.2f} s. Every cut and word on the reference's own 24 fps frame{f", {OFF} frames after the song's intro bar" if LONG else ""}. -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.4f}" data-width="{W}" data-height="{H}" data-fps="{FPS}">
{vids}
{chr(10).join(words)}
      <audio id="music" src="assets/audio/{soundtrack}" data-start="0" data-duration="{TOTAL:.4f}" data-track-index="3" data-volume="1"></audio>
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
    json.dump({"id": "pulkit-zero", "name": "pulkit-zero"}, open(os.path.join(HERE, "meta.json"), "w"))
    print(f"project written: {len(layers)} video layers, {len(words)} words")

    # --- grade every layer (HyperFrames media treatment)
    hf = mv.hf_cmd()
    for L in layers:
        g = L["grade"]
        r = mv.run(hf + ["media-treatment", "--selector", f"#{L['id']}", "--grading", json.dumps(g), "--apply", "--json"], cwd=HERE)
        if r.returncode:
            sys.exit(f"grading {L['id']} failed:\n{r.stdout[-800:]}{r.stderr[-800:]}")
    print("graded", len(layers), "layers")

    r = mv.run(hf + ["check", "--json"], cwd=HERE)
    try:
        chk = json.loads(r.stdout)
        print("check ok:", chk.get("ok"))
    except Exception:
        print("check output:", r.stdout[-1500:], r.stderr[-500:])

    if "--no-render" in sys.argv:
        return
    name = "pulkit-zero-10s" if LONG else "pulkit-zero"
    out = os.path.join(HERE, "renders", name + ".mp4")
    r = mv.run(hf + ["render", "--quality", "looks", "-o", out], cwd=HERE)
    if r.returncode or not os.path.exists(out):
        sys.exit("render failed:\n" + r.stdout[-2000:] + r.stderr[-1000:])
    muted = os.path.join(HERE, "renders", name + "-muted.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-an", "-c:v", "copy", muted], check=True)
    print("rendered", out, "and", muted)


if __name__ == "__main__":
    main()
