"""Scenes 2-10 of the 30 s edit (imported by build.py). Frames are local to each scene (lf), 24 fps.

The user's rule: no zoom, push, pull or pan of our own. Footage holds its frame; what moves is the footage itself,
the cuts, and the reference's own type and card devices, as measured frame by frame:
- spread caption words cut in on one frame at full strength (no fade), 2 frames before they are said
- hero words resolve from pixel blocks: big blocks, small blocks, sharp (the reference's "first" f99-f101)
- some words land stretched along their travel and snap down in held steps, with no overshoot ("billion",
  "completely", "209")
- fast moves carry a smear along the move, sized to the speed (the reference's f942); slow moves stay crisp
- one-frame punctuation: strobes, negatives, a bleached first frame, white cards before photos, silhouettes
"""
import json, math, os

from build import (Scene, S, D, T, W, H, FPS, BLACK, PAPER, YELLOW, CYAN, INK, WORDS, wf, word, ROOT, CAP_SIZE,
                   CAP_LS, CAP_BASE, HERO_LS, HEROES, BASEL, tw, cap_positions, cap_line, label, lockup,
                   lockup_final, selbox, hero, line_a)

WORK = os.path.join(ROOT, '..', 'palmer-src', 'work2')
DARK = '#0b0c0e'


def px_resolve(sc, eid, lf, name, n_live, z=6, cam=None):
    """a hero word resolving: big pixel blocks (lf), small blocks (lf+1), the live word from lf+2"""
    sc.img(f'{eid}-pa', f'assets/img/px_{name}_a.png', lf, 1, z=z, cam=cam)
    sc.img(f'{eid}-pb', f'assets/img/px_{name}_b.png', lf + 1, 1, z=z, cam=cam)
    hero(sc, eid, lf + 2, n_live, name, z=z, cam=cam)


def smear_filter(sc, fid):
    """an SVG blur whose x/y spread is keyed per frame: the smear of a fast move along its direction"""
    sc.els.append(f'<svg width="0" height="0" style="position:absolute;left:0;top:0"><filter id="{fid}" '
                  f'x="-30%" y="-30%" width="160%" height="160%" color-interpolation-filters="sRGB">'
                  f'<feGaussianBlur id="{fid}-g" stdDeviation="0 0"/></filter></svg>')


def smear_steps(sc, fid, lf, vel, k=0.12):
    """vel = [(vx, vy) px a frame]: the measured smear is about a third of the travel, a Gaussian sigma of 0.12x"""
    for i, (vx, vy) in enumerate(vel):
        sc.set(f'#{fid}-g', lf + i, {'attr': {'stdDeviation': f'{abs(vx) * k:.1f} {abs(vy) * k:.1f}'}})


def white_card(sc, eid, lf, n, x, y, w, h, z=30, color=PAPER, radius=0):
    sc.clip(eid, lf, n, f'<div style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;'
                        f'height:{h:.0f}px;background:{color};border-radius:{radius}px"></div>', z=z)


# ===================================================================== S2 walk (film f75-157)
WALK_RATE = 0.82          # 75 frames of the walk stay inside its 63 usable frames
PH = (800, 150)           # Palmer's head (centre x, top y) in the walk shot


