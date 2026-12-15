"""v14: "never work again" together at the centre (the user's Frame.io note on v13 at f1000: "Never walk again to
be written together at the center").

Their l11-l29-v3 has its words burned into the two shots under that line, The Circuit's red car and its boat,
spread left and right ("never ... work again"). This rebuilds those frames clean from The Circuit itself, in their
look, and the scene (scenes3.u13) writes the words together at the centre in their caption style.

Measured on their frames 283-318 (`fit`, which writes tools/u13_look.json):
- framing: their zoom is 1920/1760 about the frame's top-left corner, on both shots (correlation 0.998 on the car)
- frames: their frame n shows Circuit frame CAR[n] or BOAT[n], matched one by one (a 23.976 -> 30 fps pulldown:
  their frames 288, 293, 301, 306, 311 and 316 repeat the one before)
- grade: per shot, a cubic in (b, g, r) with every cross term, fitted on their pixels away from the words and glow
- halftone: a screen of dots fixed to the frame, a square lattice of period 2.509 px at 22.5 degrees (phase coherence
  0.999 over their frames); its strength depends on the brightness under it, strongest in the mid-tones
- grain: monochrome, one pixel fine, fixed to each source frame, strongest in the mid-tones
- the negative flash (their frame 283, between the Bugatti and the car): a cubic map of the graded first car frame;
  their grain and halftone go on over it, as over every frame

    python3 -I tools/prep8.py fit      # measure their look (again only if a source changes)
    python3 -I tools/prep8.py          # bake assets/clips/u13.mp4: their frames, then the rebuilt ones
"""
import itertools, json, math, os, shutil, subprocess, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import prep as P  # noqa: E402
import prep6  # noqa: E402
import timeline  # noqa: E402

CIRCUIT = os.path.join(P.K, 'circuit.mp4')                   # 1920x1080, 23.976 fps, bt709
WORKD = os.path.join(P.WORK, 'v14', 'u13')
LOOK = os.path.join(HERE, 'u13_look.json')
FPS = 24
ZOOM = 1920 / 1760
FLASH = 283                                                  # their negative frame; the car runs 284-296
CAR = dict(zip(range(284, 297), [5231, 5232, 5233, 5234, 5234, 5235, 5236, 5237, 5238, 5238, 5239, 5240, 5241]))
BOAT = dict(zip(range(297, 319), [34645, 34645, 34646, 34647, 34647, 34648, 34649, 34650, 34651, 34651, 34652,
                                  34653, 34654, 34655, 34655, 34656, 34657, 34658, 34659, 34659, 34660, 34661]))
FIRST, LAST = 936, 1034                                      # the scene's old frames (scenes3.u13)
K0 = (0.3684, 0.1531)                                        # the halftone's two base frequencies (cycles/px),
K1 = (-0.1526, 0.3688)                                       # refined by `fit`
YY, XX = np.mgrid[0:1080, 0:1920].astype(np.float32)


def at(f):
    """their frame on screen at our old frame f (prep6: t = VO - 32.333 s), held at their last before black"""
    return min(math.floor((f / FPS - timeline.L11_OFF) * 30 + 1e-6), 318)


def decode(src, frames, out_dir):
    """their / The Circuit's frames as RGB PNGs (bt709, as displayed), named by frame number"""
    os.makedirs(out_dir, exist_ok=True)
    want = sorted(set(frames))
    if all(os.path.exists(os.path.join(out_dir, f'{n}.png')) for n in want):
        return
    tmp = os.path.join(out_dir, '_tmp')
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    sel = '+'.join(f'eq(n\\,{n})' for n in want)
    P.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf',
           f"select='{sel}',scale=in_color_matrix=bt709:in_range=tv,format=rgb24", '-fps_mode', 'passthrough',
           os.path.join(tmp, '%04d.png')])
    got = sorted(os.listdir(tmp))
    assert len(got) == len(want), (len(got), len(want))
    for n, g in zip(want, got):
        os.replace(os.path.join(tmp, g), os.path.join(out_dir, f'{n}.png'))
    os.rmdir(tmp)


