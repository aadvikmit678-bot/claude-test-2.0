"""SVG path data for the L01 opening's hand-drawn marks (compositions/l01-opening.html).

Prints, or with --into FILE replaces the tokens in FILE:
  __ELL_CENTER__  the ellipse's centre line (the draw-on mask runs along it)
  __ELL_FILL__    the ellipse as a filled stroke whose width swells and tapers, like a marker
  __GRID_FILL__   the 3x3 grid: two wobbly verticals, two horizontals (the top one rough, like a torn edge)
All in 1920x1080 frame pixels. Deterministic (seeded).
"""
import argparse
import math

import numpy as np


def ellipse(cx=386.0, cy=563.0, rx=292.0, ry=57.0, tilt_deg=-2.0, n=180):
    tilt = math.radians(tilt_deg)
    t0 = -1.35  # start: top, a little right of centre; drawn clockwise on screen
    t1 = t0 + 2 * math.pi + 0.42  # overshoot past the start, a little above it (the loop doesn't close)
    ts = np.linspace(t0, t1, n + 1)
    k = 1 + 0.022 * np.sin(3 * ts + 0.7) + 0.012 * np.sin(5 * ts + 1.3)
    x = rx * k * np.cos(ts)
    y = ry * k * np.sin(ts) - 9 * (ts - t0) / (2 * math.pi)
    xr = x * math.cos(tilt) - y * math.sin(tilt)
    yr = x * math.sin(tilt) + y * math.cos(tilt)
    return np.stack([cx + xr, cy + yr], 1)


def arclen(p):
    d = np.hypot(*np.diff(p, axis=0).T)
    return np.concatenate([[0], np.cumsum(d)])


def normals(p):
    g = np.gradient(p, axis=0)
    g /= np.hypot(g[:, 0], g[:, 1])[:, None] + 1e-9
    return np.stack([-g[:, 1], g[:, 0]], 1)


def ribbon(p, w):
    """Closed polygon of a stroke along p with per-point width w (round-ish ends from the taper)."""
    nrm = normals(p)
    a = p + nrm * (w[:, None] / 2)
    b = p - nrm * (w[:, None] / 2)
    pts = np.concatenate([a, b[::-1]])
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"


def line_d(p):
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in p)


def ellipse_paths():
    p = ellipse()
    s = arclen(p)
    u = s / s[-1]
    # marker pressure: thin touch-down, full in the run, lifting off at the end
    w = 1.2 + 4.0 * np.clip(np.sin(np.pi * np.clip(u * 1.08, 0, 1)) ** 0.5, 0, 1)
    w *= 1 + 0.12 * np.sin(u * 23.0 + 0.4)
    return line_d(p), ribbon(p, w), float(s[-1])


def grid_paths(seed=7):
    rng = np.random.default_rng(seed)
    out = []

    def wob(n, amp, freq):
        ph = rng.uniform(0, 2 * np.pi, 3)
        x = np.linspace(0, 1, n)
        return amp * (np.sin(2 * np.pi * freq * x + ph[0]) + 0.5 * np.sin(2 * np.pi * freq * 2.7 * x + ph[1])
                      + 0.25 * np.sin(2 * np.pi * freq * 7.3 * x + ph[2]))

    # verticals at x 620 and 1245, full height
    for x0 in (620.0, 1245.0):
        n = 120
        y = np.linspace(-10, 1090, n)
        x = x0 + wob(n, 0.9, 1.3)
        w = 1.9 + 0.5 * np.abs(wob(n, 1.0, 3.1))
        out.append(ribbon(np.stack([x, y], 1), w))
    # horizontal at y 698: thin
    n = 200
    x = np.linspace(-10, 1930, n)
    y = 698.0 + wob(n, 1.0, 1.1)
    w = 1.9 + 0.5 * np.abs(wob(n, 1.0, 2.9))
    out.append(ribbon(np.stack([x, y], 1), w))
    # horizontal at y 348: the rough one (a torn edge): heavier, with fine roughness
    n = 640
    x = np.linspace(-10, 1930, n)
    y = 348.0 + wob(n, 1.6, 0.9) + rng.normal(0, 0.35, n)
    w = 2.6 + 1.6 * np.abs(wob(n, 1.0, 5.0)) + np.abs(rng.normal(0, 0.45, n))
    out.append(ribbon(np.stack([x, y], 1), w))
    return " ".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--into", help="replace the tokens in this file")
    a = ap.parse_args()
    centre, fill, length = ellipse_paths()
    grid = grid_paths()
    if a.into:
        src = open(a.into).read()
        for tok, val in (("__ELL_CENTER__", centre), ("__ELL_FILL__", fill), ("__GRID_FILL__", grid),
                         ("__ELL_LEN__", f"{math.ceil(length) + 4}")):
            src = src.replace(tok, val)
        open(a.into, "w").write(src)
        print("wrote", a.into, "ellipse length", round(length, 1))
    else:
        print("ellipse length", round(length, 1))
        print(centre[:200], "...")


if __name__ == "__main__":
    main()
