#!/usr/bin/env python3
"""Pulkit B-roll text video: text in, finished 1080x1920 MP4 out.

    python3 tools/make_video.py "your line here"
    python3 tools/make_video.py "first beat || second beat" --mode two
    python3 tools/make_video.py "line" --mode montage --tags gym,night
    python3 tools/make_video.py "line" --shots desk-stress,night-bar-phone
    python3 tools/make_video.py --spec spec.json          (same keys as the flags)

Writes videos/<id>/ (a self-contained HyperFrames project you can open and edit in Studio or the HyperFrames
desktop app) and renders/<id>.mp4. The look is the house grade from catalog/style.json, applied per shot with
`hyperframes media-treatment` (balanced to each shot's own brightness); the text is plain white TeX Gyre Heros
(a free Helvetica clone) with a faint gradient behind it only where the footage is bright. No audio: add the
trending sound in Instagram.

Modes: single (one shot), two (two shots, cut at the middle or at the || beat), montage (4-8 short cuts),
auto (picks from the text: a || beat -> two, 9+ s of text -> montage, else single).
"""
import argparse, hashlib, json, math, os, re, shutil, subprocess, sys, time
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT = os.path.join(ROOT, "catalog")
LIB = os.path.join(ROOT, "assets", "clips")
FONT_FILE = os.path.join(ROOT, "assets", "fonts", "texgyreheros-regular.otf")
W, H, FPS = 1080, 1920, 30
CLI_VERSION = "0.10.58"


# ---------------------------------------------------------------- helpers
def hf_cmd():
    cands = [os.environ.get("HF_LAUNCHER", ""),
             os.path.expanduser("~/.claude/skills/hyperframes/scripts/plugin-cli.mjs"),
             os.path.join(os.path.dirname(ROOT), ".claude/skills/hyperframes/scripts/plugin-cli.mjs")]
    for c in cands:
        if c and os.path.exists(c):
            return ["node", c, "--cli-version", CLI_VERSION]
    return ["npx", "--yes", f"hyperframes@{CLI_VERSION}"]


def run(cmd, cwd=None, quiet=True):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.returncode and not quiet:
        sys.stderr.write(r.stdout[-2000:] + r.stderr[-2000:])
    return r


def load_json(p, default=None):
    try:
        return json.load(open(p))
    except FileNotFoundError:
        return default


def slugify(s, n=5):
    words = re.findall(r"[a-z0-9]+", s.lower())
    return "-".join(words[:n]) or "video"


# ---------------------------------------------------------------- text
def house_punctuation(text):
    """House rule: no commas or full stops in captions. Abbreviation dots (U.S., e.g.) stay; ? ! and ... stay."""
    keep = {}

    def protect(m):
        keep[f"\u0000{len(keep)}\u0000"] = m.group(0)
        return f"\u0000{len(keep) - 1}\u0000"
    t = re.sub(r"\b(?:[A-Za-z]\.){2,}|\.{3}|\u2026", protect, text)
    t = re.sub(r",", "", t)
    t = re.sub(r"\.(?=\s|$)", "", t)
    for k, v in keep.items():
        t = t.replace(k, v)
    return t


def split_beats(text):
    beats = [b.strip() for b in re.split(r"\s*\|\|\s*", text.strip()) if b.strip()]
    return beats or [text.strip()]


def words(s):
    return len(re.findall(r"\S+", s))


def default_duration(beats):
    # time to read it twice at a relaxed pace, so the loop gets a replay; 5 to 11 s
    n = sum(words(b) for b in beats)
    return round(min(11.0, max(5.0, 2.6 + 0.36 * n + 0.8 * (len(beats) - 1))), 2)


STOP_WORDS = {"a", "an", "the", "my", "your", "our", "their", "his", "her", "its", "to", "of", "in", "on", "at", "for",
              "and", "or", "but", "so", "i", "i'm", "you", "we", "is", "was", "be", "with", "from", "that", "this",
              "it", "as", "by", "if", "into", "no", "not", "just", "me"}
MAX_W = 690          # text column: centred, inside the Reels/TikTok/Shorts safe area (x 195-885)
SAFE_TOP, TOP_CENTRE, LOW_TOP, LOW_BOTTOM = 300, 560, 1000, 1240


