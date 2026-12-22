"""The reference's film look (reel DhLdPr3x-yJ, 1920x1080, 30 fps), measured off its own frames.

Motion        everything steps at 16 pictures a second inside the 30 fps film: frame n shows step floor(n / 1.875)
Lens          sharp to 70 % of the frame's radius, fully soft (gaussian, sigma 12 px) at 100 %:
              m = smoothstep(0.70, 1.00, r), r = hypot(dx / 960, dy / 540)
Colour fringe red 8 px up-left, blue 7.5 px down-right, in from 55 % of the radius (0.03 at .6, .16 at .7, .35 at .8)
Dot screen    cos(2 pi x / 8.52) cos(2 pi y / 8.52), 12.6 levels at mid grey, none in black or white
"""
import os, subprocess
import numpy as np, cv2

W, H, FPS, STEP = 1920, 1080, 30, 16
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(HERE, '..', '..', 'kanye-src'))
KEYS = dict(l.rstrip('\n').split('\t') for l in open(os.path.join(SRC, 'meta', 'keys.tsv')))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
R = np.hypot((xx - 960) / 960, (yy - 540) / 540)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


M_SOFT = smooth(0.70, 1.00, R)[..., None].astype(np.float32)
M_FRINGE = (0.42 * smooth(0.55, 0.85, R))[..., None].astype(np.float32)
DOTS = (np.cos(2 * np.pi * xx / 8.52) * np.cos(2 * np.pi * yy / 8.52)).astype(np.float32)[..., None]
VIG = (1 - 0.42 * smooth(0.55, 1.35, R))[..., None].astype(np.float32)


def step(n):                         # the picture (16 a second) that film frame n shows
    return int(np.floor(n / 1.875 + 1e-9))


def frame_of(k):                     # the first film frame of step k
    return int(np.ceil(1.875 * k - 1e-9))


def shift(ch, dx, dy):
    return cv2.warpAffine(ch, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def split(im):                       # RGB in
    o = im.copy(); o[..., 0] = shift(im[..., 0], -8, -8); o[..., 2] = shift(im[..., 2], 7.5, 7.5); return o


def dots(im, k=1.0):                 # im 0..255 float RGB
    a = im.mean(2, keepdims=True) / 255.0; w = np.clip(1 - np.abs(2 * a - 1), 0, 1) ** 1.1
    return im + 12.6 * k * w * DOTS


def lens(im, soft=12.0, k=1.0):
    s = split(im); a = im * (1 - M_FRINGE * k) + s * (M_FRINGE * k)
    b = cv2.GaussianBlur(s, (0, 0), soft)
    return a * (1 - M_SOFT * k) + b * (M_SOFT * k)


_G = {}


def grain(k, amt=5.0):               # one grain picture per step, seeded
    if k not in _G:
        if len(_G) > 6: _G.clear()
        g = np.random.default_rng(1000 + k).normal(0, 1, (H // 2, W // 2)).astype(np.float32)
        g = cv2.GaussianBlur(cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR), (0, 0), 0.8); _G[k] = (g / g.std())[..., None]
    return _G[k] * amt


def curve(im, pts):                  # monotone tone curve through (in, out) points, per channel the same
    x, y = zip(*pts); lut = np.interp(np.arange(256), x, y).astype(np.float32)
    lut = cv2.GaussianBlur(lut[None], (0, 0), 6, borderType=cv2.BORDER_REPLICATE)[0]
    return lut[np.clip(im, 0, 255).astype(np.uint8)] + (im - np.floor(im)) * 0


def grade(im, exp=1.0, sat=0.86, warm=0.0, green=0.0, lift=8.0, contrast=1.0, teal=0.0, gamma=1.0, hi=None):
    """a printed-film grade: exposure, saturation, warm / green casts in the mids, teal shadows, lifted black"""
    x = np.clip(im * exp, 0, 400) / 255.0
    x = np.where(x > 0.75, 0.75 + (1 - np.exp(-(x - 0.75) / 0.25)) * 0.25, x)          # highlight shoulder
    if hi: x = np.where(x > hi[0], hi[0] + (x - hi[0]) * hi[1], x)                       # highlights pulled down (white type goes over them)
    x = np.power(np.clip(x, 0, 1), gamma)
    if contrast != 1: x = np.clip((x - 0.42) * contrast + 0.42, 0, 1)
    l = x.mean(2, keepdims=True); x = l + (x - l) * sat
    mid = 4 * l * (1 - l)
    x = x + mid * np.float32([0.075, 0.025, -0.085]) * warm + mid * np.float32([-0.03, 0.05, -0.03]) * green
    x = x + (1 - l) ** 3 * np.float32([-0.03, 0.012, 0.018]) * teal
    return np.clip(x, 0, 1) * (255 - lift) + lift * np.float32([0.9, 1.0, 0.95])


def bw(im, exp=1.0, contrast=1.1, tint=(1.0, 1.0, 0.985), lift=8.0):
    l = np.clip((im @ np.float32([0.32, 0.56, 0.12])) * exp, 0, 330) / 255.0
    l = np.where(l > 0.78, 0.78 + (1 - np.exp(-(l - 0.78) / 0.22)) * 0.22, l); l = np.clip((l - 0.42) * contrast + 0.42, 0, 1)
    return (l[..., None] * np.float32(tint)) * (255 - lift) + lift


def well(im, amt=0.35, cx=960, cy=556, rx=760, ry=250):
    """a soft dip in the light behind the type"""
    return im * (1 - amt * np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2) * 1.2))[..., None]


