"""Clips and stills for the second 30 s (film f777-1497), cut with prep.py's machinery.

    python3 -I tools/prep3.py            # every clip and still (skips ones already made; --force to remake)

Card clips are cut at the card's own shape (1796x838, the reference's "Pc Build" card), full-frame ones at 1920x1080.
"""
import math, os, subprocess, sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import prep as P  # noqa: E402

K, ZIPS, CLIPS, IMG, WORK = P.K, P.ZIPS, P.CLIPS, P.IMG, P.WORK
CARD = (1796, 838)
FULL = (1920, 1080)
CIR = (0, 108, 1728, 972)            # circuit.mp4 without its channel mark (top right)
CIR_CARD = (0, 128, 1728, 806)       # the same at the card's shape

# name: (source, in s, duration s, crop, look, speed, size)
SHOTS = {
    # S11 "At 21 Zuckerberg buys the whole thing for 2 billion dollars" (the card)
    's11_zuck_a': (f'{K}/circuit.mp4', 329.45, 2.60, CIR_CARD, None, 1.0, CARD),     # on stage with the headsets
    's11_zuck_b': (f'{K}/circuit.mp4', 332.42, 1.85, CIR_CARD, None, 1.0, CARD),     # wearing the Rift
    # S13 "24. Rich. A couple of Lambos. Never work again."
    # the stage shot is cut larger than the frame, like the reference's first shot of this device (its layer rests
    # at x -290..2110, top flush): source x 392..1920, y 0..910 at 1.5x rests at x -290..2002, y -15..1349
    's13_stage': (f'{K}/min60_auto.mp4', 481.02, 1.56, (392, 0, 1528, 910), None, 1.0, (2292, 1364)),
    's13_car': (f'{K}/circuit.mp4', 303.42, 2.20, CIR, None, 1.0, FULL),             # Palmer driving, 52 frames
    # S14 "But instead of retiring to a beach, Palmer takes his flip-flops into the Pentagon and starts building
    # weapons"
    's14_beach': (f'{K}/circuit.mp4', 300.90, 1.40, CIR, 'dim80', 1.0, FULL),        # palms at sunset
    's14_palmer': (f'{K}/ted.mp4', 153.90, 1.40, (320, 110, 1600, 900), None, 1.0, FULL),  # full body, flip-flops, walking
    's14_pent': (f'{K}/circuit.mp4', 487.92, 1.05, (300, 140, 1320, 742), 'dim70', 1.0, FULL),  # the Pentagon from the air
    's14_strike': (f'{K}/bolt.mp4', 121.892, 1.34, (192, 216, 3456, 1944), None, 1.0, FULL),
}
LAMBO = ZIPS + '/images_cars_repair/images_cars_repair/02_lamborghini/'
# name: (file, crop x y w h)  (the photos are CC: credit their authors when the film is published, see sources.txt)
PHOTOS = {
    's13_lambo_a': (LAMBO + 'lambo_Revuelto_orange_studio_Goodwood2023.jpg', (115, 60, 3610, 2030)),
    's13_lambo_b': (LAMBO + 'lambo_Revuelto_orange_Goodwood2023.jpg', (0, 136, 3840, 2160)),
}


def clips(only=None):
    for name, spec in SHOTS.items():
        if only and name not in only:
            continue
        P.make_clip(name, spec[:6], size=spec[6])
        print('clip', name)


def still(name, src, t, crop=None, size=FULL, q=2):
    """one frame of a source as assets/img/<name>.jpg"""
    out = os.path.join(IMG, f'{name}.jpg')
    if os.path.exists(out) and not P.FORCE:
        return out
    vf = []
    if crop:
        x, y, w, h = crop
        vf.append(f'crop={w}:{h}:{x}:{y}')
    vf.append(f'scale={size[0]}:{size[1]}:flags=lanczos')
    P.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', src, '-frames:v', '1', '-vf', ','.join(vf),
           '-q:v', str(q), out])
    return out


