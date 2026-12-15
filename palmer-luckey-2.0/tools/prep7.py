"""v13 S2: the pictures for "dressed like he's headed to the beach" (film f110-157).

    python3 -I tools/prep7.py            # writes assets/img/s2_*.png|jpg (always remade: it is quick)

- the photo grid (the user's reference reel DgGB0i9znBM, its opening): nine Palmer photos in Hawaiian shirts, each
  cell cut at its own shape around his face, with its first two frames (washed out to white, then negative)
- the glowing type over it ("dressed", "like"): a soft halo fitted to that reel's "In 2018" (white type on black: 54
  levels 8 px off the ink, 45 at 16, 33 at 30, 25 at 60, 17 at 100, 10 at 140) and the one-frame bloom it lands with
- the beach frame (the user's l01-opening-v1 at 0:05, made bigger): Palmer full length, cut out of Steve
  Jurvetson's photo (CC BY 2.0, the TED outfit), the user's floating beach (its own transparency), a light grain
"""
import os, sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import prep as P  # noqa: E402
from build import pil_font, tw  # noqa: E402

IMG = os.path.join(P.ROOT, 'assets', 'img')
PH = os.path.join(P.SRC, 'raw', 'final_palmer')
V13 = os.path.join(P.SRC, 'work2', 'v13')
USER = os.path.join(P.SRC, 'user_v13')

# ---------------------------------------------------------------- the grid
# the reel's grid at its first frame, scaled to 1920 x 1080: lines at x 462, 1406 and y 286, 807; the outer cells
# run past the frame so that the pull-back (to 0.86 here) never shows the grid's own edge
GX = [-240, 462, 1406, 2160]
GY = [-130, 286, 807, 1210]
GRID_C = (934, 546)                      # the middle cell's centre: the pull-back is about it
# reading order: (photo, his face in it as a share of its width and height, where the face sits in the cell)
CELLS = [
    ('34_luckey_Palmer_Luckey_GDC_2016_closeup.jpg', (0.475, 0.33), (0.67, 0.60), 1.0),
    ('11_luckey_Palmer_Luckey_Web_Summit_2018_seated_closeup.jpg', (0.64, 0.33), (0.50, 0.62), 1.0),
    ('50_luckey_Palmer_Luckey_Web_Summit_2018_national_security_talk.jpg', (0.49, 0.32), (0.34, 0.60), 1.0),
    ('10_luckey_Palmer_Luckey_CES_2026_gesturing.jpg', (0.48, 0.20), (0.67, 0.30), 1.0),
    ('63_luckey_DF2_4755.jpg', (0.70, 0.38), (0.76, 0.32), 1.0),
    ('01_Palmer_Luckey_official_Anduril_leadership_portrait.jpg', (0.50, 0.33), (0.34, 0.34), 1.0),
    ('20_luckey_Palmer_Luckey_DIB_fireside_Philadelphia_Aug2026_seated.jpg', (0.55, 0.30), (0.67, 0.30), 1.0),
    ('01_luckey_Collision_2019_gesturing_on_set.jpg', (0.48, 0.47), (0.50, 0.32), 1.0),
    ('01_luckey_Palmer_Luckey_CES_2026_closeup.jpg', (0.48, 0.36), (0.34, 0.30), 1.0),
]


# v14, the user's note on v13 (Frame.io, f119): "Why are you using the same clips of Palmer Luckey in the same outfit?
# ... Change the ones that I have marked ... Go through the drive again." The five marked cells (top left, top
# middle, middle right, bottom middle, bottom right) repeated the shirts of others; they are moving clips now, each a
# different shirt: cell -> (source in palmer-src/k, start s, his face as a share of the frame, zoom). The crops keep
# the channels' marks (The Circuit's, MOONSHOTS, 60 MINUTES) out of the cell.
VIDEO_CELLS = {
    0: ('circuit.mp4', 95.6, (0.53, 0.39), 1.6),          # white bird-print shirt, in a garden (The Circuit)
    1: ('jakepaul.mp4', 120.5, (0.385, 0.35), 1.2),       # blue and gold tropical print, at Anduril
    5: ('billionaires.mp4', 201.0, (0.40, 0.28), 1.4),    # olive leaf-print shirt, at the Moonshots mic
    7: ('zuck_fired.mp4', 31.0, (0.29, 0.33), 1.3),       # lime shirt, at a bar
    8: ('min60_auto.mp4', 282.0, (0.37, 0.22), 1.8),      # pink 80s print, with 60 Minutes
}
CELL_FRAMES = 12


