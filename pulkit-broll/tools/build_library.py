#!/usr/bin/env python3
"""Rebuild the clip library (assets/clips) from the Frame.io share, for a fresh machine or session.

    python3 tools/build_library.py            only the clips catalog/segments.json uses, up to their last moment
    python3 tools/build_library.py --all      every clip in the share, full length (new uploads get new names)

Gets fresh signed links from the public share (headless Chromium via Playwright), downloads the originals into
.cache/originals and makes the SDR library copies with tools/make_proxy.py (iPhone HLG tone-mapped, constant
30/60 fps, a keyframe a second, no audio). Clips are matched to the catalogue by their Frame.io asset id
(catalog/frameio_manifest.json), so new uploads never rename existing clips. Clips already in assets/clips are
kept. Ends by re-measuring every segment.
"""
import argparse, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHARE = "https://next.frame.io/share/dac1732e-1d9a-4505-adc9-ddbbea51d6ae/021f8bf4-b888-4236-8431-45ccac8c6389"
CACHE = os.path.join(ROOT, ".cache")
ORIG = os.path.join(CACHE, "originals")
LIB = os.path.join(ROOT, "assets", "clips")
SAVED = os.path.join(ROOT, "catalog", "frameio_manifest.json")


def stem_of(name):
    return re.sub(r"[^A-Za-z0-9]+", "_", name.rsplit(".", 1)[0]).strip("_")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--share", default=SHARE)
    a = ap.parse_args()
    os.makedirs(ORIG, exist_ok=True)
    os.makedirs(LIB, exist_ok=True)

    segs = json.load(open(os.path.join(ROOT, "catalog", "segments.json")))["segments"]
    need = {}                                         # library file -> seconds needed from its start
    for s in segs:
        need[s["clip"]] = max(need.get(s["clip"], 0), s["out"] + 1.0)

    saved = json.load(open(SAVED))
    lib_by_id = {x["id"]: x["file"].rsplit(".", 1)[0] + ".mp4" for x in saved["assets"]}
    next_no = max(int(x["file"][:2]) for x in saved["assets"]) + 1

    live_path = os.path.join(CACHE, "manifest_live.json")
    r = subprocess.run(["node", os.path.join(ROOT, "tools", "frameio_manifest.cjs"), a.share, live_path],
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit("could not list the Frame.io share:\n" + r.stderr[-800:])
    live = json.load(open(live_path))["assets"]

    jobs, added = [], []
    for x in live:
        lib = lib_by_id.get(x["id"])
        if lib is None:                               # not in the catalogue's manifest: a new upload
            if not a.all:
                continue
            ext = x["name"].rsplit(".", 1)[-1].lower()
            src_name = f"{next_no:02d}_{stem_of(x['name'])}.{ext}"
            next_no += 1
            lib = src_name.rsplit(".", 1)[0] + ".mp4"
            saved["assets"].append({"order": None, "id": x["id"], "name": x["name"], "file": src_name,
                                    "duration": x.get("duration"), "bytes": x.get("bytes")})
            added.append(lib)
        elif not a.all and lib not in need:
            continue
        if os.path.exists(os.path.join(LIB, lib)):
            continue
        ext = x["name"].rsplit(".", 1)[-1].lower()
        jobs.append((x, lib.rsplit(".", 1)[0] + "." + ext, lib))
    gone = sorted(set(need) - set(lib_by_id[x["id"]] for x in live if x["id"] in lib_by_id))
    if gone:
        print("warning: the share no longer has", gone)
    if added:
        json.dump(saved, open(SAVED, "w"), indent=1)
        print("new in the share (watch them and add their moments to catalog/segments.json):", added)
    print(f"{len(jobs)} clips to fetch and convert")

    def fetch(job):
        x, src, lib = job
        dst = os.path.join(ORIG, src)
        if not (os.path.exists(dst) and os.path.getsize(dst) == x.get("bytes")):
            subprocess.run(["curl", "-sS", "-L", "--fail", "--retry", "4", "-o", dst + ".part", x["original"]], check=True)
            os.replace(dst + ".part", dst)
        return job

    def convert(job):
        x, src, lib = job
        cmd = ["python3", "-I", os.path.join(ROOT, "tools", "make_proxy.py"), os.path.join(ORIG, src), os.path.join(LIB, lib)]
        if not a.all and lib in need and need[lib] < (x.get("duration") or 1e9) - 0.5:
            cmd += ["--until", f"{need[lib]:.2f}"]
        r = subprocess.run(cmd, capture_output=True, text=True)
        print(("ok   " if r.returncode == 0 else "FAIL ") + lib + ("" if r.returncode == 0 else " " + r.stdout[-300:]), flush=True)
        return r.returncode

    with ThreadPoolExecutor(6) as ex:
        fetched = list(ex.map(fetch, jobs))
    with ThreadPoolExecutor(2) as ex:
        fails = sum(1 for rc in ex.map(convert, fetched) if rc)
    subprocess.run(["python3", os.path.join(ROOT, "tools", "measure_segments.py")])
    print("library ready" if not fails else f"{fails} clips failed")


if __name__ == "__main__":
    main()