# ------------------------------------------------------------------ frames in and out (bt709, tv range)
def probe(path):
    r = P.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
               '-of', 'csv=p=0', path])
    w, h = r.stdout.strip().split(',')[:2]
    return int(w), int(h)


def read_rgb(path):
    """every frame of a clip as an RGB array"""
    w, h = probe(path)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-vf',
                          'scale=in_color_matrix=bt709:in_range=tv,format=rgb24', '-f', 'rawvideo', '-'],
                         stdout=subprocess.PIPE)
    out = []
    while True:
        buf = p.stdout.read(w * h * 3)
        if len(buf) < w * h * 3:
            break
        out.append(np.frombuffer(buf, np.uint8).reshape(h, w, 3))
    p.wait()
    return out


def write_rgb(frames, out, fps=24, crf=14):
    h, w = frames[0].shape[:2]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}',
                          '-r', str(fps), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
                          '-an', '-c:v', 'libx264', '-crf', str(crf), '-preset', 'slow', '-g', '12',
                          '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                          '-color_range', 'tv', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for f in frames:
        p.stdin.write(np.ascontiguousarray(f, np.uint8).tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit(f'FAILED: encode {out}')


# ------------------------------------------------------------------ the reference's lens, baked into a card
def lens_L(w, h, ox, oy):
    """the lens's strength at each pixel of a w x h picture whose corner sits at (ox, oy) of the 1920x1080 frame:
    nothing inside about 500 px of the centre, full at the corners (see scenes3.lens_L)"""
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.hypot(xs + ox - 960, ys + oy - 540)
    return np.clip((r - 500) / 480, 0, 1) ** 1.5


def round_mask(w, h, radius, ss=4):
    im = Image.new('L', (w * ss, h * ss), 0)
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), radius * ss, fill=255)
    return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255.0


def lens_card(name, rect=(62, 59, 1796, 838), margin=16, radius=16, ground=(7, 8, 11), sigma=5.5, shift=4):
    """<name>.mp4 (cut at the card's size) -> <name>_card.mp4: the rounded card on the scene's ground with `margin`
    px of ground around it, seen through the reference's lens where the card rests on screen: toward the frame's
    edge the picture dims (24 % at the corner) and 30 % of it becomes a soft copy with red displaced up-left and blue
    down-right, which also spills over the card's edge (the orange fringe on the reference card's left side)."""
    out = os.path.join(CLIPS, f'{name}_card.mp4')
    if os.path.exists(out) and not P.FORCE:
        return out
    x, y, w, h = rect
    W2, H2 = w + 2 * margin, h + 2 * margin
    L = lens_L(W2, H2, x - margin, y - margin)[..., None]
    m, v = 0.30 * L, 1 - 0.24 * L
    mask = np.zeros((H2, W2, 1), np.float32)
    mask[margin:margin + h, margin:margin + w, 0] = round_mask(w, h, radius)
    g = np.array(ground, np.float32)
    res = []
    for f in read_rgb(os.path.join(CLIPS, f'{name}.mp4')):
        f = f.astype(np.float32)
        if f.shape[:2] != (h, w):
            f = cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA)
        can = np.empty((H2, W2, 3), np.float32)
        can[:] = g
        can[margin:margin + h, margin:margin + w] = f
        can = g + (can - g) * mask
        soft = cv2.GaussianBlur(can, (0, 0), sigma)
        soft[..., 0] = np.roll(soft[..., 0], (-shift, -shift), (0, 1))
        soft[..., 2] = np.roll(soft[..., 2], (shift, shift), (0, 1))
        o = v * ((1 - m) * can + m * soft)
        # the ground itself stays the ground where nothing spills (the vignette is the picture's, not the page's)
        o = np.where(mask > 0, o, g + (o - v * g))
        res.append(np.clip(o + 0.5, 0, 255).astype(np.uint8))
    write_rgb(res, out)
    print('card', name, len(res), 'frames', (W2, H2))
    return out


