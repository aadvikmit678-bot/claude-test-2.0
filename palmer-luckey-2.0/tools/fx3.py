"""Third pass of baked graphics, after the user's notes on v5 (measured against the reference reel again):

- the hook's glitch frames: the reference's dot clusters (16 px squares, f1-f11) and its three glitch panels
  (f12 a flat grey-teal panel with dark dither and a white dot cluster, f13 a near-white panel holding a pale dither
  of the picture, f14 a white panel with grey dots), at the reference's sizes
- the "fired" flip-book pages: the two real headlines in the footage (CNET's "Facebook Reportedly Fired Palmer
  Luckey...", the Circuit 5:51; WSJ's "2017 Facebook fires Palmer Luckey", 1:42.7-1:46), scaled so the word sits on
  one spot at one size, full frame, light and dark, with the reference's depth of field, vignette and fringes
- a longer money flip-book (a new macro shot every 3-4 frames) for "is worth 61 billion dollars"
- the user's montage for "Now, his weapons company" (assets/clips/s5_l05.mp4, picture only)

    python3 -I tools/fx3.py [hook pages money l05]
"""
import json, os, subprocess, sys
import numpy as np
import cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B  # noqa: E402
import fx  # noqa: E402

IMG = os.path.join(B.ROOT, 'assets', 'img')
CLIPS = os.path.join(B.ROOT, 'assets', 'clips')
WORK = os.path.join(B.ROOT, '..', 'palmer-src', 'work2')
W, H = 1920, 1080

# the reference's dot clusters, measured on its f1 (dark), f2 (white) and f5 (small, bottom left): (x, y, w, h)
DOTS_DARK = [(1683, 20, 16, 16), (1747, 20, 16, 16), (1795, 20, 16, 16), (1844, 20, 16, 16), (1892, 20, 16, 16),
             (1651, 36, 16, 16), (1715, 52, 16, 16), (1763, 52, 16, 16), (1811, 52, 17, 16), (1860, 52, 16, 16),
             (1683, 68, 16, 16), (1828, 84, 16, 16), (1795, 116, 16, 16), (1828, 116, 16, 16), (1860, 116, 16, 16),
             (1731, 132, 16, 16), (1892, 132, 16, 16), (1474, 148, 16, 16), (1763, 148, 16, 16),
             (1811, 148, 17, 16), (1860, 148, 16, 16)]
DOTS_WHITE = [(1683, 20, 16, 16), (1731, 20, 16, 16), (1779, 20, 16, 16), (1828, 20, 16, 16), (1876, 20, 16, 16),
              (1651, 36, 16, 16), (1715, 52, 16, 16), (1763, 52, 16, 16), (1811, 52, 17, 16), (1860, 52, 16, 16),
              (1683, 68, 16, 16), (1892, 68, 16, 16), (1828, 84, 16, 16), (1860, 100, 16, 16), (1892, 100, 16, 16),
              (1795, 116, 15, 16), (1828, 116, 16, 16), (1731, 132, 16, 16), (1860, 132, 16, 16),
              (1892, 132, 16, 16), (1763, 148, 16, 16), (1795, 148, 16, 16), (1828, 148, 16, 16)]
DOTS_SMALL = [(178, 1002, 6, 6), (35, 1009, 4, 4), (160, 1008, 7, 6), (23, 1011, 3, 8), (46, 1013, 6, 7),
              (88, 1013, 6, 7), (148, 1014, 6, 6), (16, 1020, 7, 6), (34, 1020, 6, 6), (57, 1020, 7, 6),
              (70, 1020, 6, 6), (100, 1020, 6, 6), (112, 1020, 7, 6), (40, 1032, 6, 6), (88, 1032, 7, 7),
              (165, 1032, 7, 6), (16, 1037, 7, 7), (76, 1038, 6, 6), (153, 1038, 7, 6), (16, 1049, 6, 7),
              (64, 1049, 6, 7), (130, 1049, 6, 7), (0, 1050, 4, 6), (40, 1062, 6, 6)]

