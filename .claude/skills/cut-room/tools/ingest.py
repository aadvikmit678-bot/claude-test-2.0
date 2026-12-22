#!/usr/bin/env python3
"""Make the three files the Cut room board needs for one video, and print its facts as JSON.

    python3 ingest.py SRC --id ig-DgaMJS5TfRB --out DIR            # a reference reel
    python3 ingest.py SRC --id cut-v8 --out DIR --quality review   # a cut of our own edit, for Review
    python3 ingest.py SRC --id preset-three-strips --out DIR --trim 6.13,7.23
    python3 ingest.py SRC --id clip-opening-v4 --out DIR --quality clip --sound sfx.wav,0.62   # a part for the Timeline
    python3 ingest.py VO.mp3 --id vo-kanye --out DIR --voice   # the Timeline's voice track: sound in an MP4, and its peaks

Writes into DIR:
    <id>.mp4        H.264 + AAC, faststart, the source's own frame rate (so one step in the board is one frame of
                    the source), a keyframe every second so seeking is quick
    <id>.jpg        the poster: one frame, not a flash or a black frame
    <id>-strip.jpg  16 frames in a row for the timeline
and prints {"id", "video", "poster", "strip", "dur", "fps", "w", "h", "bytes"}.

The board's asset store takes files up to 32 MiB; the proxy is re-encoded smaller if it comes out bigger.
"""
import argparse
import json
import os
import subprocess
import sys

LIMIT = 31 * 1024 * 1024


def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode != 0:
        sys.exit("failed: %s\n%s" % (" ".join(cmd), p.stderr[-1500:]))
    return p.stdout


def probe(path):
    out = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
               "stream=width,height,avg_frame_rate,r_frame_rate,nb_frames:stream_side_data=rotation:format=duration",
               "-of", "json", path])
    d = json.loads(out)
    s = d["streams"][0]
    num, den = (s.get("avg_frame_rate") or s.get("r_frame_rate") or "30/1").split("/")
    fps = float(num) / float(den or 1) if float(den or 1) else 30.0
    rot = 0
    for sd in s.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(sd["rotation"])
    w, h = int(s["width"]), int(s["height"])
    if abs(rot) in (90, 270):
        w, h = h, w
    has_audio = bool(run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=codec_name",
                          "-of", "csv=p=0", path]).strip())
    return {"w": w, "h": h, "fps": fps, "fps_txt": "%s/%s" % (num, den), "dur": float(d["format"]["duration"]), "audio": has_audio}


def even(x):
    return max(2, int(round(x / 2.0)) * 2)


def luma_stats(path, t):
    """Mean brightness (0-255) and spread of one frame, to skip flashes and black frames for the poster."""
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.3f" % t, "-i", path, "-frames:v", "1", "-vf",
                        "scale=64:64,format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    b = p.stdout
    if len(b) < 4096:
        return None
    vals = list(b[:4096])
    m = sum(vals) / len(vals)
    sd = (sum((v - m) ** 2 for v in vals) / len(vals)) ** 0.5
    return m, sd


def make_strip(mp4, strip, n=16, cw=120, ch=96):
    """The timeline strip: n cells in a row, each the middle frame of one nth of the clip, picked by frame number."""
    frames = int(run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                      "stream=nb_read_packets", "-of", "csv=p=0", mp4]).strip().split(",")[0] or 0)
    if frames < 1:
        sys.exit("no frames in %s" % mp4)
    idx = sorted(set(min(frames - 1, int((k + 0.5) * frames / n)) for k in range(n)))
    sel = "+".join("eq(n\\,%d)" % i for i in idx)
    vf = ("select='%s',scale=%d:%d:force_original_aspect_ratio=increase:flags=bilinear,crop=%d:%d,tile=%dx1"
          % (sel, cw, ch, cw, ch, len(idx)))
    run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-vf", vf, "-fps_mode", "passthrough", "-frames:v", "1", "-q:v", "6", strip])