def lens_apply(f, L, sigma=5.5, shift=4):
    """one float RGB picture through the lens of strength L (h x w x 1): it dims toward the frame's edge and 30 %
    of it becomes a soft copy with red displaced up-left and blue down-right"""
    m, v = 0.30 * L, 1 - 0.24 * L
    soft = cv2.GaussianBlur(f, (0, 0), sigma)
    soft[..., 0] = np.roll(soft[..., 0], (-shift, -shift), (0, 1))
    soft[..., 2] = np.roll(soft[..., 2], (shift, shift), (0, 1))
    return v * ((1 - m) * f + m * soft)


def lens_clip(name, ox=0, oy=0):
    """<name>.mp4 -> <name>_lens.mp4: a full picture whose corner rests at (ox, oy) of the frame, through the lens"""
    out = os.path.join(CLIPS, f'{name}_lens.mp4')
    if os.path.exists(out) and not P.FORCE:
        return out
    fr = read_rgb(os.path.join(CLIPS, f'{name}.mp4'))
    h, w = fr[0].shape[:2]
    L = lens_L(w, h, ox, oy)[..., None]
    write_rgb([np.clip(lens_apply(f.astype(np.float32), L) + 0.5, 0, 255).astype(np.uint8) for f in fr], out)
    print('lens', name, len(fr), 'frames', (w, h))
    return out


def photo(name):
    """assets/img/<name>.jpg: a still photo cropped to the frame, through the lens"""
    out = os.path.join(IMG, f'{name}.jpg')
    if os.path.exists(out) and not P.FORCE:
        return out
    src, (x, y, w, h) = PHOTOS[name]
    im = Image.open(src).convert('RGB').crop((x, y, x + w, y + h)).resize(FULL, Image.LANCZOS)
    f = lens_apply(np.asarray(im, np.float32), lens_L(FULL[0], FULL[1], 0, 0)[..., None])
    Image.fromarray(np.clip(f + 0.5, 0, 255).astype(np.uint8)).save(out, quality=93, subsampling=0)
    print('photo', name)
    return out


# ------------------------------------------------------------------ the reference's cut-out (ref f1325-1360)
CYAN_RGB = (14, 136, 198)       # the outline's colour, measured (ref f1325-1342: 13-18, 133-138, 193-203)


def stepped(alpha, step=12, grow=10):
    """a matte pixelated in `step` px blocks and grown by `grow` px with a square kernel (the staircase stays)"""
    h, w = alpha.shape
    small = cv2.resize(alpha, (w // step, h // step), interpolation=cv2.INTER_AREA)
    blocky = cv2.resize((small > 96).astype(np.uint8) * 255, (w, h), interpolation=cv2.INTER_NEAREST)
    return cv2.dilate(blocky, np.ones((grow * 2 + 1, grow * 2 + 1), np.uint8)) if grow else blocky


def subject_alpha(fr, split=(700, 1100)):
    """the right-hand person's matte: everything left of the emptiest column between the two people is dropped"""
    a = fr[:, :, 3].copy()
    cnt = (a > 128).sum(0)
    x = split[0] + int(cnt[split[0]:split[1]].argmin())
    a[:, :x] = 0
    return a


def matte(name):
    """the clip's matte (HyperFrames remove-background), cached in the work folder"""
    raw = os.path.join(WORK, f'{name}_raw.webm')
    if not os.path.exists(raw) or P.FORCE:
        hf = ['node', os.path.join(P.ROOT, '..', '.claude', 'skills', 'hyperframes', 'scripts', 'plugin-cli.mjs')]
        P.run(hf + ['remove-background', os.path.join(CLIPS, f'{name}.mp4'), '-o', raw, '--quality', 'best'])
    return P.read_alpha_webm(raw)


def boil_frames(name, lag=2, step=12, grow=10, rim=4, split=(700, 1100)):
    """per frame: (subject RGB, subject alpha, cyan alpha). The reference's outline is the subject's own matte from
    a frame or two earlier, in 12 px stair steps and grown about 10 px, so it trails whatever moves and its shape
    changes on every frame (ref f1325-1342); a thin rim of the current matte keeps it closed."""
    fr = matte(name)
    al = [subject_alpha(f, split) for f in fr]
    out = []
    for i, f in enumerate(fr):
        ring = np.maximum(stepped(al[max(0, i - lag)], step, grow), stepped(al[i], step, rim))
        out.append((f[:, :, :3], al[i], ring))
    return out


def boil_cut(name, first=2, n=None, **kw):
    """assets/cut/<name>_cut.webm: the subject over its cyan outline, alpha = both (frames first .. first+n)"""
    out = os.path.join(P.CUT, f'{name}_cut.webm')
    if os.path.exists(out) and not P.FORCE:
        return out
    seq = os.path.join(WORK, f'{name}_cutseq')
    os.makedirs(seq, exist_ok=True)
    for o in os.listdir(seq):
        os.remove(os.path.join(seq, o))
    frames = boil_frames(name, **kw)[first:]
    if n:
        frames = frames[:n]
    cy = np.array(CYAN_RGB, np.float32)
    for i, (rgb, a, ring) in enumerate(frames):
        af = (a.astype(np.float32) / 255.0)[..., None]
        rgba = np.zeros(rgb.shape[:2] + (4,), np.uint8)
        rgba[:, :, :3] = np.clip(rgb.astype(np.float32) * af + cy * (1 - af) + 0.5, 0, 255).astype(np.uint8)
        rgba[:, :, 3] = np.maximum(ring, a)
        cv2.imwrite(os.path.join(seq, f'{i:04d}.png'), cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA))
    P.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', os.path.join(seq, '%04d.png'),
           '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '18', '-row-mt', '1',
           '-auto-alt-ref', '0', '-g', '12', out])
    print('cut', name, len(frames), 'frames')
    return out


