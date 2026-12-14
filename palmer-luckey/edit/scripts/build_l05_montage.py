#!/usr/bin/env python3
"""Build the L05 card montage (version 3) as one video file.

The card in compositions/l05-worth-montage.html plays this file under the live pixel-reveal matte.
Eleven shots: very fast while the blocks reveal (3-4 frames each), then each shot runs longer
(6, 8, 12, 17 frames), and the last one, Palmer, ramps into slow motion for "billion" and the burn-out.
Cuts land on the VO: "company" 0.833 s, "is" 1.300 s, "$61" 1.700 s, "billion" 2.267 s.

Output: 1696x1130 (the 848x565 card at 2x), 30 fps, 105 frames = the scene's 3.5 s, no audio.
Baked in, frame by frame against scene time (frame k is on screen at k/30 s):
  - the static grain texture of the v2 photo (same seed, same strength curve);
  - the exit burn: After Effects Exposure, 21 stops per second from 2.95 s, clipping to white.
    It exposes the clean frame and the grain goes on top, so dark areas stay solid instead of speckling.

Usage (from palmer-luckey/edit):
  python3 scripts/build_l05_montage.py --raw <folder with the Drive footage saved under the keys below>
Keys (see palmer-luckey/notes/keys.tsv for the Drive file ids):
  montage2     = "anduril montage 2.mp4"
  fight_unfair = "Anduril Fight Unfair.mp4"
  bolt         = "Introducing Bolt & Bolt-M.mp4"
  min60_auto   = "Palmer Luckey on making autonomous weapons for the U.S. and its allies   60 Minutes.mp4"
  fact         = "anduril fact .mp4"
  jakepaul     = "Day with Jake Paul, Anti Fund & Palmer Luckey, Anduril.mp4"
"""
import argparse
import json
import os
import subprocess
from fractions import Fraction

import numpy as np
from PIL import Image, ImageFilter

FPS = 30
W, H = 1696, 1130  # the card at 2x; 3:2
N = 105  # 3.5 s
BURN_START = 2.95  # scene seconds, same as the v2 canvas burn
BURN_STOPS_PER_S = 21.0  # measured on the reference
INTERP_FPS = 120  # motion-interpolated shots are sampled from this rate

# One entry per shot, in order. src = time of the first source frame shown (seconds in the source file).
# crop = (x, y, w, h) at 3:2 in source pixels. speed < 1 or ramp = (v_start, v_end, ramp_seconds) slows the
# shot down with motion interpolation (minterpolate); other shots play at 1x, frame for frame.
SHOTS = [
    # Fast: the pixel reveal runs from frame 5 to frame 21, so these flash through it.
    dict(name="jet over the desert", key="montage2", src=38.30, n=8, crop=(148, 0, 1620, 1080)),
    dict(name="drone swarm over a valley", key="montage2", src=7.70, n=3, crop=(148, 0, 1620, 1080)),
    dict(name="Sentry tower on a peak", key="montage2", src=1.60, n=3, crop=(148, 0, 1620, 1080)),
    dict(name="rocket motor static fire", key="fight_unfair", src=16.90, n=3, crop=(150, 0, 1620, 1080)),
    dict(name="Bolt diving at the pickup", key="bolt", src=120.60, n=4, crop=(300, 0, 3240, 2160)),
    dict(name="fireball (on 'weapons')", key="bolt", src=123.40, n=4, crop=(300, 0, 3240, 2160)),
    # Slowing down: each shot longer than the last.
    # 60 Minutes' bug sits left of x=275, so the crop starts at 282 and keeps the whole ANDURIL logo.
    dict(name="ANDURIL sign ('company')", key="min60_auto", src=374.20, n=6, crop=(282, 10, 1590, 1060)),
    dict(name="Arsenal factory aerial", key="fact", src=0.50, n=8, crop=(148, 0, 1620, 1080)),
    # Tight crop: the jet is small in the full frame; 1440x960 around it reads at the card's size.
    dict(name="Fury takes off ('is')", key="jakepaul", src=25.40, n=12, crop=(720, 380, 1440, 960)),
    dict(name="Roadrunner launch ('$61')", key="montage2", src=28.487, n=17, crop=(148, 0, 1620, 1080), speed=0.85),
    # The hero: starts at its own cut, ramps from 1x to 0.4x over 0.55 s, then holds 0.4x into the burn.
    dict(name="Palmer, arms up ('billion')", key="jakepaul", src=54.1667, n=37, crop=(200, 0, 2160, 1440),
         ramp=(1.0, 0.4, 0.55)),
]


def probe_fps(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
         "-of", "csv=p=0", path], check=True, capture_output=True, text=True).stdout.strip()
    return float(Fraction(out))


def source_offsets(shot):
    """Seconds into the source, from the shot's first frame, for each of its frames on screen."""
    n = shot["n"]
    if "ramp" in shot:
        v0, v1, ramp = shot["ramp"]
        sub = 50  # integrate the speed curve finely
        offs, acc = [], 0.0
        for k in range(n):
            offs.append(acc)
            for s in range(sub):
                t = (k + (s + 0.5) / sub) / FPS
                u = min(1.0, t / ramp)
                ease = u * u * (3 - 2 * u)  # smoothstep: no kink where the ramp starts or ends
                acc += (v0 + (v1 - v0) * ease) / FPS / sub
        return offs
    speed = shot.get("speed", 1.0)
    return [k * speed / FPS for k in range(n)]


