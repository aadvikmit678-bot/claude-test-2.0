#!/usr/bin/env python3
"""Build the L05 card montage as one video file (version 4: every shot visibly moving).

The card in compositions/l05-worth-montage.html plays this file under the live pixel-reveal matte.
Ten shots, all chosen for motion (camera moves, flights, a strike, a fireball), in a montage that
slows down twice over:
  - the cuts get longer: 4-frame shots while the blocks reveal, then 6, 8, 12, 17, then Palmer for 37;
  - the playback gets slower: 2x and 1.5x, then 1.25-1.3x, then Palmer ramps from 0.9x into 0.45x slow motion.
Cuts land on the VO: "company" 0.833 s, "is" 1.300 s, "$61" 1.700 s, "billion" 2.267 s.

No frame is ever held. A shot plays at a speed where every output frame is a new source frame, or it is
motion-interpolated (ffmpeg minterpolate). The Jake Paul vlog and the Anduril sizzle edit repeat every fifth frame
(24 fps footage in a 30 fps file), so their repeats are found and dropped first and they are treated as 24 fps.

Output: 1696x1130 (the 848x565 card at 2x), 30 fps, 105 frames = the scene's 3.5 s, no audio.
Baked in, frame by frame against scene time (frame k is on screen at k/30 s):
  - the static grain texture of the v2 photo (same seed, same strength curve);
  - the exit burn: After Effects Exposure, 21 stops per second from 2.95 s, clipping to white.
    It exposes the clean frame and the grain goes on top, so dark areas stay solid instead of speckling.

Usage (from palmer-luckey/edit):
  python3 scripts/build_l05_montage.py --raw <folder with the Drive footage saved under the keys below>
  Add --check to measure every shot's motion in the finished file (needs opencv-python).
Keys (see palmer-luckey/notes/keys.tsv for the Drive file ids):
  edit_montage = "anduril edit montage.mp4"
  bluechip  = "BlueChip Rebuilding American Computer Manufacturing.mp4"
  bolt      = "Introducing Bolt & Bolt-M.mp4"
  montage2  = "anduril montage 2.mp4"
  edit1     = "anduril edit .mp4"
  secretlab = "I Visited A Secret Tech Lab.mp4"
  circuit   = "Palmer Luckey Wants to Be Silicon Valley's War King   The Circuit.mp4"
  jakepaul  = "Day with Jake Paul, Anti Fund & Palmer Luckey, Anduril.mp4"
A clip the user sent in chat (not on the Drive), saved under this key:
  ooffaxis  = "Video_by_ooffaxis_0-30s.mp4" (a B&W jet edit, 1080x1920 24 fps: landscape turned on its side)
The user's other clip, "Video_by_curiosity_films1_0-18s.mp4", is a re-edit of the Bolt footage; its pick is rebuilt
from bolt.mp4 with that edit's colour grade (GRADES below), so the file itself is not needed.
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
# crop = (x, y, w, h) at 3:2 in source pixels (after transpose, if any). speed = playback speed; ramp =
# (v_start, v_end, seconds) eases from one speed to the other (smoothstep) and holds. decimate = find and drop the
# file's repeated frames first. transpose = ffmpeg transpose mode, to turn a sideways source upright.
SHOTS = [
    # Fast and sped up. The pixel reveal runs from frame 5 to frame 21, so these play through it.
    # No landscapes: every shot has a clear subject (a jet, a drone, Palmer).
    dict(name="Fury taking off at dusk", key="edit_montage", src=3.75, n=9, speed=1.5, crop=(100, 0, 1080, 720),
         decimate=True),
    dict(name="Bolt drone flying at the camera", key="bolt", src=50.50, n=4, speed=2.0, crop=(300, 0, 3240, 2160)),
    dict(name="Palmer, close ('his')", key="bluechip", src=72.75, n=4, speed=1.5, crop=(30, 0, 3240, 2160)),
    dict(name="Bolt strike: the windscreen shatters", key="bolt", src=119.85, n=4, speed=1.5,
         crop=(300, 0, 3240, 2160)),
    # The Circuit's "Anduril" credit (top left) and Bloomberg bug (top right) sit above y=140.
    dict(name="Ghost helicopter drone ('weapons')", key="circuit", src=765.50, n=4, speed=1.5,
         crop=(270, 140, 1410, 940)),
    # Slowing down: each shot longer and slower than the last.
    dict(name="tracking past the ANDURIL sign ('company')", key="secretlab", src=4.80, n=6, speed=1.5,
         crop=(150, 0, 1620, 1080)),
    dict(name="factory robot arms", key="edit1", src=29.15, n=8, speed=1.25, crop=(149, 0, 1617, 1078)),
    # The user's pick from the ooffaxis edit (0:02.92-0:03.83). That edit is a landscape piece turned on its side
    # in a vertical file (its tracking labels run sideways), so it is turned back 90 degrees counter-clockwise
    # (transpose=2) to 1920x1080, then cropped like any 16:9 source.
    dict(name="ooffaxis: jet in tracking boxes ('is')", key="ooffaxis", src=3.00, n=12, speed=1.25,
         transpose=2, crop=(150, 0, 1620, 1080)),
    # The user's pick from the curiosity_films1 edit (0:07.6-0:08.0): the Bolt strike over the pickup. That edit is
    # this same 4K shot at real speed, scaled to 720p, with repeated frames and a colour grade, and it cuts away right
    # after the burst. So the shot comes from the 4K original with that grade (CURIOSITY_GRADE) and runs on into the
    # fireball. It opens on the flash (2:02.11), then the burst (the user's frame), then the fireball billowing.
    dict(name="Bolt strike fireball over the pickup ('$61')", key="bolt", src=122.109, n=17, speed=1.3,
         crop=(300, 0, 3240, 2160), grade="curiosity"),
    # The hero: starts at its own cut, ramps from 0.9x to 0.45x over 0.55 s, then holds 0.45x into the burn.
    dict(name="Palmer, arms up ('billion')", key="jakepaul", src=54.1667, n=37, crop=(200, 0, 2160, 1440),
         decimate=True, ramp=(0.9, 0.45, 0.55)),
]


# The curiosity_films1 edit's colour grade, fitted on its frames against the same 4K frames (geometry matched to
# 0.4 px, timing frame for frame): out = [R G B 1] @ GRADE, 8-bit sRGB values. Mean residual 1.8 of 255.
GRADES = {
    "curiosity": np.array([[0.90941, 0.00238, -0.01608],
                           [0.11272, 0.93235, 0.0349],
                           [-0.04238, 0.0463, 0.97545],
                           [4.12465, 3.24885, 2.19471]]),
}


def probe_fps(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
         "-of", "csv=p=0", path], check=True, capture_output=True, text=True).stdout.strip()
    return float(Fraction(out))


def changing_frames(path, start, seconds):
    """Indices (from the seek point) of the frames that differ from the one before: a repeated frame is dropped.
    Decoded small and grey; a repeat measures ~0.0-0.2 mean difference, a real frame 1+."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start:.5f}", "-t", f"{seconds:.4f}", "-i", path, "-an",
                          "-vf", "scale=320:180,format=gray", "-fps_mode", "passthrough",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], check=True, capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 180, 320).astype(np.int16)
    return [0] + [i for i in range(1, len(fr)) if np.mean(np.abs(fr[i] - fr[i - 1])) >= 0.5]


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
    native = probe_fps(path)
    content = native * 4 / 5 if shot.get("decimate") else native  # frames per second after dropping repeats
    first = round(shot["src"] * native) / native  # snap to a real frame of the file
    start = first - 0.25 / native  # seek a hair early: the first decoded frame is `first`
    x, y, w, h = shot["crop"]
    turn = f"transpose={shot['transpose']}," if shot.get("transpose") is not None else ""
    resize = f"{turn}crop={w}:{h}:{x}:{y},scale={W}:{H}:flags=lanczos+accurate_rnd+full_chroma_int"
    to_rgb = "scale=in_color_matrix=bt709:in_range=tv:flags=accurate_rnd+full_chroma_int,format=rgb24"
    offs = source_offsets(shot)
    # Uniform timestamps from 0 at the first kept frame. For a file that repeats frames, keep only the frames that
    # change and give them the content's own frame rate.
    if shot.get("decimate"):
        keep = changing_frames(path, start, offs[-1] * native / content + 0.6)
        pre = "select='" + "+".join(f"eq(n,{i})" for i in keep) + f"',setpts=N/({content}*TB)"
    else:
        pre = "setpts=PTS-STARTPTS"
    speed = shot.get("speed", 1.0)
    # Interpolate whenever plain sampling would show a source frame twice.
    plain_idx = [round(k * speed / FPS * content) for k in range(shot["n"])]
    interp = "ramp" in shot or len(set(plain_idx)) < len(plain_idx)
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{start:.5f}"]
    if interp:
        idx = [round(o * INTERP_FPS) for o in offs]
        assert len(set(idx)) == len(idx), "interpolated frames repeat; raise INTERP_FPS"
        sel = "+".join(f"eq(n,{i})" for i in idx)
        vf = (f"{pre},{resize},"
              f"minterpolate=fps={INTERP_FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"
              f"select='{sel}',{to_rgb}")
        cmd += ["-t", f"{offs[-1] + 0.4:.4f}", "-i", path, "-an", "-vf", vf, "-fps_mode", "passthrough"]
    else:
        vf = f"{pre},setpts=PTS/{speed},fps={FPS},{resize},{to_rgb}"
        cmd += ["-i", path, "-an", "-vf", vf, "-fps_mode", "passthrough"]
    cmd += ["-frames:v", str(shot["n"]), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, check=True, capture_output=True).stdout
    frames = np.frombuffer(raw, np.uint8)
    if frames.size != shot["n"] * W * H * 3:
        raise SystemExit(f"{shot['name']}: got {frames.size // (W * H * 3)} frames, wanted {shot['n']}")
    frames = frames.reshape(shot["n"], H, W, 3)
    if shot.get("grade"):
        g = GRADES[shot["grade"]]
        frames = np.stack([np.clip(f.astype(np.float32) @ g[:3].astype(np.float32) + g[3].astype(np.float32), 0, 255)
                           .round().astype(np.uint8) for f in frames])
    return frames, first, offs, interp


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