# ------------------------------------------------------------------ the giant word (ref f1343-1360, "INSTEAD")
# The reference's word fills the frame in an ultra-heavy compressed face whose curves and diagonals run in stair
# steps; the shot plays inside the letters, the ground (7, 8, 11) shows outside, and the cut-out person with the
# cyan outline stays on top, sharp. Only the letters' height changes, on held steps (rows of the letter block):
#   2 frames 503-569 (a slit) . 3 frames 162-902 . 2 frames 62-982 . 3 frames 33-1008 . 3 frames 26-1018 .
#   2 frames 38-1021 . 1 negative grey frame at full height . 1 negative frame at 188-878 . 1 normal frame at
#   184-877 . cut
# Ours holds 13 frames (f1034-1046, "But instead"), so each height holds 2 frames instead of 2-3.
# The letters: Coolvetica Heavy Compressed, each letter stretched to the reference letter's own box (the gaps
# between letters are only 7-10 px wide) and stepped in 14 x 21 px blocks. Against ref f1354: IoU 0.83.
# Under the cut-out the picture goes soft toward the frame's edge, more than in the card scenes: a letter's edge is
# sharp at the top centre and a 45 px ramp at the corners (ref f1354), so the soft share reaches 1 there.
WORD_BOX = {'I': (16, 153), 'N': (161, 464), 'S': (475, 765), 'T': (770, 1040), 'E': (1051, 1277),
            'A': (1290, 1565), 'D': (1582, 1881)}
WORD_ROWS = [(503, 569)] * 2 + [(162, 902)] * 2 + [(62, 982)] * 2 + [(33, 1008)] * 2 + [(26, 1018)] * 2 + [
    (38, 1021), (188, 878), (184, 877)]
WORD_NEG = (10, 11)             # these two frames are negative and grey
# the reference's negative: luma in -> grey out (measured on ref f1357 / f1358 at the same places)
NEG_PTS = [(0, 252), (8, 246), (21, 214), (41, 192), (51, 181), (104, 130), (112, 118), (166, 50), (200, 8),
           (255, 0)]
GROUND = (7, 8, 11)


