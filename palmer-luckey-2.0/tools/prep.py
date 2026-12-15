"""Cut every shot of the 30 s edit from the raw sources, crop out channel bugs and burned text, conform to
1920x1080 at 24 fps, bake its look, and make the cut-outs and the special frames.

    python3 -I tools/prep.py            # every clip (skips ones already made; --force to remake)
    python3 -I tools/prep.py cuts       # the cut-outs (hyperframes remove-background, then the yellow outline)
    python3 -I tools/prep.py fx         # pixel mosaic, silhouettes, glitch blocks, headline pages, icons

Sources: ../palmer-src (the Drive folders "Palmer Lucky" and "Jamie Dimon", and the user's ZIPs; git-ignored).
"""
import json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
SRC = os.path.abspath(os.path.join(ROOT, '..', 'palmer-src'))
K = os.path.join(SRC, 'k')
DIMON = os.path.join(SRC, 'dimon', 'raw')
ZIPS = os.path.join(SRC, 'user_zips')
CLIPS = os.path.join(ROOT, 'assets', 'clips')
CUT = os.path.join(ROOT, 'assets', 'cut')
IMG = os.path.join(ROOT, 'assets', 'img')
WORK = os.path.join(SRC, 'work2')
for d in (CLIPS, CUT, IMG, WORK):
    os.makedirs(d, exist_ok=True)
FORCE = '--force' in sys.argv
FPS = 24
# the film renders at 60 fps: sources shot at 30 / 25 fps keep their own rate (no cut-out depends on them; s1_a and
# s8_arms stay at 24 with their cut-outs and baked frames)
NATIVE = {'s1_b': 30, 's7_taxi': 30, 's7_fly': 30, 's3_sign': 30, 's3_shirt': 25, 's3_sh': 30, 's3_sh_bw': 30}

M_OPP = os.path.join(DIMON, 'Black ROCK LARRY FINK', 'cinematic',
                     '💻🚀 Create Opportunities, Not Excuses  Online Income & Success Mindset [0-13.7s].mp4')
M_COUNT = os.path.join(DIMON, 'money', 'pinterest videos',
                       'From Klickpin.com- Try these 11 Classy side hustle ideas that can help you create a more '
                       'curated classy and Pinterest-worthy result for beginners.mp4')

LOOK = {
    None: '',
    'vig': 'vignette=angle=0.5',
    'bw': 'format=gray,eq=contrast=1.12:brightness=-0.02,format=yuv420p',
    'money': 'eq=saturation=0.38:contrast=1.1:brightness=-0.03,colorbalance=rs=-0.05:gs=0.05:bs=0.03:rm=-0.04:gm=0.03,'
             'gblur=sigma=1.3,vignette=angle=0.75',
    'dark': 'eq=contrast=1.08:brightness=-0.02,vignette=angle=0.55',
    'dim80': "lutyuv=y='16+(val-16)*0.80'",      # a darker plate under thin white type
    'dim70': "lutyuv=y='16+(val-16)*0.70'",
}