def glue(text):
    """Keep a number with its short unit or word (1 am, 9 lakhs, 113 kgs, 2 years) on one line."""
    units = r"(am|pm|kgs?|lakhs?|crores?|cr|k|m|bn|mins?|minutes?|hours?|hrs?|days?|weeks?|months?|years?|yrs?|secs?|seconds?|percent|x)"
    return re.sub(r"(\b\d[\d,.]*%?)\s+" + units + r"\b", "\\1\u00a0\\2", text, flags=re.I)


def wrap_lines(text, size, max_w=MAX_W):
    """Line breaks measured with the real font: fewest lines that fit, then the most even split (no orphans).
    Your own line breaks (\\n) are kept."""
    from PIL import ImageFont
    f = ImageFont.truetype(FONT_FILE, size)
    width = lambda ws: f.getlength(" ".join(ws).replace("\u00a0", " ")) * (1 - 0.012)
    out = []
    for para in glue(text).split("\n"):
        ws = [w for w in para.split(" ") if w]
        if not ws:
            out.append("")
            continue
        k, cur = 1, []                                    # greedy: fewest lines
        for w in ws:
            if cur and width(cur + [w]) > max_w:
                k, cur = k + 1, [w]
            else:
                cur.append(w)
        n = len(ws)
        best = {}                                         # DP over break points: even lines, phrase-friendly breaks

        def line_cost(i, j, last):
            wd = width(ws[i:j])
            if wd > max_w and j > i + 1:
                return None
            c = 0.0 if last else (max_w - wd) ** 2
            end = ws[j - 1].lower().strip(",.;:!?\"'")
            if not last and end in STOP_WORDS:
                c += 60000                                # never leave "my", "the", "your"... at a line end
            if not last and ws[j - 1][-1:] in ",.;:!?":
                c -= 25000                                # breaking after punctuation reads naturally
            if last and j - i == 1 and n > 1:
                c += 90000                                # no one-word last line
            if last:
                c += max(0.0, (max_w * 0.45) - wd) ** 2 * 0.5   # last line not much shorter than the rest
            return c

        def solve(i, lines_left):
            if (i, lines_left) in best:
                return best[(i, lines_left)]
            if lines_left == 1:
                c = line_cost(i, n, True)
                r = (c, [n]) if c is not None else (1e12, [n])
            else:
                r = (1e12, [n])
                for j in range(i + 1, n - lines_left + 2):
                    c = line_cost(i, j, False)
                    if c is None:
                        break
                    sub = solve(j, lines_left - 1)
                    if c + sub[0] < r[0]:
                        r = (c + sub[0], [j] + sub[1])
            best[(i, lines_left)] = r
            return r

        r = solve(0, min(k, n))
        if k + 1 <= n:                                    # one more line if that avoids a dangling word
            r2 = solve(0, k + 1)
            if r2[0] + 30000 < r[0]:
                r = r2
        cuts = r[1]
        i = 0
        for j in cuts:
            out.append(" ".join(ws[i:j]))
            i = j
    return out


# ---------------------------------------------------------------- picking shots
KEYWORDS = {
    "gym": r"\b(gym|kg|kgs|weight|fat|body|lift|workout|protein|fitness|diet|shape|1 ?am)\b",
    "call": r"\b(call|calls|client|clients|meeting|sales|pitch|closed?|deal|zoom|loom|prospect|founder|vc|fund)\b",
    "team": r"\b(team|hire|hired|hiring|people|co-?founder|friends?|together|culture)\b",
    "podcast": r"\b(podcast|mic|episode|show|record|recording|content|videos?|camera|editor)\b",
    "travel": r"\b(travel|japan|osaka|tokyo|city|cities|trip|flight|abroad|move|moved|goa|dehradun)\b",
    "night": r"\b(night|2 ?am|3 ?am|4 ?am|late|midnight|sleep|monster|tired|drive)\b",
    "work": r"\b(work|agency|business|money|revenue|mrr|price|pricing|email|emails|build|grind|laptop|startup)\b",
    "reflect": r"\b(alone|ashamed|scared|fail|failed|failing|lost|quit|doubt|stuck|regret|honest|truth|life)\b",
    "home": r"\b(house|home|parents|room|morning|coffee|matcha|watch)\b",
}


def text_tags(text):
    t = text.lower()
    return [k for k, rx in KEYWORDS.items() if re.search(rx, t)]


