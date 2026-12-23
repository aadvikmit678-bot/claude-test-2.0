"""The camera of part 2 (film frames 414-632, 30 fps), one path shared by the pictures (prep_d.py) and the type (build_b.py),
so everything in the frame moves as one.     python3 -I tools/motion_b.py   prints its speed, frame by frame

Measured off reel DhBNYoMzA9C, frame to frame: every shot starts at full speed on its first frame and slows on a long tail
(65 42 36 29 22 20 | 15 13 11 12 10 10 | 7 6 6 5 3 3 px a frame at 24 fps: ONE slide through three pictures), it never lands and
stops; slides go left; pull-backs run at -16..-19 % a frame straight through a cut; the pages share one slow push of +0.9 % a frame."""
import math
import numpy as np
from scipy.interpolate import CubicSpline

SHUT = .62
def kick(k, A, t1=4.2, t2=11.0, w=.70):          # what is left of a slide, k frames after its cut
    v = A * (w / t1 + (1 - w) / t2); return A - v * k if k < 0 else A * (w * math.exp(-k / t1) + (1 - w) * math.exp(-k / t2))
def whip(k, B, t=2.2): return B * (1 - k / t) if k < 0 else B * math.exp(-k / t)     # the way already gone, k frames before the cut

# ---- "Back in 2002"  414-453: the four pictures, then five full ones on one slide; the number stands, and leaves with them
grid = lambda n: kick(n - 414, 250)
pics = lambda n: kick(n - 426, 330) - whip(453 - n, 220)
# v6 (the user: "Back in 2002 written like version 5, but in white glow font"): the number glides in from the left on that reel's long tail
# (reel DhOLgC5NHF6, 30.75-31.4 s), and is still creeping when the whip takes it away with the pictures
glide = lambda n: -(1053 * .8937 ** (n - 428) + 333 * math.exp(-(n - 428) / 2))
year = lambda n: glide(n) - (whip(453 - n, 220) if n > 443 else 0.0)
# ---- "this college dropout"  453-485   one slide; no zoom on him
bear = lambda n: kick(n - 453, 500) - whip(485 - n, 220)
# ---- "walks"  485-493
hall = lambda n: kick(n - 485, 420, 3.4, 10)
# ---- "into Roc-A-Fella"  493-517   one push through the six pages
page = lambda n: math.exp(.0062 * (n - 505))
# v7 (the user: "into much closer to Roc-A-Fella", "blur the surroundings", "2, 3 more"): nine pages, getting shorter; the two words stand side by side in
# one place and at one size on all of them (as "podcast" does in the reference), so the pages change behind them. first frame, look
PAGES = [(493, 'term'), (496, 'dark'), (499, 'light'), (502, 'light'), (505, 'term'), (508, 'dark'), (510, 'light'), (512, 'dark'), (514, 'dark')]
PHRASE = dict(base=598, into=(362, 158), name=(646, 912))        # baseline; "into": pen x, size; the name: pen x, width
# ---- "in a"  517-524   already pulling back
closet = lambda n: 1.24 * math.exp(-.031 * (n - 517))
# ---- "pink polo in front of street guys"  524-577   one move: back from him, along the wall, to them, and away
# back from him, along the wall, to them. The camera never pushes in: it goes back all the way, faster again into the next shot's pull-back
_d = CubicSpline([520, 524, 533, 542, 549, 553, 557, 561, 565, 569, 573, 575, 577, 578], [-.386, -.262, .017, .296, .500, .590, .640, .664, .678, .690, .714, .757, .860, .930])
_x = CubicSpline([520, 524, 533, 542, 545, 549, 553, 557, 561, 565, 569, 573, 577, 578], [0, 0, 0, 0, 0, 110, 540, 1270, 1880, 2170, 2275, 2318, 2334, 2336])
_y = CubicSpline([520, 524, 533, 542, 549, 553, 557, 561, 565, 569, 573, 577, 578], [72, 65, 36, 25, 55, 92, 108, 100, 80, 66, 60, 60, 60])
def wall(n): return math.exp(float(_d(n))), max(0.0, float(_x(n))) if n > 544 else 0.0, float(_y(n))       # distance, centre x, y (a picture 1920 wide fills the frame at distance 1)
# ---- "who want his"  577-590   "beats"  590-605   "not"  605-612   "him"  612-632: pull-backs, each from full speed
two = lambda n: math.exp(.56 * .82 ** max(-1.5, n - 577))
keys = lambda n: math.exp(.62 * .835 ** max(-1.5, n - 590))
him = lambda n: math.exp(.30 * .87 ** max(-1.5, n - 605))       # v7: one shot from "not" on, no white page


def about(z, X=0.0, Y=0.0): return z, X, Y                # screen = 960 + (p - 960) z + X, the same for y about 540
def wall_cam(n): D, x, y = wall(n); return 1 / D, -x / D, -y / D


if __name__ == '__main__':
    def row(name, f, a, b, log=False): print(f'{name:7s}', ' '.join((f'{(f(n) / f(n - 1) - 1) * 100:+.1f}%' if log else f'{f(n) - f(n - 1):+.0f}') for n in range(a + 1, b)))
    row('grid', grid, 414, 426); row('pics', pics, 426, 453); row('bear', bear, 453, 485); row('hall', hall, 485, 493); row('page', page, 493, 517, True); row('closet', closet, 517, 524, True)
    row('wall z', lambda n: 1 / wall(n)[0], 524, 577, True); print('wall x', ' '.join(f'{-(wall(n)[1] - wall(n - 1)[1]) / wall(n)[0]:+.0f}' for n in range(525, 577))); print('wall D', ' '.join(f'{wall(n)[0]:.2f}' for n in range(524, 577, 3)), '| x', ' '.join(f'{wall(n)[1]:.0f}' for n in range(524, 577, 3)))
    row('two', two, 577, 590, True); row('keys', keys, 590, 605, True); row('him', him, 605, 632, True)