def s2():
    sc = Scene('s2', 75, 158)
    A = cap_positions([9, 10, 11, 12, 13])
    starts = [0] + [sc.lw(i) for i in (10, 11, 12, 13)]
    cap_line(sc, 's2-a', [9, 10, 11, 12, 13], 34, starts=starts, z=30)
    _, xw, ww = A[2]                                    # "walks"
    cxw = xw + ww / 2
    # f82-83 in the reference: a white pixel where the word will be; the word; the selection box snaps onto it
    sc.clip('s2-dot', 2, 2, f'<div style="position:absolute;left:{cxw - 7:.0f}px;top:536px;width:14px;height:14px;'
                            f'background:{INK}"></div>', z=31)
    selbox(sc, 's2-sel0', 6, 2, xw - 18, 494, ww + 36, 98, z=32)

    def tr(s, cx, top):
        return cx - PH[0] * s, top - PH[1] * s
    # f89-96: the photo grows out of the box, on ones; the B&W plate is the box's window, Palmer (colour, yellow
    # stepped outline) stands in it bigger than the box, his legs past its bottom edge
    sc.camera('s2-pg', z=4, origin='0px 0px')
    sc.camera('s2-cg', z=10, origin='0px 0px')
    sc.video('s2-plate', 'assets/clips/s2_walk_bw.mp4', 8, 11, cam='s2-pg', rate=WALK_RATE)
    sc.video('s2-cut', 'assets/cut/s2_walk.webm', 8, 75, cam='s2-cg', rate=WALK_RATE)
    G = 9
    for k in range(G):
        p = k / (G - 1)
        bw, bh = 340 + 90 * p, 410 + 110 * p
        bx, by = cxw - bw / 2, 497 - bh / 2
        s = 0.70 + 0.19 * p
        tx, ty = tr(s, cxw, by - 10)
        L, Tt = (bx - tx) / s, (by - ty) / s
        R, Bm = (bx + bw - tx) / s, (by + bh - ty) / s
        for g in ('#s2-pg', '#s2-cg'):
            sc.set(g, 8 + k, {'x': round(tx, 1), 'y': round(ty, 1), 'scale': round(s, 4), 'transformOrigin': '0px 0px'})
        sc.set('#s2-plate', 8 + k, {'clipPath': f'inset({Tt:.1f}px {W - R:.1f}px {H - Bm:.1f}px {L:.1f}px)'})
        selbox(sc, f's2-sel{k + 1}', 8 + k, 1, bx, by, bw, bh, z=32)
    # f97-98: the box flies up into a near-full-frame card tilted in perspective (handles on). The people keep the
    # size they reached in the box (the reference's cut-out is 809 px tall at f96, 833-843 at f97-98): no jump
    for k, trap in enumerate(([(240, 104), (1752, 104), (1672, 960), (330, 960)],
                              [(240, 90), (1770, 90), (1690, 975), (320, 975)])):
        loc = ', '.join(f'{(px - tx) / s:.0f}px {(py - ty) / s:.0f}px' for px, py in trap)
        sc.set('#s2-plate', 17 + k, {'clipPath': f'polygon({loc})'})
        selbox(sc, f's2-tilt{k}', 17 + k, 1, 0, 0, 0, 0, poly=trap, z=32)
    # f99-119: the card drops into a wide strip; Palmer walks out of it toward the camera, over the type.
    # The strip holds the Pentagon (B&W) on "Pentagon", then the palms (colour) on "beach".
    clip_strip = 'clip-path:inset(400px 140px 280px 140px)'
    sc.video('s2-pent', 'assets/clips/s2_pent.mp4', 19, 42, z=4, box=(0, 200, W, H), extra=clip_strip)
    lb = sc.lw(21)
    sc.video('s2-beach', 'assets/clips/s2_beach.mp4', lb, 83 - lb, z=4, box=(0, 200, W, H), media_start=0.2,
             extra=clip_strip)
    selbox(sc, 's2-strip', 19, 64, 140, 600, 1640, 400, z=12)
    px_resolve(sc, 's2-pentw', sc.lw(14), 'pentagon', 83 - sc.lw(14) - 2, z=6)
    px_resolve(sc, 's2-beachw', lb, 'beach', 83 - lb - 2, z=6)
    # the line goes behind him once he is out of the box; the next line is behind him too
    sc.set([f'#s2-a{k}' for k in range(5)], 19, {'zIndex': 7})
    cap_line(sc, 's2-b', [15, 16, 17, 18, 19, 20], 83, z=30)
    # f120: one high-key frame (black stays black, the picture blows out)
    sc.flash_dodge('s2-flash', 82, 1)
    return sc


# ===================================================================== S3 outfit (film f158-227)
CARD_W, CARD_H, CARD_Y = 560, 800, 96
CARD_X = (100, 680, 1260)


def s3():
    sc = Scene('s3', 158, 228)
    # the reference's cover wall: each card lands as a blank white card for a frame, then the picture; nothing
    # slides. The spoken words run along the bottom edge, one under each card.
    cards = [(22, 's3_sign', 0.0, 0.55), (23, 's3_shorts', 0.05, 0.75), (24, 's3_shirt', 0.0, 1.0)]
    for k, (wi, clip, m0, rate) in enumerate(cards):
        lf = sc.lw(wi)
        x = CARD_X[k]
        white_card(sc, f's3-white{k}', lf, 1, x, CARD_Y, CARD_W, CARD_H, z=30, radius=26)
        sc.video(f's3-v{k}', f'assets/clips/{clip}.mp4', lf + 1, 70 - lf - 1, media_start=m0, rate=rate, z=10 + k,
                 box=(x, CARD_Y, CARD_W, CARD_H), extra='border-radius:26px')
    base = 1012
    sc.text('s3-w0', sc.lw(22), 70 - sc.lw(22), word(22), CARD_X[0], base=base, z=20)
    sc.text('s3-w1', sc.lw(23), 70 - sc.lw(23), word(23), CARD_X[1], base=base, z=20)
    sc.text('s3-w2', sc.lw(24), 70 - sc.lw(24), word(24), CARD_X[2], base=base, z=20)
    xs = CARD_X[2] + CARD_W - tw(word(25), CAP_SIZE)
    sc.text('s3-w3', sc.lw(25), 70 - sc.lw(25), word(25), round(xs), base=base, z=20)
    return sc


# ===================================================================== S4 fired (film f228-286)
def s4_lock(sc, eid, lf, n, color=INK, final=False, z=55):
    if final:
        lockup_final(sc, eid, lf, n, 'fired him at', '24', color=color, z=z)
    else:
        lockup(sc, eid, lf, n, 'fired him at', '24', color=color, z=z)


