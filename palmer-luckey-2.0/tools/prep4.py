"""Scene 15's pictures (film f1170-1302): the fireball that covers the strike, the zoom through it, the Anduril
mark and its badge, the ring of words, the sword card and the shot the card's photo becomes.

    python3 -I tools/prep4.py [burst] [ring] [plate] [card]        # all of them when none is named

Everything here is the reference's own device, measured on ref f1222-1325 (the GTA 6 leak reel) and rebuilt with
this story's pictures:
- the next picture arrives through its own shapes (ref f1222-1230): a real fireball plate grows out of the strike
  and covers the frame, pale first, then orange, then showing the fire it leads into
- the zoom through that picture (ref f1231-1233) ends in the mark, giant and glowing (ref f1234), which pulls back
  to a small white mark on navy (ref f1235-1243); a rounded square traces itself in neon round it (ref f1244-1251)
- the ring: words set round the badge with their heads to the centre, each larger than the last, each arriving
  from outside the frame out of focus while the camera pulls back; the frame racks out of focus (ref f1252-1281)
- the card: pulls back to half its size in five frames, hangs, rushes in on its headline, drifts across it and
  dives into its photo, which becomes the shot (ref f1282-1325)

The mark is the Anduril logo's own symbol (assets/img/anduril_symbol.png: the symbol's path from the logo's SVG,
rasterised in Chromium). The sword is the Andúril replica in the user's photo, cut out along its own edges.
"""
import math, os, subprocess, sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import prep as P  # noqa: E402
import prep3 as P3  # noqa: E402

K, ZIPS, CLIPS, IMG = P.K, P.ZIPS, P.CLIPS, P.IMG
FONTS = os.path.join(P.ROOT, 'assets', 'fonts')
W, H = 1920, 1080
NAVY = np.array([24, 30, 38], np.float32)            # the reference's ground in this device (corners 18, 24, 30)
INK = np.array([247, 248, 243], np.float32)
FIREBALL = ZIPS + '/stock_fx_1_explosions/stock_fx_1_explosions/mixkit_38818_fire_explosion_black_bg_720p.mp4'
SPARKS = ZIPS + '/stock_fx_2_sparks/stock_fx_2_sparks/mixkit_30749_sparks_hitting_black_surface_slowmo_720p.mp4'
SWORD = ZIPS + '/images_logos/images_logos/01_lotr_sword/sword_Anduril_United_Cutlery_replica_vertical.jpg'
ORANGE = np.array([255, 150, 44], np.float32)       # the badge's glow, top (ref #CE7730 at half strength)
PINK = np.array([238, 62, 150], np.float32)         # and bottom (ref #BA4489)


def frames(path, n, size=(W, H), start=0.0, step=1):
    """n frames of a clip from `start` s, as float RGB at `size`"""
    vf = [f'scale={size[0]}:{size[1]}:flags=lanczos', 'scale=in_color_matrix=bt709:in_range=tv,format=rgb24']
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{start:.3f}', '-i', path, '-frames:v', str(n * step), '-vf',
                        ','.join(vf), '-f', 'rawvideo', '-'], capture_output=True)
    a = np.frombuffer(r.stdout, np.uint8).reshape(-1, size[1], size[0], 3)
    return [a[i].astype(np.float32) for i in range(0, len(a), step)]