def voice(src, vid, out, rate=20):
    """The voiceover for the Timeline. The board stores no bare audio files, so the sound goes in an MP4 with a tiny black
    picture. Also prints the waveform the lane draws: `rate` peaks a second, 0-100."""
    os.makedirs(out, exist_ok=True)
    mp4 = os.path.join(out, vid + ".mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=black:s=64x64:r=5", "-i", src, "-map", "0:v", "-map", "1:a:0", "-shortest",
         "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-g", "5", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", mp4])
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], stdout=subprocess.PIPE).stdout
    a = memoryview(pcm).cast("h")
    n = 8000 // rate
    pk = [max(abs(min(a[i:i + n])), abs(max(a[i:i + n]))) for i in range(0, len(a), n)]
    top = float(max(pk) or 1)
    print(json.dumps({"id": vid, "video": mp4, "dur": round(len(a) / 8000.0, 3), "rate": rate, "peaks": [int(round(100 * p / top)) for p in pk]}))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--id", required=True, help="the file stem, e.g. ig-<code>, preset-<name>, cut-v8")
    ap.add_argument("--out", required=True)
    ap.add_argument("--trim", help="start,end in seconds of the source")
    ap.add_argument("--quality", choices=["ref", "review", "clip"], default="ref",
                    help="ref: short side 720, up to 1.5 Mbit/s. review: short side 1080, crisp, for our own cuts. "
                         "clip: a part for the Timeline, crisper still, with keyframes close together for scrubbing")
    ap.add_argument("--sound", help="FILE,GAIN: use this sound instead of the video's own (a part's effects without the voice)")
    ap.add_argument("--voice", action="store_true", help="SRC is the voiceover: make the Timeline's voice track")
    ap.add_argument("--poster-at", type=float, help="seconds into the (trimmed) clip; default picks a clear frame")
    ap.add_argument("--mute", action="store_true")
    ap.add_argument("--strip-only", action="store_true", help="remake <id>-strip.jpg from the <id>.mp4 already in --out")
    a = ap.parse_args()

    os.makedirs(a.out, exist_ok=True)
    if a.voice:
        return voice(a.src, a.id, a.out)
    if a.strip_only:
        make_strip(os.path.join(a.out, a.id + ".mp4"), os.path.join(a.out, a.id + "-strip.jpg"))
        print(json.dumps({"id": a.id, "strip": os.path.join(a.out, a.id + "-strip.jpg")}))
        return
    src = probe(a.src)
    t0, t1 = 0.0, src["dur"]
    if a.trim:
        t0, t1 = [float(x) for x in a.trim.split(",")]
        t1 = min(t1, src["dur"])
    dur = max(0.04, t1 - t0)

    short = 720 if a.quality == "ref" else 1080
    k = min(1.0, short / float(min(src["w"], src["h"])))
    w, h = even(src["w"] * k), even(src["h"] * k)
    mp4 = os.path.join(a.out, a.id + ".mp4")
    gop = max(1, int(round(src["fps"]))) // (2 if a.quality == "clip" else 1)
    crf, maxrate = {"review": (22, 6000), "clip": (19, 14000)}.get(a.quality, (27, 1500))
    snd, gain = (a.sound.rsplit(",", 1) + ["1"])[:2] if a.sound else (None, "1")
    for attempt in range(4):
        cmd = ["ffmpeg", "-v", "error", "-y"]
        if a.trim:
            cmd += ["-ss", "%.4f" % t0, "-t", "%.4f" % dur]
        cmd += ["-i", a.src] + (["-i", snd] if snd else []) + ["-map", "0:v:0"]
        if snd:
            cmd += ["-map", "1:a:0", "-af", "volume=%s,apad" % gain, "-t", "%.4f" % dur, "-c:a", "aac", "-b:a", "160k", "-ac", "2"]
        elif src["audio"] and not a.mute:
            cmd += ["-map", "0:a:0", "-c:a", "aac", "-b:a", "112k", "-ac", "2"]
        cmd += ["-vf", "scale=%d:%d:flags=lanczos,format=yuv420p" % (w, h), "-c:v", "libx264", "-preset", "slow", "-crf", str(crf),
                "-maxrate", "%dk" % maxrate, "-bufsize", "%dk" % (maxrate * 2), "-g", str(gop), "-keyint_min", str(gop),
                "-sc_threshold", "0", "-fps_mode", "passthrough", "-movflags", "+faststart", mp4]
        run(cmd)
        if os.path.getsize(mp4) <= LIMIT:
            break
        crf += 3
        maxrate = int(maxrate * 0.7)
    else:
        sys.exit("could not get %s under 31 MiB; trim it or split it" % mp4)

    out = probe(mp4)

    # poster: the clearest of a few frames (not blown out, not black, with some detail)
    if a.poster_at is not None:
        pt = a.poster_at
    else:
        best, pt = -1, min(out["dur"] * 0.3, max(0.0, out["dur"] - 0.05))
        for frac in (0.3, 0.18, 0.45, 0.6, 0.1, 0.75):
            t = out["dur"] * frac
            st = luma_stats(mp4, t)
            if not st:
                continue
            m, sd = st
            score = sd - abs(m - 110) * 0.25
            if 28 < m < 205 and score > best:
                best, pt = score, t
    poster = os.path.join(a.out, a.id + ".jpg")
    pk = min(1.0, 640.0 / max(out["w"], out["h"]))
    run(["ffmpeg", "-v", "error", "-y", "-ss", "%.3f" % pt, "-i", mp4, "-frames:v", "1", "-vf",
         "scale=%d:%d:flags=lanczos" % (even(out["w"] * pk), even(out["h"] * pk)), "-q:v", "4", poster])

    strip = os.path.join(a.out, a.id + "-strip.jpg")
    make_strip(mp4, strip)

    fps = out["fps"]
    fps = int(round(fps)) if abs(fps - round(fps)) < 0.02 else round(fps, 3)
    print(json.dumps({"id": a.id, "video": mp4, "poster": poster, "strip": strip, "dur": round(out["dur"], 3), "fps": fps,
                      "w": out["w"], "h": out["h"], "bytes": os.path.getsize(mp4)}))


if __name__ == "__main__":
    main()