def s4():
    sc = Scene('s4', 228, 287)
    pages = json.load(open(os.path.join(WORK, 's4_pages.json')))
    # f0-8: the Facebook wordmark held still over Zuckerberg at his desk (the reference's logo over its key art),
    # f9 alone on black, f10 flying away into depth (shrinks and tilts), f11 the flip-book
    sc.video('s4-soc', 'assets/clips/s4_social.mp4', 0, 9)
    logo = open(os.path.join(ROOT, 'assets', 'img', 'facebook_2015_white.svg')).read()
    logo = logo[logo.index('<svg'):].replace('width="266px" height="100px"', 'width="940" height="353"')
    sc.clip('s4-logo', 0, 11, f'<div id="s4-logo-t" style="position:absolute;left:490px;top:352px;width:940px;'
                              f'height:353px;transform-origin:50% 50%">{logo}</div>', z=10)
    sc.set('#s4-logo-t', 10, {'scale': 0.46, 'rotation': -9, 'x': 160, 'y': -70})
    # f11-28: a found headline every 2 frames with "fired" on one spot; the label box and caret stay; the
    # highlight sweeps across the word (difference: black on white pages, white on dark ones)
    seq = [0, 3, 6, 1, 4, 7, 2, 5, 8]
    prog = [0.0, 0.0, 0.22, 0.45, 0.66, 0.84, 1.0, 1.0, 1.0]
    for k, pi in enumerate(seq):
        pg = pages[pi]
        lf = 11 + 2 * k
        sc.img(f's4-p{k}', f'assets/img/{pg["img"]}', lf, 2, z=5)
        if prog[k] > 0:
            wv = (pg['w'] + 28) * prog[k]
            sc.clip(f's4-hl{k}', lf, 2, f'<div style="position:absolute;left:{pg["x"] - 14}px;top:{pg["y"] - 12}px;'
                                       f'width:{wv:.0f}px;height:{pg["h"] + 24}px;background:#fff"></div>', z=8,
                    style='mix-blend-mode:difference')
    label(sc, 's4-lab', 11, 18, 'Facebook', 196, 552, z=20, caret=True)
    # f29-54: black; "fired him at 24" (small / big), pulling back 14 % as the small words close in
    s4_lock(sc, 's4-lock', 29, 26)
    # f55-58: strobe W, B, W, B; the caption inverts with each flash and "Now" replaces it on the third
    sc.solid('s4-st1', 55, 1, PAPER, z=60)
    sc.solid('s4-st3', 57, 1, PAPER, z=60)
    s4_lock(sc, 's4-lk', 55, 1, color=DARK, final=True, z=61)
    s4_lock(sc, 's4-lw', 56, 1, final=True, z=61)
    sc.text('s4-now-k', 57, 1, word(31), 960, base=CAP_BASE, color=DARK, z=62, anchor='center')
    sc.text('s4-now-w', 58, 1, word(31), 960, base=CAP_BASE, z=62, anchor='center')
    return sc


# ===================================================================== S5 worth (film f287-383)
MONEY_SMALL, MONEY_BIG = 148, 450
BIG_BASE = 706


def money_layout():
    w61 = tw('61', MONEY_BIG, ls=HERO_LS)
    wb = tw('billion', MONEY_BIG, ls=HERO_LS)
    gap = 69
    x61 = round(960 - (w61 + gap + wb) / 2)
    return x61, round(x61 + w61 + gap)


BILLION_XB = (money_layout()[1], BIG_BASE)


def letters_html(cls, txt, x, base, size, ls, color=INK, fam='HN Medium'):
    """a word as one absolutely placed span per letter (for the bend); returns html and letter centres"""
    from build import pil_font
    f = pil_font(fam, size)
    out, cx, xs = '', x, []
    for j, ch in enumerate(txt):
        adv = f.getlength(ch)
        out += (f'<div class="{cls}" id="{cls}{j}" style="position:absolute;left:{cx:.1f}px;'
                f'top:{base - BASEL[fam] * size:.1f}px;font:{size}px/1 \'{fam}\';color:{color};white-space:pre;'
                f'transform-origin:50% 100%">{ch}</div>')
        xs.append(cx + adv / 2)
        cx += adv + ls * size
    return out, xs


