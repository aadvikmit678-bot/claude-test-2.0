#!/usr/bin/env python3
"""Match each shot's look to the reference shot it replaces.

    python3 tools/calibrate.py --match    fit tone curves per shot (ungraded clip -> reference shot), write tools/grades.json
    python3 tools/calibrate.py --report   snapshot every shot next to the reference and print brightness / colour
    python3 tools/calibrate.py --nudge    like --report, then add a damped exposure nudge per shot
    python3 tools/calibrate.py --intro    fit the --long intro shots to the reference's black and white open (pooled)

--match: for every shot, the ungraded conformed frame at the shot's middle reference frame and that reference frame
(both with the type areas masked) are compared quantile by quantile: per colour channel for colour shots (this carries
the reference's tone AND its colour: the strobe's blue and red versions, the teal of the second half), on luma for the
black-and-white open. The curve goes 85% of the way, its slope is clamped, and its ends follow the reference's black
and white points. The curves are HyperFrames' own `curves` grading (master / red / green / blue), applied by build.py.
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "pulkit-broll", "tools"))
import make_video as mv

REF_FPS = 24
REF = os.path.join(HERE, ".cache", "ref.mp4")
Q = [0.02, 0.1, 0.25, 0.5, 0.75, 0.9, 0.98]
ALPHA = 0.85
INTRO_ALPHA, INTRO_MAX_SLOPE = 0.8, 1.5                    # --intro: a little lighter than the open, no steep steps
ALPHA_LOOK = {"blue": 1.0, "red": 1.0, "dark": 1.0, "day": 0.9, "bw": 0.9, "night": 0.9}   # the strobe goes all the way


def mask(shape):
    m = np.ones(shape[:2], bool)
    for x0, y0, x1, y1 in ((380, 240, 580, 310), (75, 140, 360, 280), (50, 185, 360, 350)):   # the type, at 960x540
        m[y0:y1, x0:x1] = False
    return m


def frame_at(path, t):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.4f}", "-i", path, "-frames:v", "1", "-vf", "scale=960:540",
                       "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    from io import BytesIO
    return np.asarray(Image.open(BytesIO(p.stdout)).convert("RGB")).astype(float) / 255


def lin(a):
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def fit_curve(src, ref, alpha=ALPHA):
    """Quantile-matched tone curve src -> ref (display values), damped and with clamped slopes; <= 9 points."""
    xs = np.quantile(src, Q)
    ys = np.quantile(ref, Q)
    ys = xs + alpha * (ys - xs)
    y0 = alpha * np.quantile(ref, 0.005)
    y1 = 1 - alpha * (1 - np.quantile(ref, 0.998))
    pts = [(0.0, float(y0))]
    for x, y in zip(xs, ys):
        if x - pts[-1][0] < 0.015 or x > 0.985:
            continue
        pts.append((float(x), float(y)))
    pts.append((1.0, float(max(y1, pts[-1][1] + 0.02))))
    out = [pts[0]]                                             # monotone, slopes within [0.12, 4]
    for x, y in pts[1:]:
        px, py = out[-1]
        dx = x - px
        y = min(max(y, py + 0.12 * dx), py + 4.0 * dx, 1.0)
        out.append((x, y))
    return [[round(x, 4), round(y, 4)] for x, y in out]


def apply_curve(v, pts):
    xs, ys = zip(*pts)
    return np.interp(v, xs, ys)


def shot_times(sl):
    shots = sl["shots"]
    ends = [s["from"] for s in shots[1:]] + [sl["end_frame"]]
    out = []
    for s, e in zip(shots, ends):
        a, b = s["from"] + s.get("neg_head", 0), e - s.get("neg_tail", 0)
        if s.get("flicker"):
            b = s["flicker"][0][0]
        mid = (a + b - 1) // 2
        out.append((s, mid, (mid + 0.5) / REF_FPS))
    return out


def match(sl, gr):
    conf = json.load(open(os.path.join(HERE, ".cache", "conform.json")))
    for k, (s, mid, t) in enumerate(shot_times(sl), 1):
        clip = os.path.join(HERE, "assets", "clips", f"s{k:02d}.mp4")
        ours = frame_at(clip, conf[f"s{k:02d}"]["pre"] + (mid + 0.5 - s["from"]) / REF_FPS)
        ref = frame_at(REF, t)
        m = mask(ours.shape)
        tune = gr["shots"].setdefault(str(k), {})
        for key in ("exposure", "temperature", "tint"):
            tune.pop(key, None)
        if s["look"] == "natural":
            continue
        if s["look"] == "bw":
            lo = (ours[m] * [0.2126, 0.7152, 0.0722]).sum(1)
            lr = (ref[m] * [0.2126, 0.7152, 0.0722]).sum(1)
            tune["curves"] = {"master": fit_curve(lo, lr, ALPHA_LOOK.get("bw", ALPHA))}
            sim = apply_curve(lo, tune["curves"]["master"])
            print(f"{k:3d} bw    luma {lo.mean():.3f} -> {sim.mean():.3f} (ref {lr.mean():.3f})")
        else:
            a = ALPHA_LOOK.get(s["look"], ALPHA)
            tune["curves"] = {c: fit_curve(ours[m][:, i], ref[m][:, i], a) for i, c in enumerate(("red", "green", "blue"))}
            sim = np.stack([apply_curve(ours[m][:, i], tune["curves"][c]) for i, c in enumerate(("red", "green", "blue"))], 1)
            print(f"{k:3d} {s['look']:5} rgb {np.round(ours[m].mean(0), 3)} -> {np.round(sim.mean(0), 3)} "
                  f"(ref {np.round(ref[m].mean(0), 3)})")


def natural(sl, gr):
    """The house B-roll grade's own balance (pulkit-broll make_video.shot_grade): exposure and highlights from the shot's
    measured brightness. Shots of one locked-off take share one value, so its jump cuts match exactly."""
    conf = json.load(open(os.path.join(HERE, ".cache", "conform.json")))
    lum = {}
    for k, (s, mid, t) in enumerate(shot_times(sl), 1):
        if s["look"] != "natural":
            continue
        fr = frame_at(os.path.join(HERE, "assets", "clips", f"s{k:02d}.mp4"), conf[f"s{k:02d}"]["pre"] + (mid + 0.5 - s["from"]) / REF_FPS)
        lum[k] = (s["seg"], float((fr * [0.2126, 0.7152, 0.0722]).sum(2).mean() * 255))
    groups = {}
    for k, (seg, l) in lum.items():
        groups.setdefault(seg, []).append(l)
    for k, (seg, l) in lum.items():
        mean = sum(groups[seg]) / len(groups[seg]) if seg.startswith("kitchen-") else l
        exp = max(-0.45, min(0.08, math.log2(100 / max(mean, 20)) * 0.55))
        hl = -0.22 - 0.25 * max(0.0, min(1.0, (mean - 90) / 80))
        gr["shots"][str(k)] = {"exposure": round(exp, 3), "highlights": round(hl, 3)}
        print(f"{k:3d} {seg:26s} luma {l:6.1f}  (used {mean:6.1f})  exposure {exp:+.3f}  highlights {hl:+.3f}")


def intro(sl, gr):
    """The --long intro shots have no reference shot of their own: each black and white one is fitted (luma, as in --match)
    to the pooled tone of the reference's black and white open, so the intro cuts into "if" in the same look. Stored in
    grades.json under "i1", "i2", ... (build.py looks the intro shots up by those keys). Build with --long first."""
    conf = json.load(open(os.path.join(HERE, ".cache", "conform.json")))
    w = [0.2126, 0.7152, 0.0722]
    pooled = []
    for s, mid, t in shot_times(sl):
        if s["look"] == "bw":
            ref = frame_at(REF, t)
            pooled.append((ref[mask(ref.shape)] * w).sum(1))
    pooled = np.concatenate(pooled)
    shots = sl.get("intro", {}).get("shots", [])
    ends = [s["from"] for s in shots[1:]] + [0]
    for j, (s, e) in enumerate(zip(shots, ends), 1):
        name = f"si{j}"
        if s["look"] != "bw" or name not in conf:
            continue
        mid = (s["from"] + e - 1) // 2
        ours = frame_at(os.path.join(HERE, "assets", "clips", name + ".mp4"), conf[name]["pre"] + (mid + 0.5 - s["from"]) / REF_FPS)
        lo = (ours[mask(ours.shape)] * w).sum(1)
        curve = fit_curve(lo, pooled, INTRO_ALPHA)
        for i in range(1, len(curve)):                            # gentle: a steep step would turn a bright wall blotchy
            curve[i][1] = round(min(curve[i][1], curve[i - 1][1] + INTRO_MAX_SLOPE * (curve[i][0] - curve[i - 1][0])), 4)
        gr["shots"][f"i{j}"] = {"curves": {"master": curve}}
        print(f" i{j} bw    luma {lo.mean():.3f} -> {apply_curve(lo, curve).mean():.3f} (reference open {pooled.mean():.3f})")


def report(sl, gr, nudge):
    times = shot_times(sl)
    out = os.path.join(HERE, "snapshots", "calibrate")
    r = mv.run(mv.hf_cmd() + ["snapshot", "--at", ",".join(f"{t:.4f}" for _, _, t in times), "--no-end", "--against", REF,
                              "-o", out], cwd=HERE)
    if r.returncode:
        sys.exit("snapshot failed:\n" + r.stdout[-1500:] + r.stderr[-1500:])
    files = sorted(os.listdir(out))
    print(f"{'shot':>4} {'look':6} {'t':>6}  {'ours':>6} {'ref':>6} {'dEV':>6}   rgb ours / ref")
    for k, (s, mid, t) in enumerate(times, 1):
        tag = f"{k - 1:02d}-at-"
        fo = [f for f in files if f.startswith("frame-" + tag) and f.endswith(".png")]
        fr = [f for f in files if f.startswith("ref-" + tag) and f.endswith(".png")]
        a = np.asarray(Image.open(os.path.join(out, fo[0])).convert("RGB").resize((960, 540))).astype(float) / 255
        b = np.asarray(Image.open(os.path.join(out, fr[0])).convert("RGB").resize((960, 540))).astype(float) / 255
        m = mask(a.shape)
        w = [0.2126, 0.7152, 0.0722]
        la, lb = (lin(a[m]) * w).sum(1).mean(), (lin(b[m]) * w).sum(1).mean()
        dev = math.log2(max(lb, 1e-4) / max(la, 1e-4))
        print(f"{k:4d} {s['look']:6} {t:6.3f}  {(a[m] * w).sum(1).mean():6.3f} {(b[m] * w).sum(1).mean():6.3f} {dev:+6.2f}   "
              f"{np.round(a[m].mean(0), 3)} / {np.round(b[m].mean(0), 3)}")
        if nudge:
            tune = gr["shots"].setdefault(str(k), {})
            tune["exposure"] = round(max(-1.0, min(1.0, tune.get("exposure", 0.0) + 0.6 * dev)), 3)


def main():
    sl = json.load(open(os.path.join(HERE, "tools", "shotlist.json")))
    gp = os.path.join(HERE, "tools", "grades.json")
    gr = json.load(open(gp))
    if "--match" in sys.argv:
        match(sl, gr)
    if "--natural" in sys.argv:
        natural(sl, gr)
    if "--intro" in sys.argv:
        intro(sl, gr)
    if "--report" in sys.argv or "--nudge" in sys.argv:
        report(sl, gr, "--nudge" in sys.argv)
    if any(a in sys.argv for a in ("--match", "--nudge", "--natural", "--intro")):
        json.dump(gr, open(gp, "w"), indent=1)
        print("updated", gp)


if __name__ == "__main__":
    main()
