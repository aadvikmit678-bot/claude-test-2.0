#!/usr/bin/env python3
"""Build the L05 card montage and its full-screen "dollars" insert (version 7).

The card in compositions/l05-worth-montage.html plays this file under the live pixel-reveal matte.
Seven clips, every one playing at its own normal speed (1x), cut on the voiceover:
  - "Now," (0-0.5 s, under the pixel reveal): the Fury taking off;
  - "his" (0.5 s): Palmer, close;
  - "company" (0.833 s): tracking past the ANDURIL sign;
  - "is" (1.300 s): the user's ooffaxis jet;
  - "$61" (1.700 s): the user's Bolt strike fireball;
  - "billion" (2.267 s): Palmer, arms up, to the scene's end.
Then on "dollars" (2.767 s, the "d" of the word) the user's money-counter clip takes the whole screen, above the
card and the type, cut in on a camera flash, and burns out to white (INSERTS, a second file).

24 fps footage plays at its own pace in this 30 fps file, so one frame in five shows twice, as on any editor's
timeline. The Jake Paul vlog and the Anduril sizzle edit already carry those repeats and play frame for frame.

Output: 1696x1130 (the 848x565 card at 2x), 30 fps, 105 frames = the scene's 3.5 s, no audio.
Baked in, frame by frame against scene time (frame k is on screen at k/30 s):
  - the static grain texture of the v2 photo (same seed, same strength curve);
  - the exit burn: After Effects Exposure, 21 stops per second from 2.95 s, clipping to white.
    It exposes the clean frame and the grain goes on top, so dark areas stay solid instead of speckling.

Usage (from palmer-luckey/edit):
  python3 scripts/build_l05_montage.py --raw <folder with the Drive footage saved under the keys below>
  Add --check to measure every clip's motion in the finished file (needs opencv-python).
Keys (see palmer-luckey/notes/keys.tsv for the Drive file ids):
  edit_montage = "anduril edit montage.mp4"
  bluechip  = "BlueChip Rebuilding American Computer Manufacturing.mp4"
  secretlab = "I Visited A Secret Tech Lab.mp4"
  bolt      = "Introducing Bolt & Bolt-M.mp4"
  jakepaul  = "Day with Jake Paul, Anti Fund & Palmer Luckey, Anduril.mp4"
Clips the user sent, saved under these keys:
  ooffaxis  = "Video_by_ooffaxis_0-30s.mp4", sent in chat (a B&W jet edit, 1080x1920 24 fps: landscape turned
              on its side)
  money     = Drive file 1D1zhl2AuxRUD_Dy87LgEglVkGzV84noY (a bill counter flipping $100 notes, 1280x720 30 fps)
The user's other clip, "Video_by_curiosity_films1_0-18s.mp4", is a re-edit of the Bolt footage; its pick is rebuilt
from bolt.mp4 with that edit's colour grade (GRADES below), so the file itself is not needed.
"""
import argparse
import json
import math
import os
import subprocess
from fractions import Fraction

import numpy as np
from PIL import Image, ImageFilter

FPS = 30
W, H = 1696, 1130  # the card at 2x; 3:2
N = 105  # 3.5 s
BURN_START = 3.12  # scene seconds: after "dollars" lands (its "d" at 2.75 s, its "s" ends ~3.26 s)
# The card must be white by the scene's last frame. Exposure alone leaves the deepest shadows (sRGB < ~25) dark
# that long, so a neutral lift in linear light eases in (cubic) and reaches full white on the last frame.
BURN_WHITE_AT = (N - 1) / 30
BURN_STOPS_PER_S = 21.0  # measured on the reference
INTERP_FPS = 120  # a shot marked interpolate=True is sampled from this rate
FULL_W, FULL_H = 1920, 1080  # full-screen inserts