def s5():
    sc = Scene('s5', 287, 384)
    # f0-9 (reference f181-189): "Now" centred; the hangar's white silhouette (f0 smaller, f1 black, f2), the shot
    # inside that shape on black (f3-5), the rest of the frame arriving through a pixel-block dissolve (f6-8)
    sc.text('s5-now0', 0, 3, word(31), 960, base=CAP_BASE, z=60, anchor='center', style='')
    sc.set('#s5-now0', 0, {'mixBlendMode': 'difference'})
    sc.text('s5-now', 3, 6, word(31), 960, base=CAP_BASE, z=60, anchor='center')
    sc.img('s5-sil0', 'assets/img/s5_sil_hangar.png', 0, 1, z=40,
           style='transform:scale(0.82);transform-origin:960px 1080px')
    sc.img('s5-sil2', 'assets/img/s5_sil_hangar.png', 2, 1, z=40)
    sc.camera('s5-hm', z=2, style='-webkit-mask-image:url(assets/img/s5_mask_hangar.png);'
                                  'mask-image:url(assets/img/s5_mask_hangar.png);-webkit-mask-size:1920px 1080px;'
                                  'mask-size:1920px 1080px;-webkit-mask-repeat:no-repeat;mask-repeat:no-repeat')
    sc.video('s5-hangar', 'assets/clips/s5_hangar.mp4', 3, 29, media_start=0.1, cam='s5-hm')
    for k in range(3):
        u = f'url(assets/img/s5_mask_d{k + 1}.png)'
        sc.set('#s5-hm', 6 + k, {'webkitMaskImage': u, 'maskImage': u})
    sc.set('#s5-hm', 9, {'webkitMaskImage': 'none', 'maskImage': 'none'})
    # "his" -> "his weapons" -> "his weapons company": heavy, bottom-left, appended word by word
    size, base, x = 200, 1000, 44
    for k, i in enumerate((32, 33, 34)):
        lf = sc.lw(i)
        sc.text(f's5-h{k}', lf, 32 - lf, word(i), round(x), base=base, size=size, ls=HERO_LS, z=30)
        x += tw(word(i) + ' ', size, ls=HERO_LS) + HERO_LS * size
    # f32-90 (reference f121-179): the money flip-book, a new macro shot every few frames; its first frame
    # bleached with the type in black
    # s5_flip2 = s5_flip without its dark first 3 frames and the black frame 52 (52 frames, played over 59)
    sc.video('s5-flip', 'assets/clips/s5_flip2.mp4', 32, 59, rate=0.88)
    sc.flash_dodge('s5-bleach', 32, 1)
    # "is worth" small, centred on top (like "That's")
    w_is, w_wo = tw('is', MONEY_SMALL, ls=-0.08), tw('worth', MONEY_SMALL, ls=-0.08)
    sp = 0.26 * MONEY_SMALL
    x_is = round(960 - (w_is + sp + w_wo) / 2)
    x_wo = round(x_is + w_is + sp)
    sc.text('s5-is-k', 32, 1, 'is', x_is, base=317, size=MONEY_SMALL, ls=-0.08, color=DARK, z=95)
    sc.text('s5-is', 33, 58, 'is', x_is, base=317, size=MONEY_SMALL, ls=-0.08, z=30,
            inner_style='transform-origin:960px 540px')
    sc.text('s5-worth', sc.lw(36), 91 - sc.lw(36), 'worth', x_wo, base=317, size=MONEY_SMALL, ls=-0.08, z=30,
            inner_style='transform-origin:960px 540px')
    # "6", then "61" (typed), big, at the left where the lockup will sit
    x61, xb = money_layout()
    l6 = sc.lw(37)
    sc.text('s5-6', l6, 3, '6', x61, base=BIG_BASE, size=MONEY_BIG, ls=HERO_LS, z=30)
    h61, c61 = letters_html('s5-L', '61', x61, BIG_BASE, MONEY_BIG, HERO_LS)
    sc.clip('s5-61', l6 + 3, 91 - l6 - 3, h61, z=30, inner_style='transform-origin:960px 540px',
            attrs='data-layout-allow-overlap')
    # "billion": big pixel blocks (f151), then the live word held about 2x tall (5 frames), the whole line a
    # step larger (3 frames), then at rest (f159)
    lb = sc.lw(38)
    sc.img('s5-bpx', 'assets/img/px_billion.png', lb, 1, z=30)
    hb, cb = letters_html('s5-B', 'billion', xb, BIG_BASE, MONEY_BIG, HERO_LS)
    sc.clip('s5-bil', lb + 1, 91 - lb - 1, f'<div id="s5-bil-g" style="position:absolute;left:0;top:0;width:{W}px;'
                                           f'height:{H}px;transform-origin:{xb}px {BIG_BASE}px" '
                                           f'data-layout-allow-overlap>{hb}</div>', z=30,
            inner_style='transform-origin:960px 540px', attrs='data-layout-allow-overlap')
    sc.steps('#s5-bil-g', lb + 1, [{'scaleY': 2.0}] * 5 + [{'scaleY': 1.0}])
    big_all = ['#s5-61-in', '#s5-bil-in', '#s5-is-in', '#s5-worth-in']
    sc.set(big_all, lb + 6, {'scale': 1.16})
    sc.set(big_all, lb + 9, {'scale': 1.0})
    # "dollars" small under "billion", left-aligned to it
    ld = sc.lw(39)
    sc.text('s5-dollars', ld, 91 - ld, 'dollars', xb - 22, base=879, size=MONEY_SMALL, ls=-0.08, z=30,
            inner_style='transform-origin:960px 540px')
    # f84-90 (reference f174-179): the type bends like a curling sheet, more each frame, then f91 black
    cxs = [(f'#s5-L{j}', c) for j, c in enumerate(c61)] + [(f'#s5-B{j}', c) for j, c in enumerate(cb)]
    for k in range(7):
        b = (k + 1) / 7
        for sel, c in cxs:
            u = (c - 960) / 860
            sc.set(sel, 84 + k, {'y': round(230 * b * u * u, 1), 'rotation': round(34 * b * u, 2),
                                 'scaleY': round(1 + 0.25 * b * abs(u), 3)})
        sc.set(['#s5-is-in', '#s5-worth-in', '#s5-dollars-in'], 84 + k, {'scale': round(1 + 0.12 * b, 3)})
        sc.set(['#s5-61-in', '#s5-bil-in'], 84 + k, {'scale': round(1 + 0.14 * b, 3)})
    sc.solid('s5-blk', 91, 6, BLACK, z=70)
    return sc