def cell_clip(i):
    """a moving cell: the source scaled to cover the cell at its zoom, his face at the cell's target, 24 fps; its
    first frame washed out (the cell's white frame) and its second negative, as the photo cells"""
    import subprocess
    src, t0, focus, zoom = VIDEO_CELLS[i]
    _, _, cw, ch = cell_box(i)
    target = CELLS[i][2]
    path = os.path.join(P.K, src)
    W, H = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                    'stream=width,height', '-of', 'csv=p=0', path], capture_output=True, text=True,
                                   check=True).stdout.strip().split(','))
    s = max(cw / W, ch / H) * zoom
    sw, sh = round(W * s / 2) * 2, round(H * s / 2) * 2
    ew, eh = cw + cw % 2, ch + ch % 2                     # even, for yuv420p; the page crops the odd pixel
    ox = int(min(max(focus[0] * sw - target[0] * cw, 0), sw - ew))
    oy = int(min(max(focus[1] * sh - target[1] * ch, 0), sh - eh))
    out = os.path.join(P.CLIPS, f's2_cell_{i}.mp4')
    P.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t0:.3f}', '-i', path, '-vf',
           f'scale={sw}:{sh}:flags=lanczos,crop={ew}:{eh}:{ox}:{oy},fps={P.FPS},format=yuv420p',
           '-frames:v', str(CELL_FRAMES), '-an', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-g', '12',
           '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
           '-movflags', '+faststart', out])
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', out, '-vf',
                          'select=lt(n\\,2),scale=in_color_matrix=bt709:in_range=tv,format=rgb24', '-fps_mode',
                          'passthrough', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    f0, f1 = np.frombuffer(raw, np.uint8).reshape(2, eh, ew, 3).astype(np.float32)[:, :ch, :cw]
    Image.fromarray(np.clip(0.14 * f0 + 0.86 * 244, 0, 255).astype(np.uint8)).save(
        os.path.join(IMG, f's2_cell_{i}_w.jpg'), quality=92)
    Image.fromarray(np.clip(255 - f1, 0, 255).astype(np.uint8)).save(
        os.path.join(IMG, f's2_cell_{i}_n.jpg'), quality=92)
    print('cell', i, 'clip', src, t0, (cw, ch), 'scale', round(s, 3), 'crop at', (ox, oy))


def cell_box(i):
    c, r = i % 3, i // 3
    return GX[c], GY[r], GX[c + 1] - GX[c], GY[r + 1] - GY[r]


def cut(photo, focus, target, zoom, cw, ch):
    im = np.asarray(Image.open(os.path.join(PH, photo)).convert('RGB')).astype(np.float32)
    H, W = im.shape[:2]
    s = max(cw / W, ch / H) * zoom
    sw, sh = W * s, H * s
    ox = min(max(focus[0] * sw - target[0] * cw, 0), sw - cw)
    oy = min(max(focus[1] * sh - target[1] * ch, 0), sh - ch)
    M = np.float32([[s, 0, -ox], [0, s, -oy]])
    return cv2.warpAffine(im, M, (cw, ch), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC,
                          borderMode=cv2.BORDER_REFLECT)


def grid():
    for i, (photo, focus, target, zoom) in enumerate(CELLS):
        if i in VIDEO_CELLS:
            cell_clip(i)
            continue
        x, y, cw, ch = cell_box(i)
        f = cut(photo, focus, target, zoom, cw, ch)
        Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).save(os.path.join(IMG, f's2_cell_{i}.jpg'), quality=92)
        # its first frame: the picture washed out nearly to white (ref n001, n004, n007); its second: negative
        w = 0.14 * f + 0.86 * 244
        Image.fromarray(np.clip(w, 0, 255).astype(np.uint8)).save(os.path.join(IMG, f's2_cell_{i}_w.jpg'), quality=92)
        n = 255 - f
        Image.fromarray(np.clip(n, 0, 255).astype(np.uint8)).save(os.path.join(IMG, f's2_cell_{i}_n.jpg'), quality=92)
        print('cell', i, photo[:40], (cw, ch))


