#!/usr/bin/env python3
"""Media for the 16:9 Ashton edit (HyperFrames), into assets/.

The first 17.8 s copy reel DfMw6OWiKAF's opening beat for beat (fast photo cuts with smoke and photo-negative
patches, the dotted card, the logo on white, black-and-white cinematic clips and flipping money, teal film clips,
the typed line, the '70s logo, the backlit cast, the dot-matrix finale); the rest is the earlier edit re-laid
for 16:9 (the CNBC card, the trading floor, the polaroid wall).

Run: python3 -I tools/prep.py <scratchpad> [names...]
  <scratchpad> holds ash/src (the Drive videos), ash/src2, ak16/drive (the new Drive folders), pat_src.
"""
import os
import shutil
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SP = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
A = f"{ROOT}/assets"
REPO = os.path.abspath(os.path.join(ROOT, ".."))
SRC, SRC2, DRV, PAT = f"{SP}/ash/src", f"{SP}/ash/src2", f"{SP}/ak16/drive", f"{SP}/pat_src"
RPUB = f"{REPO}/ashton-insider/remotion/public"
MINT = (201, 249, 184)
INK = (8, 8, 8)
W, H = 1920, 1080
HAAR = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
for d in ("img", "clips", "fonts", "audio", "js"):
    os.makedirs(f"{A}/{d}", exist_ok=True)


def run(*args):
    subprocess.run(list(args), check=True)