# ===================================================================== S6 kid (film f384-457)
def brackets(x, y, w, h, L=72, t=12, color='#ffffff'):
    b = ''
    for cx, cy, sx, sy in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
        hx = cx if sx > 0 else cx - L
        hy = cy if sy > 0 else cy - t
        vx = cx if sx > 0 else cx - t
        vy = cy if sy > 0 else cy - L
        b += (f'<div style="position:absolute;left:{hx:.0f}px;top:{hy:.0f}px;width:{L}px;height:{t}px;'
              f'background:{color}"></div><div style="position:absolute;left:{vx:.0f}px;top:{vy:.0f}px;'
              f'width:{t}px;height:{L}px;background:{color}"></div>')
    return b


def s6():
    sc = Scene('s6', 384, 458)
    # the Kickstarter face (f0-21), cut to the soldering bench on "fixed" (f22-41); the frame holds still
    sc.video('s6-kid', 'assets/clips/s6_kid.mp4', 0, 42)
    cap_line(sc, 's6-a', [40, 41, 42, 43, 44, 45], sc.lw(46), z=45)
    L2 = cap_line(sc, 's6-b', [46, 47, 48], sc.lw(49), z=45)
    cap_line(sc, 's6-c', [49, 50, 51], 74, z=45, color=DARK, span=(170, 1130))   # clear of the card
    # the face-tracking reticle on "kid": white corner brackets closing in, a blinking translucent cyan box
    lk = sc.lw(44)
    rx, ry, rw, rh = 780, 150, 660, 720
    for k, f in enumerate((1.35, 1.12, 1.0)):
        w_, h_ = rw * f, rh * f
        n = 1 if k < 2 else 22 - (lk + 2)
        sc.clip(f's6-ret{k}', lk + k, n, brackets(rx + rw / 2 - w_ / 2, ry + rh / 2 - h_ / 2, w_, h_), z=30)
    for k in range(4):
        sc.clip(f's6-cy{k}', lk + 2 + 2 * k, 1, f'<div style="position:absolute;left:{rx + 14}px;top:{ry + 14}px;'
                                              f'width:{rw - 28}px;height:{rh - 28}px;background:{CYAN};'
                                              f'opacity:0.34"></div>', z=29)
    # "iPhones": the selection box snaps onto the word; the frame goes black and a card grows out of the box
    # (on ones), a repair photo inside it changing every 3 frames; a camera flash on the first
    xi, wi_, li = L2[48]
    selbox(sc, 's6-sel0', li, 2, xi - 18, 494, wi_ + 36, 98, z=40)
    cx = xi + wi_ / 2
    fx, fy, fw, fh = cx - 300, 150, 600, 760
    g0 = li + 2
    sx0, sy0, sw0, sh0 = xi - 18, 494, wi_ + 36, 98
    grow = [0.38, 0.62, 0.78, 0.89, 0.95, 0.985, 1.0]
    for k, p in enumerate(grow):
        bx, by = sx0 + (fx - sx0) * p, sy0 + (fy - sy0) * p
        bw, bh = sw0 + (fw - sw0) * p, sh0 + (fh - sh0) * p
        selbox(sc, f's6-sel{k + 1}', g0 + k, 1, bx, by, bw, bh, z=40)
        sc.set('#s6-card-in', g0 + k, {'clipPath': f'inset({by:.1f}px {W - bx - bw:.1f}px '
                                                   f'{H - by - bh:.1f}px {bx:.1f}px)'})
    cards = ''.join(f'<img class="s6-c" id="s6-c{k}" src="assets/img/s6_card_{k}.jpg" style="position:absolute;'
                    f'left:{fx:.0f}px;top:{fy}px;width:{fw}px;height:{fh}px;opacity:0">' for k in range(6))
    sc.clip('s6-card', g0, 74 - g0, cards, z=20)
    order = [0, 1, 2, 3, 4, 5, 0]
    for j, c in enumerate(order):
        sc.set('#s6-card .s6-c', g0 + 3 * j, {'opacity': 0})
        sc.set(f'#s6-c{c}', g0 + 3 * j, {'opacity': 1})
    lp = sc.lw(49)                                     # "for": the paper comes with the line's first word
    selbox(sc, 's6-selc', g0 + len(grow), lp - g0 - len(grow), fx, fy, fw, fh, z=40)
    white_card(sc, 's6-flash', g0, 1, fx, fy, fw, fh, z=25, color='#ffffff')
    # "for pocket money": the ground cuts to paper (the reference's "DMCA takedowns", f784-811); black type, the
    # handles go dark, 1-bit pixel bills and a coin print in on twos, each as grey blocks first
    sc.solid('s6-paper', lp, 74 - lp, PAPER, z=15)
    selbox(sc, 's6-selk', lp, 72 - lp, fx, fy, fw, fh, z=40, color=DARK)
    for k, (img, x, y) in enumerate((('bill', 250, 180), ('coin', 700, 230), ('bill', 360, 700),
                                      ('bill', 820, 660))):
        f0 = lp + 2 * k
        sc.img(f's6-g{k}', f'assets/img/s6_px_{img}_grey.png', f0, 1, x=x, y=y, z=18)
        sc.img(f's6-i{k}', f'assets/img/s6_px_{img}_k.png', f0 + 1, 72 - f0 - 1, x=x, y=y, z=18)
    # f72 (reference f411 / f461): one frame of white with the next subject, the Fury, as a black silhouette
    sc.img('s6-stamp', 'assets/img/s7_sil_fury.png', 72, 1, z=60)
    return sc


