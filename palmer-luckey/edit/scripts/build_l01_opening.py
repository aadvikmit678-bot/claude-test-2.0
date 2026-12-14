#!/usr/bin/env python3
"""Build the footage layers of the opening (L01-L02) in the style of the v1_forge reel
(https://www.instagram.com/reel/Dgw_pwbzHzD/, 0-4.95 s): B&W halftone portraits in a spotlight, a photo-card
collage, and a paper grid with a walking cut-out. The type, the light-bar strobes, the drawn ellipse, the panels
and the wipes are HTML in compositions/l01-opening.html; this script bakes only the footage.

Scene time = VO time (the scene starts at 0). 30 fps. Outputs (1920x1080):
  assets/video/l01-portraits.mp4  frames 0-83   (0.00-2.80 s) "This is the most dangerous man in Silicon Valley,"
  assets/video/l01-collage.mp4    frames 84-129 (2.80-4.33 s) "and he walks into the Pentagon"
  assets/video/l01-grid.mp4       frames 126-199 (4.20-6.66 s) "dressed like he's headed to the beach."

Every person is cut out with `hyperframes remove-background` (local model), which also removes channel bugs and
lower thirds. Cut-outs are cached in --work.

Also writes assets/img/l01-screen.png, the dot screen laid over everything in the scene (type included).

Usage (from palmer-luckey/edit):
  python3 scripts/build_l01_opening.py --raw <footage folder> [--work <cache dir>] [--only portraits,collage,grid,screen]
"""
import argparse
import os
import subprocess

import numpy as np
from PIL import Image, ImageFilter

FPS = 30
W, H = 1920, 1080
CLI = ["node", "/root/.claude/skills/hyperframes/scripts/plugin-cli.mjs"]

# Portrait montage. head = (x, y, height) of the head (hair top to chin) in the source scaled to 1920x1080.
# Every portrait is scaled about its head centre so the head is 820 px tall, centred at (960, 450).
PORTRAITS = [
    dict(key="bluechip", src=73.60, n=5, head=(700, 330, 660)),
    dict(key="wsj", src=91.60, n=5, head=(780, 435, 870), glitch=(1, (560, 300, 520, 300))),  # young Palmer, 2012
    dict(key="rogan", src=45.00, n=5, head=(840, 435, 510)),
    dict(key="circuit", src=1650.0, n=5, head=(1020, 390, 660)),
    dict(key="edit2", src=82.50, n=5, head=(1470, 307, 585)),
    dict(key="min60_auto", src=473.0, n=5, head=(960, 345, 510)),  # in an Oculus Rift
    dict(key="zuck_fired", src=60.00, n=5, head=(675, 352, 435)),
    dict(key="wsj", src=330.0, n=5, head=(765, 375, 570)),
    dict(key="billionaires", src=30.00, n=5, head=(795, 390, 540)),
    dict(key="edit2", src=80.00, n=6, head=(690, 330, 540)),  # "man": hand on his chin
    # "in Silicon Valley,": a longer hold under the outlined title; its 2nd frame is the negative flash.
    dict(key="bluechip", src=75.50, n=33, head=(720, 375, 750), negative=[1], bg_word="Silicon"),
]
HEAD_PX, HEAD_CX, HEAD_CY = 820, 960, 450


def run(cmd):
    subprocess.run(cmd, check=True, capture_output=True)


def clip_mp4(raw, key, src, n, out, crop=None, scale=True):
    """n frames at the clip's own pace from src: cropped (optional), then scaled to 1920 wide unless scale=False."""
    vf = ",".join(([f"crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]}"] if crop else []) +
                  (["scale=1920:-2"] if scale else ["null"]))
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{src:.3f}", "-i", f"{raw}/{key}.mp4", "-an", "-frames:v", str(n),
         "-vf", vf, "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", out])


def cutout(mp4, webm):
    if not os.path.exists(webm):
        run(CLI + ["remove-background", mp4, "-o", webm, "--quality", "best"])
    return webm


def rgba_frames(webm):
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=width,height", "-of", "csv=p=0", webm], capture_output=True, text=True)
    w, h = map(int, probe.stdout.strip().split(","))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-c:v", "libvpx-vp9", "-i", webm, "-f", "rawvideo",
                          "-pix_fmt", "rgba", "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 4)