# name: (source, in s, duration s, crop (x, y, w, h) in source px or None, look, speed)
SHOTS = {
    # S1 hook
    's1_a': (f'{K}/jakepaul.mp4', 239.20, 2.10, None, None, 1.0),          # Palmer, Roadrunner behind
    's1_b': (f'{K}/jakepaul.mp4', 142.00, 1.60, None, None, 1.0),          # arms crossed, looking up
    # S2 walk
    's2_walk': (f'{K}/circuit.mp4', 750.40, 3.20, (0, 108, 1728, 972), None, 1.0),
    's2_pent': (f'{K}/circuit.mp4', 488.00, 2.40, (300, 140, 1320, 742), 'bw', 1.0),
    's2_beach': (f'{K}/circuit.mp4', 301.00, 2.00, (0, 108, 1728, 972), None, 1.0),
    's2_car': (f'{K}/circuit.mp4', 303.60, 2.00, (0, 108, 1728, 972), None, 1.0),
    # S3 outfit (4:5 cards, 960x1200)
    's3_sign': (f'{K}/min60_auto.mp4', 618.90, 2.40, (440, 120, 740, 925), None, 1.0),
    's3_shorts': (f'{K}/circuit.mp4', 87.20, 2.40, (300, 330, 560, 700), None, 1.0),
    's3_shirt': (f'{K}/min60_putin.mp4', 56.00, 2.40, (560, 30, 840, 1050), None, 1.0),
    # S4 fired: Zuckerberg (The Social Network) at his desk, behind the Facebook wordmark; the crop drops the bug
    's4_social': (f'{K}/socialnet.mp4', 90.10, 0.60, (300, 0, 1620, 911), 'dark', 1.0),
    # S5 worth
    's5_hangar': (f'{K}/anduril_16.mp4', 5.60, 2.00, None, 'dark', 1.0),
    's5_money': (M_OPP, 3.45, 4.40, None, 'money', 1.0),
    's5_count': (M_COUNT, 0.70, 2.60, None, 'money', 1.0),
    # S6 kid
    # the Kickstarter face from 91.65 (cut to the soldering bench at 92.55); the crop drops WSJ's bug and lower third
    's6_kid': (f'{K}/wsj.mp4', 91.65, 2.60, (40, 170, 1312, 738), 'vig', 1.0),
    # v6 (the user's notes): S2 the plain walk at normal speed (the whole shot, 749.19-753.0); S3 cards: flip-flops in
    # the Shawn Ryan wide (192.57 cut in), shorts in the 60 Minutes studio portrait (83.7 cut in); S6 the 2012 bench
    # (92.54-94.04) for "So how does a kid who fixed broken"; S10 the 2012 Kickstarter clip (91.25-92.54), shot in his
    # workshop, for "in his parents' garage" (a real video, not the still)
    's2_walkn': (f'{K}/circuit.mp4', 749.30, 3.62, (0, 108, 1728, 972), None, 1.0),
    's3_ff': (f'{K}/zuck_fired.mp4', 192.62, 3.00, None, None, 1.0),
    # shorts (the user: the studio portrait left the card half black; a real video): TED, full body on stage, 4:47-4:50
    's3_sh': (f'{K}/ted.mp4', 287.00, 3.00, None, None, 1.0),
    's6_bench': (f'{K}/wsj.mp4', 92.56, 1.46, (40, 170, 1312, 738), 'vig', 1.0),
    's10_kick': (f'{K}/wsj.mp4', 91.27, 1.25, (40, 170, 1312, 738), 'vig', 1.0),
    # S7 jets
    's7_taxi': (f'{K}/jakepaul.mp4', 24.80, 0.50, None, None, 1.0),
    's7_fly': (f'{K}/jakepaul.mp4', 25.10, 0.80, None, None, 1.0),
    's7_takeoff': (f'{K}/secretlab.mp4', 176.10, 1.10, (0, 0, 1707, 960), None, 1.0),
    's7_apache': (f'{K}/fight_unfair.mp4', 19.00, 0.60, None, None, 1.0),
    's7_f16': (f'{K}/circuit.mp4', 938.20, 0.60, (0, 108, 1728, 972), None, 1.0),
    's7_ch53': (f'{K}/fight_unfair.mp4', 18.45, 0.50, None, None, 1.0),
    's7_tank': (f'{K}/fight_unfair.mp4', 19.95, 0.50, None, None, 1.0),
    's7_static': (f'{K}/fight_unfair.mp4', 16.75, 0.60, None, None, 1.0),
    # S8 name
    's8_arms': (f'{K}/jakepaul.mp4', 54.00, 2.10, None, None, 1.0),
    # S9 seventeen
    's9_sim': (f'{K}/circuit.mp4', 442.00, 1.80, (100, 150, 1600, 900), None, 1.0),
    # S10 Oculus
    's10_hammer': (f'{K}/ironman_cave.mp4', 6.55, 0.80, (492, 277, 2855, 1606), 'dark', 1.0),
    's10_sparks': (f'{K}/ironman_cave.mp4', 11.90, 0.80, (492, 277, 2855, 1606), 'dark', 1.0),
    's10_proto': (f'{K}/circuit.mp4', 314.60, 1.60, (0, 135, 1680, 945), None, 1.0),
}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f'FAILED: {" ".join(cmd)[:300]}\n{r.stderr[-1500:]}')
    return r


def is_hdr(src):
    """a PQ (HDR10) source, e.g. the Iron Man 4K clip: it must be tone-mapped, or the renderer promotes the whole
    film to HDR and drops every blend mode"""
    t = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_transfer',
                        '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip()
    return t in ('smpte2084', 'arib-std-b67')


TONEMAP = ('zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,'
           'zscale=t=bt709:m=bt709:r=tv,format=yuv420p')


def make_clip(name, spec, out_dir=CLIPS, size=None):
    src, t0, dur, crop, look, speed = spec
    out = os.path.join(out_dir, f'{name}.mp4')
    if os.path.exists(out) and not FORCE:
        return out
    if size is None:
        size = (960, 1200) if name.startswith('s3_') else (1920, 1080)
    vf = [TONEMAP] if is_hdr(src) else []
    if crop:
        x, y, w, h = crop
        vf.append(f'crop={w}:{h}:{x}:{y}')
    vf.append(f'scale={size[0]}:{size[1]}:flags=lanczos')
    if speed != 1.0:
        vf.append(f'setpts=PTS/{speed}')
    vf.append(f'fps={NATIVE.get(name, FPS)}')
    if LOOK.get(look):
        vf.append(LOOK[look])
    vf.append('format=yuv420p')
    run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t0:.3f}', '-t', f'{dur * speed:.3f}', '-i', src,
         '-vf', ','.join(vf), '-an', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-g', '12',
         '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
         '-movflags', '+faststart', out])
    return out


