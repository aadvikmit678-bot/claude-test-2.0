#!/usr/bin/env python3
"""Cut Pulkit's shots for one reel from the camera originals and light them for it.

    python3 -I tools/cut.py REEL_FOLDER ORIGINALS [--only s03,s06] [--relight-only]

Reads REEL_FOLDER/shots.json. For each shot:
  1. cut   work/raw/ID.mp4     the reel's own size and fps, Rec.709, silent, a few spare frames at the end
  2. matte work/matte/ID.mov   people cut out (hyperframes remove-background, local), only when the shot has "relight"
  3. light assets/clips/ID.mp4 what index.html plays

"tone" {level, gamma} on a shot that is not relit sets its brightness and contrast; tools/tone.py works it out from the reel.
"relight" turns a bright room into a dark one while the person stays lit, the way a colourist does it with windows:
  room     how much light is left on everything that is not a person (0.01 near black, 1 untouched)
  person   how much is left on the people
  face     {x, y, rx, ry, min}: the person's light falls off from this point to `min` of itself
  lights   [{x, y, rx, ry, gain}]: soft spots left on in the room (a screen, a lamp, a pool of light);
           x and y may be [first, last] to follow something that moves. For a screen use its corners instead:
           {keys: [[frame, [[x, y], [x, y], [x, y], [x, y]]], ...], gain, soft}
  hide     [{keys: ...}]: parts the cut-out took along that should go dark with the room (a mic, a chair)
  edge     how many pixels to pull the cut-out's edge in (default 4); a bright wall showing through hair is darkened too
  black    how much haze to take out of the person's darks (default 0.006)
All positions and sizes are fractions of the frame.
"""
import argparse, json, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

SPARE = 6
HF = ["node", os.path.expanduser("~/.claude/skills/hyperframes/scripts/plugin-cli.mjs")]
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "12", "-g", "12", "-color_range", "tv", "-colorspace", "bt709",
       "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart"]


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, **kw)


def probe(path):
    return json.loads(sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                          "stream=color_transfer,width,height,nb_read_packets", "-of", "json", str(path)], text=True).stdout)["streams"][0]


def cut(shot, cfg, src_dir, reel):
    src = src_dir / f"{shot['src']}.mp4"
    if not src.exists():
        return f"{shot['id']}: {src} is missing (fetch it with pulkit-broll/tools/fetch.cjs --original)"
    w, h = cfg["size"]; n = shot["to"] - shot["from"] + SPARE; step = shot.get("step", 1); zoom = shot.get("zoom", 1); chain = []
    if probe(src).get("color_transfer") == "arib-std-b67":
        chain.append("colorspace=all=bt709:iall=bt2020:itrc=bt709:fast=1")
    if step > 1:
        chain.append(f"select='not(mod(n\\,{step}))'")
    chain.append(f"setpts=N/{cfg['fps']}/TB")
    cw = f"(min(iw\\,ih*{w}/{h})/{zoom})"; ch = f"({cw}*{h}/{w})"
    chain.append(f"crop='{cw}':'{ch}':'min(max(iw*{shot.get('cx', .5)}-{cw}/2\\,0)\\,iw-{cw})':'min(max(ih*{shot.get('cy', .5)}-{ch}/2\\,0)\\,ih-{ch})'")
    chain.append(f"scale={w}:{h}:flags=lanczos")
    if shot.get("flip"):
        chain.append("hflip")
    chain.append("format=yuv420p")
    dst = reel / "work" / "raw" / f"{shot['id']}.mp4"
    r = sh(["ffmpeg", "-v", "error", "-y", "-ss", str(shot["in"]), "-i", str(src), "-an", "-vf", ",".join(chain),
            "-r", str(cfg["fps"]), "-frames:v", str(n), *ENC, str(dst)], text=True)
    if r.returncode:
        return f"{shot['id']}: {r.stderr.strip()[:300]}"
    got = int(probe(dst)["nb_read_packets"])
    return None if got >= n - SPARE else f"{shot['id']}: only {got} frames, needs {n - SPARE}"