# ---------------------------------------------------------------- the glowing type
GLOW_SZ, GLOW_LS, GLOW_BASE = 136, -0.02, 637       # ref "2018": digits 97 px tall, baseline 637, centre y 588
GLOW_SIG = [5, 12, 26, 55, 100]
GLOW_PAD = 300


def mask_of(txt, x, base, size=GLOW_SZ, ls=GLOW_LS, box=None):
    """the word drawn white on black, as a float mask of the frame region box = (x0, y0, w, h)"""
    x0, y0, w, h = box
    f = pil_font('HN Medium', size)
    im = Image.new('L', (w, h), 0)
    d, xx = ImageDraw.Draw(im), float(x - x0)
    for ch in txt:
        d.text((xx, base - y0), ch, font=f, fill=255, anchor='ls')
        xx += f.getlength(ch) + ls * size
    return np.asarray(im, np.float32) / 255


def fit_halo():
    """gains for GLOW_SIG so the halo round "2018" at 137 px matches the reel's (levels over black, 0-255)"""
    box = (700, 300, 1100, 600)
    m = mask_of('2018', 1090, 637, size=137, ls=0.0, box=box)
    blurs = [cv2.GaussianBlur(m, (0, 0), s) for s in GLOW_SIG]
    row = 637 - 48 - box[1]                             # the digits' middle row
    right = int(np.where(m[row] > 0.5)[0].max())
    want = {8: 54, 16: 45, 30: 33, 60: 25, 100: 17, 140: 10}
    A = np.array([[b[row, right + d] for b in blurs] for d in want])
    y = np.array(list(want.values()), np.float64) / 255
    from scipy.optimize import nnls
    k, _ = nnls(A, y)
    print('halo gains', [round(v, 3) for v in k], 'fit', [round(v * 255) for v in A @ k])
    return k


def glow(name, txt, x, base, gains):
    """assets/img/s2_glow_<name>.png (the halo it rests in) and s2_bloom_<name>.png (its first frame: the word
    swollen and blown out, ref n002 / n004); returns the box both sit in"""
    w = int(tw(txt, GLOW_SZ, 'HN Medium', GLOW_LS)) + 10
    x0, y0 = int(x) - GLOW_PAD, int(base - GLOW_SZ) - GLOW_PAD
    box = (x0, y0, w + 2 * GLOW_PAD, GLOW_SZ + 2 * GLOW_PAD)
    m = mask_of(txt, x, base, box=box)
    halo = sum(k * cv2.GaussianBlur(m, (0, 0), s) for k, s in zip(gains, GLOW_SIG))
    rng = np.random.default_rng(sum(map(ord, name)))

    def save(a, path):
        a = np.clip(a * 255 + rng.random(a.shape, np.float32) - 0.5, 0, 255).astype(np.uint8)
        rgba = np.dstack([np.full(a.shape + (3,), 246, np.uint8), a])
        Image.fromarray(rgba).save(os.path.join(IMG, path), optimize=True)
    save(halo, f's2_glow_{name}.png')
    bloom = np.clip(3.4 * cv2.GaussianBlur(m, (0, 0), 9) + 2.2 * halo, 0, 1)
    save(bloom, f's2_bloom_{name}.png')
    return box


GLOW_WORDS = [('dressed', 641), ('like', 1221)]       # centred where the reel's "In" and "2018" sit


def glows():
    gains = fit_halo()
    out = {}
    for name, cx in GLOW_WORDS:
        x = cx - tw(name, GLOW_SZ, 'HN Medium', GLOW_LS) / 2
        out[name] = (round(x, 1), glow(name, name, x, GLOW_BASE, gains))
    return out


# ---------------------------------------------------------------- the beach frame
PALMER_H = 930                           # his height on the frame (head to sole)


