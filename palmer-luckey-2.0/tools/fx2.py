"""Second pass of baked graphics, sized from the reference measurements (see tools/build.py, TYPE).

    python3 -I tools/fx2.py

- pixel (mosaic) first frames of hero words, as full-frame transparent PNGs at their exact layout positions
- the hangar's pixel-block dissolve masks (silhouette + growing block sets)
- the iPhone repair cards for the S6 flip-book, and grey-block first frames of the pixel icons
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B  # noqa: E402

IMG = os.path.join(B.ROOT, 'assets', 'img')
ZIPS = os.path.join(B.ROOT, '..', 'palmer-src', 'user_zips')


def ink_rgba(hexc):
    hexc = hexc.lstrip('#')
    return tuple(int(hexc[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def draw_word(txt, x, base, size, fam, ls, color=B.INK, canvas=(B.W, B.H)):
    """Draw like Chrome: each glyph at its advance plus letter-spacing; x = left of the box, base = baseline."""
    im = Image.new('RGBA', canvas, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = B.pil_font(fam, size)
    cx = x
    for ch in txt:
        d.text((cx, base), ch, font=f, fill=ink_rgba(color), anchor='ls')
        cx += f.getlength(ch) + ls * size
    return im


def mosaic_rgba(im, block, levels=4):
    """Pixelate an RGBA image the way the reference's first frames look: blocks keep their coverage as a few grey
    levels (edge blocks read grey on black), colour stays the ink."""
    w, h = im.size
    small = im.resize((max(1, w // block), max(1, h // block)), Image.BOX)
    a = np.array(small).astype(float)
    cov = a[..., 3] / 255.0
    q = np.round(cov * levels) / levels
    q[cov < 0.12] = 0
    out = np.zeros_like(a)
    out[..., :3] = a[..., :3] / np.maximum(cov[..., None], 1e-3)
    out[..., 3] = q * 255
    out = np.clip(out, 0, 255).astype(np.uint8)
    return Image.fromarray(out).resize((w, h), Image.NEAREST)


def hero_pixels():
    """two pixel stages per hero word, as in the reference's "first" (f99 big blocks, f100 small blocks, f101 sharp)"""
    for name, spec in B.HEROES.items():
        txt, x, base, size, fam, ls, block = spec
        im = draw_word(txt, x, base, size, fam, ls)
        mosaic_rgba(im, block).save(os.path.join(IMG, f'px_{name}_a.png'))
        mosaic_rgba(im, max(4, block * 2 // 5), levels=6).save(os.path.join(IMG, f'px_{name}_b.png'))
        print('pixel hero', name)


def billion_pixels(x, base, size=450, ls=-0.068):
    """the reference's f151: "billion" as big pixel blocks, already stretched about 2x up from its baseline"""
    im = draw_word('billion', x, base, size, 'HN Medium', ls)
    a = np.array(im)
    h = a.shape[0]
    ys = np.clip(base - (base - np.arange(h)) / 2.0, 0, h - 1).astype(int)     # stretch 2x upward about the baseline
    st = Image.fromarray(a[ys])
    mosaic_rgba(st, 44, levels=3).save(os.path.join(IMG, 'px_billion.png'))
    print('pixel billion')


def hangar_dissolve():
    """Masks for the hangar reveal: the silhouette, then blocks of the frame joining it in a fixed order."""
    sil = np.array(Image.open(os.path.join(IMG, 's5_mask_hangar.png')).convert('RGBA'))[..., 3] > 127
    bs = 60
    gw, gh = B.W // bs, B.H // bs
    rng = np.random.default_rng(7)
    order = rng.permutation(gw * gh)
    for k, frac in enumerate((0.22, 0.5, 0.8)):
        m = sil.copy()
        for i in order[:int(len(order) * frac)]:
            gx, gy = i % gw, i // gw
            m[gy * bs:(gy + 1) * bs, gx * bs:(gx + 1) * bs] = True
        rgba = np.zeros(m.shape + (4,), np.uint8)
        rgba[..., :3] = 255
        rgba[..., 3] = m * 255                      # CSS masks read alpha
        Image.fromarray(rgba).save(os.path.join(IMG, f's5_mask_d{k + 1}.png'))
    print('hangar dissolve masks')


def repair_cards(w=600, h=760):
    src = os.path.join(ZIPS, 'images_cars_repair', 'images_cars_repair', '03_iphone_repair_hands')
    names = ['repair_hands_iPhone6s_cracked_screen_vertical.jpg', 'repair_hands_iPhone6s_open_vertical.jpg',
             'repair_hands_closeup_repair_lab_horizontal.jpg', 'repair_hands_iPhone6s_internals_vertical.jpg',
             'repair_hands_phone_repairer_01_horizontal.jpg', 'repair_hands_iPhone6s_battery_vertical.jpg']
    for k, n in enumerate(names):
        im = Image.open(os.path.join(src, n)).convert('RGB')
        sw, sh = im.size
        s = max(w / sw, h / sh)
        im = im.resize((round(sw * s), round(sh * s)), Image.LANCZOS)
        l, t = (im.size[0] - w) // 2, (im.size[1] - h) // 2
        im.crop((l, t, l + w, t + h)).save(os.path.join(IMG, f's6_card_{k}.jpg'), quality=92)
    print('repair cards', len(names))


def grey_blocks(name, block=18):
    """The reference's icons land as grey blocks for a frame first."""
    im = Image.open(os.path.join(IMG, name)).convert('RGBA')
    a = np.array(mosaic_rgba(im, block))
    a[..., :3] = np.where(a[..., 3:4] > 0, 150, 0)
    Image.fromarray(a).save(os.path.join(IMG, name.replace('.png', '_grey.png')))


def sim_dither():
    """the simulator as the reference's 1-bit figure on black: the image's local detail (a high-pass), Floyd-Steinberg
    dithered in 3 px blocks, on twos"""
    import cv2
    import fx
    fr = fx.frames('s9_sim')
    seq = os.path.join(B.ROOT, '..', 'palmer-src', 'work2', 's9_dith2')
    os.makedirs(seq, exist_ok=True)
    for i in range(len(fr)):
        g = cv2.cvtColor(fr[i - (i % 2)], cv2.COLOR_RGB2GRAY).astype(np.float32)
        hp = np.clip((g - cv2.GaussianBlur(g, (0, 0), 18)) * 2.8, 0, 255).astype(np.uint8)
        Image.fromarray(fx.fs_dither(hp, block=3)).save(os.path.join(seq, f'{i:04d}.png'))
    fx.encode(seq, os.path.join(B.ROOT, 'assets', 'clips', 's9_sim_dither2.mp4'))
    print('simulator dither')


if __name__ == '__main__':
    hero_pixels()
    import scenes2
    billion_pixels(*scenes2.BILLION_XB)
    hangar_dissolve()
    repair_cards()
    for n in ('s6_px_bill.png', 's6_px_coin.png'):
        grey_blocks(n)
    sim_dither()
    print('fx2 done')
