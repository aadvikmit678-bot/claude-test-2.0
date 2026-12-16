"""v17: the clips for "he's headed to the beach" (S2, film f120-157), in its three versions.

The user on v16: the beach frame "is very very bad". Three versions:
- squares: their reference Dc803cWhYln (5.6-8.0 s): four squares, the camera pushing into one after another. The
  squares are four shots nobody else in the film uses: Palmer walking up to his beach house with Emily Chang (The
  Circuit 368.75 s, its shot 368.15-370.84), Palmer on his boat's deck against the sky (The Circuit 1620.3 s, its shot
  1617.46-1623.5), Palmer on a stage in a Hawaiian shirt (The Circuit 366.2 s, shot 366.11-368.15), and a real beach.
  The line stays v16's, dark ink (the user: "Typography should be original only"), so the top two squares are chosen
  and framed for it to read where it crosses them (measured frame by frame on the camera's path: the ink's contrast
  with what is under each word): the walk framed so his words fall on the street and the cars beside the two of
  them, not on Emily's navy sweater; the deck close so the words are on the sky, Palmer's face at the right edge
  (his floral shirt at BlueChip, v17's first try, put "to the" on a black factory).
- split: their reference Dg-fjk4o3X1 (4.2-5.2 s): Palmer's cut-out on the plain ground, then the frame divides and
  the beach pans smoothly on the right half.
- clip: the user's own clip (uploaded with v17: Palmer walking a beach, a coconut in his hand; 1920x1080, 24 fps, 73
  frames, one shot), as it is: palmer-src/user_v17/beach_walk_hf.mp4, without its sound.
The beach: "Plage d'Isola Rossa - 2017 - vagues" by Benoit Prieur, Wikimedia Commons, CC0 (palmer-src/stock, with
CREDITS.json); a locked-off phone shot, steady to 0.2 px, so its pan is ours: an even, eased crop move.

    python3 -I tools/prep10.py
"""
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
REPO = os.path.abspath(os.path.join(ROOT, '..'))
K = os.path.join(REPO, 'palmer-src', 'k')
BEACH = os.path.join(REPO, 'palmer-src', 'stock', 'isola_rossa_2017_vagues.webm')
CLIPS = os.path.join(ROOT, 'assets', 'clips')
SQ_W, SQ_H = 1536, 864          # a square at the camera's deepest push (1.6 x 960x540): sharp when pushed in
SQ_DUR = 1.75                   # the scene's 38 frames and a little more
CIR = (0, 108, 1728, 972)       # The Circuit without its channel mark (top right)
SQUARES = {   # name -> (source, from s, crop (x, y, w, h) or None)
    'tl': (os.path.join(K, 'circuit.mp4'), 368.75, (175, 200, 1555, 875)),   # walking up to his house: "he's headed"
    'tr': (os.path.join(K, 'circuit.mp4'), 1620.3, (0, 0, 1210, 680)),       # on his boat, the sky: "to the"
    'bl': (os.path.join(K, 'circuit.mp4'), 366.2, CIR),       # on a stage, Hawaiian shirt (seen when the grid is whole)
    'br': (BEACH, 20.0, None),                                # the beach: "beach"
}
BEACH_FROM, PAN_DUR, PAN_X = 20.0, 1.4, (400, 640)    # the split's right half: 960x1080 of the shot, panned 240 px
USER_BEACH = os.path.join(REPO, 'palmer-src', 'user_v17', 'beach_walk_hf.mp4')


def run(args):
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + args, check=True)


def enc(out):
    return ['-an', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]


def squares():
    for name, (src, t0, crop) in SQUARES.items():
        vf = 'fps=24'
        if crop:
            x, y, w, h = crop
            vf += f',crop={w}:{h}:{x}:{y}'
        vf += f',scale={SQ_W}:{SQ_H}:flags=lanczos,setsar=1'
        out = os.path.join(CLIPS, f's2_sq_{name}.mp4')
        run(['-ss', f'{t0:.3f}', '-i', src, '-t', f'{SQ_DUR}', '-vf', vf] + enc(out))
        print('wrote', out)


def beach_pan():
    """the split's right half: the beach panning smoothly (sine ease in and out), 960x1080 at 1:1"""
    x0, x1 = PAN_X
    xe = f"{x0}+{x1 - x0}*(0.5-0.5*cos(PI*t/{PAN_DUR}))"
    out = os.path.join(CLIPS, 's2_beach_pan.mp4')
    run(['-ss', f'{BEACH_FROM:.3f}', '-i', BEACH, '-t', f'{PAN_DUR}', '-vf',
         f"fps=24,crop=960:1080:x='{xe}':y=0,setsar=1"] + enc(out))
    print('wrote', out)


def user_beach():
    """the user's clip, whole and as it is (its colour tags kept: BT.709 with the sRGB curve), without its sound"""
    out = os.path.join(CLIPS, 's2_user_beach.mp4')
    run(['-i', USER_BEACH, '-vf', 'fps=24,setsar=1', '-colorspace', 'bt709', '-color_primaries', 'bt709',
         '-color_trc', 'iec61966-2-1', '-color_range', 'tv'] + enc(out))
    print('wrote', out)


if __name__ == '__main__':
    squares()
    beach_pan()
    user_beach()