def word_mask(h=993, fy=15, sx=14, sy=21, size=900):
    """the word as a hard mask 1920 x h: each letter stretched to its box, its bars thickened by fy, in sx x sy px
    blocks (a letter keeps its own box, so the thin gaps between letters stay open)"""
    from PIL import ImageFont
    f = ImageFont.truetype(os.path.join(P.ROOT, 'assets', 'fonts', 'Coolvetica-HvComp.otf'), size)
    m = np.zeros((h, FULL[0]), np.uint8)
    for ch, (x0, x1) in WORD_BOX.items():
        w = x1 - x0 + 1
        im = Image.new('L', (size, int(size * 1.6)), 0)
        ImageDraw.Draw(im).text((200, size * 1.2), ch, font=f, fill=255, anchor='ls')
        g = np.array(im)
        yy, xx = np.where(g.max(1) > 128)[0], np.where(g.max(0) > 128)[0]
        c = np.zeros((h, w), np.uint8)
        c[fy:h - fy] = cv2.resize(g[yy[0]:yy[-1] + 1, xx[0]:xx[-1] + 1], (w, h - 2 * fy), interpolation=cv2.INTER_AREA)
        c = cv2.dilate(c, np.ones((2 * fy + 1, 1), np.uint8))
        small = cv2.resize(c, (round(w / sx), round(h / sy)), interpolation=cv2.INTER_AREA)
        m[:, x0:x1 + 1] = cv2.resize((small > 120).astype(np.uint8) * 255, (w, h), interpolation=cv2.INTER_NEAREST)
    return m


def word_clip(name='s14_instead', src='s13_car', first=32, mix=1.3, sigma=10.0, shift=4):
    """assets/clips/<name>.mp4: the shot inside the giant letters (soft toward the frame's edge), the cut-out person
    and the cyan outline sharp on top, the letters' height on WORD_ROWS, two negative frames, the vignette last"""
    out = os.path.join(CLIPS, f'{name}.mp4')
    if os.path.exists(out) and not P.FORCE:
        return out
    shot = read_rgb(os.path.join(CLIPS, f'{src}.mp4'))
    cut = boil_frames(src)
    full = word_mask()
    L = lens_L(FULL[0], FULL[1], 0, 0)[..., None]
    soft_share, vig = np.clip(mix * L, 0, 1), 1 - 0.24 * L
    g, cy = np.array(GROUND, np.float32), np.array(CYAN_RGB, np.float32)
    lut = np.interp(np.arange(256), [p[0] for p in NEG_PTS], [p[1] for p in NEG_PTS]).astype(np.float32)
    res = []
    for k, (r0, r1) in enumerate(WORD_ROWS):
        i = min(first + k, len(shot) - 1)
        m = np.zeros((FULL[1], FULL[0]), np.float32)
        m[r0:r1 + 1] = cv2.resize(full, (FULL[0], r1 - r0 + 1), interpolation=cv2.INTER_AREA) > 127
        f = g + (shot[i].astype(np.float32) - g) * m[..., None]
        soft = cv2.GaussianBlur(f, (0, 0), sigma)
        soft[..., 0] = np.roll(soft[..., 0], (-shift, -shift), (0, 1))
        soft[..., 2] = np.roll(soft[..., 2], (shift, shift), (0, 1))
        f = (1 - soft_share) * f + soft_share * soft
        _, a, ring = cut[i]
        rf, af = (ring.astype(np.float32) / 255.0)[..., None], (a.astype(np.float32) / 255.0)[..., None]
        f = f * (1 - rf) + cy * rf
        f = f * (1 - af) + shot[i].astype(np.float32) * af
        if k in WORD_NEG:
            y = 0.2126 * f[..., 0] + 0.7152 * f[..., 1] + 0.0722 * f[..., 2]
            f = np.repeat(lut[np.clip(y + 0.5, 0, 255).astype(np.uint8)][..., None], 3, 2)
        res.append(np.clip(f * vig + 0.5, 0, 255).astype(np.uint8))
    write_rgb(res, out)
    print('word', name, len(res), 'frames')
    return out