def matte(shot, reel):
    raw, out = reel / "work/raw" / f"{shot['id']}.mp4", reel / "work/matte" / f"{shot['id']}.mov"
    if out.exists() and out.stat().st_mtime > raw.stat().st_mtime:
        return None
    r = sh([*HF, "remove-background", str(raw), "-o", str(out), "--json"], text=True)
    return None if out.exists() and r.returncode == 0 else f"{shot['id']}: cut-out failed: {(r.stderr or r.stdout)[-300:]}"


def shape(s, h, w, f):
    """A soft-edged polygon that follows its corners: keys = [[frame, [[x, y], ...]], ...]."""
    keys = s["keys"]; pts = np.array(keys[0][1] if f <= keys[0][0] else keys[-1][1], float)
    for (f0, p0), (f1, p1) in zip(keys, keys[1:]):
        if f0 <= f <= f1: q = (f - f0) / max(1, f1 - f0); pts = np.array(p0, float) * (1 - q) + np.array(p1, float) * q
    im = Image.new("L", (w // 2, h // 2), 0); ImageDraw.Draw(im).polygon([(x * w / 2, y * h / 2) for x, y in pts], fill=255)
    m = ndi.gaussian_filter(np.asarray(im, np.float32) / 255, s.get("soft", 0.006) * w / 2)
    return np.repeat(np.repeat(m, 2, 0), 2, 1)[:h, :w]


def solid(m, limit):
    """Close small holes in the cut-out (a blurred hand), leave real gaps (an arm on a hip) open."""
    lab, n = ndi.label(m < 0.5)
    if n > 1:
        size = np.bincount(lab.ravel()); small = np.isin(lab, np.where(size < limit)[0]) & (lab > 0)
        if small.any(): m = np.where(ndi.binary_dilation(small, iterations=3), 1.0, m).astype(np.float32)
    return m


def spot(xx, yy, s, k):
    at = lambda v: v[0] + (v[1] - v[0]) * k if isinstance(v, list) else v
    d = ((xx - at(s["x"])) / s["rx"]) ** 2 + ((yy - at(s["y"])) / s["ry"]) ** 2
    return np.exp(-1.2 * d ** 1.5)


def light(job):
    shot, w, h, fps, reel = job; sid = shot["id"]; raw = Path(reel) / "work/raw" / f"{sid}.mp4"; dst = Path(reel) / "assets/clips" / f"{sid}.mp4"
    R = shot.get("relight")
    T = shot.get("tone")
    if not R and T:
        curve = f"clip({T['level']}*pow(val/255,{T['gamma']})*255,0,255)"
        r = sh(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-vf", f"format=gbrp,lutrgb=r='{curve}':g='{curve}':b='{curve}',scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", *ENC, str(dst)], text=True)
        return r.stderr.strip() or None
    if not R:
        r = sh(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-c", "copy", str(dst)], text=True); return r.stderr.strip() or None
    rgb = np.frombuffer(sh(["ffmpeg", "-v", "error", "-i", str(raw), "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]).stdout, np.uint8).reshape(-1, h, w, 3)
    a = np.frombuffer(sh(["ffmpeg", "-v", "error", "-i", str(Path(reel) / "work/matte" / f"{sid}.mov"), "-vf", "alphaextract,format=gray", "-f", "rawvideo", "-"]).stdout, np.uint8).reshape(-1, h, w)
    n = min(len(rgb), len(a)); dec = (np.arange(256) / 255.0).astype(np.float32) ** 2.2
    enc = (np.linspace(0, 1, 4096) ** (1 / 2.2) * 255).astype(np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); xx /= w; yy /= h
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", *ENC, str(dst)], stdin=subprocess.PIPE)
    edge, band, black = R.get("edge", 4), 16, R.get("black", 0.006); rng = np.random.default_rng(7)
    face = spot(xx, yy, R["face"], 0) if R.get("face") else None
    ramp = lambda v, lo, hi: np.clip((v - lo) / (hi - lo), 0, 1)
    for i in range(n):
        m0 = solid(a[i].astype(np.float32) / 255, w * h * 0.0015); px = rgb[i].astype(np.float32) / 255
        m = ramp(ndi.gaussian_filter(ndi.uniform_filter(m0, edge * 2 + 1), 1.5), 0.55, 0.95)                         # pulled in, soft
        Y = px @ np.array([.2126, .7152, .0722], np.float32); top = px.max(axis=2); sat = (top - px.min(axis=2)) / (top + 1e-3)
        ring = (ndi.uniform_filter(m0, 81) > 0.02) & (m0 < 0.02); wall = float(np.median(Y[ring])) if ring.any() else 0
        if wall > 0.3:                                                                                               # bright wall showing through hair
            near = ramp(1 - ndi.uniform_filter(m0, band * 2 + 1), 0.015, 0.25)
            m = m * (1 - near * ramp(Y, 0.32 * wall, 0.64 * wall) * (1 - ramp(sat, 0.14, 0.30)))
        for s in R.get("hide", []): m = m * (1 - shape(s, h, w, i))
        k = i / max(1, n - 1 - SPARE)
        room = np.full((h, w), R.get("room", 0.02), np.float32)
        for s in R.get("lights", []): room = np.maximum(room, s["gain"] * (shape(s, h, w, i) if "keys" in s else spot(xx, yy, s, min(k, 1))))
        who = np.full((h, w), R.get("person", 0.7), np.float32)
        if face is not None: who *= R["face"].get("min", 0.2) + (1 - R["face"].get("min", 0.2)) * face
        lin = dec[rgb[i]]; behind = lin
        if wall > 0.3:                                                                                               # the wall, painted in behind the edge
            q = 4; away = (ndi.uniform_filter(m0, 25)[::q, ::q] < 0.01).astype(np.float32); den = ndi.gaussian_filter(away, 7) + 1e-3
            fill = np.stack([ndi.gaussian_filter(lin[::q, ::q, c] * away, 7) / den for c in range(3)], axis=2)
            fill = np.stack([ndi.zoom(fill[..., c], q, order=1)[:h, :w] for c in range(3)], axis=2)
            edgeband = ramp(ndi.uniform_filter(m0, 21), 0.0, 0.08)[..., None]; behind = lin * (1 - edgeband) + fill * edgeband
        out = behind * (room * (1 - m))[..., None] + np.maximum(lin - black, 0) * (np.maximum(who, room) * m)[..., None]
        out = enc[(np.clip(out, 0, 1) * 4095).astype(np.int32)] + rng.uniform(-0.5, 0.5, (h, w, 1)).astype(np.float32)   # dither, no banding in the dark
        p.stdin.write(np.clip(out + 0.5, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); return None if p.wait() == 0 else f"{sid}: encode failed"


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("reel", type=Path); ap.add_argument("originals", type=Path)
    ap.add_argument("--only", default=""); ap.add_argument("--relight-only", action="store_true"); a = ap.parse_args()
    reel = a.reel.resolve(); cfg = json.loads((reel / "shots.json").read_text()); only = {x for x in a.only.split(",") if x}
    shots = [s for s in cfg["shots"] if not only or s["id"] in only]; w, h = cfg["size"]; bad = []
    for d in ("work/raw", "work/matte", "assets/clips"): (reel / d).mkdir(parents=True, exist_ok=True)
    if not a.relight_only:
        with ThreadPoolExecutor(3) as ex: bad += [p for p in ex.map(lambda s: cut(s, cfg, a.originals, reel), shots) if p]
    lit = [s for s in shots if s.get("relight") and not any(b.startswith(s["id"]) for b in bad)]
    bad += [p for p in (matte(s, reel) for s in lit) if p]          # one at a time: the cut-out already uses every core
    good = [s for s in shots if not any(b.startswith(s["id"]) for b in bad)]
    with ProcessPoolExecutor(4) as ex: bad += [p for p in ex.map(light, [(s, w, h, cfg["fps"], str(reel)) for s in good]) if p]
    print(json.dumps({"ok": not bad, "shots": len(good), "relit": len(lit), "problems": bad})); sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
