"""Bake the reference's special frames from the real footage: pixel mosaic, inverted threshold, glitch blocks,
pixel letters, stepped silhouettes, greyscale / overexposed punctuation frames, headline pages, pixel icons.

    python3 -I tools/fx.py [s1 s4 s5 s6 s7 s8 s9 s10]
"""
import os, subprocess, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
CLIPS = os.path.join(ROOT, 'assets', 'clips')
CUT = os.path.join(ROOT, 'assets', 'cut')
IMG = os.path.join(ROOT, 'assets', 'img')
FONTS = os.path.join(ROOT, 'assets', 'fonts')
SRC = os.path.abspath(os.path.join(ROOT, '..', 'palmer-src'))
WORK = os.path.join(SRC, 'work2')
os.makedirs(IMG, exist_ok=True)
W, H = 1920, 1080
BLACK = (8, 9, 11)
PAPER = (240, 239, 235)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def frames(name, n=None):
    cap = cv2.VideoCapture(os.path.join(CLIPS, f'{name}.mp4'))
    out = []
    while True:
        ok, f = cap.read()
        if not ok or (n is not None and len(out) >= n):
            break
        out.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
    return out


def alpha_frames(path, w=W, h=H):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-c:v', 'libvpx-vp9', '-i', path, '-f', 'rawvideo',
                          '-pix_fmt', 'rgba', '-'], capture_output=True, check=True).stdout
    n = len(raw) // (w * h * 4)
    return np.frombuffer(raw, np.uint8)[: n * w * h * 4].reshape(n, h, w, 4)


def encode(seq_dir, out, fps=24):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-i', os.path.join(seq_dir, '%04d.png'),
                    '-c:v', 'libx264', '-crf', '12', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-g', '1', out],
                   check=True)