def check(path, edl):
    """Optical flow between consecutive frames of each shot, in px per frame at the card's on-screen size.
    mean = the whole frame; p95 = the fastest-moving 5% (a fireball or a pair of arms moving over a still
    background). A pair counts as held when even its fastest 5% hardly moves. Measured before the burn
    (frames from 2.95 s on are mostly white by design)."""
    try:
        import cv2
    except ImportError:
        print("--check needs opencv-python (pip install opencv-python-headless); skipped")
        return True
    dw, dh = 424, 282
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={dw}:{dh}", "-f", "rawvideo",
                          "-pix_fmt", "gray", "-"], check=True, capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, dh, dw)
    ok = True
    burn_frame = int(np.ceil(BURN_START * FPS))
    for s in edl:
        a, b = s["scene_frames"]
        b = min(b, burn_frame)
        mags, p95s = [], []
        for k in range(a, b - 1):
            f = cv2.calcOpticalFlowFarneback(fr[k], fr[k + 1], None, 0.5, 4, 21, 3, 5, 1.2, 0)
            m = np.hypot(f[..., 0], f[..., 1]) * 2
            mags.append(float(np.mean(m)))
            p95s.append(float(np.percentile(m, 95)))
        held = sum(p < 0.25 for p in p95s)
        ok &= held == 0
        print(f"  {a:3d}-{s['scene_frames'][1]:3d}  motion mean {np.mean(mags):5.2f}  p95 {np.mean(p95s):5.2f}"
              f" (lowest {min(p95s):5.2f}) px/frame{'  HELD FRAMES: %d' % held if held else ''}  {s['name']}")
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raw", required=True, help="folder with the source footage, named <key>.mp4")
    ap.add_argument("--out", default="assets/video/l05-montage.mp4")
    ap.add_argument("--crf", type=int, default=16)
    ap.add_argument("--edl", default="notes/l05-montage-edl.json", help="where to write the cut list")
    ap.add_argument("--check", action="store_true", help="measure each shot's motion in the finished file")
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
        frames, first, offs, interp = extract(shot, args.raw)
        if "ramp" in shot:
            speed = "ramp %.2fx to %.2fx over %.2f s" % shot["ramp"]
        else:
            speed = "%.2fx" % shot.get("speed", 1.0)
        edl.append(dict(
            name=shot["name"], source=shot["key"] + ".mp4",
            scene_frames=[k, k + shot["n"]], scene_seconds=[round(k / FPS, 3), round((k + shot["n"]) / FPS, 3)],
            source_seconds=[round(first, 3), round(first + offs[-1], 3)],
            speed=speed, interpolated=interp, repeats_dropped=bool(shot.get("decimate")), crop=shot["crop"]))
        for f in frames:
            enc.stdin.write(finish(f, grain, k / FPS).tobytes())
            k += 1
        print(f"{edl[-1]['scene_frames'][0]:3d}-{edl[-1]['scene_frames'][1]:3d}  {speed:<28} {shot['name']}")
    enc.stdin.close()
    if enc.wait() != 0:
        raise SystemExit("encode failed")
    if args.edl:
        os.makedirs(os.path.dirname(args.edl) or ".", exist_ok=True)
        with open(args.edl, "w") as fh:
            json.dump(dict(fps=FPS, size=[W, H], frames=N, burn_start=BURN_START, shots=edl), fh, indent=1)
    print("wrote", args.out, "and", args.edl)
    if args.check and not check(args.out, edl):
        raise SystemExit("a shot holds a frame: see HELD FRAMES above")


if __name__ == "__main__":
    main()