def place(rgba, head):
    """Scale an RGBA frame about the head so it is HEAD_PX tall at (HEAD_CX, HEAD_CY); return 1080x1920 RGBA."""
    hx, hy, hh = head
    s = HEAD_PX / hh
    im = Image.fromarray(rgba)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(im, (round(HEAD_CX - hx * s), round(HEAD_CY - hy * s)), im)
    # pull the matte in by ~2 px and soften it: the cut-out's edge pixels carry the old, bright background,
    # which read as a thin glowing outline (e.g. along an arm) at this size
    a = out.getchannel("A").filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(0.8))
    out.putalpha(a)
    return np.asarray(out)


def spotlight_bg(seed):
    """Dark grey with a lighter disc behind the head, like the reference's spotlight wall."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    rng = np.random.default_rng(seed)
    cx, cy, r = 960 + rng.uniform(-40, 40), 470 + rng.uniform(-20, 20), 560
    d = np.hypot(x - cx, y - cy)
    disc = 1 - np.clip((d - r) / 28.0, 0, 1)  # soft edge
    inside = 0.44 - 0.14 * np.clip(d / r, 0, 1) ** 2
    outside = 0.17 - 0.06 * np.clip((d - r) / 700, 0, 1)
    return outside + (inside - outside) * disc


def word_glow(text, size=760, weight=900, y_center=470):
    """Giant, soft, faint type for the background (the reference's huge letters behind the head)."""
    from PIL import ImageDraw, ImageFont
    font = ImageFont.truetype("assets/fonts/Inter-Variable.ttf", size)
    font.set_variation_by_axes([32, weight])
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    l, t, r, b = d.textbbox((0, 0), text, font=font)
    d.text(((W - (r - l)) / 2 - l, y_center - (b - t) / 2 - t), text, font=font, fill=255)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(9))).astype(np.float32) / 255.0


def bw(rgb):
    lum = (0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]) / 255.0
    lum = np.clip((lum - 0.04) / 0.90, 0, 1) ** 0.85
    return lum * lum * (3 - 2 * lum) * 0.55 + lum * 0.45  # gentle S-curve: deeper blacks, brighter highlights


def dot_screen(tone, period=5.5, mix=0.5, seed=0):
    """AM halftone: round dots on a 45-degree grid (period px apart), sized by the ink coverage, mixed over the
    continuous tone, plus fine grain. Measured on the reference: ~5.5 px dot pitch at 1920x1080."""
    y, x = np.mgrid[0:tone.shape[0], 0:tone.shape[1]].astype(np.float32)
    u, v = (x + y) / np.sqrt(2), (x - y) / np.sqrt(2)
    spot = (np.cos(2 * np.pi * u / period) + np.cos(2 * np.pi * v / period)) / 4 + 0.5  # 1 at dot centres
    ink = np.clip((spot - tone) / 0.22 + 0.5, 0, 1)
    out = tone * (1 - mix) + (1 - ink) * mix
    g = np.random.default_rng(seed).normal(0, 0.03, tone.shape).astype(np.float32)
    return np.clip(out + g, 0, 1)


def push(img, s):
    """Zoom about the frame centre by s (>= 1), sub-pixel exact. Applied to the continuous tone BEFORE the dot
    screen, so the camera pushes in while the printed dots stay put (as in the reference; scaling the screened
    footage in HTML beat its dots against the overlay screen into moire)."""
    if abs(s - 1) < 1e-6:
        return img
    data = (1 / s, 0, (W / 2) * (1 - 1 / s), 0, 1 / s, (H / 2) * (1 - 1 / s))

    def one(ch):
        return np.asarray(Image.fromarray(np.ascontiguousarray(ch, dtype=np.float32), mode="F").transform(
            (W, H), Image.AFFINE, data, resample=Image.BICUBIC))

    if img.ndim == 2:
        return one(img)
    return np.stack([one(img[..., c]) for c in range(img.shape[2])], -1)


def ease_out(u):
    u = min(max(u, 0.0), 1.0)
    return 1 - (1 - u) ** 2


def encoder(out, w=W, h=H):
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    return subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-framerate", str(FPS),
         "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264",
         "-preset", "slow", "-crf", "16", "-tune", "grain", "-g", "15", "-colorspace", "bt709",
         "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", out], stdin=subprocess.PIPE)