# ------------------------------------------------------------------ primitives
def mosaic(rgb, block, tones=5, palette=None):
    """Block mosaic posterised to a few tones (k-means palette from the frame, or the one given)."""
    h, w, _ = rgb.shape
    small = cv2.resize(rgb, (max(1, w // block), max(1, h // block)), interpolation=cv2.INTER_AREA)
    px = small.reshape(-1, 3).astype(np.float32)
    if palette is None:
        crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
        _, labels, centers = cv2.kmeans(px, tones, None, crit, 3, cv2.KMEANS_PP_CENTERS)
        palette = centers
    d = ((px[:, None, :] - palette[None, :, :]) ** 2).sum(-1)
    q = palette[d.argmin(1)].reshape(small.shape).astype(np.uint8)
    return cv2.resize(q, (w, h), interpolation=cv2.INTER_NEAREST), palette, (w // block, h // block)


def dot_cluster(img, block, cells, color):
    """The reference's sparse dark dots: small squares on a few cells of the block grid."""
    out = img.copy()
    s = max(4, block // 3)
    for cx, cy in cells:
        x, y = cx * block + block // 2 - s // 2, cy * block + block // 2 - s // 2
        out[y:y + s, x:x + s] = color
    return out


def threshold_inverted(rgb, block):
    """f2 of the reference: the mosaic in greys, inverted, posterised to 4 light levels."""
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    h, w = g.shape
    small = cv2.resize(g, (w // block, h // block), interpolation=cv2.INTER_AREA)
    inv = 255 - small
    lv = np.array([92, 150, 205, 242], np.uint8)
    idx = np.clip((inv.astype(np.int32) * 4) // 256, 0, 3)
    q = lv[idx]
    q = cv2.resize(q, (w, h), interpolation=cv2.INTER_NEAREST)
    return np.dstack([q, q, q])


def pixel_text(text, cap_px, color, step=None, font_name='HelveticaNeue-Heavy.otf', pad=4):
    """Chunky pixel letters: the word drawn small, thresholded, scaled up with nearest neighbour."""
    small_size = 26
    f = font(font_name, small_size)
    bb = f.getbbox(text)
    tw, th = bb[2] - bb[0] + pad * 2, bb[3] - bb[1] + pad * 2
    im = Image.new('L', (tw, th), 0)
    ImageDraw.Draw(im).text((pad - bb[0], pad - bb[1]), text, font=f, fill=255)
    im = im.point(lambda v: 255 if v > 120 else 0)
    scale = cap_px / max(1, (bb[3] - bb[1]))
    big = im.resize((int(tw * scale), int(th * scale)), Image.NEAREST)
    rgba = Image.new('RGBA', big.size, color + (0,))
    rgba.putalpha(big)
    solid = Image.new('RGBA', big.size, color + (255,))
    out = Image.new('RGBA', big.size, (0, 0, 0, 0))
    out.paste(solid, (0, 0), big)
    return out


def stepped_silhouette(text, size, step=14, font_name='HelveticaNeue-Heavy.otf', grow=1):
    """The reference's white "VI" frame: the hero's shape filled solid with stair-stepped edges."""
    f = font(font_name, size)
    bb = f.getbbox(text)
    tw, th = bb[2] - bb[0] + 40, bb[3] - bb[1] + 40
    im = Image.new('L', (tw, th), 0)
    ImageDraw.Draw(im).text((20 - bb[0], 20 - bb[1]), text, font=f, fill=255)
    a = np.array(im)
    k = np.ones((step * 2 + 1, step * 2 + 1), np.uint8)
    a = cv2.dilate(a, k, iterations=grow)   # fill the counters a little: a solid block, as the reference's
    small = cv2.resize(a, (tw // step, th // step), interpolation=cv2.INTER_AREA)
    small = (small > 60).astype(np.uint8) * 255
    blocky = cv2.resize(small, (tw // step * step, th // step * step), interpolation=cv2.INTER_NEAREST)
    out = Image.new('RGBA', (blocky.shape[1], blocky.shape[0]), (255, 255, 255, 0))
    out.putalpha(Image.fromarray(blocky))
    return out, (20 - bb[0], 20 - bb[1])


def hero_png(text, size, path, color=(255, 255, 255), font_name='HelveticaNeue-Heavy.otf', scale=2):
    """A hero word as a transparent PNG at `scale`x resolution (shown at 1x), tight to its ink with 20 px pad.
    Returns (w, h) at 1x and the ink box offset (pad)."""
    f = font(font_name, size * scale)
    bb = f.getbbox(text)
    pad = 20 * scale
    tw, th = bb[2] - bb[0] + pad * 2, bb[3] - bb[1] + pad * 2
    im = Image.new('RGBA', (tw, th), color + (0,))
    ImageDraw.Draw(im).text((pad - bb[0], pad - bb[1]), text, font=f, fill=color + (255,))
    im.save(path)
    return tw // scale, th // scale


def dither_block(rgb, x, y, w, h, bg=(110, 116, 118), dots=(245, 245, 245)):
    """A glitch block: a grey rectangle holding a 1-bit dithered copy of the picture under it."""
    crop = Image.fromarray(rgb[y:y + h, x:x + w]).convert('L')
    crop = ImageOps.autocontrast(crop, cutoff=2)
    small = crop.resize((w // 3, h // 3), Image.BILINEAR).convert('1')   # Floyd-Steinberg
    small = small.resize((w, h), Image.NEAREST)
    m = np.array(small).astype(bool)
    out = np.zeros((h, w, 4), np.uint8)
    out[..., :3] = bg
    out[..., 3] = 255
    out[m, :3] = dots
    return Image.fromarray(out)


# ------------------------------------------------------------------ S1
def s1():
    fr = frames('s1_a', 48)
    seq = os.path.join(WORK, 's1_mosaic')
    os.makedirs(seq, exist_ok=True)
    blocks = {1: 20, 2: 20, 3: 20, 4: 16, 5: 16, 6: 12, 7: 12, 8: 8, 9: 8, 10: 5, 11: 5}
    _, pal, _ = mosaic(fr[1], 20, 5)
    cells = [(84, 3), (86, 3), (87, 4), (85, 5), (88, 5), (86, 6), (89, 7), (84, 7), (87, 8), (90, 4)]
    for f in range(12):
        if f == 0:
            img = np.zeros((H, W, 3), np.uint8); img[:] = BLACK
        elif f == 2:
            img = threshold_inverted(fr[f], blocks[f])
            img = dot_cluster(img, 20, cells, (250, 250, 250))
        else:
            b = blocks[f]
            img, _, _ = mosaic(fr[f], b, 5 if b >= 12 else 7, pal if b >= 12 else None)
            if b >= 16:
                img = dot_cluster(img, 20, cells, (236, 226, 214))
        Image.fromarray(img).save(os.path.join(seq, f'{f:04d}.png'))
    encode(seq, os.path.join(CLIPS, 's1_mosaic.mp4'))
    # pixel words (white, and black for the inverted frame)
    for word in ('this', 'is', 'the', 'most'):
        for col, tag in (((255, 255, 255), 'w'), ((14, 14, 16), 'k')):
            pixel_text(word, 110, col).save(os.path.join(IMG, f's1_px_{word}_{tag}.png'))
    # the hero word, and its stepped white silhouette, laid out once for the DOM and the baked frames
    import json
    size, cap_top = 258, 250
    bb = font('HelveticaNeue-Heavy.otf', size).getbbox('DANGEROUS')
    hw = bb[2] - bb[0]
    x_ink = (W - hw) // 2
    pw, ph = hero_png('DANGEROUS', size, os.path.join(IMG, 's1_hero.png'))
    sil, _ = stepped_silhouette('DANGEROUS', size, step=12)
    sil.save(os.path.join(IMG, 's1_sil_dangerous.png'))
    lay = {'text': 'DANGEROUS', 'size': size, 'img': [x_ink - 20, cap_top - 20, pw, ph],
           'sil': [x_ink - 20, cap_top - 20, sil.width, sil.height], 'label': [x_ink, cap_top + (bb[3] - bb[1]) + 34],
           'card': [520, 150, 1060, 830]}
    json.dump(lay, open(os.path.join(WORK, 's1_layout.json'), 'w'))
    # glitch blocks on f12, f14, f15 (positions as the reference's: top right, bottom left, right)
    dither_block(fr[12], 1430, 70, 420, 220).save(os.path.join(IMG, 's1_glitch_a.png'))
    dither_block(fr[14], 300, 760, 360, 150).save(os.path.join(IMG, 's1_glitch_b.png'))
    dither_block(fr[15], 1340, 520, 230, 110).save(os.path.join(IMG, 's1_glitch_c.png'))
    print('s1: mosaic, pixel words, silhouette, glitch blocks')


def s1_punct():
    """f39-41 composites: square greyscale card, greyscale frame, overexposed white (the reference's f33-35).
    Needs the hero layout from build.py (HERO_S1)."""
    import json
    lay = json.load(open(os.path.join(WORK, 's1_layout.json')))
    fr = frames('s1_a', 48)
    al = alpha_frames(os.path.join(CUT, 's1_a_subj.webm'))
    hero = Image.open(os.path.join(IMG, 's1_hero.png')).convert('RGBA')
    hx, hy, hw_, hh_ = lay['img']
    hero = hero.resize((hw_, hh_), Image.LANCZOS)
    lab_f = font('HelveticaNeue-Medium.otf', 34)

    def comp(f, hero_col, bg=None, subj_grey=False, invert=False):
        base = Image.fromarray(fr[f]).convert('RGB') if bg is None else Image.new('RGB', (W, H), bg)
        if subj_grey and bg is None:
            base = ImageOps.grayscale(base).convert('RGB')
        tint = Image.new('RGBA', hero.size, hero_col + (255,))
        tint.putalpha(hero.split()[3])
        base.paste(tint, (hx, hy), tint)
        if bg is None:
            a = al[f][..., 3]
            subj = Image.fromarray(al[f][..., :3])
            if subj_grey:
                subj = ImageOps.grayscale(subj).convert('RGB')
            base.paste(subj, (0, 0), Image.fromarray(a))
        return base

    # f39: the square card: the frame greyscale and high key inside a portrait rectangle
    card = comp(39, (150, 150, 150), subj_grey=True)
    card = ImageOps.autocontrast(card, cutoff=1)
    card = Image.blend(card, Image.new('RGB', card.size, (255, 255, 255)), 0.35)
    x0, y0, x1, y1 = lay['card']
    card.crop((x0, y0, x1, y1)).save(os.path.join(IMG, 's1_card_f39.png'))
    comp(40, (205, 205, 205), subj_grey=True).save(os.path.join(IMG, 's1_grey_f40.jpg'), quality=95)
    comp(41, (150, 150, 150), bg=PAPER).save(os.path.join(IMG, 's1_white_f41.jpg'), quality=95)
    print('s1: punctuation frames')




# ------------------------------------------------------------------ shared
def dof_page(img, band_y0, band_y1, blur=7, vignette=0.42, fringe=3):
    """The reference's headline look: sharp only in the headline's band, defocused above and below, a strong
    vignette and blue/orange fringes in the soft parts."""
    a = np.array(img.convert('RGB')).astype(np.float32)
    soft = cv2.GaussianBlur(a, (0, 0), blur)
    h, w, _ = a.shape
    ys = np.arange(h)[:, None].astype(np.float32)
    feather = 70.0
    m = np.clip(np.minimum((ys - (band_y0 - feather)) / feather, ((band_y1 + feather) - ys) / feather), 0, 1)
    m = np.repeat(m, w, 1)[..., None]
    out = a * m + soft * (1 - m)
    # colour fringes in the defocused parts
    if fringe:
        r = np.roll(out[..., 0], fringe, axis=1); b = np.roll(out[..., 2], -fringe, axis=1)
        out[..., 0] = out[..., 0] * m[..., 0] + r * (1 - m[..., 0])
        out[..., 2] = out[..., 2] * m[..., 0] + b * (1 - m[..., 0])
    # vignette
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / np.sqrt(2)
    out *= (1 - vignette * np.clip(d, 0, 1) ** 1.6)[..., None]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def place_word(page, box, anchor=(760, 470), cap=96):
    """Scale and move a page so the word box (x, y, w, h) sits at `anchor` with a `cap` px tall box."""
    x, y, w, h = box
    s = cap / h
    big = page.resize((int(page.width * s), int(page.height * s)), Image.LANCZOS)
    out = Image.new('RGB', (W, H), (10, 10, 12))
    out.paste(big, (int(anchor[0] - x * s), int(anchor[1] - y * s)))
    return out, int(w * s)


def matte_silhouette(alpha, step=10, white_bg=True):
    """1 frame of white with the subject as a black stair-stepped silhouette (the reference's f411)."""
    small = cv2.resize(alpha, (W // step, H // step), interpolation=cv2.INTER_AREA)
    small = (small > 100).astype(np.uint8) * 255
    blocky = cv2.resize(small, (W, H), interpolation=cv2.INTER_NEAREST)
    out = np.full((H, W, 3), 246, np.uint8) if white_bg else np.zeros((H, W, 3), np.uint8)
    out[blocky > 0] = (10, 10, 12)
    return Image.fromarray(out)


def fs_dither(gray, block=3, fg=(245, 245, 245), bg=(10, 10, 12), invert=False):
    g = Image.fromarray(gray)
    if invert:
        g = ImageOps.invert(g)
    small = g.resize((gray.shape[1] // block, gray.shape[0] // block), Image.BILINEAR).convert('1')
    m = np.array(small.resize((gray.shape[1], gray.shape[0]), Image.NEAREST)).astype(bool)
    out = np.zeros(gray.shape + (3,), np.uint8)
    out[:] = bg
    out[m] = fg
    return out


# ------------------------------------------------------------------ S4 the headline pages
def s4():
    import json
    pages = [  # (source frame, word box x, y, w, h, dark page?)
        ('cnet.png', (432, 532, 244, 68), True),
        ('wsj1.png', (372, 902, 92, 34), False),
        ('wsj2.png', (372, 902, 92, 34), True),
    ]
    meta = []
    for i, (fn, box, dark) in enumerate(pages):
        src = Image.open(os.path.join(WORK, 's4', fn)).convert('RGB')
        for j, (cap, dx) in enumerate(((96, 0), (124, -40), (84, 30))):
            pg, ww = place_word(src, box, anchor=(760 + dx, 470), cap=cap)
            pg = dof_page(pg, 470 - 10, 470 + cap + 20)
            name = f's4_page_{i}{j}.jpg'
            pg.save(os.path.join(IMG, name), quality=92)
            meta.append({'img': name, 'x': 760 + dx, 'y': 470, 'w': ww, 'h': cap, 'dark': dark})
    json.dump(meta, open(os.path.join(WORK, 's4_pages.json'), 'w'), indent=1)
    # Facebook 2015 wordmark, white, no blue box
    svg = open(os.path.join(SRC, 'user_zips', 'images_logos', 'images_logos', 'logos', 'svg',
                            'Facebook_New_Logo__2015_.svg')).read()
    import re
    svg = re.sub(r'<rect[^>]*/>', '', svg)
    svg = svg.replace('fill="#FFFFFF"', 'fill="#ffffff"').replace('fill="#3B5998"', 'fill="none"')
    open(os.path.join(IMG, 'facebook_2015_white.svg'), 'w').write(svg)
    print('s4: pages', len(meta))


# ------------------------------------------------------------------ S5 hangar silhouette, money flip-book
def s5():
    fr = frames('s5_hangar', 2)
    g = cv2.cvtColor(fr[0], cv2.COLOR_RGB2GRAY)
    m = (g < 120).astype(np.uint8) * 255
    m[:, :int(W * 0.18)] = 0; m[:, int(W * 0.86):] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((21, 21), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m)
    k = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    m = (lab == k).astype(np.uint8) * 255
    step = 12
    small = cv2.resize(m, (W // step, H // step), interpolation=cv2.INTER_AREA)
    blocky = cv2.resize((small > 110).astype(np.uint8) * 255, (W, H), interpolation=cv2.INTER_NEAREST)
    sil = Image.new('RGBA', (W, H), (255, 255, 255, 0)); sil.putalpha(Image.fromarray(blocky))
    sil.save(os.path.join(IMG, 's5_sil_hangar.png'))
    Image.fromarray(blocky).save(os.path.join(IMG, 's5_mask_hangar.png'))
    # the money flip-book: a new shot every 2-5 frames (the reference's f121-179)
    money = frames('s5_money'); count = frames('s5_count')
    segs = [('m', 0, 4), ('m', 9, 3), ('c', 8, 4), ('m', 17, 3), ('m', 24, 4), ('c', 22, 3), ('m', 32, 3),
            ('m', 41, 4), ('m', 47, 3), ('c', 36, 4), ('m', 76, 3), ('m', 83, 4), ('m', 90, 3), ('c', 50, 3),
            ('m', 97, 4), ('m', 102, 4)]
    seq = os.path.join(WORK, 's5_flip'); os.makedirs(seq, exist_ok=True)
    k = 0
    for src, a, n in segs:
        clip = money if src == 'm' else count
        for i in range(n):
            Image.fromarray(clip[min(a + i, len(clip) - 1)]).save(os.path.join(seq, f'{k:04d}.png')); k += 1
    encode(seq, os.path.join(CLIPS, 's5_flip.mp4'))
    print('s5: hangar silhouette, flip-book frames', k)


# ------------------------------------------------------------------ S6 pixel icons, the iPhone card
PIX_BILL = ["....................",
            ".##################.",
            ".#................#.",
            ".#.####......####.#.",
            ".#.#..#..##..#..#.#.",
            ".#....#.#..#.#....#.",
            ".#....#..##..#....#.",
            ".#.####......####.#.",
            ".#................#.",
            ".##################.",
            "...................."]
PIX_COIN = ["..######..",
            ".#......#.",
            "#...##...#",
            "#..#.....#",
            "#...##...#",
            "#.....#..#",
            "#...##...#",
            ".#......#.",
            "..######.."]


def pix_icon(rows, cell, color=(255, 255, 255)):
    h, w = len(rows), len(rows[0])
    im = Image.new('RGBA', (w * cell, h * cell), color + (0,))
    d = ImageDraw.Draw(im)
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c == '#':
                d.rectangle([x * cell, y * cell, x * cell + cell - 1, y * cell + cell - 1], fill=color + (255,))
    return im


def s6():
    pix_icon(PIX_BILL, 12).save(os.path.join(IMG, 's6_px_bill.png'))
    pix_icon(PIX_COIN, 12).save(os.path.join(IMG, 's6_px_coin.png'))
    ph = Image.open(os.path.join(SRC, 'user_zips', 'images_cars_repair', 'images_cars_repair', '03_iphone_repair_hands',
                                 'repair_hands_iPhone6s_cracked_screen_vertical.jpg')).convert('RGB')
    w0, h0 = ph.size
    ch = int(w0 * 1.25)
    ph = ph.crop((0, (h0 - ch) // 2, w0, (h0 - ch) // 2 + ch)).resize((520, 650), Image.LANCZOS)
    ph.save(os.path.join(IMG, 's6_iphone.jpg'), quality=92)
    print('s6: icons, iPhone card')


# ------------------------------------------------------------------ S7 Fury silhouette, dithered negative
def s7():
    fr = frames('s7_fly', 12)
    g = cv2.cvtColor(fr[9], cv2.COLOR_RGB2GRAY)
    a = (g < 95).astype(np.uint8) * 255
    a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    matte_silhouette(a, step=8).save(os.path.join(IMG, 's7_sil_fury.png'))
    small = cv2.resize(a, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    blocky = cv2.resize((small > 100).astype(np.uint8) * 255, (W, H), interpolation=cv2.INTER_NEAREST)
    blocky = cv2.dilate(blocky, np.ones((9, 9), np.uint8))
    st = Image.new('RGBA', (W, H), (250, 250, 250, 0)); st.putalpha(Image.fromarray(blocky))
    st.save(os.path.join(IMG, 's7_stamp_fury.png'))
    tk = frames('s7_takeoff', 28)
    gg = cv2.cvtColor(tk[26], cv2.COLOR_RGB2GRAY)
    Image.fromarray(fs_dither(gg, block=3, invert=True)).save(os.path.join(IMG, 's7_dneg_a.png'))
    gg2 = cv2.cvtColor(tk[27], cv2.COLOR_RGB2GRAY)
    Image.fromarray(fs_dither(gg2, block=3, invert=True)).save(os.path.join(IMG, 's7_dneg_b.png'))
    print('s7: Fury silhouette, dithered negatives')


# ------------------------------------------------------------------ S8 silhouette, the name, greyscale frame
def s8():
    import json
    al = alpha_frames(os.path.join(WORK, 's8_arms_raw.webm'))
    matte_silhouette(al[6][..., 3], step=10).save(os.path.join(IMG, 's8_sil_palmer.png'))
    size = 214
    f = font('HelveticaNeue-Heavy.otf', size)
    bb = f.getbbox('PALMER LUCKEY'); hw = bb[2] - bb[0]
    x_ink = (W - hw) // 2
    cap_top = 150
    pw, ph = hero_png('PALMER', size, os.path.join(IMG, 's8_palmer.png'))
    lw, lh = hero_png('LUCKEY', size, os.path.join(IMG, 's8_luckey.png'))
    x_l = x_ink + int(f.getlength('PALMER '))
    lay = {'palmer': [x_ink - 20, cap_top - 20, pw, ph], 'luckey': [x_l - 20, cap_top - 20, lw, lh]}
    json.dump(lay, open(os.path.join(WORK, 's8_layout.json'), 'w'))
    # the exit's greyscale frame (local frame 40 of the cut-out shot)
    fr = frames('s8_arms_bw', 44)
    k = 43
    base = Image.fromarray(fr[k]).convert('RGB')
    for name, key in (('s8_palmer.png', 'palmer'), ('s8_luckey.png', 'luckey')):
        im = Image.open(os.path.join(IMG, name)).convert('RGBA')
        x, y, w_, h_ = lay[key]
        im = im.resize((w_, h_), Image.LANCZOS)
        tint = Image.new('RGBA', im.size, (200, 200, 200, 255)); tint.putalpha(im.split()[3])
        base.paste(tint, (x, y), tint)
    cut = alpha_frames(os.path.join(CUT, 's8_arms.webm'))[k]
    subj = ImageOps.grayscale(Image.fromarray(cut[..., :3])).convert('RGB')
    base.paste(subj, (0, 0), Image.fromarray(cut[..., 3]))
    base.save(os.path.join(IMG, 's8_grey.jpg'), quality=94)
    print('s8: silhouette, name, greyscale frame')


# ------------------------------------------------------------------ S9 dithered simulator, headset clones, 17
def s9():
    fr = frames('s9_sim')
    seq = os.path.join(WORK, 's9_dith'); os.makedirs(seq, exist_ok=True)
    for i in range(len(fr)):
        src = fr[i - (i % 2)]          # on twos
        g = cv2.cvtColor(src, cv2.COLOR_RGB2GRAY)
        g = cv2.equalizeHist(g)
        Image.fromarray(fs_dither(g, block=4)).save(os.path.join(seq, f'{i:04d}.png'))
    encode(seq, os.path.join(CLIPS, 's9_sim_dither.mp4'))
    # the old VR helmet drawing (The Circuit 7:21): one clone, then tints from 1-bit white to colour
    cap = cv2.VideoCapture(os.path.join(SRC, 'k', 'circuit.mp4'))
    cap.set(cv2.CAP_PROP_POS_MSEC, 441.0 * 1000)
    ok, f = cap.read()
    img = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    crop = img[150:1020, 570:1350]                      # the drawing
    ink = (crop < 120).astype(np.uint8) * 255
    ink = cv2.resize(ink, (260, 290), interpolation=cv2.INTER_AREA)
    tints = [(255, 255, 255), (220, 240, 236), (120, 214, 200), (64, 190, 150), (40, 170, 220), (52, 120, 230),
             (90, 90, 240), (150, 80, 230)]
    for i, col in enumerate(tints):
        im = Image.new('RGBA', (260, 290), col + (0,))
        a = ink if i == 0 else cv2.dilate(ink, np.ones((3, 3), np.uint8))
        if i == 0:   # 1-bit: hard threshold, pixelated
            a = cv2.resize(cv2.resize(a, (65, 72), interpolation=cv2.INTER_AREA), (260, 290),
                           interpolation=cv2.INTER_NEAREST)
            a = (a > 90).astype(np.uint8) * 255
        im.putalpha(Image.fromarray(a))
        im.save(os.path.join(IMG, f's9_clone_{i}.png'))
    pixel_text('17', 150, (255, 255, 255), font_name='HelveticaNeue-Bold.otf').save(os.path.join(IMG, 's9_px_17.png'))
    print('s9: dithered simulator, clones, pixel 17')


# ------------------------------------------------------------------ S10 the Oculus logo
def s10():
    svg = open(os.path.join(SRC, 'user_zips', 'images_logos', 'images_logos', 'logos', 'svg',
                            'Logo_Oculus_horizontal.svg')).read()
    svg = svg.replace('#1C1E20', '#ffffff')
    open(os.path.join(IMG, 'oculus_white.svg'), 'w').write(svg)
    print('s10: Oculus logo')

if __name__ == '__main__':
    todo = sys.argv[1:] or ['s1']
    for t in todo:
        globals()[t]()