def clips():
    for name, spec in SHOTS.items():
        make_clip(name, spec)
        print('clip', name)
    # B&W plates for the cut-out scenes
    for name in ('s2_walk', 's8_arms', 's2_beach'):
        src, t0, dur, crop, look, speed = SHOTS[name]
        make_clip(name + '_bw', (src, t0, dur, crop, 'bw', speed))
        print('clip', name + '_bw')


# ----------------------------------------------------------------- cut-outs
def read_frames(path):
    import cv2
    cap = cv2.VideoCapture(path)
    out = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        out.append(f)
    return out


def read_alpha_webm(path):
    """RGBA frames of a VP9 alpha WebM (ffmpeg's libvpx-vp9 decoder keeps the alpha)."""
    w, h = 1920, 1080
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-c:v', 'libvpx-vp9', '-i', path, '-f', 'rawvideo',
                          '-pix_fmt', 'rgba', '-'], capture_output=True, check=True).stdout
    n = len(raw) // (w * h * 4)
    return np.frombuffer(raw, np.uint8)[: n * w * h * 4].reshape(n, h, w, 4)


def stepped_outline(alpha, step=6, grow=14):
    """The reference's outline: the matte pixelated in `step` px blocks, then grown by `grow` px (a square kernel
    keeps the staircase)."""
    import cv2
    h, w = alpha.shape
    small = cv2.resize(alpha, (w // step, h // step), interpolation=cv2.INTER_AREA)
    small = (small > 110).astype(np.uint8) * 255
    blocky = cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)
    k = np.ones((grow * 2 + 1, grow * 2 + 1), np.uint8)
    return cv2.dilate(blocky, k)


def cutout(name, keep=None, outline='#EDCA17'):
    """assets/cut/<name>.webm: the subject in colour over its yellow stepped outline, alpha = outline."""
    out = os.path.join(CUT, f'{name}.webm')
    if os.path.exists(out) and not FORCE:
        return out
    clip = os.path.join(CLIPS, f'{name}.mp4')
    raw_cut = os.path.join(WORK, f'{name}_raw.webm')
    if not os.path.exists(raw_cut) or FORCE:
        hf = ['node', os.path.join(ROOT, '..', '.claude', 'skills', 'hyperframes', 'scripts', 'plugin-cli.mjs')]
        run(hf + ['remove-background', clip, '-o', raw_cut, '--quality', 'best'])
    frames = read_alpha_webm(raw_cut)
    col = tuple(int(outline[i:i + 2], 16) for i in (1, 3, 5))
    seq = os.path.join(WORK, f'{name}_seq')
    os.makedirs(seq, exist_ok=True)
    import cv2
    for i, fr in enumerate(frames):
        a = fr[:, :, 3].copy()
        if keep is not None:  # keep only this x range (drop a second person)
            x0, x1 = keep
            a[:, :x0] = 0
            a[:, x1:] = 0
        ring = stepped_outline(a)
        rgba = np.zeros_like(fr)
        rgba[:, :, 0], rgba[:, :, 1], rgba[:, :, 2] = col
        rgba[:, :, 3] = ring
        sub = fr[:, :, :3].astype(np.float32)
        af = (a.astype(np.float32) / 255.0)[..., None]
        rgba[:, :, :3] = (sub * af + rgba[:, :, :3].astype(np.float32) * (1 - af)).astype(np.uint8)
        rgba[:, :, 3] = np.maximum(ring, a)
        cv2.imwrite(os.path.join(seq, f'{i:04d}.png'), cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA))
        # the plain subject (no outline) for type-behind scenes
    run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(seq, '%04d.png'),
         '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '18', '-row-mt', '1',
         '-auto-alt-ref', '0', out])
    return out


def subject_only(name, keep=None):
    """assets/cut/<name>_subj.webm: the subject alone (no outline), for type behind a person."""
    out = os.path.join(CUT, f'{name}_subj.webm')
    if os.path.exists(out) and not FORCE:
        return out
    raw_cut = os.path.join(WORK, f'{name}_raw.webm')
    if not os.path.exists(raw_cut):
        hf = ['node', os.path.join(ROOT, '..', '.claude', 'skills', 'hyperframes', 'scripts', 'plugin-cli.mjs')]
        run(hf + ['remove-background', os.path.join(CLIPS, f'{name}.mp4'), '-o', raw_cut, '--quality', 'best'])
    if keep is None:
        run(['ffmpeg', '-v', 'error', '-y', '-c:v', 'libvpx-vp9', '-i', raw_cut, '-c:v', 'libvpx-vp9',
             '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '18', '-auto-alt-ref', '0', out])
    return out


def cuts():
    cutout('s2_walk', keep=(0, 960))
    cutout('s8_arms')
    subject_only('s1_a')
    print('cuts done')


if __name__ == '__main__':
    what = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not what or 'clips' in what:
        clips()
    if 'cuts' in what:
        cuts()