# ===================================================================== S7 jets (film f458-550)
def s7():
    sc = Scene('s7', 458, 551)
    sc.video('s7-taxi', 'assets/clips/s7_taxi.mp4', 0, 6)
    sc.video('s7-fly', 'assets/clips/s7_fly.mp4', 6, 9, media_start=0.25)
    cap_line(sc, 's7-a', [52, 53, 54], 15)
    sc.flash_negative('s7-neg0', 13, 2)
    # "FIGHTER", then "JETS": wide display type across the top over the take-off (the reference's "FIRING"),
    # then four frames of the dithered negative with the word still on
    sc.video('s7-take', 'assets/clips/s7_takeoff.mp4', 15, 12, media_start=0.39)
    wide = dict(size=330, font='HN Heavy', ls=0.0, z=20, anchor='center',
                style='transform:translateX(-50%) scaleX(1.4);transform-origin:50% 0')
    lf_f, lf_j = sc.lw(55), sc.lw(56)
    sc.text('s7-fi', lf_f, lf_j - lf_f, 'FIGHTER', 960, base=330, **wide)
    sc.text('s7-je', lf_j, 31 - lf_j, 'JETS', 960, base=330, **wide)
    sc.img('s7-dn1', 'assets/img/s7_dneg_a.png', 27, 2, z=10)
    sc.img('s7-dn2', 'assets/img/s7_dneg_b.png', 29, 2, z=10)
    # the military, a cut every 5-7 frames, the line on the caption baseline; one negative frame
    clips = [('s7_apache', 31, 7, 0.04), ('s7_f16', 38, 6, 0.04), ('s7_ch53', 44, 6, 0.04), ('s7_tank', 50, 5, 0.04),
             ('s7_static', 55, 7, 0.04), ('s7_fly', 62, 5, 0.45)]
    for k, (c, a, n, m) in enumerate(clips):
        sc.video(f's7-m{k}', f'assets/clips/{c}.mp4', a, n, media_start=m)
    sc.flash_negative('s7-neg1', 55, 1)
    cap_line(sc, 's7-b', [57, 58, 59, 60, 61], 67)
    # "on earth": a white globe icon, halftone-dot rings rippling out on twos, white inversions
    lo = 67
    gx, gy, gr = 960, 330, 150
    globe = (f'<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0">'
             f'<g fill="none" stroke="{INK}" stroke-width="9" transform="translate({gx},{gy})">'
             f'<circle r="{gr}"/><ellipse rx="{gr * 0.42:.0f}" ry="{gr}"/><ellipse rx="{gr * 0.8:.0f}" ry="{gr}"/>'
             f'<line x1="-{gr}" y1="0" x2="{gr}" y2="0"/><path d="M-{gr * 0.87:.0f} -{gr * 0.5:.0f} '
             f'Q0 -{gr * 0.3:.0f} {gr * 0.87:.0f} -{gr * 0.5:.0f}"/><path d="M-{gr * 0.87:.0f} {gr * 0.5:.0f} '
             f'Q0 {gr * 0.3:.0f} {gr * 0.87:.0f} {gr * 0.5:.0f}"/></g></svg>')
    sc.clip('s7-globe', lo, 92 - lo, globe, z=20)
    for r_i in range(3):
        f0 = lo + 2 + r_i * 6
        n = 92 - f0
        dots = ''
        for rr, cnt in ((100, 90), (109, 98), (118, 106)):
            dots += ''.join(f'<circle cx="{math.cos(2 * math.pi * k / cnt) * rr:.1f}" '
                            f'cy="{math.sin(2 * math.pi * k / cnt) * rr:.1f}" r="2.6"/>' for k in range(cnt))
        sc.clip(f's7-ring{r_i}', f0, n, f'<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0">'
                                        f'<g transform="translate({gx},{gy})"><g id="s7-rg{r_i}" fill="{INK}">'
                                        f'{dots}</g></g></svg>', z=19, attrs='data-layout-allow-occlusion')
        for k in range(0, n, 2):
            sc.set(f'#s7-rg{r_i}', f0 + k, {'scale': round(1.6 + k * 0.42, 2),
                                            'opacity': round(max(0.0, 0.85 - k / 22), 2), 'svgOrigin': '0 0'})
    cap_line(sc, 's7-c', [62, 63], 92)
    sc.flash_negative('s7-inv1', 76, 1)
    sc.flash_negative('s7-inv2', 79, 2)
    # f92 (reference f411): white with the next shot's subject as a black pixel silhouette
    sc.img('s7-sil', 'assets/img/s8_sil_palmer.png', 92, 1, z=60)
    return sc


# ===================================================================== S8 name (film f551-600)
NAME_SIZE, NAME_BASE, NAME_SX = 437, 430, 0.71


