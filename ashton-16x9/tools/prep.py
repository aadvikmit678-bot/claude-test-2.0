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


# ---------------------------------------------------------------- v5: the user's notes on v4 (more video, clean faces, Kelso on video)
CN = "crop=1310:737:310:15,scale=1920:1080:flags=lanczos"      # CNBC, above its lower third
CNG = "crop=1352:760:289:0,scale=1920:1080:flags=lanczos"      # CNBC's full-screen graphics, above the lower third
ETC = "crop=1520:855:290:0,scale=1920:1080:flags=lanczos"      # ET: clear of its bug (bottom left, x 106-253, y 858-1006) and the Checkup bug (top left, x 71-282)
CO = "crop=1700:956:110:0,scale=1920:1080:flags=lanczos"       # CONAN: clear of the tbs bug
SEN = "crop=1580:889:0:30,scale=1920:1080:flags=lanczos"       # the Senate hearing: clear of the abc bug
PQC = "crop=1680:945:120:40,scale=1920:1080:flags=lanczos"     # Prime Quadrant, a little closer
FULL = "scale=1920:1080"
MONEY = "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080"
MG = f"{REPO}/ashton-insider/remotion/public/mg16"             # the Remotion motion graphics' media


def v5clips():
    """every clip is 0.6 s (18 frames) or more, longer than any use of it, so nothing freezes"""
    sec_, pq, sv = f"{SRC}/v_25secret.mp4", f"{S3}/v_primeq.mp4", f"{SRC}/clip_soundventures.mp4"
    tw, co, lal = f"{SRC}/v_twin.mp4", f"{S3}/v_conan.mp4", f"{SRC}/v_archivobandida.mp4"
    money = f"{REPO}/dimon-src/_drive/money asset.mp4"
    # the user's three newer videos: WIRED's autocomplete interview, Sound Ventures at Disrupt (720p), Fallon
    wd, sv6, fa = f"{SP}/ash/src6/v_wired.mp4", f"{SP}/ash/src6/v_svinv.mp4", f"{SP}/ash/src6/v_fallon.mp4"
    for name, src, t0, vf in (
        # A: a clean close-up instead of the cut-out on mint; "Hollywood actor" over three of his films
        ("a6_pq", pq, 558.2, PQC),
        ("a8_lal", sec_, 509.0, FULL),                    # a dinner scene, a different look from the walk
        ("a9_dude", sec_, 524.0, FULL),
        # B: Sound Ventures' AI fund on CNBC: OpenAI, Anthropic, Stability
        ("b_fund", sv, 112.6, CNG),
        # D: the money keeps flipping under "$7.5 billion dollars"
        ("d6_money", money, 1.6, MONEY), ("d7_money", money, 3.3, MONEY), ("d8_money", money, 6.4, MONEY),
        # E: "his name is Ashton Kutcher": six clean interviews, his face in full view
        ("e_pq1", pq, 184.0, PQC), ("e_cnbc1", sv, 80.0, CN), ("e_et1", tw, 0.2, ETC), ("e_conan1", co, 12.5, CO),
        ("e_pq2", pq, 279.0, PQC), ("e_sen1", sec_, 1229.0, SEN), ("e_w1", wd, 96.5, FULL), ("e_f1", fa, 229.0, FULL),
        # F/G: That '70s Show playing under "you might know him as Michael Kelso"
        ("k1_credits", sec_, 0.3, FULL), ("k6_couch", sec_, 49.6, FULL), ("k2_smile", sec_, 8.6, FULL),
        ("k5_fez", sec_, 899.2, FULL), ("k4_diner", sec_, 60.1, FULL),
        # H: "the dim-witted guy from": a montage; then the basement, then the show's own title
        ("h_lip", sec_, 56.0, FULL), ("h_party", sec_, 52.0, FULL), ("h_sling", sec_, 135.0, FULL), ("h_couch", sec_, 64.5, FULL),
        ("h_gang2", sec_, 42.0, FULL), ("h_title", sec_, 3.2, FULL),
        # J: "smartest investors in tech": seven interviews, one every eight frames
        ("j_pqwide", pq, 133.5, FULL), ("j_cap", sec_, 1113.6, FULL), ("j_pq3", pq, 233.0, PQC), ("j_et2", tw, 121.0, ETC),
        ("j_cnbc2", sv, 137.0, CN), ("j_pq4", pq, 142.5, PQC), ("j_sen2", sec_, 1251.0, SEN), ("j_conan2", co, 104.0, CO),
        ("j_sv1", sv6, 187.0, FULL), ("j_sv2", sv6, 355.0, FULL), ("j_w2", wd, 184.5, FULL), ("j_sv3", sv6, 565.0, FULL),
        # N1: "he'd turned $30 million": five interviews
        ("n1_pq", pq, 1334.0, PQC), ("n1_cnbc", sv, 236.0, CN), ("n1_et", tw, 26.0, ETC), ("n1_conan", co, 60.0, CO),
        ("n1_pq2", pq, 1351.0, PQC), ("n1_sv", sv6, 243.0, FULL), ("n1_f", fa, 383.0, FULL), ("n1_w", wd, 151.5, FULL),
        # N2: four red carpets, then the stage
        ("n2_jobs", tw, 8.0, ETC), ("n2_tribeca", tw, 131.4, ETC), ("n2_tux", tw, 152.6, ETC), ("n2_mila", tw, 155.5, ETC),
        ("n2_pq", pq, 92.0, PQC), ("n2_sv", sv6, 579.0, FULL),
        # under "By 2016" and the counter: more of him on stage and on TV
        ("y_f1", fa, 47.0, FULL), ("y_w1", wd, 124.0, FULL), ("y_sv1", sv6, 453.0, FULL), ("y_f2", fa, 159.0, FULL),
    ):
        clip(name, src, t0, 0.6, vf)
    # D: the Jobs premiere as a plain cut (no whip streak)
    clip("d3_jobs", tw, 41.0, 0.6, "crop=1500:844:270:0,scale=1920:1080:flags=lanczos")