# One entry per clip, in order. src = time of the first source frame shown (seconds in the source file).
# n = frames on screen. crop = (x, y, w, h) at 3:2 in source pixels (after transpose, if any).
# Optional: speed (default 1, normal pace); interpolate=True for motion-interpolated slow motion;
# transpose = ffmpeg transpose mode, to turn a sideways source upright; grade = a key of GRADES.
SHOTS = [
    # Under the pixel reveal (frames 5-21): the jet is big in frame and moving.
    dict(name="Fury taking off at dusk ('Now,')", key="edit_montage", src=3.75, n=15, crop=(100, 0, 1080, 720)),
    # Kept from version 4 at the user's request. Centred on his face.
    dict(name="Palmer, close ('his')", key="bluechip", src=72.75, n=10, crop=(30, 0, 3240, 2160)),
    # A tracking shot past the sign, between that vlog's subtitles (none from 0:04.75 to 0:05.6).
    dict(name="tracking past the ANDURIL sign ('company')", key="secretlab", src=4.80, n=14,
         crop=(150, 0, 1620, 1080)),
    # The user's pick from the ooffaxis edit (0:02.92-0:03.83). That edit is a landscape piece turned on its side
    # in a vertical file (its tracking labels run sideways), so it is turned back 90 degrees counter-clockwise
    # (transpose=2) to 1920x1080, then cropped like any 16:9 source.
    dict(name="ooffaxis: jet in tracking boxes ('is')", key="ooffaxis", src=3.00, n=12, transpose=2,
         crop=(150, 0, 1620, 1080)),
    # The user's pick from the curiosity_films1 edit (0:07.6-0:08.0): the Bolt strike over the pickup. That edit is
    # this same 4K shot at real speed, scaled to 720p, with a colour grade, and it cuts away right after the burst.
    # So the shot comes from the 4K original with that grade and runs on into the fireball: it opens on the flash
    # (2:02.11), then the burst (the user's frame), then the fireball starts to billow.
    dict(name="Bolt strike fireball over the pickup ('$61')", key="bolt", src=122.109, n=17,
         crop=(300, 0, 3240, 2160), grade="curiosity"),
    # The hero, from its own cut: both arms go up.
    dict(name="Palmer, arms up ('billion')", key="jakepaul", src=54.1667, n=37, crop=(200, 0, 2160, 1440)),
]