def neg(im):
    return 255 - im


def over(im, amt):                   # overexposed (the reference's first picture after a cut): 1 = blown out
    x = im / 255.0; y = 1 - (1 - np.clip(x, 0, 1)) ** (1 + 2.6 * amt); return (x * (1 - amt) + y * amt) * 255 * (1 + 0.18 * amt)


PAPER = None


def paper():                         # the white vignetted card of the reference (255 in the middle, ~196 in the corners)
    global PAPER
    if PAPER is None:
        PAPER = (255 - 62 * smooth(0.15, 1.42, R) ** 1.0)[..., None] * np.float32([1.0, 1.0, 0.995])
    return PAPER.copy()


# ---- sources
def dur_info(key):
    p = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'csv=p=0',
                        os.path.join(SRC, 'raw', KEYS[key])], capture_output=True, text=True).stdout.strip().split(',')
    a, b = p[2].split('/'); return int(p[0]), int(p[1]), float(a) / float(b)


def grab(key, t0, t1, width=None):
    """every source frame between t0 and t1: (times, frames RGB uint8)"""
    w, h, fps = dur_info(key); f = os.path.join(SRC, 'raw', KEYS[key])
    if width: h = int(round(h * width / w / 2)) * 2; w = width
    n = int(np.ceil((t1 - t0) * fps)) + 2
    p = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-ss', f'{max(0, t0):.4f}', '-i', f, '-an', '-frames:v', str(n), '-vf', f'scale={w}:{h}:flags=lanczos',
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    a = np.frombuffer(p.stdout, np.uint8); k = len(a) // (w * h * 3); a = a[:k * w * h * 3].reshape(k, h, w, 3)
    return max(0, t0) + np.arange(k) / fps, a


class Shot:
    """a stretch of a source; at(t) gives the frame nearest t"""
    def __init__(self, key, t0, t1, width=None):
        self.t, self.f = grab(key, t0, t1, width); self.key = key

    def at(self, t):
        return self.f[int(np.clip(np.argmin(np.abs(self.t - t)), 0, len(self.f) - 1))]


def place(src, cx=0.5, cy=0.5, zoom=1.0, box=(0, 0, W, H), rot=0.0, bg=None):
    """src (h, w, 3) covering `box` on the 1920x1080 frame: cx, cy = the source point (0..1) at the box's centre; zoom 1 = just covers"""
    h, w = src.shape[:2]; bx, by, bw_, bh = box; s = max(bw_ / w, bh / h) * zoom
    hx, hy = bw_ / 2 / s / w, bh / 2 / s / h
    cx = float(np.clip(cx, hx, 1 - hx)) if hx <= 0.5 else 0.5; cy = float(np.clip(cy, hy, 1 - hy)) if hy <= 0.5 else 0.5
    m = cv2.getRotationMatrix2D((cx * w, cy * h), rot, s); m[0, 2] += bx + bw_ / 2 - cx * w; m[1, 2] += by + bh / 2 - cy * h
    interp = cv2.INTER_AREA if s < 0.6 else cv2.INTER_CUBIC
    o = cv2.warpAffine(src.astype(np.float32), m, (W, H), flags=interp, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    if (bx, by, bw_, bh) != (0, 0, W, H):
        k = np.zeros((H, W, 1), np.float32); x0, y0 = int(round(bx)), int(round(by)); k[max(0, y0):max(0, int(round(by + bh))), max(0, x0):max(0, int(round(bx + bw_)))] = 1
        o = o * k + (0 if bg is None else bg) * (1 - k)
    return np.clip(o, 0, 255)


def write(path, frames, crf=12):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-an', '-c:v', 'libx264',
                          '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                          '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-g', '15', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    n = 0
    for f in frames: p.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes()); n += 1
    p.stdin.close(); p.wait(); return n