def name_html(color=INK, show_luckey=True):
    o = '' if show_luckey else 'opacity:0'
    return (f'<div style="position:absolute;left:26px;top:{NAME_BASE - BASEL["HN Medium"] * NAME_SIZE:.1f}px;'
            f'font:{NAME_SIZE}px/1 \'HN Medium\';letter-spacing:{HERO_LS}em;color:{color};white-space:pre;'
            f'transform:scaleX({NAME_SX});transform-origin:0 0">Palmer <span style="{o}">Luckey</span></div>')


def s8():
    sc = Scene('s8', 551, 601)
    m0 = 4 / FPS
    # the B&W plate, the name behind his head, the colour cut-out with the yellow stepped outline on top;
    # f1 (reference f413): one frame with the plate turned white
    sc.video('s8-plate', 'assets/clips/s8_arms_bw.mp4', 0, 41, media_start=m0, rate=0.9)
    sc.solid('s8-white', 1, 1, PAPER, z=2)
    sc.video('s8-cut', 'assets/cut/s8_arms.webm', 0, 41, media_start=m0, rate=0.9, z=10)
    cap_line(sc, 's8-a', [64, 65, 66], sc.lw(67), z=20)
    lp, ll = sc.lw(67), sc.lw(68)
    sc.clip('s8-pal', lp, ll - lp, name_html(show_luckey=False), z=5)
    sc.clip('s8-name', ll, 39 - ll, name_html(), z=5)
    # exit triplet (reference f438-440): negative, desaturated, overexposed white with black type; then black
    sc.clip('s8-nm39', 39, 2, name_html(), z=5)
    sc.flash_negative('s8-neg', 39, 1)
    sc.flash_grey('s8-grey', 40, 1)
    sc.flash_high('s8-wh', 41, 1, color='#bdbdb9', z=40)
    sc.clip('s8-blk-type', 41, 1, name_html(color=DARK), z=41)
    sc.solid('s8-blk', 42, 8, BLACK, z=45)
    return sc


# ===================================================================== S9 seventeen (film f601-689)
def s9():
    sc = Scene('s9', 601, 690)
    phys = json.load(open(os.path.join(ROOT, 'tools', 's9_physics.json')))
    # "At" small on top; "17" as LCD pixels, then super-condensed, rising 1.34x tall and relaxing in 6 frames
    # (the reference's "209", f505-518)
    sc.text('s9-at', sc.lw(69), 18 - sc.lw(69), word(69), 240, base=250, z=20)
    l17 = sc.lw(70)
    sc.img('s9-17px', 'assets/img/s9_px_17.png', l17, 2, x=240, y=520, z=20)
    sc.text('s9-17', l17 + 2, 18 - l17 - 2, '17', 236, base=930, size=547, font='Coolvetica', ls=0.0, z=20,
            style='transform-origin:0 100%')
    for k, (yy, sy) in enumerate(((21, 1.34), (14, 1.27), (8, 1.11), (4, 1.09), (2, 1.05), (1, 1.01), (0, 1.0))):
        sc.set('#s9-17-t', l17 + 2 + k, {'y': yy, 'scaleY': sy})
    # "he decides": the simulator as 1-bit dither on twos, white glitch rectangles
    sc.video('s9-sim', 'assets/clips/s9_sim_dither2.mp4', 18, 18, media_start=0.2)   # 1-bit figure on black
    for k, (f, x, y, w, h) in enumerate(((21, 1240, 120, 300, 40), (25, 220, 700, 420, 30), (29, 1300, 820, 180, 60),
                                         (33, 600, 160, 240, 34))):
        sc.clip(f's9-gl{k}', f, 1, f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;'
                                   f'background:#f2f2f2"></div>', z=15)
    cap_line(sc, 's9-a', [71, 72], 36)
    # a row of 8 clones going from 1-bit white to colour, left to right on twos; white inversions
    l_row = 36
    xs = [round(960 + (i - 3.5) * 165 - 105) for i in range(8)]
    for i in range(8):
        smear_filter(sc, f's9-mb{i}')
        sc.img(f's9-cl{i}', f'assets/img/s9_clone_{i}.png', l_row + 2 * i, 89 - l_row - 2 * i, x=xs[i], y=240, w=210,
               h=235, z=10 + i, inner_style=f'transform-origin:{xs[i] + 105}px 357px;filter:url(#s9-mb{i})')
    sc.flash_negative('s9-inv1', 42, 2)
    sc.flash_negative('s9-inv2', 46, 2)
    cap_line(sc, 's9-b', [73, 74, 75, 76, 77, 78], sc.lw(79))
    # "sucks": the clones are knocked out of frame (precomputed rigid bodies, smeared along their speed); the word
    # lands 3x tall and squashes to normal by the 6th frame, then erodes from the left into blocks
    ls_ = sc.lw(79)
    frames = phys['frames'][:89 - ls_]
    for f, fr in enumerate(frames):
        for i, b in enumerate(fr):
            sc.set(f'#s9-cl{i}-in', ls_ + f, {'x': b['x'], 'y': b['y'], 'rotation': b['rz'], 'rotationX': b['rx'],
                                              'rotationY': b['ry'], 'transformPerspective': 1200})
    for i in range(8):
        vel = []
        for f in range(len(frames)):
            p0 = frames[f - 1][i] if f else {'x': 0, 'y': 0}
            vel.append((frames[f][i]['x'] - p0['x'], frames[f][i]['y'] - p0['y']))
        smear_steps(sc, f's9-mb{i}', ls_, vel)
    size, base = 330, 640
    wsx = tw('sucks', size, ls=HERO_LS)
    xs0 = round(960 - wsx / 2)
    sc.text('s9-sucks', ls_, 89 - ls_, 'sucks', xs0, base=base, size=size, ls=HERO_LS, z=30,
            style=f'transform-origin:50% {(BASEL["HN Medium"] - 0.26) * size:.0f}px')
    sc.steps('#s9-sucks-t', ls_, [{'scaleY': 3.0}] * 3 + [{'scaleY': 1.7}, {'scaleY': 1.25}, {'scaleY': 1.08},
                                                           {'scaleY': 1.0}])
    cells = ''
    top = base - 0.76 * size
    for r in range(5):
        for c in range(24):
            cells += (f'<div class="s9e s9e{c // 3}" style="position:absolute;'
                      f'left:{xs0 - 10 + c * (wsx + 20) / 24:.0f}px;top:{top + r * 0.9 * size / 5:.0f}px;'
                      f'width:{(wsx + 20) / 24 + 1:.0f}px;height:{0.9 * size / 5 + 1:.0f}px;background:{BLACK};'
                      f'opacity:0"></div>')
    sc.clip('s9-erode', ls_ + 9, 89 - ls_ - 9, cells, z=31, attrs='data-layout-allow-occlusion')
    for k in range(8):
        sc.set(f'#s9-erode .s9e{k}', ls_ + 9 + k, {'opacity': 1})
    return sc


