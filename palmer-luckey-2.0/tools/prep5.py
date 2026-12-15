"""Scene 16's picture (film f1303-1441): the three cards of footage, laid out per frame by cards.layout, with the
reference's lens over the whole frame. The type is HTML (scenes3.s16).

    python3 -I tools/prep5.py

Each card plays its own run of shots (the reference's cards cut inside themselves too). A card that is no longer
the newest turns grey and dims, as the reference's first card does (ref f1084-1096) and its second (ref f1170-1180).
"""
import os, subprocess, sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import prep as P  # noqa: E402
import prep3 as P3  # noqa: E402
import cards as C  # noqa: E402

K, CLIPS = P.K, P.CLIPS
W, H = 1920, 1080
GROUND = np.float32([7, 8, 11])
F0, N = 1303, 139                       # film f1303-1441
A_RISE, A_TWO, A_THREE = 0, 41, 91      # card 1 rises at f1303, card 2 starts at f1344, card 3 at f1394
PH = C.BOT - C.TOP                      # 838
WSJ = (200, 160, 1520, 855)
# each card: the picture's width, then its shots (source, in s, frames, crop of the source, the subject's x as a
# share of the picture)
CARD1 = (C.R - C.L, [('bolt', 50.40, 49, (0, 150, 3840, 1792), 0.50),      # head on, hovering
                     ('bolt', 48.86, 36, (0, 250, 3840, 1792), 0.52),      # low and fast over the scrub
                     ('bolt', 52.50, 54, (0, 184, 3840, 1792), 0.62)])     # against the evening sky
CARD2 = (1490, [('circuit', 656.00, 32, (0, 108, 1728, 972), 0.44),        # the tower alone in the desert
                ('montage2', 2.14, 28, None, 0.52),                        # its eye
                ('montage2', 1.30, 19, None, 0.50),                        # the tower on its peak
                ('wsj', 128.27, 19, WSJ, 0.50)])                           # against the sunset
CARD3 = (1490, [('montage2', 36.66, 35, None, 0.50),                       # Fury from below: U.S. AIR FORCE
                ('montage2', 38.16, 13, None, 0.42)])                      # in flight
START = [A_RISE, A_TWO, A_THREE]
GREY = [(A_TWO + 10, 12, 1.0, 0.80), (A_THREE + 8, 10, 0.8, 0.86), None]   # from, over frames, how grey, how dim


def shot(src, t0, n, crop, size):
    vf = []
    if crop:
        x, y, w, h = crop
        vf.append(f'crop={w}:{h}:{x}:{y}')
    vf += [f'scale={size[0]}:{size[1]}:force_original_aspect_ratio=increase:flags=lanczos',
           f'crop={size[0]}:{size[1]}', 'fps=24', 'scale=in_color_matrix=bt709:in_range=tv,format=rgb24']
    if P.is_hdr(f'{K}/{src}.mp4'):
        vf.insert(0, P.TONEMAP)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-i', f'{K}/{src}.mp4', '-frames:v', str(n),
                        '-vf', ','.join(vf), '-f', 'rawvideo', '-'], capture_output=True)
    a = np.frombuffer(r.stdout, np.uint8).reshape(-1, size[1], size[0], 3)
    assert len(a) == n, (src, t0, len(a), n)
    return [f.astype(np.float32) for f in a]


def card_frames(spec):
    pw, shots = spec
    fr, fx = [], []
    for src, t0, n, crop, focus in shots:
        fr += shot(src, t0, n, crop, (pw, PH))
        fx += [focus * pw] * n
    return fr, fx


def cards_clip(name='s16_cards'):
    pics = [card_frames(s) for s in (CARD1, CARD2, CARD3)]
    Lm = P3.lens_L(W, H, 0, 0)[..., None]
    out = []
    for lf in range(N):
        rise, cs = C.layout(lf, A_RISE, A_TWO, A_THREE)
        f = np.zeros((H, W, 3), np.float32) + GROUND
        for k, (l, r) in enumerate(cs):
            i = lf - START[k]
            if i < 0:
                continue
            l, r = int(round(l)), int(round(r))
            if l >= W or r - l < 8:
                continue
            fr, fxs = pics[k]
            j = min(i, len(fr) - 1)
            pic, fx, pw = fr[j], fxs[j], fr[j].shape[1]
            w = r - l
            # the picture slides inside the card only as far as it must to keep its subject half a narrow card
            # from the card's right edge (card 1), or in the card's middle (the others)
            x0 = fx - (w - C.W3 / 2) if k == 0 else fx - w / 2
            x0 = int(round(min(max(x0, 0), pw - w)))
            win = pic[:, x0:x0 + w].copy()
            g = GREY[k]
            if g and lf >= g[0]:
                u = min((lf - g[0] + 1) / g[1], 1.0)
                lum = (win @ np.float32([0.2126, 0.7152, 0.0722]))[..., None]
                win = (win * (1 - g[2] * u) + lum * g[2] * u) * (1 - (1 - g[3]) * u)
            m = P3.round_mask(w, PH, C.RAD)[..., None]
            y0 = int(round(C.TOP + (rise if k == 0 else 0)))
            ya, yb = max(y0, 0), min(y0 + PH, H)
            xa, xb = max(l, 0), min(r, W)
            if ya >= yb or xa >= xb:
                continue
            ws, ms = win[ya - y0:yb - y0, xa - l:xb - l], m[ya - y0:yb - y0, xa - l:xb - l]
            f[ya:yb, xa:xb] = f[ya:yb, xa:xb] * (1 - ms) + ws * ms
        out.append(np.clip(P3.lens_apply(f, Lm), 0, 255).astype(np.uint8))
    P3.write_rgb(out, os.path.join(CLIPS, name + '.mp4'))
    print('cards clip', name, len(out), 'frames')
    return out


if __name__ == '__main__':
    cards_clip()