def extract(shot, raw_dir):
    path = os.path.join(raw_dir, shot["key"] + ".mp4")
    fps_src = probe_fps(path)
    first = round(shot["src"] * fps_src) / fps_src  # snap to a real source frame
    start = first - 0.25 / fps_src  # seek a hair early: the first decoded frame is `first`
    x, y, w, h = shot["crop"]
    resize = f"crop={w}:{h}:{x}:{y},scale={W}:{H}:flags=lanczos+accurate_rnd+full_chroma_int"
    to_rgb = "scale=in_color_matrix=bt709:in_range=tv:flags=accurate_rnd+full_chroma_int,format=rgb24"
    offs = source_offsets(shot)
    interp = "ramp" in shot or shot.get("speed", 1.0) != 1.0
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{start:.5f}"]
    if interp:
        idx = [round(o * INTERP_FPS) for o in offs]
        assert len(set(idx)) == len(idx), "interpolated frames repeat; raise INTERP_FPS"
        sel = "+".join(f"eq(n,{i})" for i in idx)
        vf = (f"setpts=PTS-STARTPTS,{resize},"
              f"minterpolate=fps={INTERP_FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"
              f"select='{sel}',{to_rgb}")
        cmd += ["-t", f"{offs[-1] + 0.3:.4f}", "-i", path, "-an", "-vf", vf, "-fps_mode", "passthrough"]
    else:
        vf = f"setpts=PTS-STARTPTS,fps={FPS},{resize},{to_rgb}"
        cmd += ["-i", path, "-an", "-vf", vf]
    cmd += ["-frames:v", str(shot["n"]), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, check=True, capture_output=True).stdout
    frames = np.frombuffer(raw, np.uint8)
    if frames.size != shot["n"] * W * H * 3:
        raise SystemExit(f"{shot['name']}: got {frames.size // (W * H * 3)} frames, wanted {shot['n']}")
    return frames.reshape(shot["n"], H, W, 3), first, offs


def grain_field():
    """The v2 photo's texture: seeded, organic (0.7 px blur), 2-3 px specks at the card's 2x size."""
    rng = np.random.default_rng(20261214)
    g = rng.standard_normal((566, 848)).astype(np.float32)
    gi = Image.fromarray(((g * 40) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
    g2 = (np.asarray(gi.resize((1696, 1131), Image.BICUBIC)).astype(np.float32) - 128) / 40
    g2 /= g2.std()
    return g2[:H]


def finish(frame, grain, t):
    a = frame.astype(np.float32)
    if t >= BURN_START - 1e-9:
        # Exposure on the clean frame: every channel gains 2^E in linear light and clips at white, and a pixel
        # whose luminance has clipped goes pure white. Bright areas go first; darks stay solid shapes, as in the
        # reference (exposing the grain too would turn dark areas into salt-and-pepper noise).
        gain = 2.0 ** (BURN_STOPS_PER_S * (t - BURN_START))
        lin = np.power(a / 255.0, 2.2)
        lum_lin = 0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]
        a = 255.0 * np.power(np.clip(lin * gain, 0, 1), 1 / 2.2)
        a[lum_lin * gain >= 1.0] = 255.0
    # The texture sits on top, strongest in darks and gone in white, so it fades out with the burn.
    lum = (0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]) / 255.0
    amp = 16.0 * np.power(np.clip(1 - lum, 0, 1), 0.8)  # ~11 levels in darks and mids, ~1.5 in highlights
    return np.round(np.clip(a + (grain * amp)[..., None], 0, 255)).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raw", required=True, help="folder with the source footage, named <key>.mp4")
    ap.add_argument("--out", default="assets/video/l05-montage.mp4")
    ap.add_argument("--crf", type=int, default=16)
    ap.add_argument("--edl", default="notes/l05-montage-edl.json", help="where to write the cut list")
    args = ap.parse_args()
    assert sum(s["n"] for s in SHOTS) == N, "shots must fill the 105 frames exactly"

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    enc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-framerate", str(FPS), "-i", "-",
         "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p",
         "-c:v", "libx264", "-preset", "slow", "-crf", str(args.crf), "-tune", "grain",
         "-g", "15", "-keyint_min", "1",
         "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
         "-movflags", "+faststart", args.out],
        stdin=subprocess.PIPE)
    grain = grain_field()
    edl, k = [], 0
    for shot in SHOTS:
        frames, first, offs = extract(shot, args.raw)
        edl.append(dict(
            name=shot["name"], source=shot["key"] + ".mp4",
            scene_frames=[k, k + shot["n"]], scene_seconds=[round(k / FPS, 3), round((k + shot["n"]) / FPS, 3)],
            source_seconds=[round(first, 3), round(first + offs[-1], 3)],
            speed=("ramp %.2fx to %.2fx over %.2f s" % shot["ramp"]) if "ramp" in shot else shot.get("speed", 1.0),
            crop=shot["crop"]))
        for f in frames:
            enc.stdin.write(finish(f, grain, k / FPS).tobytes())
            k += 1
        print(f"{edl[-1]['scene_frames'][0]:3d}-{edl[-1]['scene_frames'][1]:3d}  {shot['name']}")
    enc.stdin.close()
    if enc.wait() != 0:
        raise SystemExit("encode failed")
    if args.edl:
        os.makedirs(os.path.dirname(args.edl) or ".", exist_ok=True)
        with open(args.edl, "w") as fh:
            json.dump(dict(fps=FPS, size=[W, H], frames=N, burn_start=BURN_START, shots=edl), fh, indent=1)
    print("wrote", args.out, "and", args.edl)


if __name__ == "__main__":
    main()