# ===================================================================== S10 Oculus (film f690-776)
def s10():
    sc = Scene('s10', 690, 777)
    # the forge (Iron Man's cave): the hammer, the sparks; young Palmer with his prototype. Still frames.
    l_in = sc.lw(85)                                   # "in": the garage line and the prototype shot
    sc.video('s10-ham', 'assets/clips/s10_hammer.mp4', 0, 12, media_start=0.05)
    sc.video('s10-spk', 'assets/clips/s10_sparks.mp4', 12, l_in - 12, media_start=0.3)
    sc.video('s10-pro', 'assets/clips/s10_proto.mp4', l_in, 46 - l_in, media_start=0.0)
    cap_line(sc, 's10-a', [80, 81, 82, 83, 84], l_in)
    cap_line(sc, 's10-b', [85, 86, 87, 88], 46)
    # black: a cool dot where the logo will be; on "Oculus" the mark grows out of it and the letters build one a
    # frame (the reference's Windows logo, pane by pane); "Rift"; then a flash
    lo, lr = sc.lw(89), sc.lw(90)
    svg = open(os.path.join(ROOT, 'assets', 'img', 'oculus_white.svg')).read()
    svg = svg[svg.index('<svg'):]
    svg = svg.replace('<svg', '<svg viewBox="0 0 986.2 212.38" width="740" height="159" ', 1).replace('id="',
                                                                                                    'id="s10-')
    lx, ly, lw_, lh = 590, 460, 740, 159
    mark_cx, mark_cy = lx + 352 / 986.2 * lw_ / 2, ly + lh / 2
    glow = 'drop-shadow(0 0 14px rgba(150,205,255,0.85)) drop-shadow(0 0 40px rgba(120,190,255,0.5))'
    sc.clip('s10-dot', 50, lo - 50, f'<div style="position:absolute;left:{mark_cx - 9:.0f}px;top:{mark_cy - 9:.0f}px;'
                                    f'width:18px;height:18px;border-radius:9px;background:#dff1ff;'
                                    f'box-shadow:0 0 22px 8px rgba(140,200,255,0.8)"></div>', z=20)
    sc.clip('s10-logo', lo, 87 - lo, f'<div id="s10-logo-t" style="position:absolute;left:{lx}px;top:{ly}px;'
                                     f'width:{lw_}px;height:{lh}px;filter:{glow}">{svg}</div>', z=20)
    parts = ['#s10-path43', '#s10-path41', '#s10-path49', '#s10-path53', '#s10-logo-t rect', '#s10-path45',
             '#s10-path47']
    for sel in parts:
        sc.set(sel, lo, {'opacity': 0})
    sc.set('#s10-path43', lo, {'opacity': 1, 'scale': 0.3, 'transformOrigin': '50% 50%'})
    sc.set('#s10-path43', lo + 1, {'scale': 0.7})
    sc.set('#s10-path43', lo + 2, {'scale': 1.0})
    for k, sel in enumerate(parts[1:]):
        sc.set(sel, lo + 2 + k, {'opacity': 1})
    sc.text('s10-rift', lr, 87 - lr, word(90), 960, base=CAP_BASE + 150, z=21, anchor='center')
    # the end (the user's call: no light rays, a flash): one full white frame, one overexposed frame, then black
    sc.solid('s10-flash', 84, 1, '#ffffff', z=60)
    sc.flash_high('s10-hot', 85, 1, color='#e6e6e2')
    sc.solid('s10-end', 86, 1, BLACK, z=60)
    return sc


SCENES = [s2, s3, s4, s5, s6, s7, s8, s9, s10]