# v14, the user's note on v13 (Frame.io, f139): "I want it's headed to the beach, like the reference that I gave him of
# him walking: how he walks and how he walks towards the beach." Their l01's figure is TED's stage-left wide shot
# (637.33 s on): Palmer in profile facing right, the Hawaiian shirt, shorts and flip-flops, his hands coming down, his
# weight shifting. The same shot, cut out (HyperFrames remove-background) and moving, faces the floating beach.
TED_WALK = (637.40, 40)                  # start (s) and frames at 24 fps
WALK_CROP = (40, 120, 520, 780)          # x, y, w, h: him, clear of the "Coming up" line at the bottom
WALK_HEIGHT = 677                        # his height in the crop, head to sole (measured on the matte)
WALK_SCALE = PALMER_H / WALK_HEIGHT
WALK_BOX = (50, -6, 714, 1072)           # where the scaled crop sits: his head at y 105, soles at 1035, centred as before


def walk():
    """assets/clips/s2_palmer_walk.webm: the TED figure, its matte cleaned (a patch of the stage's blue light behind
    his shorts in the first frames keyed out, specks dropped), scaled to the beach frame's height, VP9 with alpha"""
    import subprocess
    work = os.path.join(P.WORK, 'v14', 'walk')
    os.makedirs(work, exist_ok=True)
    src, cut = os.path.join(work, 'ted_walk_src.mp4'), os.path.join(work, 'ted_walk_cut.mov')
    x, y, w, h = WALK_CROP
    if not os.path.exists(src):
        P.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{TED_WALK[0]:.3f}', '-i', os.path.join(P.K, 'ted.mp4'), '-vf',
               f'crop={w}:{h}:{x}:{y},fps={P.FPS},format=yuv420p', '-frames:v', str(TED_WALK[1]), '-an',
               '-c:v', 'libx264', '-crf', '10', '-preset', 'slow', '-colorspace', 'bt709', '-color_primaries',
               'bt709', '-color_trc', 'bt709', src])
    if not os.path.exists(cut):
        hf = ['node', os.path.join(P.ROOT, '..', '.claude', 'skills', 'hyperframes', 'scripts', 'plugin-cli.mjs')]
        P.run(hf + ['remove-background', src, '-o', cut, '--quality', 'best'])
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', cut, '-pix_fmt', 'rgba', '-f', 'rawvideo', '-'],
                         capture_output=True, check=True).stdout
    frames = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 4)
    bw, bh = WALK_BOX[2], WALK_BOX[3]
    seq = os.path.join(work, 'seq')
    os.makedirs(seq, exist_ok=True)
    # in its first 8 frames the matte takes in the blue-lit audience behind his hip (rows 400-560, left of his back);
    # there, nothing may sit left of his back as the next clean frames (8-12) have it, row by row
    back = {}
    for r in range(400, 560):
        xs = [np.where(fr[r, :, 3] > 128)[0] for fr in frames[8:13]]
        back[r] = min(int(x.min()) for x in xs if len(x)) - 4
    tops, bots = [], []
    for k, fr in enumerate(frames):
        rgb = fr[..., :3].astype(np.int16)
        a = fr[..., 3].copy()
        blue = (rgb[..., 2] > rgb[..., 0] + 35) & (rgb[..., 2] > rgb[..., 1] + 15)
        a[blue] = 0
        if k < 8:
            for r, x0 in back.items():
                a[r, :x0] = 0
        n, lab, st, _ = cv2.connectedComponentsWithStats((a > 128).astype(np.uint8), 8)
        body = cv2.dilate((lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8), np.ones((7, 7), np.uint8))
        a = np.where(body > 0, a, 0).astype(np.uint8)
        ys = np.where((a > 128).any(1))[0]
        tops.append(ys[0]); bots.append(ys[-1])
        im = np.dstack([fr[..., :3], a]).astype(np.float32)
        im = cv2.resize(im, (bw, bh), interpolation=cv2.INTER_LANCZOS4)
        sharp = im[..., :3] + 0.35 * (im[..., :3] - cv2.GaussianBlur(im[..., :3], (0, 0), 1.2))
        out = np.dstack([np.clip(sharp, 0, 255), np.clip(im[..., 3], 0, 255)]).astype(np.uint8)
        cv2.imwrite(os.path.join(seq, f'{k:03d}.png'), cv2.cvtColor(out, cv2.COLOR_RGBA2BGRA))
    print('walk: his head at', min(tops), '-', max(tops), 'soles at', min(bots), '-', max(bots), '(crop px)')
    out = os.path.join(P.CLIPS, 's2_palmer_walk.webm')
    P.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(P.FPS), '-i', os.path.join(seq, '%03d.png'),
           '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '16', '-auto-alt-ref', '0',
           '-row-mt', '1', '-an', out])
    print('walk', out, len(frames), 'frames', (bw, bh))