def load(d, n):
    return cv2.imread(os.path.join(d, f'{n}.png')).astype(np.float32)


def warp(img):
    """their framing: The Circuit zoomed 1920/1760 about the top-left corner"""
    M = np.float32([[ZOOM, 0, 0], [0, ZOOM, 0]])
    return cv2.warpAffine(img, M, (1920, 1080), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def feats(X):
    """1, b, g, r and every product of them up to the third order (20 terms)"""
    v = [X[..., i] / 255.0 for i in range(3)]
    out = [np.ones_like(v[0])]
    for d in (1, 2, 3):
        for comb in itertools.combinations_with_replacement(range(3), d):
            t = np.ones_like(v[0])
            for i in comb:
                t = t * v[i]
            out.append(t)
    return np.stack(out, -1)


def apply_poly(img, coef):
    return (feats(img.reshape(-1, 3)) @ np.asarray(coef, np.float32)).reshape(img.shape)


def word_mask(U, grow=121):
    """their words and their glow: near-white, low-saturation pixels in the caption band, grown"""
    t = (U.min(2) > 175) & (U.max(2) - U.min(2) < 45)
    t[:420] = False
    t[740:] = False
    return cv2.dilate(t.astype(np.uint8), np.ones((grow, grow), np.uint8)) > 0


def lattice(look):
    th = [2 * np.pi * (look[f'k{i}'][0] * XX + look[f'k{i}'][1] * YY) + look[f'phi{i}'] for i in (0, 1)]
    return (np.cos(th[0]) + np.cos(th[1])).astype(np.float32)


def amp(look, v):
    """the halftone's strength at brightness v (piecewise linear between the fitted knots)"""
    return np.interp(v, look['amp_knots'], look['amp']).astype(np.float32)


# their grain: monochrome, one pixel fine, fixed to each source frame (their repeated frames are identical), its
# strength by the brightness under it (measured as their frames' extra fine noise over ours: 3.8 in the shadows, 9.4
# in the mid-tones, 6.5 in the highlights)
GRAIN_V = [0, 16, 48, 80, 112, 144, 176, 208, 240, 255]
GRAIN_S = [2.5, 3.8, 5.3, 7.3, 9.4, 8.2, 6.5, 5.0, 3.5, 3.0]


def finish(look, base, seed, W):
    """their last two layers on a graded frame: the grain, then the halftone screen over everything"""
    v = cv2.GaussianBlur(base.mean(2), (0, 0), 4)
    noise = np.random.default_rng(seed).standard_normal(v.shape).astype(np.float32)
    g = base + (np.interp(v, GRAIN_V, GRAIN_S).astype(np.float32) * noise)[..., None]
    return np.clip(g + amp(look, base) * W[..., None], 0, 255)


def graded(look, shot, clean):
    return np.clip(apply_poly(warp(clean), look['grade_' + shot]), 0, 255)


def styled(look, shot, clean, W, seed=0):
    """The Circuit's frame in their look: their grade, their grain, their halftone screen"""
    return finish(look, graded(look, shot, clean), seed, W)


# ===================================================================== measuring their look
def fit():
    rng = np.random.default_rng(7)
    ud, cd = os.path.join(WORKD, 'user'), os.path.join(WORKD, 'circuit')
    decode(prep6.L11, range(FLASH, 319), ud)
    decode(CIRCUIT, list(CAR.values()) + list(BOAT.values()), cd)
    U = {n: load(ud, n) for n in range(FLASH, 319)}
    C = {n: warp(load(cd, CAR[n] if n in CAR else BOAT[n])) for n in range(284, 319)}
    masks = {n: word_mask(U[n]) for n in range(284, 319)}
    for n in masks:
        masks[n][:6] = masks[n][-6:] = True
        masks[n][:, :6] = masks[n][:, -6:] = True
    look = {'zoom': ZOOM, 'car': CAR, 'boat': BOAT}
    # 1) the grade, per shot
    G = {}
    for shot, frames in (('car', CAR), ('boat', BOAT)):
        X, Y = [], []
        for n in frames:
            idx = rng.choice(np.flatnonzero(~masks[n].ravel()), 30000, replace=False)
            X.append(feats(C[n].reshape(-1, 3)[idx]))
            Y.append(U[n].reshape(-1, 3)[idx])
        X, Y = np.concatenate(X), np.concatenate(Y)
        coef, *_ = np.linalg.lstsq(X, Y, rcond=None)
        look['grade_' + shot] = coef.round(5).tolist()
        print(shot, 'grade: mean abs error', np.abs(X @ coef - Y).mean().round(2), '(before', np.abs(X[:, 1:4] * 255 - Y).mean().round(2), ')')
        for n in frames:
            G[n] = apply_poly(C[n], coef)
    # 2) the halftone: complex demodulation of their residual at each base frequency, then the plane wave that
    #    explains its phase best (a frequency correction and a phase)
    def nconv(img, w, sig):
        return cv2.GaussianBlur(img * w, (0, 0), sig) / np.maximum(cv2.GaussianBlur(w, (0, 0), sig), 1e-4)
    for i, k in enumerate((K0, K1)):
        ph = 2 * np.pi * (k[0] * XX + k[1] * YY)
        Z = 0
        for n in list(CAR)[::3] + list(BOAT)[::3]:
            r = (U[n] - G[n]).mean(2)
            r = r - cv2.GaussianBlur(r, (0, 0), 2.0)
            w = (~masks[n]).astype(np.float32)
            z = nconv(r * np.cos(ph), w, 16) - 1j * nconv(r * np.sin(ph), w, 16)
            Z = Z + z / np.maximum(np.abs(z), 1e-6) * w
        a = np.abs(Z)
        ok = a > np.percentile(a, 40)
        ok[:20] = ok[-20:] = False
        ok[:, :20] = ok[:, -20:] = False
        ys, xs = np.where(ok)
        s = rng.choice(len(ys), 60000, replace=False)
        ys, xs = ys[s], xs[s]
        u = Z[ys, xs] / a[ys, xs]
        best = (0.0, 0.0, 0.0)
        for span, steps in ((0.0015, 61), (0.00008, 41)):
            cx, cy = best[1], best[2]
            for dx in np.linspace(cx - span, cx + span, steps):
                for dy in np.linspace(cy - span, cy + span, steps):
                    v = abs(np.mean(u * np.exp(-2j * np.pi * (dx * xs + dy * ys))))
                    if v > best[0]:
                        best = (v, dx, dy)
        coh, dx, dy = best
        look[f'k{i}'] = [k[0] + dx, k[1] + dy]
        look[f'phi{i}'] = float(np.angle(np.mean(u * np.exp(-2j * np.pi * (dx * xs + dy * ys)))))
        print(f'halftone k{i}: {look[f"k{i}"][0]:.6f}, {look[f"k{i}"][1]:.6f} (phase coherence {coh:.4f})')
    # 3) its strength against the brightness under it: least squares on knots every 16 levels
    W = lattice(look)
    knots = np.arange(0, 257, 16, dtype=np.float32)
    rows, tg = [], []
    for n in list(CAR)[::2] + list(BOAT)[::2]:
        r = U[n] - G[n]
        r = r - cv2.GaussianBlur(r, (0, 0), 2.0)
        keep = ~masks[n]
        idx = rng.choice(np.flatnonzero(keep.ravel()), 40000, replace=False)
        for c in range(3):
            v = np.clip(G[n][..., c].ravel()[idx], 0, 255)
            hat = np.maximum(0, 1 - np.abs(v[:, None] - knots[None, :]) / 16)
            rows.append(hat * W.ravel()[idx][:, None])
            tg.append(r[..., c].ravel()[idx])
    A, b = np.concatenate(rows), np.concatenate(tg)
    al, *_ = np.linalg.lstsq(A, b, rcond=None)
    look['amp_knots'] = knots.tolist()
    look['amp'] = np.clip(al, 0, None).round(3).tolist()
    print('halftone strength by brightness', dict(zip(knots.astype(int).tolist(), look['amp'])))
    # 4) the negative flash: a cubic map of the rebuilt first car frame onto theirs, away from the word
    R284 = graded(look, 'car', load(cd, CAR[284]))
    keep = ~word_mask(U[284], 241)
    idx = rng.choice(np.flatnonzero(keep.ravel()), 120000, replace=False)
    X = feats(R284.reshape(-1, 3)[idx])
    Y = U[FLASH].reshape(-1, 3)[idx]
    coef, *_ = np.linalg.lstsq(X, Y, rcond=None)
    look['flash'] = coef.round(5).tolist()
    print('flash: mean abs error', np.abs(X @ coef - Y).mean().round(2))
    # 5) how close the rebuild is, away from their words
    for n in (284, 290, 296, 300, 310, 318):
        R = styled(look, 'car' if n in CAR else 'boat', load(cd, CAR[n] if n in CAR else BOAT[n]), W)
        print(n, 'rebuilt vs theirs: mean abs error', np.abs(R - U[n])[~masks[n]].mean().round(2), '(grain included)')
    json.dump(look, open(LOOK, 'w'), indent=1)
    print('wrote', LOOK)


# ===================================================================== the clip
def bake(out=os.path.join(P.CLIPS, 'u13.mp4')):
    if os.path.exists(out) and not P.FORCE:
        return out
    look = json.load(open(LOOK))
    car = {int(k): v for k, v in look['car'].items()}
    boat = {int(k): v for k, v in look['boat'].items()}
    fr = [at(f) for f in range(FIRST, LAST)]
    theirs = [n for n in fr if n < FLASH]
    ours = [n for n in fr if n >= FLASH]
    assert fr == theirs + ours and len(set(theirs)) == len(theirs)
    cd = os.path.join(WORKD, 'circuit')
    decode(CIRCUIT, [car[n] for n in ours if n in car] + [boat[n] for n in ours if n in boat] + [car[284]], cd)
    W = lattice(look)
    seq = os.path.join(WORKD, 'seq')
    shutil.rmtree(seq, ignore_errors=True)
    os.makedirs(seq)
    for j, n in enumerate(ours):
        if n == FLASH:
            neg = np.clip(apply_poly(graded(look, 'car', load(cd, car[284])), look['flash']), 0, 255)
            img = finish(look, neg, 1, W)
        elif n in car:
            img = styled(look, 'car', load(cd, car[n]), W, seed=car[n])
        else:
            img = styled(look, 'boat', load(cd, boat[n]), W, seed=boat[n])
        cv2.imwrite(os.path.join(seq, f'{j:04d}.png'), np.round(img).astype(np.uint8))
    a = prep6.pick(prep6.L11, theirs, os.path.join(P.CLIPS, '_u13a.mp4'))
    b = os.path.join(P.CLIPS, '_u13b.mp4')
    P.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(seq, '%04d.png'), '-vf',
           'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-r', str(FPS), '-an',
           '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-g', '12',
           '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', b])
    lst = os.path.join(P.CLIPS, '_u13.txt')
    open(lst, 'w').write(f"file '{a}'\nfile '{b}'\n")
    P.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags',
           '+faststart', out])
    for p_ in (a, b, lst):
        os.remove(p_)
    n = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                            'stream=nb_read_frames', '-of', 'csv=p=0', out], capture_output=True, text=True,
                           check=True).stdout.strip())
    assert n == LAST - FIRST, n
    print('clip u13.mp4', n, 'frames:', len(theirs), 'theirs, then', len(ours), 'rebuilt clean (their frames',
          ours[0], '-', ours[-1], ')')
    return out


def entries():
    """the scene's frames (from its start) where their words came in: "never" on the negative flash, "work" mid-shot,
    "again" on the cut to the boat. The centred words come in on the same frames."""
    fr = [at(f) for f in range(FIRST, LAST)]
    return {w: next(i for i, n in enumerate(fr) if n >= m) for w, m in (('never', 283), ('work', 290), ('again', 297))}


if __name__ == '__main__':
    if sys.argv[1:2] == ['fit']:
        fit()
    else:
        bake()
        print('entries', entries())