def smooth(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def screen(a, b):
    """two float RGB pictures (0-255), screened"""
    return 255 - (255 - a) * (255 - b) / 255


def vignette():
    return 1 - 0.24 * P3.lens_L(W, H, 0, 0)[..., None]


def zoom_blur(f, strength, n=28, scale=1.0, cx=W / 2, cy=H / 2):
    """a radial zoom blur: the mean of n copies scaled from `scale` to `scale * (1 + strength)` about (cx, cy)"""
    acc = np.zeros_like(f)
    for i in range(n):
        s = scale * (1 + strength * i / (n - 1))
        M = np.float32([[s, 0, (1 - s) * cx], [0, s, (1 - s) * cy]])
        acc += cv2.warpAffine(f, M, (f.shape[1], f.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return acc / n


def grad_map(f, stops):
    """a picture's luminance mapped through colour stops [(luma 0-1, (r, g, b)), ...]"""
    l = (f @ np.float32([0.2126, 0.7152, 0.0722])) / 255
    xs = [s[0] for s in stops]
    return np.dstack([np.interp(l, xs, [s[1][c] for s in stops]) for c in range(3)]).astype(np.float32)


HEAT = [(0.0, (46, 18, 78)), (0.35, (150, 40, 120)), (0.65, (236, 78, 130)), (1.0, (255, 196, 160))]


# ===================================================================== the sword, cut out of the photo
def sword_rgba():
    """The replica's blade and cross-guard, cut along their own edges: the blade's two edges are straight (fitted
    to the photo row by row), its point is read off the plain wall behind it, and the guard is a band drawn round
    the bar. The grip is in a hand, so the cut stops under the guard. Steel only: the colour the room threw on it
    is taken out."""
    im = cv2.imread(SWORD)
    h, w = im.shape[:2]
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(int)
    metal = (hsv[..., 1] < 70) & (hsv[..., 2] > 95)
    tip, base = np.array([847., 142.]), np.array([365., 1090.])
    d = (base - tip) / np.linalg.norm(base - tip)
    aL, bL, aR, bR = -0.5233, 903.2, -0.5081, 939.6          # x = a y + b, fitted on rows 170-1050
    mask = np.zeros((h, w), np.float32)
    for y in range(140, 1094):
        xl, xr = aL * y + bL, aR * y + bR
        if y < 330:
            xc = tip[0] + d[0] * (y - tip[1]) / d[1]
            xs = np.arange(int(xc - 40), int(xc + 40))
            idx = np.nonzero(metal[y, xs])[0]
            if not len(idx):
                continue
            c = np.argmin(np.abs(xs[idx] - xc))
            a = b = idx[c]
            while a - 1 in idx:
                a -= 1
            while b + 1 in idx:
                b += 1
            xl, xr = max(xs[a], xl), min(xs[b], xr)
        mask[y, int(round(xl)):int(round(xr)) + 1] = 1
    # the guard: a bar from one finial to the other, flared at its ends
    g0, g1 = np.array([258., 1054.]), np.array([450., 1170.])
    ax = (g1 - g0) / np.linalg.norm(g1 - g0)
    nr = np.array([-ax[1], ax[0]])
    ln = np.linalg.norm(g1 - g0)
    top, bot = [], []
    for t in np.linspace(-12, ln + 12, 60):
        e = min(t + 12, ln + 12 - t)
        hw = 9 + 9 * smooth(np.float32(26 - e), 0, 26)
        p = g0 + ax * t
        top.append(p - nr * hw)
        bot.append(p + nr * hw)
    gm = np.zeros((h, w), np.uint8)
    cv2.fillPoly(gm, [np.int32(top + bot[::-1])], 1)
    mask = np.maximum(mask, gm.astype(np.float32))
    mask = cv2.GaussianBlur(mask, (0, 0), 0.9)
    rgb = cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32)
    l = rgb @ np.float32([0.2126, 0.7152, 0.0722])
    l = np.clip((l - 150) * 1.45 + 132, 0, 255)                   # the photo's flat daylight, given some depth
    steel = np.dstack([l * 0.97, l * 1.0, l * 1.04])             # cool steel
    # skin showing through the guard band reads as a dull patch: lift it toward the bar's own grey
    skin = ((hsv[..., 0] < 25) & (hsv[..., 1] > 55)) & (gm > 0)
    steel[skin] = steel[skin] * 0.35 + 150 * 0.65
    return np.dstack([np.clip(steel, 0, 255), mask * 255]).astype(np.uint8), (tip, base)


# the shot the card's photo becomes: 1920 x 1080; the card's photo is a wider world round it
BAND = (210, 694.5, 660, 371.25)        # the shot's place on the 1080-wide card (x, y, w, h)
PHOTO_Y = 486                           # the photo starts here on the card (under the header's fade)
CARD_WH = (1080, 1264)
PX = W / BAND[2]                        # plate px per card px
WORLD_OFF = (round(BAND[0] * PX), round((BAND[1] - PHOTO_Y) * PX))     # the shot's corner in the world picture
WORLD_WH = (round(CARD_WH[0] * PX), round((CARD_WH[1] - PHOTO_Y) * PX))
SWORD_DEG = 24.0                        # the sword's lie on the shot, from level, point up to the right
SWORD_LEN = 1500


def plate_parts():
    """the world picture's still parts: the ground and the sword (RGBA at its place in the world)"""
    rgba, (tip, base) = sword_rgba()
    sw, sh = rgba.shape[1], rgba.shape[0]
    # rotate about the sword's middle so the blade lies SWORD_DEG from level, and scale it to SWORD_LEN
    mid = (tip + base) / 2
    ang_now = math.degrees(math.atan2(-(tip[1] - base[1]), tip[0] - base[0]))      # 63 deg above level
    k = SWORD_LEN / np.linalg.norm(tip - base)
    ww, wh = WORLD_WH
    cx, cy = WORLD_OFF[0] + W / 2 + 10, WORLD_OFF[1] + H / 2 + 6
    M = cv2.getRotationMatrix2D((float(mid[0]), float(mid[1])), -(ang_now - SWORD_DEG), k)
    M[0, 2] += cx - mid[0]
    M[1, 2] += cy - mid[1]
    sword = cv2.warpAffine(rgba, M, (ww, wh), flags=cv2.INTER_CUBIC, borderValue=0)
    ys, xs = np.mgrid[0:wh, 0:ww].astype(np.float32)
    r = np.hypot((xs - cx) / (ww * 0.42), (ys - cy) / (wh * 0.42))
    glow = np.clip(1 - r, 0, 1)[..., None] ** 1.6
    ground = np.float32([30, 20, 15]) + glow * np.float32([118, 66, 30])      # the forge's glow round the blade
    return ground, sword


def plate_frames(n=7, start=1.30):
    """the shot: the sword lying across the frame on a dark ground, real sparks flying over it"""
    ground, sword = plate_parts()
    sp = frames(SPARKS, n, start=start)
    a = sword[..., 3:4].astype(np.float32) / 255
    srgb = sword[..., :3].astype(np.float32)
    ox, oy = WORLD_OFF
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    edge = (smooth(xs, 0, 260) * smooth(W - xs, 0, 260) * smooth(ys, 0, 200) * smooth(H - ys, 0, 200))[..., None]
    world0, out = None, []
    for i in range(n):
        f = ground.copy()
        warm = 1 + 0.10 * np.float32([1.0, 0.45, 0.1])                # the sparks' light on the steel
        f = f * (1 - a) + np.clip(srgb * warm, 0, 255) * a
        s = np.clip(sp[i] * 1.25, 0, 255) * edge
        f[oy:oy + H, ox:ox + W] = screen(f[oy:oy + H, ox:ox + W], s)
        if i == 0:
            world0 = f.copy()
        out.append(f[oy:oy + H, ox:ox + W].copy())
    return world0, out


# ===================================================================== the fireball that covers the strike
STRIKE_AT = (868, 228)                  # the strike's own fireball in the shot (s14_strike_lens, frames 20-28)
BURST_T = [0.70, 0.74, 0.80, 0.88, 0.97, 1.08, 1.21, 1.36, 1.54]        # the plate's own seconds, one a film frame
BURST_COVER = [0.05, 0.14, 0.27, 0.41, 0.55, 0.68, 0.80, 0.91, 1.0]     # how much of the frame it covers (ref f1222-1230)
FIRE_T = 1.66                           # from here the plate is fire edge to edge: the picture the burst leads into


def plate_at(t):
    return frames(FIREBALL, 1, start=t)[0]


def fire_tex(n=14, start=FIRE_T):
    return frames(FIREBALL, n, start=start)


def burst(names='s14_burst_{}.png'):
    """nine pictures with alpha (film f1170-1178): a real fireball, set on the strike's own and grown each frame
    so that it covers the share of the frame the reference's shapes cover, the last one edge to edge"""
    f0 = plate_at(0.74)
    ys, xs = np.nonzero(f0.max(2) > 70)
    ox, oy = float(xs.mean()), float(ys.mean())
    out = []
    for k, t in enumerate(BURST_T):
        src = plate_at(t)

        def at(s):
            M = np.float32([[s, 0, STRIKE_AT[0] - s * ox], [0, s, STRIKE_AT[1] - s * oy]])
            g = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
            return g, smooth(g.max(2), 22, 84)
        lo, hi = 0.2, 4.0
        for _ in range(12):                      # the scale that gives this frame its cover
            mid = (lo + hi) / 2
            if float((at(mid)[1] > 0.5).mean()) < BURST_COVER[k]:
                lo = mid
            else:
                hi = mid
        if t > 1.0:                              # the plate's own lower edge has to stay under the frame
            hi = max(hi, (H - STRIKE_AT[1]) / (H - oy) + 0.04)
        g, a = at(hi)
        col = np.clip(g / np.maximum(a, 0.1)[..., None] * 1.12, 0, 255)
        if k == len(BURST_T) - 1:
            a = np.ones_like(a)
            col = np.clip(g * 1.12, 0, 255)
        rgba = np.dstack([col, a * 255]).astype(np.uint8)
        Image.fromarray(rgba).save(os.path.join(IMG, names.format(k)), optimize=True)
        out.append(rgba)
        print('burst', k, 'scale %.2f' % hi, 'cover %.2f' % float((a > 0.5).mean()))
    return out


# ===================================================================== the mark and its badge
def mark_src():
    im = np.asarray(Image.open(os.path.join(IMG, 'anduril_symbol.png')).convert('RGBA'))[..., 3].astype(np.float32) / 255
    return im


def mark_layer(src, size, cx, cy, sigma=0.0):
    """the mark, `size` px wide, centred at (cx, cy) on the frame: a float mask"""
    k = size / src.shape[1]
    if k < 0.5:                                  # shrink by area first, then place
        small = cv2.resize(src, (max(2, round(src.shape[1] * k)), max(2, round(src.shape[0] * k))), interpolation=cv2.INTER_AREA)
        M = np.float32([[1, 0, cx - small.shape[1] / 2], [0, 1, cy - small.shape[0] / 2]])
        m = cv2.warpAffine(small, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
    else:
        M = np.float32([[k, 0, cx - k * src.shape[1] / 2], [0, k, cy - k * src.shape[0] / 2]])
        m = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
    if sigma:
        m = cv2.GaussianBlur(m, (0, 0), sigma)
    return m


def diag_colour():
    """the glow's colour over the frame: orange on the upper left, pink on the lower right"""
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    t = np.clip((xs / W * 0.55 + ys / H * 0.45), 0, 1)[..., None]
    return ORANGE * (1 - t) + PINK * t


# the mark's ten frames (film f1182-1191 = ref f1234-1243): width, centre y, edge blur, colour, glow (sigma, gain)
MARK = [(2700, 520, 12, (255, 236, 236), (60, 1.0)), (1250, 545, 7, (255, 226, 230), (80, 0.9)),
        (540, 566, 4, (228, 132, 160), (42, 0.5)), (160, 582, 3.5, (104, 66, 96), (0, 0)),
        (116, 584, 2.6, (96, 64, 92), (0, 0)), (112, 584, 2.0, (132, 100, 126), (0, 0)),
        (108, 584, 1.2, (184, 168, 182), (0, 0)), (106, 584, 0.8, (222, 216, 222), (0, 0)),
        (104, 584, 0.5, (240, 240, 240), (0, 0)), (104, 584, 0.4, (244, 244, 242), (0, 0))]
MARK_REST = (104, 584)


def zoom_frames(tex):
    """the zoom through the fire (film f1179-1181 = ref f1231-1233): each frame further in and more smeared,
    turning from fire to the badge's pink and violet"""
    base = np.clip(tex[2] * 1.12, 0, 255)
    z0 = zoom_blur(base, 0.30, scale=1.05)
    z0 = z0 * 0.72 + grad_map(z0, HEAT) * 0.28
    z1 = zoom_blur(base, 0.75, scale=1.7)
    z1 = z1 * 0.42 + grad_map(z1, HEAT) * 0.58
    z2 = cv2.GaussianBlur(zoom_blur(base, 1.1, scale=3.0), (0, 0), 26)
    z2 = grad_map(np.clip(z2 * 1.25, 0, 255), HEAT)
    return [z0, z1, z2]


def mark_frames(tex=None):
    """the mark's ten frames. v13 (the user: no fire): with tex None the ground is the device's navy from the
    first frame, and the mark's own glow is the only light"""
    src = mark_src()
    col = diag_colour()
    if tex is None:
        back = np.zeros((H, W, 3), np.float32) + NAVY
    else:
        back = cv2.GaussianBlur(zoom_blur(np.clip(tex[5] * 1.12, 0, 255), 1.3, scale=4.2), (0, 0), 34)
        back = grad_map(np.clip(back * 1.2, 0, 255), HEAT)
    out = []
    for k, (size, cy, sig, rgb, (gs, gg)) in enumerate(MARK):
        m = mark_layer(src, size, 960, cy, sig)
        if k == 0:
            f = back * 0.92
        elif k == 1:
            f = NAVY + (back - NAVY) * 0.16
        else:
            f = np.zeros((H, W, 3), np.float32) + NAVY
        if gg:
            g = cv2.GaussianBlur(mark_layer(src, size, 960, cy, sig * 2), (0, 0), gs)
            g = g / max(float(g.max()), 1e-3)
            f = screen(f, np.clip(col * g[..., None] * gg * 1.25, 0, 255))
            g2 = cv2.GaussianBlur(m, (0, 0), gs * 0.3)
            f = screen(f, np.clip(col * g2[..., None] * gg * 1.1, 0, 255))
        f = f * (1 - m[..., None]) + np.float32(rgb) * m[..., None]
        out.append(f)
    return out


B0, TILE = 384, 768                     # the badge is drawn with its rim 384 px across on a 768 px tile


def rrect_pts(size, rad, n=1440):
    """points round a rounded square centred on 0, from the top centre clockwise, and each one's distance from
    the top centre along the rim as a share of half the rim"""
    h = size / 2
    segs = []
    s, a = h - rad, rad
    per = 8 * s + 2 * math.pi * a
    pts = []
    for i in range(n):
        d = per * i / n
        # top edge right half, corner, right edge, corner, bottom, corner, left, corner, top left half
        parts = [(s, 'tr'), (math.pi * a / 2, 'c1'), (2 * s, 'r'), (math.pi * a / 2, 'c2'), (2 * s, 'b'),
                 (math.pi * a / 2, 'c3'), (2 * s, 'l'), (math.pi * a / 2, 'c4'), (s, 'tl')]
        for ln, kind in parts:
            if d <= ln:
                break
            d -= ln
        t = d / ln if ln else 0
        if kind == 'tr':
            p = (d, -h)
        elif kind == 'c1':
            p = (s + a * math.sin(t * math.pi / 2), -s - a * math.cos(t * math.pi / 2))
        elif kind == 'r':
            p = (h, -s + d)
        elif kind == 'c2':
            p = (s + a * math.cos(t * math.pi / 2), s + a * math.sin(t * math.pi / 2))
        elif kind == 'b':
            p = (s - d, h)
        elif kind == 'c3':
            p = (-s - a * math.sin(t * math.pi / 2), s + a * math.cos(t * math.pi / 2))
        elif kind == 'l':
            p = (-h, s - d)
        elif kind == 'c4':
            p = (-s - a * math.cos(t * math.pi / 2), -s - a * math.sin(t * math.pi / 2))
        else:
            p = (-s + d, -h)
        along = per * i / n
        pts.append((p[0], p[1], min(along, per - along) / (per / 2)))
    return pts


_BADGE = {}


def badge_tile(trace=1.0, wipe=1.0, body=1.0, lit=1.0, mark=1.0):
    """the badge on its tile: (light to screen on, the dark body's alpha). trace: how far the neon line has run
    from the top centre down both sides (0-1); wipe: how much of the mark shows, from its top; lit: the line's
    strength; mark: the mark's strength"""
    ss = 2
    T = TILE * ss
    if 'rim' not in _BADGE:
        _BADGE['pts'] = rrect_pts(B0 * ss, 0.175 * B0 * ss)
        im = Image.new('L', (T, T), 0)
        ImageDraw.Draw(im).rounded_rectangle((T / 2 - B0 * ss / 2, T / 2 - B0 * ss / 2, T / 2 + B0 * ss / 2, T / 2 + B0 * ss / 2),
                                             0.175 * B0 * ss, fill=255)
        _BADGE['body'] = cv2.resize(np.asarray(im, np.float32) / 255, (TILE, TILE), interpolation=cv2.INTER_AREA)
        src = mark_src()
        mw = round(B0 * 0.56)
        mh = round(mw * src.shape[0] / src.shape[1])
        m = cv2.resize(src, (mw, mh), interpolation=cv2.INTER_AREA)
        full = np.zeros((TILE, TILE), np.float32)
        y0, x0 = TILE // 2 - mh // 2 - 4, TILE // 2 - mw // 2
        full[y0:y0 + mh, x0:x0 + mw] = m
        _BADGE['mark'] = (full, y0, mh)
        ys = np.mgrid[0:TILE, 0:TILE][0].astype(np.float32)
        t = np.clip((ys - (TILE / 2 - B0 / 2)) / B0, 0, 1)[..., None]
        _BADGE['col'] = ORANGE * (1 - t) + PINK * t
    pts = _BADGE['pts']
    im = Image.new('L', (T, T), 0)
    d = ImageDraw.Draw(im)
    lw = round(0.019 * B0 * ss)
    run = [(T / 2 + x, T / 2 + y) for x, y, a in pts if a <= trace]
    for x, y in run:
        d.ellipse((x - lw / 2, y - lw / 2, x + lw / 2, y + lw / 2), fill=255)
    rim = cv2.resize(np.asarray(im, np.float32) / 255, (TILE, TILE), interpolation=cv2.INTER_AREA)
    # the line fades out toward its two running ends
    if trace < 1:
        fade = Image.new('L', (T, T), 0)
        fd = ImageDraw.Draw(fade)
        for x, y, a in pts:
            if a <= trace:
                v = int(255 * min(1.0, (trace - a) / 0.22 + 0.12))
                fd.ellipse((T / 2 + x - lw, T / 2 + y - lw, T / 2 + x + lw, T / 2 + y + lw), fill=v)
        rim *= cv2.resize(np.asarray(fade, np.float32) / 255, (TILE, TILE), interpolation=cv2.INTER_AREA)
    col = _BADGE['col']
    g1 = cv2.GaussianBlur(rim, (0, 0), 0.05 * B0)
    g2 = cv2.GaussianBlur(rim, (0, 0), 0.16 * B0)
    light = (np.float32([255, 250, 240]) * rim[..., None] * 1.0 + col * g1[..., None] * 4.6 + col * g2[..., None] * 4.4) * lit
    full, y0, mh = _BADGE['mark']
    if mark > 0 and wipe > 0:
        ys = np.mgrid[0:TILE, 0:TILE][0].astype(np.float32)
        edge = y0 + wipe * (mh + 24) - 12
        vis = smooth(edge - ys, -10, 10)
        m = full * vis
        front = np.clip(1 - np.abs(edge - ys) / 46, 0, 1) * (1 if wipe < 1 else 0)        # warm at the wipe's edge
        mcol = np.float32([246, 244, 240]) * (1 - front[..., None]) + np.float32([255, 170, 70]) * front[..., None]
        halo = cv2.GaussianBlur(m, (0, 0), 0.04 * B0)
        light = light + (mcol * m[..., None] + col * halo[..., None] * 1.1) * mark
    return np.clip(light, 0, 255), _BADGE['body'] * body


def put_badge(f, size, cx, cy, **kw):
    """the badge with its rim `size` px across, centred at (cx, cy), on a float frame"""
    light, body = badge_tile(**kw)
    k = size / B0
    n = max(8, round(TILE * k))
    interp = cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR
    light = cv2.resize(light, (n, n), interpolation=interp)
    body = cv2.resize(body, (n, n), interpolation=interp)
    x0, y0 = round(cx - n / 2), round(cy - n / 2)
    xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + n, W), min(y0 + n, H)
    if xa >= xb or ya >= yb:
        return f
    sl = (slice(ya, yb), slice(xa, xb))
    ts = (slice(ya - y0, yb - y0), slice(xa - x0, xb - x0))
    b = body[ts][..., None]
    f[sl] = f[sl] * (1 - b) + np.float32([15, 19, 26]) * b
    f[sl] = screen(f[sl], light[ts])
    return f


# the badge's eight frames (film f1192-1199 = ref f1244-1251): rim width, centre, trace, line strength, body,
# the small mark's strength, the badge mark's wipe
FORM = [(300, (961, 552), 0.16, 0.22, 0.55, 1.00, 0.0), (300, (961, 551), 0.26, 0.40, 0.90, 1.00, 0.0),
        (300, (961, 550), 0.44, 1.00, 1.00, 0.85, 0.0), (272, (960, 548), 0.52, 1.00, 1.00, 0.55, 0.0),
        (218, (960, 545), 0.62, 1.00, 1.00, 0.25, 0.0), (204, (959, 542), 0.74, 1.00, 1.00, 0.08, 0.36),
        (198, (959, 540), 0.90, 1.00, 1.00, 0.00, 0.72), (196, (958, 538), 1.00, 1.00, 1.00, 0.00, 1.0)]
BADGE_REST = (196, (958, 538))


def form_frames():
    src = mark_src()
    out = []
    for size, (cx, cy), trace, lit, body, old, wipe in FORM:
        f = np.zeros((H, W, 3), np.float32) + NAVY
        f = put_badge(f, size, cx, cy, trace=trace, wipe=wipe, body=body, lit=lit, mark=1.0 if wipe else 0.0)
        if old:
            m = mark_layer(src, MARK_REST[0], 960, MARK_REST[1], 0.4)[..., None] * old
            f = f * (1 - m) + np.float32([244, 244, 242]) * m
        out.append(f)
    return out


# ===================================================================== the ring of words
HN = os.path.join(FONTS, 'HelveticaNeue-Medium.otf')
RS = 2.4                                # words are drawn this many times their resting size, then shrunk to fit


def word_mask(txt, size, upto=None, tail=0, tail_sigma=0.0, ls=-0.07):
    """a word (or its first `upto` letters, the last `tail` of them out of focus) at font `size`, on a canvas the
    whole word fits; and the point of the canvas that is the word's middle"""
    f = ImageFont.truetype(HN, int(size))
    adv = [f.getlength(ch) + ls * size for ch in txt]
    pad, base = int(size * 0.35), int(size * 1.05)
    w, h = int(sum(adv) + 2 * pad), int(size * 1.5)

    def draw(a, b):
        im = Image.new('L', (w, h), 0)
        d = ImageDraw.Draw(im)
        x = float(pad)
        for i, ch in enumerate(txt):
            if a <= i < b:
                d.text((x, base), ch, font=f, fill=255, anchor='ls')
            x += adv[i]
        return np.asarray(im, np.float32) / 255
    n = len(txt) if upto is None else upto
    m = draw(0, max(n - tail, 0))
    if tail and n:
        m = np.maximum(m, cv2.GaussianBlur(draw(max(n - tail, 0), n), (0, 0), tail_sigma))
    return m, (pad + (sum(adv) - ls * size) / 2, base - 0.36 * size)


def place(m, anchor, k, rot, px, py, sigma=0.0):
    """a word's mask scaled by k, turned rot degrees clockwise about its middle and set with that middle at
    (px, py) on the frame"""
    if k < 0.98:
        m = cv2.resize(m, (max(2, round(m.shape[1] * k)), max(2, round(m.shape[0] * k))), interpolation=cv2.INTER_AREA)
        ax, ay = anchor[0] * k, anchor[1] * k
        s = 1.0
    else:
        ax, ay, s = anchor[0], anchor[1], k
    c, sn = math.cos(math.radians(rot)) * s, math.sin(math.radians(rot)) * s
    M = np.float32([[c, -sn, px - (c * ax - sn * ay)], [sn, c, py - (sn * ax + c * ay)]])
    out = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
    if sigma > 0.2:
        out = cv2.GaussianBlur(out, (0, 0), sigma)
    return out


# where each word rests when the ring has pulled back (px from the frame's centre, as measured on the reference's
# "wanted / PC / players / to / wait", ref f1270-1276): its head points at the centre
RING = {
    # v13 (the user: "Anduril" written normally, not sideways): level, centred under the badge, outside the turn
    'anduril': dict(lines=['Anduril'], pos=(-2, 108), size=72, rot=0, level=True),
    'after': dict(lines=['after'], pos=(-285, 79), size=120, rot=66),
    'sword': dict(lines=['the sword'], pos=(-67, -358), size=130, rot=165),
    'from': dict(lines=['from'], pos=(470, -300), size=165, rot=-112),
    # the front one: two lines set right, so its lower line sits at the high end and clears the frame's foot
    'lotr': dict(lines=['Lord of the', 'Rings'], pos=(330, 320), size=165, rot=-35, align=1),
}
# film frame -> (letters shown on each line, how many of the last are out of focus)
TYPED = {
    'anduril': {1203: [(3, 1)], 1204: [(5, 2)], 1205: [(7, 2)], 1206: [(7, 0)]},       # as it is said (f1201-1211)
    'after': {1217: [(5, 0)]},
    'sword': {1222: [(3, 0)], 1226: [(7, 3)], 1227: [(9, 2)], 1228: [(9, 0)]},
    'from': {1234: [(4, 0)]},
    'lotr': {1238: [(4, 0), (0, 0)], 1242: [(7, 2), (0, 0)], 1243: [(7, 0), (0, 0)], 1244: [(11, 3), (0, 0)],
             1245: [(11, 0), (0, 0)], 1247: [(11, 0), (3, 1)], 1248: [(11, 0), (5, 2)], 1249: [(11, 0), (5, 0)]},
}
ENTER = {'anduril': 1203, 'after': 1217, 'sword': 1222, 'from': 1234, 'lotr': 1238}
E_SCALE_1 = [1.26, 1.15, 1.07, 1.02, 1.0]         # the first word rises toward the badge while it is typed (ref f1250-1254)
E_SCALE = [1.45, 1.22, 1.10, 1.04, 1.0]           # a word arrives from outside the frame, toward its place
E_BLUR = [10, 6, 3, 1.5, 0]
E_SCALE_F = [1.6, 1.36, 1.2, 1.1, 1.04, 1.0]      # the front one from nearer
E_BLUR_F = [16, 12, 8, 5, 2.5, 1.0, 0]
# The ring's scale, one value a frame (1 = pulled back). The reference's ring holds, pulls back in 16 frames while
# its words arrive (ref f1252-1267, the badge's width there: 235, 230, 225, 218, 212, 202, 192, 181, 169, 157, 143,
# 129, 124, 120, 115, 113 px against 110 at rest), holds again, and pulls back once more as it racks out of focus
# (ref f1277-1281). Ours holds on the badge and its name until the next word is due, then makes the same move.
PULL0 = 1217                                       # v13: once the badge has formed (f1209-1216)
PULL = [2.136, 2.09, 2.045, 1.98, 1.93, 1.836, 1.745, 1.645, 1.536, 1.427, 1.30, 1.173, 1.127, 1.09, 1.045, 1.027,
        1.01]
RACK_PULL = {1249: 0.93, 1250: 0.85, 1251: 0.77, 1252: 0.70, 1253: 0.65}
RING_TURN = 5.0                                    # the ring turns back this many degrees as it pulls back


def ring_scale(f):
    if f in RACK_PULL:
        return RACK_PULL[f]
    i = f - PULL0
    return PULL[0] if i < 0 else PULL[i] if i < len(PULL) else 1.0


def ring_turn(f):
    return RING_TURN * (ring_scale(min(f, 1248)) - 1) / (PULL[0] - 1)


RACK0 = 1246                                       # the rack out of focus starts here (8 frames)
RACK = {'inner': ([1.5, 3, 5, 7, 9, 11, 13, 14], [1, .95, .85, .7, .55, .42, .3, .2]),
        'mid': ([0.8, 1.6, 2.6, 3.8, 5.2, 6.8, 8.5, 10], [1, 1, 1, .97, .94, .9, .87, .85]),
        'front': ([0, 0, 0.5, 1.0, 1.8, 2.6, 3.4, 4.0], [1] * 8)}
DEPTH = {'anduril': 'inner', 'after': 'inner', 'sword': 'mid', 'from': 'mid', 'lotr': 'front'}
BADGE_FADE = {1244: .85, 1245: .65, 1246: .45, 1247: .3, 1248: .15}
B_REST = 92                                         # the badge's rim when the ring has pulled back


def _interp(keys, f):
    from scipy.interpolate import PchipInterpolator
    return float(PchipInterpolator([k[0] for k in keys], [k[1] for k in keys])(f))


def ring_frames(f0=1217, f1=1254, bases=None):
    """the ring's frames f0..f1-1; a frame in `bases` (film frame -> picture) is drawn over that picture instead
    of the badge (the mark and the badge forming, under the typed name)"""
    out = []
    cache = {}
    bases = bases or {}
    L = P3.lens_L(W, H, 0, 0)[..., None]
    for f in range(f0, f1):
        sg, rr = ring_scale(f), ring_turn(f)
        fr = np.zeros((H, W, 3), np.float32) + NAVY
        ba = 1.0 if f < 1244 else BADGE_FADE.get(f, 0.0)
        if f in bases:
            fr, ba = bases[f].astype(np.float32).copy(), 0.0
        if ba:
            g = np.zeros((H, W, 3), np.float32) + NAVY
            g = put_badge(g, B_REST * sg, 958, 538)
            fr = fr * (1 - ba) + g * ba
        ink = np.zeros((H, W, 3), np.float32)
        cr, sr = math.cos(math.radians(rr)), math.sin(math.radians(rr))
        for key, w in RING.items():
            sched = TYPED[key]
            keys = [k for k in sched if k <= f]
            if not keys:
                continue
            shown = sched[max(keys)]
            e, blur, alpha = 1.0, 0.0, 1.0
            if key in ENTER:
                i = f - ENTER[key]
                es, eb = ((E_SCALE_F, E_BLUR_F) if key == 'lotr' else (E_SCALE_1, [0] * 5) if key == 'anduril'
                          else (E_SCALE, E_BLUR))
                e = es[i] if i < len(es) else 1.0
                blur = eb[i] if i < len(eb) else 0.0
            if f >= RACK0:
                rb, ra = RACK[DEPTH[key]]
                blur, alpha = max(blur, rb[f - RACK0]), ra[f - RACK0]
            k = sg * e
            px, py = w['pos'][0] * k, w['pos'][1] * k
            if w.get('level'):
                px, py, rot = 960 + px, 540 + py, 0.0
            else:
                px, py = 960 + cr * px - sr * py, 540 + sr * px + cr * py
                rot = w['rot'] + rr
            size = w['size']
            lay = np.zeros((H, W), np.float32)
            nl = len(w['lines'])
            for li, (txt, (upto, tail)) in enumerate(zip(w['lines'], shown)):
                if not upto:
                    continue
                ck = (key, li, upto, tail)
                if ck not in cache:
                    cache[ck] = word_mask(txt, size * RS, upto, tail, tail_sigma=0.05 * size * RS)
                m, anchor = cache[ck]
                # lines of a block: set left, 0.93 of the size apart, about the block's middle
                if nl > 1:
                    wid = [word_mask(t, size * RS)[1][0] * 2 for t in w['lines']] if ('w', key) not in cache else cache[('w', key)]
                    cache[('w', key)] = wid
                    dx = (max(wid) - wid[li]) * (1 if w.get('align') else -1) / 2 / RS * k
                    dy = (li - (nl - 1) / 2) * 0.93 * size * k
                    ox = math.cos(math.radians(rot)) * dx - math.sin(math.radians(rot)) * dy
                    oy = math.sin(math.radians(rot)) * dx + math.cos(math.radians(rot)) * dy
                else:
                    ox = oy = 0.0
                lay = np.maximum(lay, place(m, anchor, k / RS, rot, px + ox, py + oy))
            if blur > 0.2:
                lay = cv2.GaussianBlur(lay, (0, 0), blur)
            lay *= alpha
            # the lens's colour fringe grows with the word: red up-left, blue down-right
            sh = int(round(min(max(size * k / 110, 1), 5)))
            ink[..., 0] = np.maximum(ink[..., 0], np.roll(lay, (-sh, -sh), (0, 1)))
            ink[..., 1] = np.maximum(ink[..., 1], lay)
            ink[..., 2] = np.maximum(ink[..., 2], np.roll(lay, (sh, sh), (0, 1)))
        fr = fr * (1 - ink) + INK * ink
        out.append(P3.lens_apply(fr, L))
        if f % 6 == 0:
            print('ring', f, 'scale %.2f' % sg, flush=True)
    return out


MARK0 = 1199                            # v13: the mark comes on "Anduril" (said f1201-1211), 2 frames early


def ring_clip(name='s15_ring'):
    """film f1199-1253: the mark, the badge and the ring (v13: no zoom through fire; the user: "don't do this
    fire effect"), the name typed level under the mark as it is said"""
    pre = mark_frames() + form_frames()
    fr = ring_frames(MARK0, 1254, bases={MARK0 + i: p for i, p in enumerate(pre)})
    P3.write_rgb([np.clip(f, 0, 255).astype(np.uint8) for f in fr], os.path.join(CLIPS, name + '.mp4'))
    print('ring clip', name, len(fr), 'frames')
    return fr


# ===================================================================== the sword card
CARD_SS = 2
KICKER, HEAD, BYLINE = 'ANDÚRIL', ['THE SWORD THAT', 'WAS BROKEN AND', 'FORGED AGAIN'], 'THE LORD OF THE RINGS   |   J.R.R. TOLKIEN'
HEAD_BASE, HEAD_SIZE = (206, 306, 406), 108
HEAD_MID = (540, 306)                   # the headline's middle on the card
BAND_MID = (BAND[0] + BAND[2] / 2, BAND[1] + BAND[3] / 2)


def _spaced(d, x, y, txt, font, fill, track, anchor_mid=True):
    adv = [font.getlength(ch) + track for ch in txt]
    w = sum(adv) - track
    x0 = x - w / 2 if anchor_mid else x
    for ch, a in zip(txt, adv):
        d.text((x0, y), ch, font=font, fill=fill, anchor='ls')
        x0 += a
    return w


def card_header():
    """the card's paper top with its type, at CARD_SS times size: RGB and the alpha that fades it into the photo
    (the reference's news card: a small spaced kicker, a bold condensed headline, a spaced byline)"""
    k = CARD_SS
    cw, ch = CARD_WH[0] * k, CARD_WH[1] * k
    im = Image.new('RGB', (cw, ch), (252, 252, 250))
    d = ImageDraw.Draw(im)
    ink = (12, 12, 14)
    fk = ImageFont.truetype(os.path.join(FONTS, 'HelveticaNeue-Bold.otf'), 19 * k)
    _spaced(d, 540 * k, 96 * k, KICKER, fk, (20, 20, 22), 0.62 * 19 * k)
    fh = ImageFont.truetype(os.path.join(FONTS, 'BarlowCondensed-Bold.ttf'), HEAD_SIZE * k)
    for line, by in zip(HEAD, HEAD_BASE):
        _spaced(d, 540 * k, by * k, line, fh, ink, 0.012 * HEAD_SIZE * k)
    fb = ImageFont.truetype(os.path.join(FONTS, 'HelveticaNeue-Bold.otf'), int(15.5 * k))
    _spaced(d, 540 * k, 458 * k, BYLINE, fb, (24, 24, 26), 0.34 * 15.5 * k)
    ys = np.mgrid[0:ch, 0:cw][0].astype(np.float32) / k
    a = 1 - smooth(ys, PHOTO_Y, PHOTO_Y + 52)
    return np.asarray(im, np.float32), a


def card_H(anchor, at, s, rz, rx, ry, F=2600.0):
    """the card's place on the frame: its point `anchor` sits at `at`, scaled s, turned rz (clockwise), tipped rx
    (top away) and ry (right away), seen through a lens of focal length F px"""
    a, b, c = math.radians(rz), math.radians(rx), math.radians(ry)
    Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
    Ry = np.array([[math.cos(c), 0, math.sin(c)], [0, 1, 0], [-math.sin(c), 0, math.cos(c)]])
    R = Rz @ Rx @ Ry
    src, dst = [], []
    for x, y in ((0, 0), (CARD_WH[0], 0), (CARD_WH[0], CARD_WH[1]), (0, CARD_WH[1])):
        p = R @ np.array([(x - anchor[0]) * s, (y - anchor[1]) * s, 0.0])
        z = F / (F + p[2])
        src.append((x, y))
        dst.append((at[0] + p[0] * z, at[1] + p[1] * z))
    return cv2.getPerspectiveTransform(np.float32(src), np.float32(dst))


# film frame: (card width on the frame, the card's middle, turn) -- measured on ref f1282-1299 (ours = ref - 28)
CARD_A = {1254: (1330, (950, 358), 1.5), 1255: (977, (948, 474), -0.5), 1256: (794, (953, 503), -2.5),
          1257: (716, (950, 506), -3.7), 1258: (673, (949, 510), -5.5), 1259: (637, (946, 518), -8.7),
          1260: (631, (946, 521), -9.2), 1261: (631, (948, 525), -9.0), 1262: (636, (953, 531), -8.1),
          1263: (645, (958, 538), -6.7), 1264: (659, (965, 546), -5.0), 1265: (679, (973, 557), -3.5),
          1266: (705, (981, 572), -2.2), 1267: (737, (993, 591), -1.2), 1268: (779, (1005, 620), -0.1),
          1269: (836, (1023, 646), 0.7), 1270: (896, (1048, 675), 1.4), 1271: (980, (1085, 717), 2.0)}
# film frame: (where the headline's middle sits, scale, turn) -- ref f1300-1320: the rush in, then the drift
CARD_B = {1272: ((1322, 614), 1.62, 3.0), 1273: ((1272, 623), 1.685, 3.0), 1274: ((1250, 633), 1.731, 3.0),
          1275: ((1239, 643), 1.759, 2.8), 1276: ((1215, 654), 1.787, 2.5), 1277: ((1163, 665), 1.806, 2.2),
          1278: ((1054, 678), 1.819, 1.5), 1279: ((874, 693), 1.824, 0.5), 1280: ((743, 699), 1.826, -1.0),
          1281: ((671, 690), 1.83, -2.5), 1282: ((622, 680), 1.83, -3.8), 1283: ((590, 672), 1.83, -4.6),
          1284: ((554, 664), 1.83, -5.2), 1285: ((545, 660), 1.83, -5.5), 1286: ((541, 656), 1.83, -5.6),
          1287: ((539, 652), 1.83, -5.6), 1288: ((540, 648), 1.83, -5.5), 1289: ((545, 642), 1.83, -5.2),
          1290: ((551, 636), 1.83, -4.8), 1291: ((559, 628), 1.83, -4.4), 1292: ((565, 620), 1.83, -4.0)}
DIVE = {1293: 0.07, 1294: 0.22, 1295: 0.48, 1296: 0.78}          # the dive into the photo (ref f1321-1324)


def card_pose(f):
    """(anchor on the card, its place on the frame, scale, rz, rx, ry) at film frame f"""
    if f in CARD_A:
        wd, mid, rz = CARD_A[f]
        u = min(max((f - 1268) / 4, 0), 1)
        return (540, 632), mid, wd / CARD_WH[0], rz, 14 - 4 * u, -4 - 4 * u
    if f in CARD_B:
        at, s, rz = CARD_B[f]
        u = (f - 1272) / 20
        return HEAD_MID, at, s, rz, 10 - 3 * u, -8 + 13 * u
    t = DIVE[f]
    at0, s0, rz0 = CARD_B[1292]
    d = (BAND_MID[1] - HEAD_MID[1]) * s0
    r = math.radians(rz0)
    start = (at0[0] - math.sin(r) * d, at0[1] + math.cos(r) * d)
    at = (start[0] + (W / 2 - start[0]) * t, start[1] + (H / 2 - start[1]) * t)
    return BAND_MID, at, s0 * (PX / s0) ** t, rz0 * (1 - t), 7 * (1 - t), 5 * (1 - t)


def card_frames():
    world, plate = plate_frames(7)
    hdr, ha = card_header()
    k = CARD_SS
    hdr_rgba = np.dstack([hdr, ha * 255]).astype(np.float32)
    L = P3.lens_L(W, H, 0, 0)[..., None]
    S2 = np.diag([1 / k, 1 / k, 1.0])                                   # header px -> card px
    A = np.array([[1 / PX, 0, 0], [0, 1 / PX, PHOTO_Y], [0, 0, 1.0]])    # world px -> card px
    ys, xs = np.mgrid[0:CARD_WH[1], 0:CARD_WH[0]].astype(np.float32)
    out = []
    for f in range(1254, 1297):
        anchor, at, s, rz, rx, ry = card_pose(f)
        Hc = card_H(anchor, at, s, rz, rx, ry)
        photo = cv2.warpPerspective(world, Hc @ A, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
        pm = cv2.warpPerspective(np.ones(world.shape[:2], np.float32), Hc @ A, (W, H), flags=cv2.INTER_LINEAR)
        hd = cv2.warpPerspective(hdr_rgba, Hc @ S2, (W, H), flags=cv2.INTER_AREA if s * k < 1 else cv2.INTER_LINEAR,
                                 borderValue=0)
        cm = cv2.warpPerspective(np.ones((CARD_WH[1], CARD_WH[0]), np.float32), Hc, (W, H), flags=cv2.INTER_LINEAR)
        ha_ = hd[..., 3:4] / 255
        card = photo * (1 - ha_) + hd[..., :3] * ha_
        # focus falls off away from the point the camera holds
        foc = np.clip(np.hypot(xs - anchor[0], ys - anchor[1]) / 760, 0, 1) ** 1.6
        fm = cv2.warpPerspective(foc, Hc, (W, H), flags=cv2.INTER_LINEAR, borderValue=1)[..., None]
        sig = 2.2 + 5.5 * min(s, 2.0) ** 0.5
        cmb = cv2.GaussianBlur(cm, (0, 0), sig)
        soft = cv2.GaussianBlur(card * cm[..., None], (0, 0), sig)
        fr = np.zeros((H, W, 3), np.float32) + NAVY
        sharp = fr * (1 - cm[..., None]) + card * cm[..., None]
        blur = fr * (1 - cmb[..., None]) + soft
        fr = sharp * (1 - fm) + blur * fm
        # the lens's colour fringe on the card's edges and type
        fr[..., 0] = np.roll(fr[..., 0], (-2, -2), (0, 1))
        fr[..., 2] = np.roll(fr[..., 2], (2, 2), (0, 1))
        out.append(P3.lens_apply(fr, L))
        if f % 6 == 0:
            print('card', f, 'scale %.2f' % s, flush=True)
    for p_ in plate[:6]:
        out.append(P3.lens_apply(p_, L))
    return out


def card_clip(name='s15_card'):
    """film f1254-1302: the card (43 frames) and the shot its photo becomes (6)"""
    fr = card_frames()
    P3.write_rgb([np.clip(f, 0, 255).astype(np.uint8) for f in fr], os.path.join(CLIPS, name + '.mp4'))
    print('card clip', name, len(fr), 'frames')
    return fr


if __name__ == '__main__':
    what = [a for a in sys.argv[1:] if not a.startswith('-')]
    if not what or 'burst' in what:
        burst()
    if not what or 'ring' in what:
        ring_clip()
    if not what or 'card' in what:
        card_clip()