def build_portraits(raw, work, out):
    enc = encoder(out)
    frame_no = 0
    for i, p in enumerate(PORTRAITS):
        mp4 = f"{work}/p{i:02d}_{p['key']}_{p['src']}.mp4"
        clip_mp4(raw, p["key"], p["src"], p["n"], mp4)
        frames = rgba_frames(cutout(mp4, mp4[:-4] + ".webm"))[: p["n"]]
        bg = spotlight_bg(i)
        if p.get("bg_word"):
            bg = bg + 0.11 * word_glow(p["bg_word"])
        for j, f in enumerate(frames):
            placed = place(f, p["head"]).astype(np.float32)
            a = placed[..., 3] / 255.0
            tone = bg * (1 - a) + bw(placed[..., :3]) * a
            # the camera pushes in slowly through the montage, and again through the close-up
            if frame_no < 51:
                tone = push(tone, 1 + 0.05 * ease_out(frame_no / 51))
            else:
                tone = push(tone, 1 + 0.065 * ease_out((frame_no - 51) / 33))
            tone = dot_screen(tone, seed=frame_no)
            if j in p.get("negative", []):
                tone = 1 - tone
            if p.get("glitch") and j == p["glitch"][0]:
                x, y, w, h = p["glitch"][1]
                tone[y:y + h, x:x + w] = 1 - tone[y:y + h, x:x + w]
            v = np.round(tone * 255).astype(np.uint8)
            enc.stdin.write(np.repeat(v[..., None], 3, axis=2).tobytes())
            frame_no += 1
        print(f"portrait {i}: {p['key']} {p['src']} frames {frame_no - p['n']}-{frame_no}")
    enc.stdin.close()
    enc.wait()
    print("wrote", out, frame_no, "frames")


# ---------------- collage: "and he walks into the Pentagon" (frames 84-129) ----------------
COLLAGE_N = 46
CARD = (510, 275, 900, 530)  # x, y, w, h: the photo card, as in the reference
CIRCLE = (965, 555, 300)  # centre and radius of the dark circle on the card (here: the Pentagon)
PALMER_CARD = dict(key="ted", src=60.00, head=(1150, 320, 540), at=(965, 440), height=245)  # TED, to camera
PENTAGON = dict(key="circuit", src=488.30, crop=(560, 170, 800, 800))  # The Circuit's aerial, square on the building
PALMS = dict(key="circuit", src=302.0, crop=(250, 20, 220, 220), size=(420, 420))  # one sunset palm crown


def frames_rgb(raw, key, src, n, crop=None, size=None):
    vf = []
    if crop:
        vf.append(f"crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]}")
    if size:
        vf.append(f"scale={size[0]}:{size[1]}")
    vf.append(f"fps={FPS}")
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{src:.3f}", "-i", f"{raw}/{key}.mp4", "-an", "-vf", ",".join(vf),
           "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    data = subprocess.run(cmd, check=True, capture_output=True).stdout
    w, h = size if size else (crop[2], crop[3])
    return np.frombuffer(data, np.uint8).reshape(-1, h, w, 3)


BODY_DARK = (565, 612)  # frame y: his shirt darkens from the chin to here


