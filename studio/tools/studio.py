#!/usr/bin/env python3
"""Media helper for Raw Canvas Studio. Needs ffmpeg, ffprobe and (for links) yt-dlp.

  studio.py fetch URL [--out DIR]             download a reel or video and make a small copy for the studio
  studio.py proxy FILE [--out FILE] [--height 540]   make a small copy of a local video (for upload, max 32 MB)
  studio.py clip FILE IN OUT OUTFILE [--height 540]  cut one part (re-encoded, frame accurate), e.g. a preset demo
  studio.py sheet FILE IN OUT OUTDIR [--fps 12]      dense contact sheets of one part, with a time on every frame
  studio.py probe FILE                         print duration, size and frame rate as JSON
  studio.py brief DIR                          turn the board's exported collections (JSON lines) into a readable brief

Times are seconds or m:ss(.ms). Every command prints one JSON object on its last line.
Run with: python3 -I studio/tools/studio.py ...
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys

MAX_BYTES = 30 * 1024 * 1024  # stay under the 32 MB upload limit


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def secs(value):
    parts = str(value).strip().split(":")
    total = 0.0
    for p in parts:
        total = total * 60 + float(p)
    return total


def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_type,width,height,r_frame_rate,avg_frame_rate",
             "-of", "json", path])
    if r.returncode != 0:
        raise SystemExit(f"ffprobe failed on {path}: {r.stderr.strip()[:300]}")
    info = json.loads(r.stdout)
    video = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    rate = video.get("avg_frame_rate") or video.get("r_frame_rate") or "0/1"
    try:
        num, den = rate.split("/")
        fps = round(float(num) / float(den), 3) if float(den) else 0
    except ValueError:
        fps = 0
    return {
        "duration": round(float(info.get("format", {}).get("duration", 0) or 0), 3),
        "bytes": int(info.get("format", {}).get("size", 0) or 0),
        "width": video.get("width"), "height": video.get("height"), "fps": fps,
        "has_audio": any(s.get("codec_type") == "audio" for s in info.get("streams", [])),
    }


def make_proxy(src, dst, height=540, start=None, end=None):
    """H.264/AAC MP4 that plays in a browser, short side scaled to `height`, under MAX_BYTES."""
    meta = probe(src)
    w, h = meta.get("width") or 1920, meta.get("height") or 1080
    scale = f"scale=-2:{height}" if w >= h else f"scale={height}:-2"
    if min(w, h) <= height:
        scale = "scale=trunc(iw/2)*2:trunc(ih/2)*2"
    for crf in (26, 29, 32, 35):
        cmd = ["ffmpeg", "-v", "error", "-y"]
        if start is not None:
            cmd += ["-ss", f"{start:.3f}"]
        cmd += ["-i", src]
        if end is not None:
            cmd += ["-t", f"{end - (start or 0):.3f}"]
        cmd += ["-vf", scale, "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-pix_fmt", "yuv420p",
                "-g", "30", "-c:a", "aac", "-b:a", "96k", "-ac", "2", "-movflags", "+faststart", dst]
        r = run(cmd)
        if r.returncode != 0:
            raise SystemExit(f"ffmpeg failed: {r.stderr.strip()[:400]}")
        if os.path.getsize(dst) <= MAX_BYTES:
            break
    out = probe(dst)
    out["path"] = os.path.abspath(dst)
    return out


def cmd_fetch(a):
    m = re.search(r"instagram\.com/(?:reels?|p|tv)/([A-Za-z0-9_-]+)", a.url) or re.search(r"(?:youtu\.be/|[?&]v=|shorts/)([A-Za-z0-9_-]{6,})", a.url)
    key = m.group(1) if m else re.sub(r"[^A-Za-z0-9]+", "-", a.url)[-40:].strip("-")
    out = os.path.join(a.out, key)  # one new folder per download
    os.makedirs(out, exist_ok=True)
    src = os.path.join(out, "source.mp4")
    if not os.path.exists(src):
        r = run(["yt-dlp", "--no-playlist", "--no-warnings", "-f", "mp4/bestvideo*+bestaudio/best", "--merge-output-format", "mp4",
                 "-o", os.path.join(out, "source.%(ext)s"), "--print-json", a.url], timeout=600)
        if r.returncode != 0 or not os.path.exists(src):
            found = [f for f in os.listdir(out) if f.startswith("source.")]
            if found:
                src = os.path.join(out, found[0])
            else:
                print(json.dumps({"ok": False, "url": a.url, "error": (r.stderr or "download failed").strip()[-400:]}))
                return 1
        title = ""
        try:
            info = json.loads(r.stdout.strip().splitlines()[-1])
            title = info.get("title") or ""
            uploader = info.get("uploader") or info.get("channel") or ""
        except (ValueError, IndexError):
            uploader = ""
    else:
        title, uploader = "", ""
    proxy = make_proxy(src, os.path.join(out, "proxy.mp4"), a.height)
    print(json.dumps({"ok": True, "url": a.url, "key": key, "title": title, "uploader": uploader, "source": os.path.abspath(src), "source_meta": probe(src), "proxy": proxy}))
    return 0


def cmd_proxy(a):
    dst = a.out or os.path.splitext(a.file)[0] + ".proxy.mp4"
    print(json.dumps({"ok": True, "proxy": make_proxy(a.file, dst, a.height)}))
    return 0


def cmd_clip(a):
    t0, t1 = secs(a.start), secs(a.end)
    if t1 <= t0:
        raise SystemExit("OUT must be after IN")
    os.makedirs(os.path.dirname(os.path.abspath(a.outfile)) or ".", exist_ok=True)
    meta = make_proxy(a.file, a.outfile, a.height, t0, t1)
    poster = os.path.splitext(a.outfile)[0] + ".jpg"
    at = t0 + (t1 - t0) * (a.poster_at if a.poster_at is not None else 0.5)
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{at:.3f}", "-i", a.file, "-frames:v", "1", "-vf", "scale=640:-2", "-q:v", "4", poster])
    print(json.dumps({"ok": True, "clip": meta, "poster": os.path.abspath(poster) if os.path.exists(poster) else None, "in": t0, "out": t1}))
    return 0


def cmd_sheet(a):
    """Contact sheets of one part of a video: every frame carries its time, so a moment can be named exactly."""
    t0, t1 = secs(a.start), secs(a.end)
    os.makedirs(a.outdir, exist_ok=True)
    fps = a.fps
    n = max(1, math.ceil((t1 - t0) * fps))
    cols, rows = a.cols, a.rows
    per = cols * rows
    sheets = []
    for i in range(math.ceil(n / per)):
        s0 = t0 + i * per / fps
        dur = min(per / fps, t1 - s0)
        if dur <= 0:
            break
        dst = os.path.join(a.outdir, f"sheet_{i + 1:02d}.jpg")
        label = f"drawtext=text='%{{pts\\:hms\\:{s0:.3f}}}':x=6:y=6:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.6"
        vf = f"fps={fps},scale={a.width}:-2,{label},tile={cols}x{rows}:margin=4:padding=3:color=white"
        r = run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s0:.3f}", "-t", f"{dur:.3f}", "-i", a.file, "-vf", vf, "-frames:v", "1", "-q:v", "3", dst])
        if r.returncode != 0:  # drawtext may be missing in some builds: fall back to unlabelled sheets
            vf = f"fps={fps},scale={a.width}:-2,tile={cols}x{rows}:margin=4:padding=3:color=white"
            run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s0:.3f}", "-t", f"{dur:.3f}", "-i", a.file, "-vf", vf, "-frames:v", "1", "-q:v", "3", dst])
        if os.path.exists(dst):
            sheets.append({"path": os.path.abspath(dst), "from": round(s0, 3), "to": round(s0 + dur, 3)})
    print(json.dumps({"ok": True, "in": t0, "out": t1, "fps": fps, "frames": n, "frame_time": "frame k of a sheet is at sheet.from + k / fps", "sheets": sheets}))
    return 0


def cmd_probe(a):
    print(json.dumps(probe(a.file)))
    return 0


def load_dir(d):
    """Read collection exports: <name>.jsonl (one document per line, as db_list as_file writes them) or <name>.json."""
    data = {}
    for name in ("projects", "lines", "refs", "clips", "presets", "rules", "cuts", "notes"):
        rows = []
        for ext in (".jsonl", ".json"):
            p = os.path.join(d, name + ext)
            if not os.path.exists(p):
                continue
            text = open(p, encoding="utf-8").read().strip()
            try:
                loaded = json.loads(text)
                rows = loaded if isinstance(loaded, list) else [loaded]
            except ValueError:
                rows = [json.loads(line) for line in text.splitlines() if line.strip().startswith("{")]
            break
        out = {}
        for r in rows:
            body = r.get("data", r) if isinstance(r, dict) else {}
            rid = r.get("id") or body.get("id")
            if rid:
                out[rid] = {**body, "id": rid}
        data[name] = out
    return data


def fmt(t):
    if t is None:
        return "?"
    m = int(t // 60)
    return f"{m}:{t - m * 60:05.2f}"


def cmd_brief(a):
    d = load_dir(a.dir)
    lines_out = []
    projects = [p for p in d["projects"].values() if not a.project or p["id"] == a.project or p.get("name") == a.project]

    def cue_text(c):
        if c.get("kind") == "preset":
            p = d["presets"].get(c.get("id"))
            head = f'PRESET "{p["name"]}" [{p["id"]}] status {p.get("status", "draft")}' if p else "PRESET (deleted)"
        else:
            cl = d["clips"].get(c.get("id"))
            if cl:
                ref = d["refs"].get(cl.get("refId"), {})
                head = f'REFERENCE PART "{cl.get("name", "")}" [{cl["id"]}] {ref.get("url") or ref.get("title") or "upload"} from {fmt(cl.get("in"))} to {fmt(cl.get("out"))} [ref {cl.get("refId")}]'
            else:
                head = "REFERENCE PART (deleted)"
        take = ", ".join(c.get("take") or []) or "everything"
        extra = f'  note: {c["note"]}' if c.get("note") else ""
        return f'   -> {head}\n      take: {take}   match: {(c.get("match") or "exact").upper()}{extra}'

    for p in projects:
        lines_out.append(f'STUDIO BRIEF: {p.get("name")}  [project {p["id"]}]  {p.get("aspect", "16:9")}, {p.get("fps", 24)} fps')
        if p.get("notes"):
            lines_out += ["", "OVERALL DIRECTION", p["notes"]]
        style = p.get("style") or {}
        if style:
            lines_out += ["", "LOOK FOR THE WHOLE VIDEO"]
            for k, v in style.items():
                lines_out.append(f"{k}:")
                if v.get("id"):
                    lines_out.append(cue_text(v))
                if v.get("note"):
                    lines_out.append(f'   note: {v["note"]}')
        rules = [r for r in d["rules"].values() if r.get("on", True) is not False]
        if rules:
            lines_out += ["", "STANDING RULES"] + [f'{i + 1}. {r.get("text", "")}' for i, r in enumerate(sorted(rules, key=lambda r: r.get("createdAt", "")))]
        rows = sorted((l for l in d["lines"].values() if l.get("projectId") == p["id"]), key=lambda l: l.get("idx", 0))
        lines_out += ["", f"SCRIPT ({len(rows)} lines)"]
        for i, l in enumerate(rows):
            t = f' [{fmt(l.get("start"))}-{fmt(l.get("end"))}]' if l.get("start") is not None or l.get("end") is not None else ""
            lines_out.append(f'L{i + 1:02d}{t} ({l.get("status", "todo")}) "{l.get("text", "")}"  [line {l["id"]}]')
            for c in l.get("cues") or []:
                lines_out.append(cue_text(c))
            if l.get("note"):
                lines_out.append(f'   direction: {l["note"]}')
        notes = sorted((n for n in d["notes"].values() if n.get("projectId") == p["id"] and n.get("status") != "done"), key=lambda n: n.get("t", 0))
        if notes:
            lines_out += ["", f"OPEN REVIEW NOTES ({len(notes)})"]
            for n in notes:
                cut = d["cuts"].get(n.get("cutId"), {})
                rng = f'{fmt(n.get("t"))}' + (f'-{fmt(n["tEnd"])}' if n.get("tEnd") is not None else "")
                lines_out.append(f'- {rng} on {cut.get("label", "a cut")}: {n.get("text", "")}  [note {n["id"]}]')
                if n.get("cue"):
                    lines_out.append(cue_text(n["cue"]))
        lines_out.append("")
    waiting = [r for r in d["refs"].values() if r.get("status") == "queued"]
    if waiting:
        lines_out += ["REFERENCES WAITING TO BE FETCHED"] + [f'- {r.get("url")}  [ref {r["id"]}]' for r in waiting]
    print("\n".join(lines_out))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("fetch"); p.add_argument("url"); p.add_argument("--out", default="studio-work/refs"); p.add_argument("--height", type=int, default=540); p.set_defaults(fn=cmd_fetch)
    p = sub.add_parser("proxy"); p.add_argument("file"); p.add_argument("--out"); p.add_argument("--height", type=int, default=540); p.set_defaults(fn=cmd_proxy)
    p = sub.add_parser("clip"); p.add_argument("file"); p.add_argument("start"); p.add_argument("end"); p.add_argument("outfile"); p.add_argument("--height", type=int, default=540); p.add_argument("--poster-at", type=float, default=None, help="0-1, where in the part to take the poster frame"); p.set_defaults(fn=cmd_clip)
    p = sub.add_parser("sheet"); p.add_argument("file"); p.add_argument("start"); p.add_argument("end"); p.add_argument("outdir"); p.add_argument("--fps", type=float, default=12); p.add_argument("--cols", type=int, default=6); p.add_argument("--rows", type=int, default=5); p.add_argument("--width", type=int, default=320); p.set_defaults(fn=cmd_sheet)
    p = sub.add_parser("probe"); p.add_argument("file"); p.set_defaults(fn=cmd_probe)
    p = sub.add_parser("brief"); p.add_argument("dir"); p.add_argument("--project"); p.set_defaults(fn=cmd_brief)
    a = ap.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