# Full-screen inserts: separate files that cover the whole frame, above the card and the type. Each starts at the
# scene frame `start` and runs to the scene's end. flash = a camera flash on its first frame: an exposure pop of
# `stops`, decaying with time constant `tau` (s), in the same linear light as the burn.
INSERTS = [
    # The user's Drive clip: notes flipping through a bill counter (0:00.7-0:03.9 is the fast part). It takes the
    # whole screen on the "d" of "dollars" (VO 14.59 s = scene 2.75 s; frame 83 = 2.767 s) and burns out to white.
    dict(name="money counter flipping $100 bills, full screen ('dollars')", key="money", src=1.00, start=83,
         crop=(0, 0, 1280, 720), out="assets/video/l05-dollars.mp4", flash=dict(stops=6.0, tau=0.04)),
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


def extract(shot, raw_dir, size=(W, H)):
    path = os.path.join(raw_dir, shot["key"] + ".mp4")
    native = probe_fps(path)
    first = round(shot["src"] * native) / native  # snap to a real frame of the file
    start = first - 0.25 / native  # seek a hair early: the first decoded frame is `first`
    x, y, w, h = shot["crop"]
    turn = f"transpose={shot['transpose']}," if shot.get("transpose") is not None else ""
    ow, oh = size
    resize = f"{turn}crop={w}:{h}:{x}:{y},scale={ow}:{oh}:flags=lanczos+accurate_rnd+full_chroma_int"
    to_rgb = "scale=in_color_matrix=bt709:in_range=tv:flags=accurate_rnd+full_chroma_int,format=rgb24"
    speed = shot.get("speed", 1.0)
    offs = [k * speed / FPS for k in range(shot["n"])]
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{start:.5f}"]
    if shot.get("interpolate"):
        idx = [round(o * INTERP_FPS) for o in offs]
        assert len(set(idx)) == len(idx), "interpolated frames repeat; raise INTERP_FPS"
        sel = "+".join(f"eq(n,{i})" for i in idx)
        vf = (f"setpts=PTS-STARTPTS,{resize},"
              f"minterpolate=fps={INTERP_FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"
              f"select='{sel}',{to_rgb}")
        cmd += ["-t", f"{offs[-1] + 0.4:.4f}", "-i", path, "-an", "-vf", vf]
    else:
        # Each output frame shows the source frame at that moment, at the clip's own pace.
        vf = f"setpts=(PTS-STARTPTS)/{speed},fps={FPS},{resize},{to_rgb}"
        cmd += ["-i", path, "-an", "-vf", vf]
    cmd += ["-fps_mode", "passthrough", "-frames:v", str(shot["n"]), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, check=True, capture_output=True).stdout
    frames = np.frombuffer(raw, np.uint8)
    if frames.size != shot["n"] * ow * oh * 3:
        raise SystemExit(f"{shot['name']}: got {frames.size // (ow * oh * 3)} frames, wanted {shot['n']}")
    frames = frames.reshape(shot["n"], oh, ow, 3)
    if shot.get("grade"):
        g = GRADES[shot["grade"]].astype(np.float32)
        frames = np.stack([np.clip(f.astype(np.float32) @ g[:3] + g[3], 0, 255).round().astype(np.uint8)
                           for f in frames])
    return frames, first, offs


def grain_field(size=(W, H)):
    """The v2 photo's texture: seeded, organic (0.7 px blur), one noise sample per on-screen pixel. The card file is
    the card at 2x, so its noise is drawn at 848x566 and doubled (2-3 px specks); a full-screen insert is at 1x."""
    if size == (W, H):
        rng = np.random.default_rng(20261214)
        g = rng.standard_normal((566, 848)).astype(np.float32)
        gi = Image.fromarray(((g * 40) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
        g2 = (np.asarray(gi.resize((1696, 1131), Image.BICUBIC)).astype(np.float32) - 128) / 40
        g2 /= g2.std()
        return g2[:H]
    rng = np.random.default_rng(20261215)
    g = rng.standard_normal((size[1], size[0])).astype(np.float32)
    gi = Image.fromarray(((g * 40) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
    g2 = (np.asarray(gi).astype(np.float32) - 128) / 40
    return g2 / g2.std()


def exposure_stops(t, flash=None, flash_t=None):
    """Extra exposure at scene time t: a camera flash (from flash_t) plus the exit burn."""
    e = 0.0
    if flash and t >= flash_t - 1e-9:
        e += flash["stops"] * np.exp(-(t - flash_t) / flash["tau"])
    if t >= BURN_START - 1e-9:
        e += BURN_STOPS_PER_S * (t - BURN_START)
    return e


def finish(frame, grain, t, flash=None, flash_t=None):
    a = frame.astype(np.float32)
    stops = exposure_stops(t, flash, flash_t)
    if stops > 0.01:
        # Exposure on the clean frame: every channel gains 2^E in linear light and clips at white, and a pixel
        # whose luminance has clipped goes pure white. Bright areas go first; darks stay solid shapes, as in the
        # reference (exposing the grain too would turn dark areas into salt-and-pepper noise).
        gain = 2.0 ** stops
        lift = float(np.clip((t - BURN_START) / (BURN_WHITE_AT - BURN_START), 0, 1)) ** 3
        lin = np.power(a / 255.0, 2.2) * gain + lift
        lum_lin = 0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]
        a = 255.0 * np.power(np.clip(lin, 0, 1), 1 / 2.2)
        a[lum_lin >= 1.0] = 255.0
    # The texture sits on top, strongest in darks and gone in white, so it fades out with the burn.
    lum = (0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]) / 255.0
    amp = 16.0 * np.power(np.clip(1 - lum, 0, 1), 0.8)  # ~11 levels in darks and mids, ~1.5 in highlights
    return np.round(np.clip(a + (grain * amp)[..., None], 0, 255)).astype(np.uint8)


def check(path, edl, burn_frame=None):
    """Optical flow between consecutive frames of each clip, in px per frame at the card's on-screen size.
    mean = the whole frame; p95 = the fastest-moving 5% (a fireball or a pair of arms over a still background).
    A pair is a repeat when even its fastest 5% hardly moves. 24 fps footage at its own pace repeats one frame in
    four or five; a clip fails if a frame shows three times in a row or repeats more often than one pair in four.
    Measured before the burn (frames from 2.95 s on are mostly white by design)."""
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
    if burn_frame is None:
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
        rep = [p < 0.25 for p in p95s]
        held = any(r1 and r2 for r1, r2 in zip(rep, rep[1:]))
        too_many = sum(rep) > math.ceil(len(rep) / 4)
        ok &= not (held or too_many)
        flag = "  HOLDS A FRAME" if held else ("  TOO MANY REPEATS" if too_many else "")
        print(f"  {a:3d}-{s['scene_frames'][1]:3d}  motion mean {np.mean(mags):5.2f}  p95 {np.mean(p95s):5.2f}"
              f" px/frame, repeats {sum(rep)}/{len(rep)}{flag}  {s['name']}")
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raw", required=True, help="folder with the source footage, named <key>.mp4")
    ap.add_argument("--out", default="assets/video/l05-montage.mp4")
    ap.add_argument("--crf", type=int, default=16)
    ap.add_argument("--edl", default="notes/l05-montage-edl.json", help="where to write the cut list")
    ap.add_argument("--check", action="store_true", help="measure each clip's motion in the finished file")
    args = ap.parse_args()
    assert sum(s["n"] for s in SHOTS) == N, "clips must fill the 105 frames exactly"

    def encoder(out, w, h):
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        return subprocess.Popen(
            ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
             "-framerate", str(FPS), "-i", "-",
             "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p",
             "-c:v", "libx264", "-preset", "slow", "-crf", str(args.crf), "-tune", "grain",
             "-g", "15", "-keyint_min", "1",
             "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
             "-movflags", "+faststart", out],
            stdin=subprocess.PIPE)

    enc = encoder(args.out, W, H)
    grain = grain_field()
    edl, k = [], 0
    for shot in SHOTS:
        frames, first, offs = extract(shot, args.raw)
        speed = "%.2fx%s" % (shot.get("speed", 1.0), " interpolated" if shot.get("interpolate") else "")
        edl.append(dict(
            name=shot["name"], source=shot["key"] + ".mp4",
            scene_frames=[k, k + shot["n"]], scene_seconds=[round(k / FPS, 3), round((k + shot["n"]) / FPS, 3)],
            source_seconds=[round(first, 3), round(first + offs[-1], 3)],
            speed=speed, crop=shot["crop"], grade=shot.get("grade"), transpose=shot.get("transpose")))
        for f in frames:
            enc.stdin.write(finish(f, grain, k / FPS).tobytes())
            k += 1
        print(f"{edl[-1]['scene_frames'][0]:3d}-{edl[-1]['scene_frames'][1]:3d}  {speed:<6} {shot['name']}")
    enc.stdin.close()
    if enc.wait() != 0:
        raise SystemExit("encode failed")
    print("wrote", args.out)

    inserts = []
    full_grain = grain_field((FULL_W, FULL_H))
    for ins in INSERTS:
        n = N - ins["start"]
        frames, first, offs = extract(dict(ins, n=n), args.raw, size=(FULL_W, FULL_H))
        ienc = encoder(ins["out"], FULL_W, FULL_H)
        for i, f in enumerate(frames):
            t = (ins["start"] + i) / FPS
            ienc.stdin.write(finish(f, full_grain, t, ins.get("flash"), ins["start"] / FPS).tobytes())
        ienc.stdin.close()
        if ienc.wait() != 0:
            raise SystemExit("encode failed: " + ins["out"])
        inserts.append(dict(
            name=ins["name"], source=ins["key"] + ".mp4", file=ins["out"],
            scene_frames=[ins["start"], N], scene_seconds=[round(ins["start"] / FPS, 4), round(N / FPS, 4)],
            source_seconds=[round(first, 3), round(first + offs[-1], 3)], speed="1.00x", crop=ins["crop"],
            flash=ins.get("flash")))
        print(f"{ins['start']:3d}-{N:3d}  full screen  {ins['name']}  -> {ins['out']}")

    if args.edl:
        os.makedirs(os.path.dirname(args.edl) or ".", exist_ok=True)
        with open(args.edl, "w") as fh:
            json.dump(dict(fps=FPS, size=[W, H], frames=N, burn_start=BURN_START, shots=edl, inserts=inserts),
                      fh, indent=1)
    print("wrote", args.edl)
    if args.check:
        ok = check(args.out, edl)
        for ins in inserts:
            a = ins["scene_frames"][0]
            ok &= check(ins["file"], [dict(ins, scene_frames=[0, N - a])],
                        burn_frame=int(np.ceil(BURN_START * FPS)) - a)
        if not ok:
            raise SystemExit("a clip holds a frame: see the flags above")


if __name__ == "__main__":
    main()