def fits(seg, block_h, zone=None):
    """Can a text block this tall sit on this shot without covering him?"""
    zone = zone or seg.get("text_zone", "top")
    if zone == "low":
        return block_h <= LOW_BOTTOM - LOW_TOP
    if zone == "middle":
        return True
    return seg.get("text_bottom", 700) - SAFE_TOP >= block_h + 10


def pick_shots(segs, n, want_tags, usage, exclude=(), seed_text="", mode="single", need_s=0.0, block_h=0.0):
    """Best-scoring distinct shots: tag match, quality, freshness (less used lately), resolution.
    Single and two-shot videos skip the 1-2 s flash segments and anything long enough only with heavy slow-down;
    shots where he is talking are never auto-picked (the videos are muted)."""
    recent = {}
    for i, u in enumerate(reversed(usage[-60:])):
        for sid in u.get("shots", []):
            recent[sid] = recent.get(sid, 0) + max(0.2, 1.0 - i / 40)
    h = int(hashlib.sha1(seed_text.encode()).hexdigest()[:8], 16)
    scored = []
    for k, s in enumerate(segs):
        if s["id"] in exclude or s.get("skip") or s.get("talking"):
            continue
        min_rate = 0.5 if s.get("fps", 30) >= 50 else 0.85      # 30 fps footage stutters when slowed further
        if mode != "montage" and (s.get("montage_only") or (s["out"] - s["in"]) < need_s * min_rate):
            continue
        if mode == "montage" and (s.get("text_zone", "top") != "top" or not fits(s, block_h, "top")):
            continue                                       # one text position must suit every cut
        if not fits(s, block_h):
            continue
        match = len(set(s.get("tags", [])) & set(want_tags))
        score = match * 3.0 + s.get("quality", 3) * 1.0 - recent.get(s["id"], 0) * 2.5
        score += 1.5 if s.get("priority") else 0              # clips he marked FOR SURE USE THIS
        score -= (2.5 if mode != "montage" else 1.0) if s.get("lowres") else 0
        busy = (s.get("zone_busy") or {}).get(s.get("text_zone", "top"), 15)
        score -= max(0.0, busy - 14) * 0.09                   # busy background behind the words
        score += ((h >> (k % 24)) & 7) * 0.08          # stable tie-break that varies with the text
        scored.append((score, s))
    scored.sort(key=lambda x: -x[0])
    out, scenes_used = [], set()
    for strict in (True, False):                         # distinct places first, then fill if short
        for sc, s in scored:
            if s in out or (strict and s.get("scene", s["clip"]) in scenes_used):
                continue
            out.append(s)
            scenes_used.add(s.get("scene", s["clip"]))
            if len(out) == n:
                return out
    return out


# ---------------------------------------------------------------- measuring footage
def clip_info(path):
    j = json.loads(run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", path]).stdout)
    v = j["streams"][0]
    n, d = v["avg_frame_rate"].split("/")
    return {"w": v["width"], "h": v["height"], "fps": float(n) / float(d), "dur": float(j["format"]["duration"])}


def band_luma(path, info, media_start, span, y_top, y_bot, fit):
    """Mean luma (0-255) and edge busyness of the text band, read from 3 frames of the shot as it will be framed."""
    import numpy as np
    vals, busy = [], []
    for k in range(3):
        t = media_start + span * (0.15 + 0.35 * k)
        if fit == "cover":
            vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},crop={W}:{y_bot-y_top}:0:{y_top},scale=270:-2,format=gray"
        else:
            vf = f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:-1:-1:black,crop={W}:{y_bot-y_top}:0:{y_top},scale=270:-2,format=gray"
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-vf", vf,
                            "-f", "rawvideo", "-"], capture_output=True)
        a = np.frombuffer(r.stdout, np.uint8)
        if a.size == 0:
            continue
        hh = a.size // 270
        a = a[: hh * 270].reshape(hh, 270).astype(np.float32)
        vals.append(a.mean())
        busy.append(np.abs(np.diff(a, axis=1)).mean() + np.abs(np.diff(a, axis=0)).mean())
    if not vals:
        return 100.0, 10.0
    return float(sum(vals) / len(vals)), float(sum(busy) / len(busy))