def faces(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    s = 900 / max(g.shape)
    small = cv2.resize(g, None, fx=s, fy=s)
    f = HAAR.detectMultiScale(small, 1.1, 6, minSize=(28, 28))
    return [(x / s, y / s, w / s, h / s) for x, y, w, h in f]


def cover(img, cx, cy, ow=W, oh=H, zoom=1.0):
    """crop an ow:oh window around (cx, cy) (as large as fits, divided by zoom) and scale it to ow x oh"""
    ih, iw = img.shape[:2]
    ar = ow / oh
    ch = min(ih, iw / ar) / zoom
    cw = ch * ar
    x0 = int(np.clip(cx - cw / 2, 0, iw - cw))
    y0 = int(np.clip(cy - ch / 2, 0, ih - ch))
    return cv2.resize(img[y0:y0 + int(ch), x0:x0 + int(cw)], (ow, oh), interpolation=cv2.INTER_AREA if cw > ow else cv2.INTER_CUBIC)


def face_crop(path, fx=0.5, fy=0.42, zoom=1.0, pick=None, ow=W, oh=H):
    """16:9 crop that puts the chosen face at (fx, fy) of the frame"""
    img = cv2.imread(path)
    f = faces(img)
    if pick is not None and f:
        f = [sorted(f, key=pick)[0]]
    if f:
        x, y, w, h = max(f, key=lambda r: r[2] * r[3])
        ih, iw = img.shape[:2]
        ch = min(ih, iw / (ow / oh)) / zoom
        cw = ch * ow / oh
        cx = x + w / 2 + (0.5 - fx) * cw
        cy = y + h / 2 + (0.5 - fy) * ch
    else:
        cx, cy = img.shape[1] / 2, img.shape[0] / 2
    return cover(img, cx, cy, ow, oh, zoom)


def grade(img, sat=1.08, con=1.08, lift=0.0):
    f = img.astype(np.float32) / 255
    g = f.mean(axis=2, keepdims=True)
    f = g + (f - g) * sat
    f = (f - 0.5) * con + 0.5 + lift
    return np.clip(f * 255, 0, 255).astype(np.uint8)


def save(img, name, q=92):
    cv2.imwrite(f"{A}/img/{name}", img, [cv2.IMWRITE_JPEG_QUALITY, q])
    print("  img/" + name)


# ---------------------------------------------------------------- fonts, voice, the earlier edit's media
def base():
    for f in ("Light", "Regular", "Medium", "SemiBold", "Bold"):
        shutil.copy(f"/usr/share/fonts/opentype/inter/InterDisplay-{f}.otf", f"{A}/fonts/InterDisplay-{f}.otf")
    shutil.copy(f"{RPUB}/fonts/Inter-ExtraBold.woff2", f"{A}/fonts/Inter-ExtraBold.woff2")
    shutil.copy(f"{RPUB}/audio/vo_edit.wav", f"{A}/audio/vo.wav")
    shutil.copy(f"{RPUB}/clips/card.mp4", f"{A}/clips/k_card.mp4")
    for n in ("polaroid_frame.png", "clover.png", "tile_skype.png", "tile_spotify.png", "tile_uber.png", "tile_airbnb.png",
              "tile_sv.png", "wall_boards.jpg", "wall_tc50.jpg", "wall_bill.jpg", "wall_office.jpg", "wall_battlefield.jpg",
              "wall_oseary.jpg"):
        shutil.copy(f"{RPUB}/img/{n}", f"{A}/img/{n}")
    print("  fonts, vo.wav, k_card.mp4, wall images")


# ---------------------------------------------------------------- A: the fast photo cuts ("This Hollywood actor just turned")
def photos():
    P = f"{DRV}/por"
    save(grade(face_crop(f"{P}/Kutcher_TechCrunch_Disrupt_NY_2011_speaking.jpg", 0.40, 0.40, 1.05), 1.1, 1.1, -0.03), "a1.jpg")
    # three on stage: Ashton is the leftmost face
    save(grade(face_crop(f"{P}/Kutcher_TechCrunch_Disrupt_2024_cap_and_mic.jpg", 0.44, 0.36, 1.6, pick=lambda r: r[0])), "a2.jpg")
    save(grade(face_crop(f"{P}/Kutcher_EU_Commission_2023_full.jpg", 0.56, 0.36, 1.0)), "a3.jpg")
    wof = cv2.imread(f"{P}/Kutcher_Hollywood_Walk_of_Fame_2011_with_Jon_Cryer.jpg")
    save(grade(cover(wof, wof.shape[1] * 0.47, wof.shape[0] * 0.40), 1.12, 1.1), "a5.jpg")
    # Sound Ventures' mark, white on transparent (the reel's OpenAI knot over its subject)
    im = np.asarray(Image.open(f"{DRV}/sv/Sound_Ventures_icon.png").convert("L")).astype(np.float32)
    a = np.clip((255 - im) / 255 * 1.4, 0, 1)
    ys, xs = np.where(a > 0.05)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    out = np.zeros(a.shape + (4,), np.uint8)
    out[..., :3] = 255
    out[..., 3] = (a * 255).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(f"{A}/img/sv_mark.png")
    print("  img/sv_mark.png")


def cutout():
    """Ashton in black and white, cut out (the reel's Altman on blue; ours goes on mint)"""
    src = f"{DRV}/por/Kutcher_TechCrunch_Disrupt_NY_2011_hat_portrait.jpg"
    tmp = f"{SP}/ak16/cut_raw.png"
    if not os.path.exists(tmp):
        run("node", "/root/.claude/skills/hyperframes/scripts/plugin-cli.mjs", "remove-background", src, "-o", tmp)
    im = Image.open(tmp).convert("RGBA")
    rgb = np.asarray(im).astype(np.float32)
    g = rgb[..., :3] @ np.float32([0.299, 0.587, 0.114])
    g = np.clip((g - 128) * 1.3 + 128, 0, 255)
    out = np.dstack([g, g, g, rgb[..., 3]]).astype(np.uint8)
    o = Image.fromarray(out, "RGBA")
    o = o.crop(o.getbbox())
    o.thumbnail((1400, 1150))
    o.save(f"{A}/img/a6_cut.png")
    print("  img/a6_cut.png", o.size)


def smoke():
    """thin white smoke wisps on transparent, wider than the frame so they can drift"""
    rng = np.random.default_rng(11)
    w, h = 2600, 1080
    acc = np.zeros((h, w), np.float32)
    for _ in range(26):                                  # each wisp: a wavy line, blurred
        y0 = rng.uniform(80, h - 80)
        amp, per, ph = rng.uniform(30, 140), rng.uniform(500, 1400), rng.uniform(0, 6.3)
        slope = rng.uniform(-0.25, 0.25)
        xs = np.arange(w)
        ys = y0 + slope * (xs - w / 2) + amp * np.sin(xs / per * 6.283 + ph)
        layer = np.zeros((h, w), np.float32)
        pts = np.stack([xs, ys], 1).astype(np.int32)
        cv2.polylines(layer, [pts], False, rng.uniform(0.25, 0.8), int(rng.uniform(2, 7)), cv2.LINE_AA)
        acc += cv2.GaussianBlur(layer, (0, 0), rng.uniform(4, 16))
    noise = cv2.GaussianBlur(rng.random((h // 8, w // 8)).astype(np.float32), (0, 0), 2)
    acc *= cv2.resize(noise, (w, h)) * 1.6
    a = np.clip(acc / acc.max() * 1.3, 0, 1) ** 1.2
    out = np.zeros((h, w, 4), np.uint8)
    out[..., :3] = 240
    out[..., 3] = (a * 210).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(f"{A}/img/smoke.png")
    print("  img/smoke.png")


def grain():
    rng = np.random.default_rng(5)
    n = (rng.normal(0, 1, (512, 512)) * 38 + 128).clip(0, 255).astype(np.uint8)
    Image.fromarray(np.dstack([n, n, n, np.full_like(n, 40)]), "RGBA").save(f"{A}/img/grain.png")
    print("  img/grain.png")


# ---------------------------------------------------------------- B: the dotted card ("a $435 million bet on")
def stipple(gray, cell, dot_max, color, bg=None, gamma=1.0):
    h, w = gray.shape
    im = Image.new("RGBA", (w, h), bg if bg else (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for y in range(cell // 2, h, cell):
        for x in range(cell // 2, w, cell):
            v = 1 - gray[y, x] / 255
            r = dot_max * (v ** gamma)
            if r > 0.6:
                d.ellipse([x - r, y - r, x + r, y + r], fill=color)
    return im


def card():
    # Franklin's portrait from the $100 bill, drawn in black dots on a white card (the reel's dotted globe)
    bill = cv2.imread(f"{DRV}/money/US_100_dollar_bill_series_1996_1999.jpg")
    bh, bw = bill.shape[:2]
    por = bill[int(bh * 0.10):int(bh * 0.94), int(bw * 0.29):int(bw * 0.62)]
    g = cv2.cvtColor(por, cv2.COLOR_BGR2GRAY)
    g = cv2.resize(g, (560, int(560 * g.shape[0] / g.shape[1])), interpolation=cv2.INTER_CUBIC)
    g = cv2.equalizeHist(g)
    g = cv2.GaussianBlur(g, (0, 0), 1.2)
    dots = stipple(g, 9, 5.2, (12, 12, 12, 255), gamma=1.25)
    cw, ch = 600, 820
    card = Image.new("RGB", (cw, ch), (250, 250, 248))
    card.paste(dots, ((cw - dots.width) // 2, (ch - dots.height) // 2), dots)
    card.save(f"{A}/img/b_card.png")
    # two small cards: the same dotted Franklin, small and in mint (the reel repeats its dotted globe small, in red)
    for i, zoom in enumerate((1.0, 1.35)):
        g2 = cv2.resize(g, (int(170 * zoom), int(170 * zoom * g.shape[0] / g.shape[1])), interpolation=cv2.INTER_AREA)
        dots = stipple(g2, 5, 2.4, (54, 160, 84, 255), gamma=1.3)
        sm = Image.new("RGB", (190, 250), (250, 250, 248))
        sm.paste(dots, ((190 - dots.width) // 2, (250 - dots.height) // 2), dots)
        sm.save(f"{A}/img/b_small{i}.png")
    print("  img/b_card.png b_small0.png b_small1.png")


# ---------------------------------------------------------------- C: the Anthropic lockup ("Anthropic")
def anthropic():
    im = np.asarray(Image.open(f"{DRV}/anth/Anthropic_logo_wordmark_on_white.png").convert("L")).astype(np.float32)
    a = np.clip((255 - im) / 230, 0, 1)
    ys, xs = np.where(a > 0.05)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    word = np.zeros(a.shape + (4,), np.uint8)
    word[..., 3] = (a * 255).astype(np.uint8)
    word[..., :3] = 18
    Image.fromarray(word, "RGBA").save(f"{A}/img/c_word.png")
    # the A\ monogram: the wordmark's own A and backslash, on Anthropic's tan rounded square
    cols = np.where(a.max(axis=0) > 0.3)[0]
    gaps = np.where(np.diff(cols) > 3)[0]
    starts = [cols[0]] + [cols[g + 1] for g in gaps]
    ends = [cols[g] for g in gaps] + [cols[-1]]
    glyphs = list(zip(starts, ends))                     # A N T H R O P \ C
    gA, gS = glyphs[0], glyphs[7]
    A_ = a[:, gA[0]:gA[1] + 1]
    S_ = a[:, gS[0]:gS[1] + 1]
    gap = int(a.shape[0] * 0.06)
    mono = np.zeros((a.shape[0], A_.shape[1] + gap + S_.shape[1]), np.float32)
    mono[:, :A_.shape[1]] = A_
    mono[:, A_.shape[1] + gap:] = S_
    size = 400
    sq = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(sq).rounded_rectangle([0, 0, size - 1, size - 1], radius=86, fill=(212, 162, 127, 255))
    mh = int(size * 0.40)
    mw = int(mono.shape[1] * mh / mono.shape[0])
    m = Image.fromarray((mono * 255).astype(np.uint8), "L").resize((mw, mh), Image.LANCZOS)
    ink = Image.new("RGBA", (mw, mh), (20, 20, 19, 255))
    sq.paste(ink, ((size - mw) // 2, (size - mh) // 2 + int(size * 0.01)), m)
    sq.save(f"{A}/img/c_icon.png")
    print("  img/c_word.png c_icon.png", word.shape[1::-1])


# ---------------------------------------------------------------- clips
def clip(name, src, t0, dur, vf, fps=30):
    run("ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-t", str(dur), "-i", src, "-vf", f"{vf},fps={fps},format=yuv420p",
        "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-movflags", "+faststart", f"{A}/clips/{name}.mp4")
    print(f"  clips/{name}.mp4  {os.path.basename(src)} {t0}+{dur}")


# looks (black and white, dark teal) are applied in the compositions with `hyperframes media-treatment`, not baked in
BW = "null"
TEAL = "null"


def clips():
    allm = f"{PAT}/all_movie_clips.mp4"
    lal = f"{SRC}/v_archivobandida.mp4"
    # A9: the actor, walking at us through a crowd (A Lot Like Love), face on the left third, text on the right
    clip("a7_walk", lal, 44.0, 1.1, "crop=1800:1012:0:30,scale=1920:1080:flags=lanczos")
    # D: black-and-white cinema in suits (Tenet, from the Pattinson folder), the actor in a suit, then the money
    clip("d1_tenet", allm, 21.6, 0.7, f"crop=1500:844:360:200,scale=1920:1080:flags=lanczos,{BW}")
    clip("d2_walk", lal, 46.2, 0.7, f"crop=1800:1012:0:40,scale=1920:1080:flags=lanczos,{BW}")
    clip("d3_tenet", allm, 20.6, 0.7, f"crop=1400:788:420:250,scale=1920:1080:flags=lanczos,{BW},boxblur=2:1")
    clip("d4_money", f"{REPO}/dimon-src/_drive/money asset.mp4", 0.0, 1.4, f"scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,{BW}")
    # E: The Butterfly Effect, dark teal (the reel's Fight Club): the film band of the vertical edit, 16:9
    vel = f"{SRC}/v_velvet.mp4"
    band = "crop=900:506:110:660,scale=1920:1080:flags=lanczos"   # inside the film band, clear of the edit's watermark
    for i, t in enumerate((13.1, 14.2, 25.0, 27.0, 31.6)):
        clip(f"e{i}", vel, t, 0.6, f"{band},{TEAL}")
    # G/H: That '70s Show
    sec = f"{SRC}/v_25secret.mp4"
    clip("g_kelso", sec, 8.0, 1.0, "scale=1920:1080")
    clip("h_cast", sec, 22.4, 1.2, "scale=1920:1080")
    clip("h_couch", sec, 64.0, 1.5, "scale=1920:1080,tblend=all_mode=average")
    # J: on CNBC (the reel's Gates on Fallon), the lower-third band cropped away
    clip("j_cnbc", f"{SRC}/clip_soundventures.mp4", 186.0, 0.5, "crop=1310:737:310:15,scale=1920:1080:flags=lanczos")


def grabs():
    """stills for the '70s beat (G): Kelso's grin in four duotones, for the 2-frame alternation"""
    cap = cv2.VideoCapture(f"{SRC}/v_25secret.mp4")
    cap.set(cv2.CAP_PROP_POS_MSEC, 8600)
    ok, fr = cap.read()
    fr = cv2.resize(fr, (W, H))
    g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    tones = {"orange": ((10, 4, 0), (255, 150, 40)), "blue": ((6, 4, 30), (90, 140, 255)),
             "yellow": ((250, 250, 240), (230, 190, 20)), "mint": ((8, 8, 8), MINT)}
    for n, (lo, hi) in tones.items():
        lo, hi = np.float32(lo[::-1]), np.float32(hi[::-1])
        img = lo * (1 - g[..., None]) + hi * g[..., None]
        save(np.clip(img, 0, 255).astype(np.uint8), f"g_{n}.jpg")
    save(fr, "g_kelso.jpg")
    # the '70s badge, glowing on black (the reel's orange sun)
    badge = Image.open(f"{DRV}/kelso/That_70s_Show_logo_orange_badge.png").convert("RGB")
    badge.thumbnail((900, 900))
    badge.save(f"{A}/img/g_badge.png")
    print("  img/g_badge.png")


# ---------------------------------------------------------------- J: the dot-matrix (the reel's LED Creation of Adam)
def dots():
    # the cut-out Ashton on black: the LEDs draw his figure and leave the black for the line over it
    cut = Image.open(f"{A}/img/a6_cut.png").convert("RGBA")
    cut.thumbnail((1500, 1000))
    canvas0 = Image.new("RGB", (W, H), (0, 0, 0))
    canvas0.paste(cut, ((W - cut.width) // 2 + 60, H - cut.height + 40), cut)
    img = cv2.cvtColor(np.asarray(canvas0), cv2.COLOR_RGB2BGR)
    out = f"{SP}/ak16/dots"
    os.makedirs(out, exist_ok=True)
    n = 60                                                # 2 s at 30 fps
    for i in range(n):
        t = i / (n - 1)
        z = 1.0 + 0.08 * t
        fr = cover(img, W / 2, H / 2, W, H, z)
        cell = int(round(26 - 10 * min(1, t * 3)))        # pixelates in: big cells first, then the LED grid
        small = cv2.resize(fr, (W // cell, H // cell), interpolation=cv2.INTER_AREA)
        lum = small.astype(np.float32).mean(axis=2) / 255
        canvas = np.zeros((H, W, 3), np.uint8)
        for yy in range(small.shape[0]):
            for xx in range(small.shape[1]):
                v = lum[yy, xx]
                if v < 0.08:
                    continue
                c = small[yy, xx].astype(np.float32)
                c = (c * 0.35 + 255 * v * 0.65) * 0.78    # mostly white LEDs, a little of the photo's colour, dimmed for the type
                if v > 0.55 and (xx * 7 + yy * 3) % 11 == 0:
                    c = np.float32(MINT[::-1])
                s = max(1, int(cell * 0.30 + cell * 0.32 * v))
                x0, y0 = xx * cell + cell // 2, yy * cell + cell // 2
                cv2.rectangle(canvas, (x0 - s, y0 - s), (x0 + s, y0 + s), c.tolist(), -1)
        cv2.imwrite(f"{out}/d{i:03d}.png", canvas)
    run("ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", f"{out}/d%03d.png", "-c:v", "libx264", "-preset", "slow",
        "-crf", "16", "-pix_fmt", "yuv420p", f"{A}/clips/j_dots.mp4")
    print("  clips/j_dots.mp4")


# ---------------------------------------------------------------- L: the trading floor, horizontal
def nyse():
    img = cv2.imread(f"{SRC2}/nyse_bw.jpg")
    im = cover(img, img.shape[1] * 0.5, img.shape[0] * 0.5, 2112, 1188)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    g = np.clip((g - 0.5) * 1.25 + 0.5, 0, 1) ** 1.35
    rgb = np.float32(INK)[None, None] * (1 - g[..., None]) + np.float32(MINT)[None, None] * g[..., None]
    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).save(f"{A}/img/l_nyse.jpg", quality=90)
    print("  img/l_nyse.jpg")


# ---------------------------------------------------------------- v2: more Ashton video, the user's overlays
S3, S4, OV = f"{SP}/ash/src3", f"{SP}/ash/src4", f"{SP}/ak16/ov"


def grab(src, t):
    """one frame of a video (BGR)"""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", src, "-frames:v", "1", "-f", "image2pipe",
                          "-vcodec", "png", "-"], capture_output=True, check=True).stdout
    return cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)


def fit(img, y0, y1, x0, x1):
    return cv2.resize(img[y0:y1, x0:x1], (W, H), interpolation=cv2.INTER_CUBIC)


def v2stills():
    """the reel's opening photos, one every few frames: horizontal frames from Ashton's interviews and stages"""
    save(grade(fit(grab(f"{SRC}/clip_soundventures.mp4", 226.0), 15, 752, 310, 1620), 1.04, 1.08), "a1.jpg")  # CNBC, above the lower third
    save(grade(grab(f"{S3}/v_primeq.mp4", 161.0), 1.04, 1.08), "a2.jpg")                                      # seated on the Prime Quadrant stage
    save(grade(fit(grab(f"{SRC}/v_25secret.mp4", 1226.0), 30, 919, 0, 1580), 1.0, 1.08), "a3.jpg")           # the Senate hearing (abc bug cropped)
    save(grade(grab(f"{S3}/v_primeq.mp4", 575.0), 1.04, 1.08), "a4.jpg")                                      # close on stage, headset mic
    save(grade(fit(grab(f"{SRC}/v_twin.mp4", 24.3), 62, 850, 280, 1680), 1.04, 1.06), "a5.jpg")              # ET sit-down (logos cropped)
    # the cut-out: waist-up at an event (ET), black and white, for the mint field
    raw = f"{SP}/ak16/cut_event.png"
    src = f"{SP}/ak16/cut_event_src.png"
    if not os.path.exists(raw):
        cv2.imwrite(src, grab(f"{SRC}/v_twin.mp4", 121.0)[0:1000, 240:1920])
        run("node", "/root/.claude/skills/hyperframes/scripts/plugin-cli.mjs", "remove-background", src, "-o", raw)
    im = np.asarray(Image.open(raw).convert("RGBA")).astype(np.float32)
    g = im[..., :3] @ np.float32([0.299, 0.587, 0.114])
    g = np.clip((g - 118) * 1.35 + 128, 0, 255)
    o = Image.fromarray(np.dstack([g, g, g, im[..., 3]]).astype(np.uint8), "RGBA")
    o = o.crop(o.getbbox())
    o.thumbnail((1500, 1080))
    o.save(f"{A}/img/a6_cut.png")
    print("  img/a6_cut.png", o.size)


def v2clips():
    sec_ = f"{SRC}/v_25secret.mp4"
    # D: Anthropic's listing at Nasdaq (the user's IPO video), then Ashton in black and white, then the money
    clip("d1_ipo", f"{S4}/v_anth_ipo.mp4", 3.0, 0.5, "scale=-2:1080,crop=1920:1080")
    clip("d2_turn", f"{SRC}/v_archivobandida.mp4", 23.2, 0.5, "crop=1800:1012:0:30,scale=1920:1080:flags=lanczos")
    clip("d3_jobs", f"{SRC}/v_twin.mp4", 41.0, 0.6, "crop=1500:844:270:0,scale=1920:1080:flags=lanczos,"   # clear of the ET bug (x 106-253, y 858-1006)
         
         "gblur=sigma=42:sigmaV=0.01:enable='lt(t,0.066)',gblur=sigma=14:sigmaV=0.01:enable='between(t,0.066,0.13)'")  # the whip-in, streaked
    clip("d5_money", f"{REPO}/dimon-src/_drive/money asset.mp4", 5.2, 0.2, "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080")
    # E: a sixth Butterfly Effect shot, inside the film band of the vertical edit
    clip("e5", f"{SRC}/v_velvet.mp4", 16.4, 0.5, "crop=900:506:110:660,scale=1920:1080:flags=lanczos")
    # H: That '70s Show moving: Kelso made up by Jackie, then the gang in the basement
    clip("h1_kelso", sec_, 55.3, 1.3, "scale=1920:1080")
    clip("h2_gang", sec_, 42.6, 1.5, "scale=1920:1080")
    # J: on CONAN (the reel's Gates on Fallon), the tbs bug cropped
    clip("j_conan", f"{S3}/v_conan.mp4", 13.4, 0.5, "crop=1700:956:110:0,scale=1920:1080:flags=lanczos")


def v2overlays():
    """the user's overlays, screen-blended at low opacity in the compositions"""
    sc = "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080"
    clip("ov_track", f"{OV}/ov3.mp4", 0.0, 4.9, sc)      # tracking boxes (the reel's thin rectangles on its photos)
    clip("ov_leak", f"{OV}/ov5.mp4", 0.0, 1.29, sc)      # blue-white light leak (the reel's streaks on its red page)
    clip("ov_film", f"{OV}/ov6.mp4", 0.0, 1.5, sc)       # film burn with a white bloom
    clip("ov_hud", f"{OV}/ov2.mp4", 0.0, 4.0, sc)        # dashed HUD lines


def v2dots():
    """the reel's LED dot-matrix: the Startup Battlefield stage, dim squares on black so the line over it reads"""
    img = cv2.imread(f"{DRV}/inv/Kutcher_TechCrunch_Disrupt_SF_2011_Startup_Battlefield.jpg")
    out = f"{SP}/ak16/dots2"
    os.makedirs(out, exist_ok=True)
    n = 60
    cell = 16
    for i in range(n):
        t = i / (n - 1)
        fr = cover(img, img.shape[1] * 0.5, img.shape[0] * 0.48, W, H, 1.0 + 0.07 * t)
        small = cv2.resize(fr, (W // cell, H // cell), interpolation=cv2.INTER_AREA)
        lum = small.astype(np.float32).mean(axis=2) / 255
        canvas = np.zeros((H, W, 3), np.uint8)
        for yy in range(small.shape[0]):
            for xx in range(small.shape[1]):
                v = lum[yy, xx]
                if v < 0.10:
                    continue
                c = (small[yy, xx].astype(np.float32) * 0.3 + 255 * v * 0.7) * 0.62
                h = (xx * 7 + yy * 13 + i // 3) % 23
                if v > 0.45 and h == 0:
                    c = np.float32(MINT[::-1]) * 0.9
                elif v > 0.35 and h == 5:
                    c = np.float32((235, 170, 80)) * 0.8          # a few blue LEDs, as in the reel
                s = max(1, int(cell * 0.18 + cell * 0.22 * v))
                x0, y0 = xx * cell + cell // 2, yy * cell + cell // 2
                cv2.rectangle(canvas, (x0 - s, y0 - s), (x0 + s, y0 + s), c.tolist(), -1)
        cv2.imwrite(f"{out}/d{i:03d}.png", canvas)
    run("ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", f"{out}/d%03d.png", "-c:v", "libx264", "-preset", "slow",
        "-crf", "16", "-pix_fmt", "yuv420p", f"{A}/clips/j_dots.mp4")
    # the stage photo itself, for the frames before it turns into dots
    save(grade(cover(img, img.shape[1] * 0.5, img.shape[0] * 0.48, W, H, 1.0), 1.05, 1.08), "j_stage.jpg")
    print("  clips/j_dots.mp4")


# ---------------------------------------------------------------- v3: 25.8-42 s, "By 2016 ... called stupid"
S5 = f"{SP}/ash/src5"


def key_white(path, out, size=None, thresh=212):
    """a logo on white (or a fake checkerboard) -> transparent PNG: light, neutral pixels become clear"""
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    mx, mn = im.max(axis=2), im.min(axis=2)
    neutral = (mx - mn) < 26
    light = np.clip((mn - thresh) / (255 - thresh), 0, 1)
    alpha = 1 - np.where(neutral, light, 0)
    a = (alpha * 255).astype(np.uint8)
    o = Image.fromarray(np.dstack([im.astype(np.uint8), a]), "RGBA")
    o = o.crop(o.getbbox())
    if size:
        o.thumbnail(size)
    o.save(f"{A}/img/{out}")
    print("  img/" + out, o.size)


def v3stills():
    L_ = f"{DRV}/logos"
    key_white(f"{L_}/Uber_logo_2018_wordmark_on_white.png", "n_uber.png", (900, 400))
    # Airbnb from the clean Belo artwork: the wordmark, and the symbol on its own
    key_white(f"{L_}/Airbnb_logo_Belo_wordmark.png", "n_airbnb_wm.png", (900, 300))
    wm = Image.open(f"{A}/img/n_airbnb_wm.png")
    sym = wm.crop((0, 0, int(wm.width * 0.27), wm.height))
    sym.crop(sym.getbbox()).save(f"{A}/img/n_airbnb.png")
    print("  img/n_airbnb.png (symbol)")
    key_white(f"{L_}/Spotify_icon_2024_green.png", "n_spotify.png", (600, 600))
    key_white(f"{L_}/Skype_logo_2019_present_icon.png", "n_skype.png", (600, 600))
    key_white(f"{L_}/OpenAI_logo_2025_blossom_symbol_on_white.png", "n_openai.png", (600, 600))
    # white versions of the black marks, for the black page
    for n in ("n_uber", "n_openai"):
        im = Image.open(f"{A}/img/{n}.png").convert("RGBA")
        a = np.asarray(im)
        w = np.dstack([np.full(a.shape[:2], 245, np.uint8)] * 3 + [a[..., 3]])
        Image.fromarray(w, "RGBA").save(f"{A}/img/{n}_w.png")
        print(f"  img/{n}_w.png")
    key_white(f"{DRV}/sv2/A-Grade_Investments_logo.png", "n_agrade.png", (1014, 392), thresh=230)
    ag_ = Image.open(f"{A}/img/n_agrade.png")
    ag_.resize((ag_.width * 2, ag_.height * 2), Image.LANCZOS).save(f"{A}/img/n_agrade.png")   # the source is small; scale it here, not in CSS
    # the Uber car, cut out (the reel's cars flickering on white)
    raw = f"{SP}/ak16/uber_car_cut.png"
    if not os.path.exists(raw):
        src = f"{SP}/ak16/uber_car_src.png"
        img = cv2.imread(f"{L_}/Uber_self_driving_car_San_Francisco.jpg")
        h_, w_ = img.shape[:2]
        cv2.imwrite(src, img[int(h_ * 0.30):int(h_ * 0.98), 0:int(w_ * 0.62)])
        run("node", "/root/.claude/skills/hyperframes/scripts/plugin-cli.mjs", "remove-background", src, "-o", raw)
    o = Image.open(raw).convert("RGBA")
    o = o.crop(o.getbbox())
    o.thumbnail((900, 500))
    o.save(f"{A}/img/n_car.png")
    print("  img/n_car.png", o.size)
    # Ashton and Guy Oseary on the A-Grade stage, Disrupt NY 2013
    ag = cv2.imread(f"{DRV}/oseary/Oseary_and_Kutcher_A-Grade_Disrupt_NY_2013_alt.jpg")
    save(grade(cover(ag, ag.shape[1] * 0.5, ag.shape[0] * 0.45, W, H, 1.0), 1.04, 1.08), "n_agstage.jpg")
    for f in ("InstrumentSerif-Italic.woff2",):
        shutil.copy(f"{REPO}/gta6/assets/fonts/{f}", f"{A}/fonts/{f}")
    print("  fonts/InstrumentSerif-Italic.woff2")


def v3clips():
    sec_ = f"{SRC}/v_25secret.mp4"
    clip("n_cap", sec_, 1112.6, 2.0, "scale=1920:1080")                                   # Disrupt, the red cap
    clip("n_tux", f"{SRC}/v_twin.mp4", 151.6, 1.1, "crop=1600:900:320:0,scale=1920:1080:flags=lanczos")   # an awards red carpet
    clip("n_disrupt", sec_, 1135.0, 1.4, "scale=1920:1080")                              # on stage at Disrupt, mic in hand
    clip("n_mad1", f"{S5}/c1.mp4", 26.4, 0.8, "crop=1440:810:0:135,scale=1920:1080:flags=lanczos")       # Madonna, Truth or Dare
    clip("n_mad2", f"{S5}/c1.mp4", 83.7, 0.8, "crop=1440:810:0:135,scale=1920:1080:flags=lanczos")
    clip("n_guy", f"{S5}/c2.mp4", 12.0, 1.0, "crop=1080:608:0:656,scale=1920:1080:flags=lanczos")        # Guy Oseary
    clip("n_jobs", f"{SRC}/v_twin.mp4", 41.3, 0.3, "crop=1500:844:270:0,scale=1920:1080:flags=lanczos")  # under the JOBS sign


def v3audio():
    """the voice continues to "...called stupid" (the original file; the first 25.8 s are the edit's, sample for sample)"""
    run("ffmpeg", "-v", "error", "-y", "-i", f"{SRC}/vo.mp3", "-af", "atrim=0:41.80,afade=t=out:st=41.70:d=0.10,apad=whole_dur=42.0",
        "-ar", "48000", "-ac", "2", f"{A}/audio/vo.wav")
    print("  audio/vo.wav 42.0 s")


if __name__ == "__main__":
    ALL = {f.__name__: f for f in (base, photos, cutout, smoke, grain, card, anthropic, clips, grabs, dots, nyse,
                                    v2stills, v2clips, v2overlays, v2dots, v3stills, v3clips, v3audio)}
    for name in sys.argv[2:] or list(ALL):
        ALL[name]()