def v5stills():
    """photo montages (16:9) for the lines that had one picture or only type"""
    I, P = f"{DRV}/inv", f"{DRV}/por"
    for name, path, fy in (
        # "REAL LIFE": Ashton with founders and investors
        ("rl1", f"{I}/Kutcher_with_Michael_Arrington_Disrupt_NY_2011.jpg", 0.4), ("rl2", f"{I}/Kutcher_with_Paul_Graham_Disrupt_NY_2011.jpg", 0.4),
        ("rl3", f"{I}/Kutcher_with_Ron_Conway_Disrupt_NY_2011.jpg", 0.4), ("rl4", f"{I}/Kutcher_with_Tony_Hsieh.jpg", 0.4),
        # "By 2016": the stages
        ("y1", f"{P}/Kutcher_TechCrunch50_on_stage.jpg", 0.4), ("y2", f"{I}/Kutcher_OMR22_Hamburg_stage_wide_2022.jpg", 0.4),
        ("y3", f"{I}/Kutcher_Y_Combinator_Startup_School_audience.jpg", 0.4), ("y4", f"{I}/Kutcher_TechCrunch_Disrupt_SF_2019_on_stage.jpg", 0.4),
        # "into over $250 million": under the counter
        ("c1", f"{I}/Kutcher_TechCrunch_Disrupt_2024_fireside.jpg", 0.4), ("c2", f"{I}/Kutcher_TechCrunch_Disrupt_2024_panel_wide.jpg", 0.4),
        ("c3", f"{I}/Kutcher_TechCrunch_Disrupt_SF_2018_panel.jpg", 0.4), ("c4", f"{I}/Kutcher_TechCrunch50_investor_on_stage.jpg", 0.4),
        ("c5", f"{I}/Kutcher_and_Sarah_Lacy_Disrupt_NY_2011_wide.jpg", 0.4), ("c6", f"{P}/Kutcher_TechCrunch_Disrupt_2024_interview.jpg", 0.4),
        ("c7", f"{P}/Kutcher_OMR22_conference_stage_2022.jpg", 0.4), ("c8", f"{I}/Kutcher_on_stage_with_Michael_Arrington.jpg", 0.4),
        # "he started A-Grade": Ashton and Guy Oseary on stage, Disrupt NY 2013
        ("ag1", f"{I}/Kutcher_and_Guy_Oseary_A-Grade_Disrupt_NY_2013.jpg", 0.42), ("ag2", f"{I}/Kutcher_and_Guy_Oseary_A-Grade_Disrupt_NY_2013_wide.jpg", 0.42),
        ("ag3", f"{I}/Kutcher_A-Grade_TechCrunch_Disrupt_NY_2013_cap.jpg", 0.42),
    ):
        save(grade(face_crop(path, 0.5, fy), 1.04, 1.06), f"{name}.jpg")