# ---------------------------------------------------------------- grade
def shot_grade(style, seg, luma):
    g = json.loads(json.dumps(style["grade"]))
    mean = seg.get("luma") or luma or 110
    exp = max(-0.45, min(0.08, math.log2(style["target_luma"] / max(mean, 20)) * 0.55))
    hl = -0.22 - 0.25 * max(0.0, min(1.0, (mean - 90) / 80))
    g["adjust"]["exposure"] = round(exp + seg.get("exposure_trim", 0.0), 3)
    g["adjust"]["highlights"] = round(hl, 3)
    if seg.get("lowres"):
        g["details"]["grain"] = round(g["details"]["grain"] + 0.04, 3)
    return g


# ---------------------------------------------------------------- HTML
def video_html(vid, dur, shots, beats_t, comment):
    rows = []
    for i, s in enumerate(shots, 1):
        style = f"object-fit: {s['fit']}; object-position: {s.get('pos', '50% 50%')}"
        rate = f' data-playback-rate="{s["rate"]}"' if s.get("rate", 1) != 1 else ""
        rows.append(
            f'      <video id="shot-{i}" class="clip shot" src="assets/clips/{s["clip"]}" data-start="{s["start"]:.3f}"\n'
            f'             data-duration="{s["dur"]:.3f}" data-media-start="{s["media_start"]:.3f}"{rate} data-track-index="0"\n'
            f'             muted playsinline style="{style}"></video>')
    for i, (b0, b1) in enumerate(beats_t, 1):
        rows.append(
            f'      <div id="text-{i}" data-composition-id="text-{i}" data-composition-src="compositions/text-{i}.html"\n'
            f'           data-start="{b0:.3f}" data-duration="{b1 - b0:.3f}" data-track-index="1" data-track-kind="graphics"\n'
            f'           data-width="{W}" data-height="{H}"></div>')
    body = "\n".join(rows)
    return f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; background: #000; }}
      .shot {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; background: #000; }}
    </style>
  </head>
  <body>
    <!-- {comment} -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.3f}" data-width="{W}" data-height="{H}" data-fps="{FPS}">
{body}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""