# ------------------------------------------------------------------ the rapid montage (ref f1361-1385)
# The reference flashes a new screen every frame (some run two or three frames), a grey label box in a bold bitmap
# face jumping to a new place every three frames or so, part of it off the frame; then:
#   f1377 the label on the centre with a small picture on it . f1378 the same in 1 bit (the box a white bar, the
#   picture a mosaic in a black square) . f1379 that twice as large, glitch blocks . f1380 the picture, full frame .
#   f1381-1382 the picture enlarged, mosaic and noise . f1383-1385 it dissolves into the next shot
# Ours: 21 frames (f1132-1152, "and starts building"), the user's factory footage, the label "BUILDING".
WSJ = (200, 160, 1520, 855)          # wsj.mp4 without its bug
BUILD = [('wsj', 25.90, WSJ), ('fact', 10.20, None), ('fact', 10.25, None), ('fact', 12.80, None),
         ('wsj', 27.00, WSJ), ('wsj', 27.05, WSJ), ('circuit', 645.00, CIR), ('circuit', 648.00, CIR),
         ('bluechip', 95.00, None), ('bluechip', 95.05, None), ('wsj', 27.90, WSJ), ('bluechip', 99.00, None),
         ('wsj', 28.50, WSJ)]
BUILD_LABEL = [(1140, 965)] * 3 + [(700, -52)] * 3 + [(40, 810)] * 4 + [(-290, 108)] * 2 + [(214, 424)]
BUILD_PIC = ('circuit', 652.00, CIR)             # the picture: the sensor heads on the factory benches
PIC_BOX = (240, 110, 640, 640)                   # its subject, a square of the frame
LABEL_WH = (1490, 222)
# the label's face: the IBM VGA 8x16 caps, as in the reference's "SYSTEM CRASH" (7 px a dot: caps 70 px, cells 56)
VGA = {
    'B': ['1111110', '.11..11', '.11..11', '.11..11', '.11111.', '.11..11', '.11..11', '.11..11', '.11..11', '1111110'],
    'U': ['11...11', '11...11', '11...11', '11...11', '11...11', '11...11', '11...11', '11...11', '11...11', '.11111.'],
    'I': ['..1111.', '...11..', '...11..', '...11..', '...11..', '...11..', '...11..', '...11..', '...11..', '..1111.'],
    'L': ['1111...', '.11....', '.11....', '.11....', '.11....', '.11....', '.11...1', '.11..11', '.11.11.', '1111111'],
    'D': ['11111..', '.11.11.', '.11..11', '.11..11', '.11..11', '.11..11', '.11..11', '.11..11', '.11.11.', '11111..'],
    'N': ['11...11', '111..11', '1111.11', '1111111', '11.1111', '11..111', '11...11', '11...11', '11...11', '11...11'],
    'G': ['..1111.', '.11..11', '11....1', '11.....', '11.....', '11.1111', '11...11', '11...11', '.11..11', '..111.1'],
}


def grab(src, t, crop=None, size=FULL):
    """one frame of a source as an RGB array at `size`"""
    vf = []
    if crop:
        x, y, w, h = crop
        vf.append(f'crop={w}:{h}:{x}:{y}')
    vf += [f'scale={size[0]}:{size[1]}:flags=lanczos', 'scale=in_color_matrix=bt709:in_range=tv,format=rgb24']
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', f'{K}/{src}.mp4', '-frames:v', '1', '-vf',
                        ','.join(vf), '-f', 'rawvideo', '-'], capture_output=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(size[1], size[0], 3).copy()