def brand_card(logo, bg, frac, out, size=900):
    """a company's own logo artwork on its colour, printed like a photo (a soft vignette and grain)"""
    card_ = Image.new("RGB", (size, size), bg)
    lg = Image.open(logo).convert("RGBA")
    lg = lg.crop(lg.getbbox())
    w = int(size * frac)
    lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
    card_.paste(lg, ((size - lg.width) // 2, (size - lg.height) // 2), lg)
    a = np.asarray(card_).astype(np.float32)
    yy, xx = np.mgrid[0:size, 0:size] / (size - 1) - 0.5
    a *= (1 - 0.22 * np.clip((xx ** 2 + yy ** 2) * 2.2, 0, 1))[..., None]
    a += np.random.default_rng(7).normal(0, 4.0, a.shape[:2])[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f"{MG}/{out}", quality=92)
    print(f"  mg16/{out}")


def v5mg():
    """media for the Remotion motion graphics (the card and polaroid wall, the logos): ashton-insider/remotion/public/mg16"""
    os.makedirs(MG, exist_ok=True)
    I, P, L_ = f"{DRV}/inv", f"{DRV}/por", f"{DRV}/logos"
    # the talking head that becomes the card: CNBC, above its lower third
    run("ffmpeg", "-v", "error", "-y", "-ss", "186.0", "-t", "8.2", "-i", f"{SRC}/clip_soundventures.mp4", "-vf", f"{CN},fps=30,format=yuv420p",
        "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-movflags", "+faststart", f"{MG}/cnbc.mp4")
    print("  mg16/cnbc.mp4")
    # the wall's photos, square for the polaroid window: his investor life, and the trading floor
    for name, path in (
        ("p01", f"{I}/Kutcher_A-Grade_TechCrunch_Disrupt_NY_2013_cap.jpg"), ("p02", f"{I}/Kutcher_and_Guy_Oseary_A-Grade_Disrupt_NY_2013.jpg"),
        ("p03", f"{I}/Kutcher_with_Michael_Arrington_Disrupt_NY_2011.jpg"), ("p04", f"{I}/Kutcher_with_Paul_Graham_Disrupt_NY_2011.jpg"),
        ("p05", f"{I}/Kutcher_on_panel_with_Charlie_Rose_Disrupt_NY_2011.jpg"), ("p06", f"{P}/Kutcher_TechCrunch_Disrupt_NY_2011_speaking.jpg"),
        ("p07", f"{I}/Kutcher_on_stage_with_Michael_Arrington.jpg"), ("p08", f"{I}/Kutcher_with_Jason_Goldberg_TechCrunch50.jpg"),
        ("p09", f"{I}/Kutcher_with_Tony_Hsieh.jpg"), ("p10", f"{P}/Kutcher_TechCrunch_Disrupt_2024_cap_and_mic.jpg"),
        ("p11", f"{I}/Kutcher_OMR22_Hamburg_stage_wide_2022.jpg"), ("p12", f"{I}/Kutcher_TechCrunch50_investor_on_stage.jpg"),
        ("p13", f"{SRC2}/nyse_bw.jpg"), ("p14", f"{P}/Kutcher_portrait_EU_Commission_2023.jpg"),
        ("p15", f"{I}/Kutcher_with_Ron_Conway_Disrupt_NY_2011.jpg"), ("p16", f"{P}/Kutcher_TechCrunch_Disrupt_NY_2011_hat_portrait.jpg"),
        ("p17", f"{I}/Kutcher_Y_Combinator_Startup_School_audience.jpg"), ("p18", f"{I}/Kutcher_interviewed_by_Sarah_Lacy_Disrupt_NY_2011.jpg"),
        ("p19", f"{I}/Kutcher_TechCrunch_Disrupt_2024_fireside.jpg"), ("p20", f"{P}/Kutcher_portrait_plaid_jacket.jpg"),
    ):
        cv2.imwrite(f"{MG}/{name}.jpg", grade(face_crop(path, 0.5, 0.45, 1.0, None, 900, 900), 1.04, 1.06), [cv2.IMWRITE_JPEG_QUALITY, 92])
    print("  mg16/p01-p20.jpg")
    # the four companies, each its own logo artwork on its colour
    brand_card(f"{L_}/Skype_logo_wordmark_blue_on_white.png", (255, 255, 255), 0.74, "c_skype.jpg")
    brand_card(f"{L_}/Spotify_logo_green_wordmark_on_black.png", (14, 14, 14), 0.78, "c_spotify.jpg")
    brand_card(f"{L_}/Uber_logo_2018_wordmark_on_white.png", (255, 255, 255), 0.6, "c_uber.jpg")
    brand_card(f"{L_}/Airbnb_logo_Belo_wordmark.png", (255, 255, 255), 0.76, "c_airbnb.jpg")
    # the polaroid frame, its clover stamp, the logos for "backed the ideas", the type
    for n in ("polaroid_frame.png", "clover.png", "n_uber.png", "n_airbnb.png", "n_spotify.png", "n_skype.png", "n_openai.png", "c_icon.png"):
        shutil.copy(f"{A}/img/{n}", f"{MG}/{n}")
    for f in ("Regular", "Medium", "SemiBold", "Bold"):
        shutil.copy(f"{A}/fonts/InterDisplay-{f}.otf", f"{MG}/InterDisplay-{f}.otf")
    # paper: off-white with fine fibres and grain (the reference's white page, given a texture)
    rng = np.random.default_rng(3)
    base_ = np.full((1080, 1920), 241.0, np.float32)
    base_ += cv2.GaussianBlur(rng.normal(0, 9, (1080, 1920)).astype(np.float32), (0, 0), 1.2)
    fib = np.zeros((1080, 1920), np.float32)
    for _ in range(900):
        x, y, ang, ln = rng.uniform(0, 1920), rng.uniform(0, 1080), rng.uniform(0, np.pi), rng.uniform(8, 40)
        cv2.line(fib, (int(x), int(y)), (int(x + ln * np.cos(ang)), int(y + ln * np.sin(ang))), float(rng.uniform(-10, 6)), 1, cv2.LINE_AA)
    base_ += cv2.GaussianBlur(fib, (0, 0), 0.6)
    yy, xx = np.mgrid[0:1080, 0:1920]
    base_ -= 16 * (((xx - 960) / 960) ** 2 + ((yy - 540) / 540) ** 2) * 0.5
    paper = np.dstack([base_ + 1, base_, base_ - 4])
    cv2.imwrite(f"{MG}/paper.jpg", np.clip(paper, 0, 255).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94])
    # film grain for the page, laid over it in overlay mode with a new offset every frame
    g = cv2.GaussianBlur(rng.normal(128, 38, (1024, 1024)).astype(np.float32), (0, 0), 0.7)
    cv2.imwrite(f"{MG}/grain.png", np.clip(g, 0, 255).astype(np.uint8))
    print("  mg16/paper.jpg, grain.png, frame, logos, fonts")



# ---------------------------------------------------------------- v6: the user's notes on v5, and 42-79.5 s
# All footage and photos at the full 30 fps (the user: no low frame rate under the type; only the words step in, as in
# reel DfMw6OWiKAF). The motion graphics (MG1, MG2) and the user's distribution video are 30 fps too.
S4, S6, S8 = f"{SP}/ash/src4", f"{SP}/ash/src6", f"{SP}/ash/src8"
IPO = f"{S4}/v_anth_ipo.mp4"
FOOT_FPS = 30


def v6audio():
    """the whole voice, untouched (the user's distribution video keeps its natural pauses, so the voice does too)"""
    run("ffmpeg", "-v", "error", "-y", "-i", f"{SRC}/vo.mp3", "-af", "apad=whole_dur=79.6", "-t", "79.6",
        "-ar", "48000", "-ac", "2", f"{A}/audio/vo.wav")
    print("  audio/vo.wav 79.6 s")


def v6clips():
    sec_, pq, sv = f"{SRC}/v_25secret.mp4", f"{S3}/v_primeq.mp4", f"{SRC}/clip_soundventures.mp4"
    tw, co, wd, sv6 = f"{SRC}/v_twin.mp4", f"{S3}/v_conan.mp4", f"{S6}/v_wired.mp4", f"{S6}/v_svinv.mp4"
    money = f"{REPO}/dimon-src/_drive/money asset.mp4"
    LBOX = "scale=1920:924,pad=1920:1080:0:78:black"           # the IPO stage letterboxed: the whole ANTHROPIC wordmark
    GTAM, NMON = f"{REPO}/GTA6-v3/_dl/money/money.mp4", f"{REPO}/GTA6-v3/gta6-edit/assets/clips/nmoney.mp4"
    WSM = f"{REPO}/dimon-src/_drive/wall street videos montge edits.mp4"
    for name, src, t0, dur, vf in (
        # "bet on Anthropic": the Anthropic IPO video (the user's call), medium on the podium, the full stage, the wordmark
        ("ipo_med", IPO, 3.0, 1.2, "crop=1000:563:460:300,scale=1920:1080:flags=lanczos"),
        ("ipo_wide", IPO, 9.0, 1.2, LBOX),
        ("ipo_word", IPO, 14.0, 1.2, "crop=1180:664:380:0,scale=1920:1080:flags=lanczos"),
        ("ipo_wide2", IPO, 16.5, 1.0, LBOX),
        ("ipo_med2", IPO, 18.5, 1.2, "crop=900:506:510:330,scale=1920:1080:flags=lanczos"),
        # money, uneven
        ("m1", money, 0.3, 0.6, MONEY), ("m2", money, 1.2, 0.6, MONEY), ("m3", money, 2.4, 0.6, MONEY),
        ("m4", money, 4.4, 0.6, MONEY), ("m5", money, 5.4, 0.6, MONEY), ("m6", money, 7.2, 0.6, MONEY),
        # longer takes for the uneven cuts (AC reel: 13-53 frames a shot)
        ("h_title", sec_, 3.2, 0.9, FULL),
        ("j_conan2", co, 104.0, 0.9, CO), ("j_sv3", sv6, 565.0, 1.2, FULL), ("j_pqwide", pq, 133.5, 0.6, FULL),
        ("y_sv1", sv6, 453.0, 1.3, FULL), ("n1_cnbc", sv, 236.0, 0.9, CN), ("n1_w", wd, 151.5, 1.4, FULL),
        ("b_fund", sv, 112.6, 1.5, CNG),
        # 42-78 s
        ("s_wide", sv6, 428.0, 0.8, FULL),                     # "Ashton sits down": the Disrupt stage, everyone seated
        ("s_ash", sv6, 152.0, 0.6, FULL),
        ("e_cnbc3", sv, 84.0, 0.8, CN), ("q_pq", pq, 1351.0, 0.8, PQC), ("q_pq4", pq, 142.5, 0.8, PQC),
        ("l_conan", co, 58.0, 1.2, CO), ("l_conan2", co, 66.0, 0.6, CO),
        ("z_cap", sec_, 1112.6, 0.8, FULL), ("z_disrupt", sec_, 1135.0, 0.5, FULL), ("z_cap2", sec_, 1113.6, 1.0, FULL),
        ("k7_kelso", sec_, 135.6, 0.5, FULL), ("k8_kelso", sec_, 899.8, 0.5, FULL),
        ("n_guy", f"{S5}/c2.mp4", 12.0, 1.2, "crop=1080:608:0:656,scale=1920:1080:flags=lanczos"),   # Guy Oseary, a little longer
        # v6.1, the user's notes: "Then comes 2023" on two takes of the 2023 CNBC interview (not a fast montage); "His
        # fund" on Ashton in that interview; "$7.5 billion" on new B-roll: a money counter, the WALL ST sign, the tickers
        ("c23_wide", sv, 14.0, 1.1, CN), ("c23_ash", sv, 98.0, 1.2, CN), ("f_ash", sv, 146.0, 0.8, CN),
        ("b75_count", f"{REPO}/GTA6-v3/_dl/money/money.mp4", 0.8, 1.6, MONEY),
        ("b75_wall", f"{REPO}/dimon-src/_drive/wall street videos montge edits.mp4", 1.85, 0.6, MONEY),
        ("b75_tick", f"{REPO}/dimon-src/_drive/wall street videos montge edits.mp4", 2.55, 0.6, MONEY),
        # v6.2, the user's notes: the opening on moving interviews (not stills); a longer CONAN take for 0:16; every money
        # shot from 30 fps sources (the old "money asset" is 24 fps with 40% repeated frames: it stuttered)
        ("op_cnbc", sv, 202.0, 0.4, CN), ("op_sen", sec_, 1229.5, 0.4, SEN), ("j_conan2", co, 104.0, 1.0, CO),
        ("gm_b1", GTAM, 2.5, 0.8, MONEY), ("gm_b2", GTAM, 3.3, 0.7, MONEY), ("gm_c1", GTAM, 4.1, 0.8, MONEY),
        ("gm_c2", GTAM, 5.3, 0.9, MONEY), ("nm_a", NMON, 0.0, 0.74, MONEY), ("nm_b", NMON, 0.72, 0.74, MONEY),
        ("ws_tick2", WSM, 3.33, 0.25, MONEY), ("ws_nyse", WSM, 3.95, 0.22, MONEY),
    ):
        clip(name, src, t0, dur, vf, FOOT_FPS)
    # the user's video for "But he wasn't just bringing money ... their websites would literally crash", as delivered
    shutil.copy(f"{S8}/distribution_v2.mp4", f"{A}/clips/dist.mp4")   # the user's updated version, same timing
    print("  clips/dist.mp4 (the user's updated video, untouched)")


def led(rgb, pitch=16, rad=5.6, thr=0.16, seed=1, drop=0.06, warm=False):
    """the reel's LED dot matrix (DfMw6OWiKAF 427-473): the picture as round dots on a grid, white, pale blue, blue,
    a few yellow, on black, with a soft glow"""
    rng = np.random.default_rng(seed)
    h, w = rgb.shape[:2]
    gw, gh = w // pitch, h // pitch
    small = cv2.resize(rgb, (gw, gh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    lum = small @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    lo, hi = np.percentile(lum, 4), np.percentile(lum, 99)
    lum = np.clip((lum - lo) / max(hi - lo, 1e-3), 0, 1)
    out = np.zeros((h, w, 3), np.float32)
    for j in range(gh):
        for i in range(gw):
            v = lum[j, i]
            if v < thr or rng.random() < drop:
                continue
            if warm:   # Claude's orange (#D97757), a few cream dots
                col = (0.98, 0.9, 0.8) if (v > 0.42 and rng.random() < 0.16) else (0.87, 0.47, 0.34) if v > 0.42 else (0.62, 0.3, 0.2)
            else:
                col = (1, 1, 1) if v > 0.6 else (0.74, 0.82, 1.0) if v > 0.4 else (0.34, 0.47, 0.98) if v > 0.24 else (0.22, 0.26, 0.55)
                if v > 0.5 and rng.random() < 0.06:
                    col = (1.0, 0.86, 0.32)
            r = rad * (0.62 + 0.38 * v)
            cx, cy = int(i * pitch + pitch / 2), int(j * pitch + pitch / 2)
            cv2.circle(out, (cx, cy), int(round(r)), tuple(float(c) * (0.55 + 0.45 * float(v)) for c in col[::-1]), -1, cv2.LINE_AA)
    glow = cv2.GaussianBlur(out, (0, 0), 5)
    return np.clip((out + glow * 0.55) * 255, 0, 255).astype(np.uint8)


def thresh(rgb):
    """the reel's step between photo and dots (419): the picture cut to black and white blobs"""
    g = cv2.cvtColor(rgb, cv2.COLOR_BGR2GRAY)
    g = cv2.GaussianBlur(g, (0, 0), 2.2)
    t = np.median(g)
    b = np.where(g > t, 236, 14).astype(np.uint8)
    return cv2.cvtColor(b, cv2.COLOR_GRAY2BGR)


def logo_layer(path, out, color=None, h_px=None):
    """a logo trimmed to its ink, as RGBA (recoloured if asked)"""
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im).astype(np.float32)
    if a[..., 3].min() > 250:                                  # no alpha: ink is what is darker than the white ground
        lum = a[..., :3].mean(axis=2)
        alpha = np.clip((250 - lum) / 200, 0, 1) * 255
        a[..., 3] = alpha
    ys, xs = np.where(a[..., 3] > 8)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    if color is not None:
        a[..., :3] = color
    im = Image.fromarray(a.astype(np.uint8), "RGBA")
    if h_px:
        im = im.resize((int(im.width * h_px / im.height), h_px), Image.LANCZOS)
    im.save(f"{A}/img/{out}")
    print(f"  img/{out} {im.size}")


def v6stills():
    D, I, P, L_, AN = f"{DRV}/dario", f"{DRV}/inv", f"{DRV}/por", f"{DRV}/logos", f"{DRV}/anth"
    # Dario Amodei: the photo, the black-and-white blob step, two LED variants (they alternate: the dots twinkle)
    dar = face_crop(f"{D}/Dario_Amodei_closeup_TechCrunch_Disrupt_2023.jpg", 0.5, 0.42)
    save(grade(dar, 1.02, 1.05), "dario.jpg")
    cv2.imwrite(f"{A}/img/dario_th.jpg", thresh(dar), [cv2.IMWRITE_JPEG_QUALITY, 92])
    for k in (1, 2):
        cv2.imwrite(f"{A}/img/dario_led{k}.jpg", led(dar, seed=k), [cv2.IMWRITE_JPEG_QUALITY, 92])
    # young Ashton (TechCrunch Disrupt NY 2011) for "the impossible": the same photo to dots
    ash = face_crop(f"{P}/Kutcher_TechCrunch_Disrupt_NY_2011_hat_portrait.jpg", 0.5, 0.42)
    save(grade(ash, 1.02, 1.05), "ash11.jpg")
    cv2.imwrite(f"{A}/img/ash11_th.jpg", thresh(ash), [cv2.IMWRITE_JPEG_QUALITY, 92])
    for k in (1, 2):
        cv2.imwrite(f"{A}/img/ash11_led{k}.jpg", led(ash, seed=10 + k), [cv2.IMWRITE_JPEG_QUALITY, 92])
    # Ashton and Guy Oseary on the A-Grade stage, to dots
    ag = cv2.imread(f"{A}/img/ag1.jpg")
    cv2.imwrite(f"{A}/img/ag1_th.jpg", thresh(ag), [cv2.IMWRITE_JPEG_QUALITY, 92])
    cv2.imwrite(f"{A}/img/ag1_led.jpg", led(ag, seed=21), [cv2.IMWRITE_JPEG_QUALITY, 92])
    # Claude's starburst as LED dots, warm (the reel's starburst under "every single one of them!"): the orange
    # mark keyed off its white ground, white on black, then to dots
    sa = np.asarray(Image.open(f"{AN}/Claude_starburst_symbol.png").convert("RGB")).astype(np.float32)
    key = np.clip((sa[..., 0] - sa[..., 2] - 30) / 60, 0, 1)
    ys, xs = np.where(key > 0.2)
    key = key[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    kk = cv2.resize(key, (900, int(900 * key.shape[0] / key.shape[1])), interpolation=cv2.INTER_AREA)
    can = np.zeros((1080, 1920), np.float32)
    y0, x0 = (1080 - kk.shape[0]) // 2, (1920 - kk.shape[1]) // 2
    can[y0:y0 + kk.shape[0], x0:x0 + kk.shape[1]] = kk
    can = cv2.cvtColor((can * 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)
    cv2.imwrite(f"{A}/img/star_led.png", led(can, pitch=14, rad=5.0, thr=0.2, seed=5, drop=0.0, warm=True))
    star = np.zeros(key.shape + (4,), np.uint8)
    star[..., 0], star[..., 1], star[..., 2] = 217, 119, 87
    star[..., 3] = (key * 255).astype(np.uint8)
    Image.fromarray(star, "RGBA").resize((420, int(420 * key.shape[0] / key.shape[1])), Image.LANCZOS).save(f"{A}/img/claude_star.png")
    # OpenAI's mark as LED dots (two variants) for "Sam Altman"
    oa = Image.open(f"{L_}/OpenAI_logo_2025_blossom_symbol_on_white.png").convert("L")
    oa = Image.eval(oa, lambda v: 255 - v)                     # white mark on black
    oa.thumbnail((760, 760))
    can = Image.new("L", (1920, 1080), 0); can.paste(oa, ((1920 - oa.width) // 2, (1080 - oa.height) // 2))
    can = cv2.cvtColor(np.asarray(can), cv2.COLOR_GRAY2BGR)
    for k in (1, 2):
        cv2.imwrite(f"{A}/img/oai_led{k}.jpg", led(can, pitch=14, rad=4.8, thr=0.1, seed=30 + k, drop=0.04), [cv2.IMWRITE_JPEG_QUALITY, 92])
    # Beverly Hills: the park sign and the hedge letters
    save(grade(face_crop(f"{D}/Beverly_Hills_sign_in_park.jpg", 0.5, 0.45), 1.05, 1.06), "bh1.jpg")
    save(grade(face_crop(f"{D}/Beverly_Hills_sign_hedge_letters.jpg", 0.5, 0.45), 1.05, 1.06), "bh2.jpg")
    save(grade(face_crop(f"{D}/Rodeo_Drive_street_sign_Beverly_Hills.jpg", 0.5, 0.45), 1.05, 1.06), "bh3.jpg")
    # logos for the white page and the rivals
    logo_layer(f"{L_}/OpenAI_logo_2025_wordmark_on_white.png", "oai_word.png", h_px=150)
    logo_layer(f"{L_}/OpenAI_logo_2025_blossom_symbol_on_white.png", "oai_mark_w.png", color=(245, 245, 245), h_px=420)
    logo_layer(f"{AN}/Anthropic_logo_wordmark_on_white.png", "anth_word_w.png", color=(245, 245, 245), h_px=96)
    logo_layer(f"{DRV}/sv/Sound_Ventures_wordmark_on_white.png", "sv_word.png", color=(14, 14, 14), h_px=220)   # "(((SOUND)))"
    # v6.2: the logo pages on paper with grain (the user: more texture, no flat white), and a second dot pattern for the
    # starburst so it can shimmer
    shutil.copy(f"{MG}/paper.jpg", f"{A}/img/paper.jpg")
    shutil.copy(f"{MG}/grain.png", f"{A}/img/grain.png")
    sa = np.asarray(Image.open(f"{AN}/Claude_starburst_symbol.png").convert("RGB")).astype(np.float32)
    key = np.clip((sa[..., 0] - sa[..., 2] - 30) / 60, 0, 1)
    ys, xs = np.where(key > 0.2)
    key = key[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    kk = cv2.resize(key, (900, int(900 * key.shape[0] / key.shape[1])), interpolation=cv2.INTER_AREA)
    can = np.zeros((1080, 1920), np.float32)
    y0, x0 = (1080 - kk.shape[0]) // 2, (1920 - kk.shape[1]) // 2
    can[y0:y0 + kk.shape[0], x0:x0 + kk.shape[1]] = kk
    can = cv2.cvtColor((can * 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)
    cv2.imwrite(f"{A}/img/star_led2.png", led(can, pitch=14, rad=5.0, thr=0.2, seed=6, drop=0.08, warm=True))


def v6texture():
    """the Attention Compound reel's texture: a fine CRT/LCD grid (scanlines, RGB stripes) and a faint halftone, as an
    overlay plate (128 = no change), laid over the whole film at low opacity"""
    rng = np.random.default_rng(7)
    h, w = 1080, 1920
    yy, xx = np.mgrid[0:h, 0:w]
    base = np.full((h, w, 3), 128.0, np.float32)
    base -= (yy % 3 == 0)[..., None] * 16                       # scanlines
    for c in range(3):                                         # LCD stripes: R, G, B columns
        base[..., 2 - c] += np.where(xx % 3 == c, 7, -3.5)
    # halftone: a 45-degree dot screen whose dots swell and shrink with a slow noise
    u, v = (xx + yy) / 9.0, (xx - yy) / 9.0
    cell = np.cos(u * np.pi) * np.cos(v * np.pi)
    noise = cv2.GaussianBlur(rng.normal(0, 1, (h // 8, w // 8)).astype(np.float32), (0, 0), 6)
    noise = cv2.resize(noise / max(noise.std(), 1e-3), (w, h))
    base += (cell * (5 + 3 * noise))[..., None]
    base += rng.normal(0, 5, (h, w, 1)).astype(np.float32)     # grain
    cv2.imwrite(f"{A}/img/tex.png", np.clip(base, 0, 255).astype(np.uint8))
    print("  img/tex.png")


def v62clips():
    """v6.2, the user's notes: Sam Altman and Dario Amodei on their own videos (the user's Drive links) under their names
    and after "$435 million"; the 24 and 25 fps sources re-cut with frame blending to 30 fps (repeated frames read as a
    stutter). The Sam crops sit above the burned-in subtitles and clear of the "Mostly Human" mark.
    Drive's download quota for a big file can run out (its page then says "Quota exceeded"); closed byte ranges still
    work, so the two sources are fetched only around the seconds used:
      python3 -I tools/drive_span.py 1QBp6iwkCGfpJo-E7op9lG8t9gMvVw9ab <scratch>/v62/src/sam.mp4 6.6:8.2 49.8:52.0
      python3 -I tools/drive_span.py 1pMMKduUlqOawyHSgvTjVCb2p0MvrlMT- <scratch>/v62/src/dario.mp4 120.8:122.6 153.8:155.4"""
    SAM, DAR = f"{SP}/v62/src/sam.mp4", f"{SP}/v62/src/dario.mp4"
    WSM, wd = f"{REPO}/dimon-src/_drive/wall street videos montge edits.mp4", f"{S6}/v_wired.mp4"
    SAMC = "crop=3072:1728:{}:0,scale=1920:1080:flags=lanczos"
    for name, src, t0, dur, vf in (
        ("sam_a", SAM, 6.80, 0.9, SAMC.format(500)),            # close on Sam, listening ("Sam Altman")
        ("sam_b", SAM, 50.0, 1.7, SAMC.format(470)),            # Sam laughing ("And Sam says yes.")
        ("dario_v", DAR, 154.0, 1.0, "scale=1920:1080:flags=lanczos"),    # "Dario Amodei"
        ("dario_b", DAR, 121.0, 0.7, "crop=2560:1440:0:150,scale=1920:1080:flags=lanczos"),   # after "$435 million": framed so he sits right of the number
        ("b75_wall", WSM, 1.85, 0.6, MONEY), ("b75_tick", WSM, 2.55, 0.6, MONEY), ("ws_tick2", WSM, 3.33, 0.25, MONEY),
        ("ws_nyse", WSM, 3.95, 0.22, MONEY), ("n1_w", wd, 151.5, 1.4, FULL), ("y_w1", wd, 124.0, 0.7, FULL),
        ("n_guy", f"{S5}/c2.mp4", 12.0, 1.2, "crop=1080:608:0:656,scale=1920:1080:flags=lanczos"),
    ):
        run("ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-t", str(dur + 0.25), "-i", src, "-vf", f"{vf},framerate=fps=30,format=yuv420p",
            "-t", str(dur), "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-movflags", "+faststart", f"{A}/clips/{name}.mp4")
        print(f"  clips/{name}.mp4  {os.path.basename(src)} {t0}+{dur} (blended to 30 fps)")


if __name__ == "__main__":
    ALL = {f.__name__: f for f in (base, photos, cutout, smoke, grain, card, anthropic, clips, grabs, dots, nyse,
                                    v2stills, v2clips, v2overlays, v2dots, v3stills, v3clips, v3audio, v5clips, v5stills, v5mg,
                                    v6audio, v6clips, v6stills, v6texture, v62clips)}
    for name in sys.argv[2:] or list(ALL):
        ALL[name]()