def build_collage(raw, work, out):
    n = COLLAGE_N
    mp4 = f"{work}/collage_palmer.mp4"
    clip_mp4(raw, PALMER_CARD["key"], PALMER_CARD["src"], n, mp4)
    palmer = rgba_frames(cutout(mp4, mp4[:-4] + ".webm"))[:n]
    r = CIRCLE[2]
    pent = frames_rgb(raw, PENTAGON["key"], PENTAGON["src"], n, PENTAGON["crop"], (2 * r, 2 * r))
    palm = frames_rgb(raw, PALMS["key"], PALMS["src"], 1, PALMS["crop"], PALMS["size"])[0]
    palm_t = bw(palm.astype(np.float32))
    palm_a = np.clip((0.55 - palm_t) / 0.25, 0, 1)  # dark fronds against the bright sky
    palm_a = np.asarray(Image.fromarray((palm_a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))) / 255.0
    cx0, cy0, cw, ch = CARD
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    in_card = (xx >= cx0) & (xx < cx0 + cw) & (yy >= cy0) & (yy < cy0 + ch)
    circ = np.hypot(xx - CIRCLE[0], yy - CIRCLE[1]) <= r
    vign = 1 - 0.55 * np.clip(np.hypot((xx - 960) / 960, (yy - 540) / 540) - 0.35, 0, 1)
    enc = encoder(out)
    hx, hy, hh = PALMER_CARD["head"]
    s_p = PALMER_CARD["height"] / hh
    for i in range(n):
        card = np.full((H, W), 0.74, np.float32) - 0.06 * (yy - cy0) / ch  # light wall, darker at the bottom
        disc = bw(pent[i].astype(np.float32)) * 0.48  # the Pentagon, kept dark behind him
        sub = card[CIRCLE[1] - r:CIRCLE[1] + r, CIRCLE[0] - r:CIRCLE[0] + r]
        m = circ[CIRCLE[1] - r:CIRCLE[1] + r, CIRCLE[0] - r:CIRCLE[0] + r]
        sub[m] = disc[m]
        # palm fronds on the card's left edge: one crown at the top, a second (flipped) reaching up from the bottom,
        # so the first words sit on leaf shadow as in the reference
        ph, pw = palm_a.shape
        for pa_src, (px0, py0) in ((palm_a, (cx0 - 70, cy0 - 60)), (palm_a[::-1, :], (cx0 - 150, cy0 + ch - 330))):
            reg = card[py0:py0 + ph, px0:px0 + pw]
            pa = pa_src[: reg.shape[0], : reg.shape[1]] * 0.9
            reg[:] = reg * (1 - pa) + 0.12 * pa
        # Palmer, cut out, in front of the circle
        im = Image.fromarray(palmer[i])
        im = im.resize((round(im.width * s_p), round(im.height * s_p)), Image.LANCZOS)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        layer.paste(im, (round(PALMER_CARD["at"][0] - hx * s_p), round(PALMER_CARD["at"][1] - hy * s_p)), im)
        la = np.asarray(layer).astype(np.float32)
        a = la[..., 3] / 255.0
        pl = bw(la[..., :3])
        # below the chin his shirt is kept dark and low in contrast (the reference's man wears black), so the
        # white words over it read
        body = np.clip((yy - BODY_DARK[0]) / (BODY_DARK[1] - BODY_DARK[0]), 0, 1)
        pl = pl * (1 - body) + (0.04 + 0.30 * pl) * body
        card = card * (1 - a) + pl * a
        card = np.where(in_card, card, 0.0)
        # the background: the card itself, enlarged and blurred, dark (the reference's tunnel)
        big = Image.fromarray((np.clip(card, 0, 1) * 255).astype(np.uint8)).resize((round(W * 2.3), round(H * 2.3)))
        big = big.crop(((big.width - W) // 2, (big.height - H) // 2, (big.width - W) // 2 + W, (big.height - H) // 2 + H))
        bgv = np.asarray(big.filter(ImageFilter.GaussianBlur(22))).astype(np.float32) / 255.0 * 0.42 + 0.05
        tone = np.where(in_card, card, bgv) * vign
        tone = push(tone, 1 + 0.045 * i / n)  # a steady push in
        tone = dot_screen(tone, seed=1000 + i)
        if 34 <= i <= 35:  # a negative block over the face, as in the reference
            tone[330:560, 850:1090] = 1 - tone[330:560, 850:1090]
        rgb = np.repeat(tone[..., None], 3, axis=2)
        if i < 2:  # the cut in: cyan-tinted, lifted (the reference's glitch frame)
            rgb = np.clip(rgb * np.array([0.78, 1.0, 1.08]) + np.array([0.05, 0.16, 0.20]), 0, 1)
        enc.stdin.write((rgb * 255).round().astype(np.uint8).tobytes())
    enc.stdin.close()
    enc.wait()
    print("wrote", out, n, "frames")


# ---------------- grid: "dressed like he's headed to the beach." (frames 126-199) ----------------
GRID_N = 74
WALKER = dict(key="ted", src=152.20, crop=(1240, 200, 700, 840), mirror=True, feet=(560, 700), height=300)


def build_grid(raw, work, out):
    n = GRID_N
    mp4 = f"{work}/grid_walker.mp4"
    clip_mp4(raw, WALKER["key"], WALKER["src"], n, mp4, crop=WALKER["crop"], scale=False)
    walker = rgba_frames(cutout(mp4, mp4[:-4] + ".webm"))[:n]
    # his size and where his feet are, measured on the cut-out's first frame
    a0 = walker[0][..., 3] > 128
    rows = np.where(a0.any(axis=1))[0]
    top, bottom = rows[0], rows[-1]
    feet_x = float(np.where(a0[bottom - 12:bottom + 1].any(axis=0))[0].mean())
    body_px = bottom - top
    feet_src = (feet_x, bottom)
    print(f"walker: {body_px} px tall, feet at {feet_src} in the crop")
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rr = np.hypot((xx - 960) / 1100, (yy - 560) / 700)
    paper = np.stack([228 - 30 * rr, 224 - 31 * rr, 217 - 32 * rr], -1).clip(0, 255) / 255.0
    paper = paper * (1 + 0.018 * np.sin(2 * np.pi * yy / 6.0))[..., None]  # faint horizontal scan lines
    rng = np.random.default_rng(7)
    paper = paper + rng.normal(0, 0.008, (H, W, 1)).astype(np.float32)
    enc = encoder(out)
    s0 = WALKER["height"] / body_px
    for i in range(n):
        f = walker[i]
        if WALKER["mirror"]:
            f = f[:, ::-1]
        s = s0 * (1 + 0.06 * i / n)  # he comes a touch closer, like the reference's walkers
        im = Image.fromarray(np.ascontiguousarray(f))
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        fx = (f.shape[1] - feet_src[0]) if WALKER["mirror"] else feet_src[0]
        x0 = round(WALKER["feet"][0] - fx * s)
        y0 = round(WALKER["feet"][1] - feet_src[1] * s)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        layer.paste(im, (x0, y0), im)
        la = np.asarray(layer).astype(np.float32) / 255.0
        a = la[..., 3:4]
        rgb = la[..., :3]
        lum = (0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2])[..., None]
        rgb = lum + 0.42 * (rgb - lum)  # muted colour, like the reference's vintage cut-outs
        rgb = rgb * np.array([1.04, 1.0, 0.92])  # warm
        # soft contact shadow under his feet
        sh = np.exp(-(((xx - WALKER["feet"][0]) / 90) ** 2 + ((yy - WALKER["feet"][1] - 6) / 12) ** 2))[..., None]
        frame = paper * (1 - 0.32 * sh)
        frame = frame * (1 - a) + rgb * a
        frame = push(frame, 1 + 0.03 * ease_out(i / (n - 1)))  # a gentle push in (the grid lines follow in HTML)
        lumf = 0.2126 * frame[..., 0] + 0.7152 * frame[..., 1] + 0.0722 * frame[..., 2]
        screened = dot_screen(lumf, mix=0.28, seed=2000 + i)
        frame = np.clip(frame * (screened / np.maximum(lumf, 1e-3))[..., None], 0, 1)
        enc.stdin.write((frame * 255).round().astype(np.uint8).tobytes())
    enc.stdin.close()
    enc.wait()
    print("wrote", out, n, "frames")


# ---------------- the dot screen over everything (type included), as in the reference ----------------
def build_screen(out):
    """Dark dots, alpha up to ~0.24 (+ faint grain), on the SAME 5.5 px 45-degree grid and phase as dot_screen(),
    so over the footage it only deepens the dots already there (no moire), and over the type it prints it."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = (x + y) / np.sqrt(2), (x - y) / np.sqrt(2)
    spot = (np.cos(2 * np.pi * u / 5.5) + np.cos(2 * np.pi * v / 5.5)) / 4 + 0.5
    ink = np.clip((spot - 0.67) / 0.22 + 0.5, 0, 1)
    grain = np.abs(np.random.default_rng(20261214).normal(0, 0.0225, (H, W))).astype(np.float32)
    alpha = np.clip(0.22 * ink + grain, 0, 1)
    rgba = np.zeros((H, W, 4), np.uint8)
    rgba[..., 3] = np.round(alpha * 255).astype(np.uint8)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    Image.fromarray(rgba, "RGBA").save(out, optimize=True)
    print("wrote", out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raw", help="footage folder (needed for portraits, collage, grid)")
    ap.add_argument("--work", default="/tmp/l01-work")
    ap.add_argument("--only", default="portraits,collage,grid,screen")
    args = ap.parse_args()
    os.makedirs(args.work, exist_ok=True)
    if "screen" in args.only:
        build_screen("assets/img/l01-screen.png")
    if any(k in args.only for k in ("portraits", "collage", "grid")) and not args.raw:
        ap.error("--raw is required to build the footage layers")
    if "portraits" in args.only:
        build_portraits(args.raw, args.work, "assets/video/l01-portraits.mp4")
    if "collage" in args.only:
        build_collage(args.raw, args.work, "assets/video/l01-collage.mp4")
    if "grid" in args.only:
        build_grid(args.raw, args.work, "assets/video/l01-grid.mp4")


if __name__ == "__main__":
    main()