def label_rgba(text='BUILDING', dot=7, white=False):
    """the label box (RGBA): black with a fine dot screen and a dotted edge, the word in the bitmap face; white=True
    is its 1-bit form, a plain white bar"""
    w, h = LABEL_WH
    a = np.zeros((h, w, 4), np.float32)
    a[..., 3] = 255
    if white:
        a[..., :3] = (244, 244, 240)
        a[104:112, 380:410, :3] = 20            # the specks the reference's bar keeps
        a[96:104, 1030:1062, :3] = 20
        return a
    yy, xx = np.mgrid[0:h, 0:w]
    cell = ((xx // 2) % 4 == ((yy // 2) * 2 + (yy // 2) // 2) % 4) & ((yy // 2) % 2 == 0) | \
           ((xx // 2) % 4 == ((yy // 2) + 2) % 4) & ((yy // 2) % 2 == 1) & ((xx // 2 + yy // 2) % 2 == 0)
    a[cell, :3] = (172, 172, 178)
    edge = np.zeros((h, w), bool)
    edge[0:2, :] = edge[-2:, :] = edge[:, 0:2] = edge[:, -2:] = True
    a[edge & (((xx + yy) // 2) % 3 == 0), :3] = (150, 150, 154)
    tw_, th_ = len(text) * 8 * dot - dot, 10 * dot
    x0, y0 = (w - tw_) // 2, (h - th_) // 2 + 4
    for i, ch in enumerate(text):
        for r, row in enumerate(VGA[ch]):
            for c, v in enumerate(row):
                if v == '1':
                    a[y0 + r * dot:y0 + (r + 1) * dot, x0 + (i * 8 + c) * dot:x0 + (i * 8 + c + 1) * dot, :3] = 197
    # the text sits on a clear ground (the dots stop around the letters, as in the reference)
    return a


def paste_rgba(f, im, x, y):
    """im (RGBA float) over the frame f (float RGB) at (x, y), clipped to the frame"""
    h, w = im.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, FULL[0]), min(y + h, FULL[1])
    if x1 <= x0 or y1 <= y0:
        return
    part = im[y0 - y:y1 - y, x0 - x:x1 - x]
    al = part[..., 3:4] / 255.0
    f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - al) + part[..., :3] * al


def noise_bits(g, rng, block, fg=(244, 244, 240), bg=(8, 9, 11), gain=1.0):
    """a grey picture as the reference's noise dither: mosaic in `block` px, then every pixel white with the
    block's brightness as its chance"""
    h, w = g.shape
    small = cv2.resize(g, (max(1, w // block), max(1, h // block)), interpolation=cv2.INTER_AREA)
    big = cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST).astype(np.float32) / 255.0
    on = rng.random((h, w), dtype=np.float32) < np.clip(big * gain, 0, 1) ** 1.6
    out = np.empty((h, w, 3), np.float32)
    out[:] = bg
    out[on] = fg
    return out


def build_clip(name='s14_build'):
    """assets/clips/<name>.mp4: the montage, the 1-bit frames, the picture, its dither and the dissolve into the
    strike (21 frames)"""
    out = os.path.join(CLIPS, f'{name}.mp4')
    if os.path.exists(out) and not P.FORCE:
        return out
    rng = np.random.default_rng(14)
    lab = cv2.GaussianBlur(label_rgba(), (0, 0), 0.9)
    lab[..., 3] = 255
    pic = grab(*BUILD_PIC).astype(np.float32)
    px, py, pw, ph = PIC_BOX
    sub = pic[py:py + ph, px:px + pw]
    frames = []
    for k, (src, t, crop) in enumerate(BUILD):
        f = grab(src, t, crop).astype(np.float32)
        paste_rgba(f, lab, *BUILD_LABEL[k])
        if k == len(BUILD) - 1:                  # the last one carries the picture on the label (ref f1377)
            small = cv2.resize(sub, (300, 300), interpolation=cv2.INTER_AREA)
            f[390:690, 810:1110] = small
        frames.append(f)
    # ---- the 1-bit pair (ref f1378, f1379): a faint noise field, the label as white bars, the picture a mosaic
    grey = cv2.cvtColor(sub.astype(np.uint8), cv2.COLOR_RGB2GRAY)

    def one_bit(scale, glitch):
        f = np.empty((FULL[1], FULL[0], 3), np.float32)
        f[:] = (8, 9, 11)
        yy, xx = np.mgrid[0:FULL[1], 0:FULL[0]].astype(np.float32)
        field = np.clip(1 - np.hypot((xx - 960) / 760, (yy - 540) / 470), 0, 1) * 0.10
        f[rng.random((FULL[1], FULL[0]), dtype=np.float32) < field] = (120, 120, 124)
        bw, bh = round(LABEL_WH[0] * scale), round(LABEL_WH[1] * scale)
        bar = cv2.resize(label_rgba(white=True), (bw, bh), interpolation=cv2.INTER_NEAREST)
        paste_rgba(f, bar, 960 - bw // 2, 540 - bh // 2 - round(8 * scale))
        sq = round(500 * scale)
        f[540 - sq // 2:540 + sq // 2, 960 - sq // 2:960 + sq // 2] = (8, 9, 11)
        sp = round(300 * scale)
        spr = noise_bits(cv2.resize(grey, (sp, sp), interpolation=cv2.INTER_AREA), rng, round(22 * scale), gain=1.25)
        f[540 - sp // 2:540 - sp // 2 + sp, 960 - sp // 2:960 - sp // 2 + sp] = spr
        for gx, gy, gw, gh in glitch:
            f[gy:gy + gh, gx:gx + gw] = (244, 244, 240)
        return f
    frames.append(one_bit(1.0, [(1170, 668, 44, 22), (1170, 690, 22, 22), (1700, 668, 22, 44), (1420, 118, 66, 22),
                                (1486, 140, 44, 22), (1398, 96, 22, 22)]))
    frames.append(one_bit(1.8, [(540, 20, 180, 110), (60, 150, 190, 130), (0, 60, 90, 20), (130, 300, 60, 20),
                                (0, 380, 70, 20), (20, 470, 110, 20), (700, 80, 30, 60)]))
    # ---- the picture, then enlarged as mosaic and noise (ref f1380-1382)
    frames.append(pic.copy())
    big = cv2.cvtColor(pic[60:600, 100:1060].astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    lo, hi = np.percentile(big, 8), np.percentile(big, 97)
    big = cv2.resize(np.clip((big - lo) / (hi - lo), 0, 1) * 255, FULL, interpolation=cv2.INTER_CUBIC)
    d1, d2 = noise_bits(big, rng, 26, gain=1.0), noise_bits(big, rng, 26, gain=1.0)
    frames += [d1, d2]
    # ---- the dissolve into the next shot (ref f1383-1385). v13: the next shot is the user's clip (its fighter jet,
    # tools/prep6.py), shown as it is: the lens is on the montage's part only
    L = lens_L(FULL[0], FULL[1], 0, 0)[..., None]
    frames = [lens_apply(f, L) for f in frames]
    nxt = read_rgb(os.path.join(CLIPS, 's14x_user.mp4'))
    d2l = frames[-1]
    for k, al in enumerate((0.62, 0.38, 0.16)):
        frames.append(nxt[k].astype(np.float32) * (1 - al) + d2l * al)
    write_rgb([np.clip(f + 0.5, 0, 255).astype(np.uint8) for f in frames], out)
    print('build', name, len(frames), 'frames')
    return out


LENS_CARDS = ['s11_zuck_a', 's11_zuck_b']
LENS_CLIPS = {'s13_stage': (-290, 3), 's13_car': (0, 0), 's14_beach': (0, 0), 's14_palmer': (0, 0),
              's14_pent': (0, 0), 's14_strike': (0, 0)}


if __name__ == '__main__':
    what = [a for a in sys.argv[1:] if not a.startswith('--')]
    clips(what or None)
    for nm in LENS_CARDS:
        if not what or nm in what:
            lens_card(nm)
    for nm, (ox, oy) in LENS_CLIPS.items():
        if not what or nm in what:
            lens_clip(nm, ox, oy)
    for nm in PHOTOS:
        if not what or nm in what:
            photo(nm)
    if not what or 's13_car' in what:
        boil_cut('s13_car', first=2, n=30)       # f1004-1033; the giant word carries on from frame 32
        word_clip()
    if not what or 's14_build' in what:
        build_clip()
