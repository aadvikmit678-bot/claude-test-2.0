"""The reference's card carousel (ref f943-1221), shared by the picture bake (prep5.py) and the type (scenes3.py).

Measured edge by edge: card 1 rises from the frame's foot and settles full width (x 63-1858, y 60-898, radius 16);
card 2 slides in from the right while card 1 narrows (63-946 | 978-1859); card 3 does the same and the three
re-flow into columns (63-644 | 669-1251 | 1275-1858). Progress per frame: a slow start, a fast middle, a long settle.
"""
L, R, TOP, BOT, RAD = 62, 1858, 59, 897, 16
P_RISE = [0.0, 0.023, 0.099, 0.251, 0.594, 0.746, 0.822, 0.873, 0.933, 0.953, 0.968, 0.979, 0.987, 0.993, 1.0]
P_TWO = [0.0, 0.007, 0.026, 0.038, 0.053, 0.071, 0.094, 0.123, 0.160, 0.214, 0.302, 0.496, 0.689, 0.777, 0.831,
         0.899, 0.922, 0.940, 0.955, 0.967, 0.977, 0.985, 0.992, 1.0]
P_THREE = [0.0, 0.035, 0.086, 0.165, 0.334, 0.647, 0.772, 0.838, 0.883, 0.914, 0.937, 0.955, 0.980, 0.988, 0.993,
           0.997, 1.0]
W2 = (R - L - 30) / 2
W3 = (R - L - 2 * 26) / 3


def prog(keys, i):
    return 0.0 if i < 0 else keys[min(int(i), len(keys) - 1)]


def layout(lf, a_rise, a_two, a_three):
    """at local frame lf: (card 1's drop below its place, [(left, right) of each card])"""
    p1, p2, p3 = prog(P_RISE, lf - a_rise), prog(P_TWO, lf - a_two), prog(P_THREE, lf - a_three)
    r1 = R - (R - (L + W2)) * p2 - (W2 - W3) * p3
    l2 = r1 + (80 - 50 * p2) - 4 * p3
    r2 = l2 + W2 - (W2 - W3) * p3
    l3 = r2 + 80 - 54 * p3
    r3 = l3 + W3
    return (1 - p1) * (1080 - TOP), [(L, r1), (l2, r2), (l3, r3)]