# the hook's glitch panels: (name, source frame of s1_a, box, kind). The reference's f12/f13/f14 panels are
# 420x220, 590x170 and 290x160; ours sit clear of the word stack and of Palmer's face
GLITCH = [('s1_glitch_a', 12, (1440, 820, 420, 220), 'grey'),
          ('s1_glitch_b', 15, (224, 800, 590, 170), 'bright'),
          ('s1_glitch_c', 16, (70, 90, 290, 160), 'white')]


def put_dots(img, dots, color):
    for x, y, w, h in dots:
        img[y:y + h, x:x + w] = color
    return img


def fs_mask(p):
    """Floyd-Steinberg dither of a density map (0..1): True where a dot goes"""
    im = Image.fromarray(np.clip(255 - p * 255, 0, 255).astype(np.uint8)).convert('1')
    return ~np.array(im).astype(bool)


def glitch_panel(rgb, box, kind):
    x, y, w, h = box
    g = cv2.cvtColor(rgb[y:y + h, x:x + w], cv2.COLOR_RGB2GRAY).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), 2)
    lo, hi = np.percentile(g, 5), np.percentile(g, 95)
    n = np.clip((g - lo) / max(1.0, hi - lo), 0, 1)
    b = 6 if kind == 'grey' else 5
    small = cv2.resize(n, (w // b, h // b), interpolation=cv2.INTER_AREA)
    if kind == 'grey':
        base, dot, p = (96, 106, 110), (66, 74, 80), np.clip((0.5 - small) / 0.5, 0, 1) ** 1.4 * 0.6
    elif kind == 'bright':
        base, dot, p = (229, 226, 226), (194, 190, 190), np.clip((0.66 - small) / 0.66, 0, 1) * 0.85
    else:
        base, dot, p = (234, 230, 234), (166, 161, 166), np.clip((0.5 - small) / 0.5, 0, 1) ** 1.3 * 0.42
    m = fs_mask(p)
    big = cv2.resize(m.astype(np.uint8), (w // b * b, h // b * b), interpolation=cv2.INTER_NEAREST) > 0
    out = np.zeros((h, w, 3), np.uint8)
    out[:] = base
    out[:big.shape[0], :big.shape[1]][big] = dot
    rng = np.random.default_rng(12)
    if kind == 'grey':      # the white dot cluster in the top right (the reference's f12)
        for gy in range(6, int(h * 0.56), 13):
            for gx in range(int(w * 0.46), w - 8, 13):
                dens = 0.15 + 0.7 * ((gx - w * 0.46) / (w * 0.54)) * (1 - gy / (h * 0.56))
                if rng.random() < dens:
                    out[gy:gy + 6, gx:gx + 6] = (236, 238, 238)
    if kind == 'white':     # a few dark specks
        for sx, sy, sw, sh in ((0.62, 0.12, 14, 10), (0.55, 0.42, 18, 12), (0.27, 0.58, 16, 10), (0.8, 0.5, 10, 8)):
            px, py = int(sx * w), int(sy * h)
            out[py:py + sh, px:px + sw] = (60, 52, 58)
    rgba = np.dstack([out, np.full((h, w), 255, np.uint8)])
    return Image.fromarray(rgba)


def hook():
    fr = fx.frames('s1_a', 48)
    seq = os.path.join(WORK, 's1_mosaic3')
    os.makedirs(seq, exist_ok=True)
    # the user's note on v5: the glitch on Palmer ends earlier, clean from f7 (was f12)
    blocks = {1: 20, 2: 20, 3: 16, 4: 12, 5: 8, 6: 5}
    _, pal, _ = fx.mosaic(fr[1], 20, 5)
    for f in range(7):
        if f == 0:
            img = np.zeros((H, W, 3), np.uint8)
            img[:] = fx.BLACK
        elif f == 2:
            img = put_dots(fx.threshold_inverted(fr[f], blocks[f]), DOTS_WHITE, (246, 246, 246))
        else:
            b = blocks[f]
            img, _, _ = fx.mosaic(fr[f], b, 5 if b >= 12 else 7, pal if b >= 12 else None)
            img = put_dots(img, DOTS_DARK, (45, 19, 30))
            if f >= 5:
                img = put_dots(img, DOTS_SMALL, (196, 120, 140))
        Image.fromarray(img).save(os.path.join(seq, f'{f:04d}.png'))
    fx.encode(seq, os.path.join(CLIPS, 's1_mosaic.mp4'))
    for name, f, box, kind in GLITCH:
        glitch_panel(fr[f], box, kind).save(os.path.join(IMG, name + '.png'))
    print('hook: mosaic with dot clusters, glitch panels')


# ------------------------------------------------------------------ the "fired" pages
CAP = 145                  # the word's cap height on every page (the reference's "53 Million" is 115-120)
WX, WY = 745, 468          # its left edge and cap top: centred on the frame, the line centred on y 540
PAGE_SRC = {               # file, (left of the word, cap top, baseline), text band (y0, y1) in the source
    'cnet': ('cnet_a.png', None, (470, 680)),
    'wsjb': ('wsj_b.png', None, (893, 948)),
    'wsjc': ('wsj_c.png', None, (893, 948)),
    'wsjd': ('wsj_d.png', None, (893, 948)),
}


def word_box(L, kind):
    """left, cap top and baseline of "Fired" / "fires", from the source's own pixels"""
    if kind == 'cnet':
        stem = (L[480:660, 430:470] > 170)
        rows = np.where(stem.mean(1) > 0.25)[0] + 480
        cols = np.where((L[525:600, 400:480] > 170).mean(0) > 0.3)[0] + 400
        return int(cols.min()), int(rows.min()), int(rows.max()) + 1
    band = L[895:945, 350:480] > 205
    rows = np.where((L[890:950, 120:380] > 205).mean(1) > 0.03)[0] + 890     # the cap line of "Facebook"
    cols = np.where(band.mean(0) > 0.06)[0] + 350
    return int(cols.min()), int(rows.min()), int(rows.max()) + 1


def crisp_text(L, band, kind, s):
    """the headline's white letters as a crisp mask at scale s: the soft source mask upscaled, then a tight
    threshold (the same letterforms, sharp edges)"""
    y0, y1 = band
    if kind == 'cnet':
        t = np.clip((L.astype(np.float32) - 120) / (225 - 120), 0, 1)
    else:
        t = np.clip((L.astype(np.float32) - 190) / (232 - 190), 0, 1)
    t[:y0] = 0
    t[y1:] = 0
    big = cv2.resize(t, (int(W * s), int(H * s)), interpolation=cv2.INTER_CUBIC)
    big = cv2.GaussianBlur(big, (0, 0), 0.55 * s)
    return np.clip((big - 0.34) / 0.3, 0, 1)


def place(arr, s, x_w, y_w):
    """the scaled source placed so its word's left edge / cap top land on (WX, WY); returns a W x H crop"""
    ox, oy = int(round(WX - x_w * s)), int(round(WY - y_w * s))
    h, w = arr.shape[:2]
    out = np.zeros((H, W) + arr.shape[2:], arr.dtype)
    sx0, sy0 = max(0, -ox), max(0, -oy)
    dx0, dy0 = max(0, ox), max(0, oy)
    cw, ch = min(w - sx0, W - dx0), min(h - sy0, H - dy0)
    out[dy0:dy0 + ch, dx0:dx0 + cw] = arr[sy0:sy0 + ch, sx0:sx0 + cw]
    assert dx0 == 0 and dy0 == 0 and cw >= W - dx0 and ch >= H - dy0, ('page does not cover the frame', ox, oy, cw, ch)
    return out


def look(img, light):
    """the reference's headline look: the word's line in focus, defocus growing away from it, colour fringes in
    the soft parts, a strong vignette, a bright centre on light pages"""
    a = img.astype(np.float32)
    near = cv2.GaussianBlur(a, (0, 0), 4.5)
    far = cv2.GaussianBlur(a, (0, 0), 12)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dist = np.maximum(np.abs(yy - 548) / 125, np.abs(xx - 940) / 760)
    k1 = np.clip((dist - 0.95) / 0.35, 0, 1)[..., None]
    k2 = np.clip((dist - 1.35) / 0.6, 0, 1)[..., None]
    out = a * (1 - k1) + near * k1
    out = out * (1 - k2) + far * k2
    f = 3
    r = np.roll(out[..., 0], f, axis=1)
    b = np.roll(out[..., 2], -f, axis=1)
    out[..., 0] = out[..., 0] * (1 - k1[..., 0]) + r * k1[..., 0]
    out[..., 2] = out[..., 2] * (1 - k1[..., 0]) + b * k1[..., 0]
    d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / np.sqrt(2)
    if light:
        out = out * (0.86 + 0.2 * np.clip(1 - d * 1.6, 0, 1))[..., None]
    out *= (1 - 0.5 * np.clip(d, 0, 1) ** 1.5)[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)


def pages():
    src_dir = os.path.join(WORK, 'pages')
    meta = []
    for key, (fn, _, band) in PAGE_SRC.items():
        rgb = np.array(Image.open(os.path.join(src_dir, fn)).convert('RGB'))
        L = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        x_w, top, base = word_box(L, key)
        cap = base - top
        s = CAP / cap
        big = cv2.resize(rgb, (int(W * s), int(H * s)), interpolation=cv2.INTER_LANCZOS4)
        mask = crisp_text(L, band, key, s)
        pg = place(big, s, x_w, top).astype(np.float32)
        mk = place(mask, s, x_w, top)[..., None]
        if key != 'cnet':
            pg = cv2.GaussianBlur(pg, (0, 0), 3) * 0.34          # the photo behind the lower third goes dark
        dark = pg * (1 - mk) + 246 * mk
        # light page: the dark one inverted, mostly grey (the reference's white article pages)
        inv = 255 - dark
        grey = inv.mean(2, keepdims=True)
        light = grey * np.array([1.0, 0.995, 0.985], np.float32)
        for pol, img in (('d', dark), ('l', light)):
            name = f's4_fired_{key}_{pol}.jpg'
            Image.fromarray(look(img, pol == 'l')).save(os.path.join(IMG, name), quality=93)
            meta.append({'img': name, 'src': key, 'light': pol == 'l', 'scale': round(s, 3)})
        print('page', key, 'word', (x_w, top, base), 'cap', cap, 'scale', round(s, 2))
    json.dump({'cap': CAP, 'wx': WX, 'wy': WY, 'pages': meta}, open(os.path.join(WORK, 's4_fired.json'), 'w'),
              indent=1)


# ------------------------------------------------------------------ the money flip-book, longer
def money():
    mon = fx.frames('s5_money')
    cnt = fx.frames('s5_count')
    # one segment per shot of the source (cuts measured; its black frames 29-35, 52-55, 60-73, 101+ left out)
    segs = [('m', 3, 4), ('m', 8, 3), ('c', 8, 4), ('m', 12, 3), ('m', 16, 4), ('c', 22, 3), ('m', 20, 3),
            ('m', 25, 4), ('m', 38, 3), ('c', 36, 4), ('m', 43, 3), ('m', 47, 4), ('c', 44, 3), ('m', 56, 3),
            ('m', 74, 4), ('m', 78, 3), ('c', 50, 4), ('m', 84, 4), ('m', 92, 3), ('c', 56, 3)]
    seq = os.path.join(WORK, 's5_flip3')
    os.makedirs(seq, exist_ok=True)
    k = 0
    for src, a, n in segs:
        clip = mon if src == 'm' else cnt
        for i in range(n):
            Image.fromarray(clip[min(a + i, len(clip) - 1)]).save(os.path.join(seq, f'{k:04d}.png'))
            k += 1
    fx.encode(seq, os.path.join(CLIPS, 's5_flip3.mp4'))
    print('money flip-book', k, 'frames')


def l05():
    src = '/root/.claude/uploads/8d229234-4a2c-537a-acf3-466b5b765b30/6548c2ff-l05-worth-v7-montage.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-an', '-c:v', 'libx264', '-crf', '12', '-preset',
                    'slow', '-g', '6', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709',
                    '-color_trc', 'bt709', '-color_range', 'tv', os.path.join(CLIPS, 's5_l05.mp4')], check=True)
    print('l05 montage')


def plate_halftone():
    """S8's plate as the reference's "November 19th" plate: the picture in grey, stippled in 2 px dots (1-bit
    Floyd-Steinberg), light paper and near-black ink"""
    fr = fx.frames('s8_arms')
    seq = os.path.join(WORK, 's8_ht')
    os.makedirs(seq, exist_ok=True)
    for i, f in enumerate(fr):
        g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY).astype(np.float32)
        g = np.clip((g - 18) * 1.25, 0, 255).astype(np.uint8)
        im = Image.fromarray(g).resize((W // 2, H // 2), Image.BILINEAR).convert('1')
        m = np.array(im.resize((W, H), Image.NEAREST)).astype(bool)
        out = np.zeros((H, W, 3), np.uint8)
        out[:] = (24, 24, 26)
        out[m] = (226, 226, 222)
        Image.fromarray(out).save(os.path.join(seq, f'{i:04d}.png'))
    fx.encode(seq, os.path.join(CLIPS, 's8_arms_ht.mp4'))
    print('halftone plate', len(fr))


def dollars_pixels():
    """our "dollars" lands like the reference's "billion" (f151-152): the word as coarse blocks, then finer blocks, at
    its own place and size; the tall stretch is applied in the scene, the same one the live word starts with"""
    import fx2
    import scenes2
    x, base = scenes2.DOLLARS_XB
    im = fx2.draw_word('dollars', x, base, 450, 'HN Medium', B.HERO_LS)
    fx2.mosaic_rgba(im, 44, levels=1).save(os.path.join(IMG, 'px_dollars_a.png'))
    fx2.mosaic_rgba(im, 20, levels=1).save(os.path.join(IMG, 'px_dollars_b.png'))
    print('pixel dollars')


def more_cards(w=600, h=760):
    """more iPhone pictures for the S6 card: the six repair photos again as tight details (screen, board, battery)"""
    src = os.path.join(B.ROOT, '..', 'palmer-src', 'user_zips', 'images_cars_repair', 'images_cars_repair',
                       '03_iphone_repair_hands')
    det = [('repair_hands_iPhone6s_cracked_screen_vertical.jpg', 0.55, 0.42), ('repair_hands_iPhone6s_open_vertical.jpg', 0.5, 0.5),
           ('repair_hands_iPhone6s_internals_vertical.jpg', 0.5, 0.45), ('repair_hands_iPhone6s_battery_vertical.jpg', 0.5, 0.55),
           ('repair_hands_closeup_repair_lab_horizontal.jpg', 0.45, 0.5), ('repair_hands_phone_repairer_01_horizontal.jpg', 0.5, 0.5)]
    for k, (n, cx, cy) in enumerate(det):
        im = Image.open(os.path.join(src, n)).convert('RGB')
        sw, sh = im.size
        s = max(w / sw, h / sh) * 1.8                     # a detail: 1.8x tighter than the full card
        im = im.resize((round(sw * s), round(sh * s)), Image.LANCZOS)
        l = int(min(max(cx * im.size[0] - w / 2, 0), im.size[0] - w))
        t = int(min(max(cy * im.size[1] - h / 2, 0), im.size[1] - h))
        im.crop((l, t, l + w, t + h)).save(os.path.join(IMG, f's6_card_{6 + k}.jpg'), quality=92)
    print('more cards', len(det))


if __name__ == '__main__':
    jobs = sys.argv[1:] or ['hook', 'pages', 'money', 'l05']
    for j in jobs:
        globals()[j]()