def text_html(i, lines, y_center, size, scrim):
    import html as H_
    esc = "<br>".join(H_.escape(l).replace("\u00a0", "&nbsp;") for l in lines)
    scrim_css = scrim_div = ""
    if scrim > 0:
        top = max(0, y_center - 520)
        scrim_css = f"""
    #text-{i}-scrim {{
      position: absolute; left: 0; top: {top}px; width: {W}px; height: 1040px;
      background: radial-gradient(ellipse 78% 42% at 50% {y_center - top}px, rgba(0, 0, 0, {scrim:.2f}) 0%, rgba(0, 0, 0, {scrim * 0.55:.2f}) 45%, rgba(0, 0, 0, 0) 100%);
    }}"""
        scrim_div = f'\n    <div id="text-{i}-scrim" data-layout-ignore></div>'
    return f"""<template>
  <style>
    @font-face {{ font-family: "TeX Gyre Heros"; src: url("assets/fonts/texgyreheros-regular.otf") format("opentype"); font-weight: 400; font-style: normal; }}
    #root {{ position: absolute; inset: 0; }}{scrim_css}
    #text-{i}-copy {{
      position: absolute; left: 195px; width: 690px; top: {y_center}px; transform: translateY(-50%);
      font-family: "TeX Gyre Heros", Helvetica, Arial, sans-serif; font-weight: 400; font-size: {size}px;
      line-height: 1.2; letter-spacing: -0.012em; color: #ffffff; text-align: center; white-space: nowrap;
      text-shadow: 0 1px 2px rgba(0, 0, 0, 0.30), 0 3px 22px rgba(0, 0, 0, 0.40);
    }}
  </style>
  <div id="root" data-composition-id="text-{i}" data-width="{W}" data-height="{H}">{scrim_div}
    <p id="text-{i}-copy">{esc}</p>
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    window.__timelines["text-{i}"] = gsap.timeline({{ paused: true }});
  </script>
</template>
"""


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("text", nargs="?", help='On-screen text. "||" splits it into beats (the text changes at a cut).')
    ap.add_argument("--spec", help="JSON file with any of the options below (and text)")
    ap.add_argument("--mode", choices=["auto", "single", "two", "montage"], default=None)
    ap.add_argument("--shots", help="Comma-separated segment ids from catalog/segments.json, in order")
    ap.add_argument("--tags", help="Comma-separated tags to steer the automatic pick (gym, call, team, ...)")
    ap.add_argument("--duration", type=float, help="Length in seconds (default from the text length)")
    ap.add_argument("--cuts", type=int, help="Montage: number of cuts (default about one per 1.3 s)")
    ap.add_argument("--position", choices=["auto", "top", "middle", "low"], default=None)
    ap.add_argument("--size", type=int, default=None, help="Font size in px (default 58)")
    ap.add_argument("--slowmo", choices=["auto", "on", "off"], default=None,
                    help="Half-speed 60 fps footage (auto: single shots with room for it)")
    ap.add_argument("--id", help="Folder/file name (default: date + first words)")
    ap.add_argument("--no-render", action="store_true", help="Write the project only")
    ap.add_argument("--draft", action="store_true", help="Faster, lower-quality render")
    ap.add_argument("--keep-punctuation", action="store_true",
                    help="Keep commas and full stops (the house rule drops them from captions)")
    a = ap.parse_args()
    spec = load_json(a.spec, {}) if a.spec else {}
    for k, v in vars(a).items():
        if v not in (None, False) and k != "spec":
            spec[k] = v
    text = spec.get("text")
    if not text:
        ap.error("give the text")
    text = text.replace("\\n", "\n").strip()
    if not spec.get("keep_punctuation"):
        text = house_punctuation(text)

    style = load_json(os.path.join(CAT, "style.json"))
    segs = load_json(os.path.join(CAT, "segments.json"))["segments"]
    seg_by_id = {s["id"]: s for s in segs}
    usage_path = os.path.join(CAT, "usage.json")
    usage = load_json(usage_path, [])

    beats = split_beats(text)
    dur = float(spec.get("duration") or default_duration(beats))
    size = int(spec.get("size") or (style["text"]["size"] if sum(words(b) for b in beats) <= 22 else style["text"].get("long_text_size", 54)))
    beat_lines = [wrap_lines(b, size) for b in beats]
    block_hs = [len(l) * size * 1.2 for l in beat_lines]
    mode = spec.get("mode") or "auto"
    if mode == "auto":
        mode = "two" if len(beats) == 2 else ("montage" if dur >= 9 or len(beats) > 2 else "single")

    # --- shots
    if spec.get("shots"):
        ids = spec["shots"].split(",") if isinstance(spec["shots"], str) else spec["shots"]
        picked = [seg_by_id[i.strip()] for i in ids]
        n = len(picked)
        if mode == "single" and n > 1:
            mode = "two" if n == 2 else "montage"
    else:
        want = (spec["tags"].split(",") if isinstance(spec.get("tags"), str) else spec.get("tags")) or text_tags(text)
        n = {"single": 1, "two": 2}.get(mode) or int(spec.get("cuts") or max(4, min(8, round(dur / 1.3))))
        picked = pick_shots(segs, n, want, usage, seed_text=text, mode=mode, need_s=dur / n, block_h=max(block_hs))
    n = len(picked)

    # --- timeline: cut points
    if n == 1:
        cuts = [0.0, dur]
    elif len(beats) == n:                                      # one shot per beat, length by words
        wsum = sum(max(3, words(b)) for b in beats)
        cuts, acc = [0.0], 0.0
        for b in beats[:-1]:
            acc += dur * max(3, words(b)) / wsum
            cuts.append(round(acc * FPS) / FPS)
        cuts.append(dur)
    else:                                                      # montage: uneven cuts (house rule), 0.7x-1.3x
        import random
        rnd = random.Random(int(hashlib.sha1(text.encode()).hexdigest()[:8], 16))
        w = [rnd.uniform(0.7, 1.3) for _ in range(n)]
        cuts, acc = [0.0], 0.0
        for x in w[:-1]:
            acc += dur * x / sum(w)
            cuts.append(round(acc * FPS) / FPS)
        cuts.append(dur)

    # beats over time (text changes at the cut nearest each beat boundary)
    if len(beats) == 1:
        beats_t = [(0.0, dur)]
    elif len(beats) == n:
        beats_t = [(cuts[k], cuts[k + 1]) for k in range(n)]
    else:
        wsum = sum(max(3, words(b)) for b in beats)
        bt, acc = [0.0], 0.0
        for b in beats[:-1]:
            acc += dur * max(3, words(b)) / wsum
            bt.append(min(cuts[1:-1] or [acc], key=lambda c: abs(c - acc)) if n > 1 else round(acc * FPS) / FPS)
        bt.append(dur)
        beats_t = list(zip(bt[:-1], bt[1:]))

    slow = spec.get("slowmo") or "auto"
    shots = []
    for k, s in enumerate(picked):
        span = cuts[k + 1] - cuts[k]
        path = os.path.join(LIB, s["clip"])
        info = clip_info(path)
        rate = 1.0
        room = s["out"] - s["in"]
        if info["fps"] >= 50 and (slow == "on" or (slow == "auto" and n == 1 and s.get("slowmo_ok", True))) \
                and room >= span * 0.5:
            rate = 0.5
        need = span * rate
        min_rate = 0.5 if info["fps"] >= 50 else 0.85
        if need > room + 1e-3:                               # segment shorter than its slot: slow it down to fit
            rate = max(min_rate, room / span)
            need = span * rate
            if need > room + 1e-3:
                sys.exit(f"shot {s['id']} has {room:.1f} s, the slot needs {span * min_rate:.1f} s: pick a longer "
                         f"shot, use --duration, or use it in a montage")
        # centre the used part inside the segment (montage) or start at its best moment
        ms = s["in"] + max(0.0, (room - need) * (0.5 if n > 1 else s.get("start_bias", 0.0)))
        fit = "contain" if s.get("framed") else "cover"
        shots.append({"seg": s, "clip": s["clip"], "start": cuts[k], "dur": span, "media_start": round(ms, 3),
                      "rate": round(rate, 3), "fit": fit, "pos": s.get("pos", "50% 50%"), "info": info})

    # --- text layout: above the subject (never lower than the shot's text_bottom) or below it (low zone)
    texts, layout_notes = [], []
    for i, (b, lines, block_h, (t0, t1)) in enumerate(zip(beats, beat_lines, block_hs, beats_t), 1):
        under = [s for s in shots if s["start"] < t1 - 1e-6 and s["start"] + s["dur"] > t0 + 1e-6]
        pos = spec.get("position")
        if not pos or pos == "auto":
            pos = "low" if all(s["seg"].get("text_zone") == "low" for s in under) else "top"
        if pos == "top":
            limit = min(s["seg"].get("text_bottom", 700) for s in under if s["seg"].get("text_zone", "top") == "top") \
                if any(s["seg"].get("text_zone", "top") == "top" for s in under) else 700
            while limit - block_h < SAFE_TOP and size > 50 and not spec.get("size"):
                size -= 4                                   # long text on a tight shot: a step smaller, not on his face
                beat_lines = [wrap_lines(bb, size) for bb in beats]
                block_hs = [len(l) * size * 1.2 for l in beat_lines]
                lines, block_h = beat_lines[i - 1], block_hs[i - 1]
                layout_notes.append(f"beat {i}: text set at {size} px to fit above him")
            y = min(TOP_CENTRE, limit - block_h / 2)
            if y - block_h / 2 < SAFE_TOP:
                y = SAFE_TOP + block_h / 2
                layout_notes.append(f"beat {i}: {len(lines)} lines do not fit above him on "
                                    f"{', '.join(s['seg']['id'] for s in under)}; the words reach him")
        elif pos == "low":
            y = max(LOW_TOP + block_h / 2, min(1120, LOW_BOTTOM - block_h / 2))
            if y + block_h / 2 > LOW_BOTTOM:
                y = LOW_BOTTOM - block_h / 2
        else:
            y = 820
        y = int(round(y))
        # bright or busy footage behind the words: a faint gradient, never a box
        worst = 0.0
        for s in shots:
            if s["start"] + s["dur"] <= t0 or s["start"] >= t1:
                continue
            lum, busy = band_luma(os.path.join(LIB, s["clip"]), s["info"], s["media_start"], s["dur"] * s["rate"],
                                  int(y - block_h / 2 - 40), int(y + block_h / 2 + 40), s["fit"])
            s.setdefault("band", []).append(round(lum, 1))
            need = max(0.0, (lum - 70) / 150) * 0.55 + max(0.0, (busy - 14) / 40) * 0.25
            worst = max(worst, need)
        scrim = round(min(0.42, worst), 2) if worst > 0.06 else 0.0
        texts.append({"i": i, "text": b, "y": y, "lines": lines, "zone": pos, "scrim": scrim, "t": (t0, t1)})

    for t in texts:                                       # one size for every beat
        t["lines"] = wrap_lines(t["text"], size)
    # --- write the project
    vid = spec.get("id") or f"{datetime.now():%m%d-%H%M}-{slugify(text)}"
    vdir = os.path.join(ROOT, "videos", vid)
    if os.path.exists(vdir):
        shutil.rmtree(vdir)
    os.makedirs(os.path.join(vdir, "compositions"))
    os.makedirs(os.path.join(vdir, "assets", "clips"))
    os.makedirs(os.path.join(vdir, "assets", "fonts"))
    os.link(FONT_FILE, os.path.join(vdir, "assets", "fonts", os.path.basename(FONT_FILE)))
    for s in {x["clip"] for x in shots}:
        os.link(os.path.join(LIB, s), os.path.join(vdir, "assets", "clips", s))
    json.dump({"id": vid, "name": vid}, open(os.path.join(vdir, "meta.json"), "w"))
    desc = " / ".join(f'{s["seg"]["id"]} {s["media_start"]:.1f}s x{s["rate"]:g}' for s in shots)
    comment = f"Pulkit B-roll text video ({mode}), 1080x1920 at 30 fps. Text: {text!r}. Shots: {desc}."
    open(os.path.join(vdir, "index.html"), "w").write(video_html(vid, dur, shots, beats_t, comment.replace("--", "-")))
    for t in texts:
        open(os.path.join(vdir, "compositions", f"text-{t['i']}.html"), "w").write(
            text_html(t["i"], t["lines"], t["y"], size, t["scrim"]))
    json.dump({"text": text, "beats": beats, "mode": mode, "duration": dur,
               "shots": [{k: v for k, v in s.items() if k not in ("seg", "info")} | {"segment": s["seg"]["id"]} for s in shots],
               "texts": texts}, open(os.path.join(vdir, "spec.json"), "w"), indent=1)

    # --- grade every shot through the canonical media-treatment command
    hf = hf_cmd()
    for i, s in enumerate(shots, 1):
        g = shot_grade(style, s["seg"], s["seg"].get("luma"))
        r = run(hf + ["media-treatment", "--selector", f"#shot-{i}", "--grading", json.dumps(g), "--apply", "--json"],
                cwd=vdir)
        if r.returncode:
            sys.exit(f"grading shot-{i} failed:\n{r.stdout[-800:]}{r.stderr[-800:]}")

    r = run(hf + ["check", "--json"], cwd=vdir)
    try:
        chk = json.loads(r.stdout[r.stdout.index("{"):])
    except ValueError:
        sys.exit("check failed to run:\n" + r.stdout[-1500:] + r.stderr[-1500:])
    errs = [f for part in ("lint", "runtime", "layout", "contrast") for f in (chk.get(part) or {}).get("findings", [])
            if f.get("severity") == "error"]
    warns = [f.get("code") for part in ("lint", "runtime", "layout", "contrast") for f in (chk.get(part) or {}).get("findings", [])
             if f.get("severity") == "warning"]
    if errs:
        sys.exit("check found errors:\n" + "\n".join(json.dumps(e)[:400] for e in errs))

    out = os.path.join(ROOT, "renders", f"{vid}.mp4")
    result = {"id": vid, "dir": vdir, "mode": mode, "duration": dur,
              "shots": [f'{s["seg"]["id"]} ({s["clip"]} @ {s["media_start"]:.2f}s, x{s["rate"]:g})' for s in shots],
              "text": [{"lines": t["lines"], "y": t["y"], "zone": t["zone"], "gradient": t["scrim"]} for t in texts],
              "layout_notes": layout_notes, "check_warnings": warns}
    if not spec.get("no_render"):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        t0 = time.time()
        r = run(hf + ["render", "--quality", "draft" if spec.get("draft") else "looks", "-o", out], cwd=vdir)
        if r.returncode or not os.path.exists(out):
            sys.exit("render failed:\n" + r.stdout[-2500:] + r.stderr[-1500:])
        bad = [l for l in (r.stdout + r.stderr).splitlines() if "media_load_failed" in l or "outside the project" in l]
        if bad:
            sys.exit("render could not read the footage:\n" + "\n".join(bad[:5]))
        result["render"] = out
        result["render_seconds"] = round(time.time() - t0, 1)
        usage.append({"id": vid, "at": datetime.now().isoformat(timespec="seconds"), "text": text,
                      "shots": [s["seg"]["id"] for s in shots]})
        json.dump(usage, open(usage_path, "w"), indent=1)
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