def beach():
    """the user's floating beach: its own transparency, kept to the one big piece (faint specks dropped)"""
    a = np.asarray(Image.open(os.path.join(USER, 'floating_beach.webp')).convert('RGBA'))
    al = a[..., 3]
    n, lab, st, _ = cv2.connectedComponentsWithStats((al > 8).astype(np.uint8), 8)
    keep = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
    piece = cv2.dilate((lab == keep).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    al = np.where(piece, al, 0).astype(np.uint8)
    ys, xs = np.where(al > 8)
    x0, x1, y0, y1 = xs.min() - 4, xs.max() + 5, ys.min() - 4, ys.max() + 5
    rgba = np.dstack([a[..., :3], al])[y0:y1, x0:x1]
    Image.fromarray(rgba, 'RGBA').save(os.path.join(IMG, 's2_beach_float.png'), optimize=True)
    print('beach', rgba.shape[1], 'x', rgba.shape[0])
    return rgba.shape[1], rgba.shape[0]


def grain(n=3):
    """a light film grain, one picture a frame on the beach (the user: no texture, or a very light grain)"""
    rng = np.random.default_rng(213)
    for k in range(n):
        g = rng.normal(0, 1, (540, 960)).astype(np.float32)
        g = cv2.resize(g, (1920, 1080), interpolation=cv2.INTER_LINEAR)
        v = np.clip(128 + 46 * g, 0, 255).astype(np.uint8)
        Image.fromarray(v, 'L').save(os.path.join(IMG, f's2_grain_{k}.png'), optimize=True)


# ---------------------------------------------------------------- S6: the iPhones. v13 (the user: zoomed in on the
# phone, no hands, only iPhones) went too far; v14's note: "not this much zoomed in ... only that screen is visible: a
# dark black screen with cracks ... The iPhone should be visible". So each card shows the phone itself, its outline and
# body (the cracked one in the hand that holds it: its outline only shows with the hand)
IPH = os.path.join(P.ZIPS, 'images_cars_repair', 'images_cars_repair', '03_iphone_repair_hands')
IP_CROPS = [  # (photo, turn (degrees, + anticlockwise), the crop's centre (share of the picture), its width (share))
    ('repair_hands_iPhone6s_cracked_screen_vertical.jpg', 0.0, (0.470, 0.520), 0.86),    # the whole cracked iPhone
    ('repair_hands_iPhone6s_open_vertical.jpg', -3.0, (0.490, 0.610), 0.84),           # opened: the whole body
    ('repair_hands_iPhone6s_battery_vertical.jpg', -9.8, (0.560, 0.630), 0.82),         # the battery, Apple's mark
    ('repair_hands_iPhone6s_internals_vertical.jpg', 0.0, (0.580, 0.520), 0.80),        # the front panel's parts
    ('repair_hands_iPhone6s_battery_vertical.jpg', -9.8, (0.600, 0.720), 0.64),         # its lower corner, the port
    ('repair_hands_iPhone6s_open_vertical.jpg', -3.0, (0.520, 0.600), 0.68),           # the board in its frame
]


def iphones(w=600, h=760):
    for k, (f, rot, (cx, cy), cw) in enumerate(IP_CROPS):
        im = np.asarray(Image.open(os.path.join(IPH, f)).convert('RGB'))
        H, W = im.shape[:2]
        if rot:
            M = cv2.getRotationMatrix2D((W / 2, H / 2), rot, 1.0)
            im = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        pw = cw * W
        s = w / pw
        x0, y0 = cx * W - pw / 2, cy * H - pw * h / w / 2
        M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
        out = cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
        Image.fromarray(out).save(os.path.join(IMG, f's6_ip_{k}.jpg'), quality=92)
    print('iphones', len(IP_CROPS))


if __name__ == '__main__':
    grid()
    print(glows())
    walk()
    beach()
    grain()
    iphones()
