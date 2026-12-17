#!/usr/bin/env python3
"""wiggle: add the minimal shake (After Effects' wiggle(3, 12)) to one HyperFrames scene file. See PRESET.md.

    python3 recipe.py compositions/c_b.html 0:80              # float the whole of a scene's frames 0-80
    python3 recipe.py compositions/c_d.html 49:95 --f0 151    # only frames 49-95; the scene starts at film frame 151
    python3 recipe.py compositions/c_a.html 0:21 --amp 8      # a smaller shake

It wraps everything inside the scene's #root in a floating layer (with the scene's background as its first child
and the page motion blur switched off on it) and calls wiggleLayer() from wiggle.js before the timeline is
registered. Run it again on the same file and it does nothing. Use it only where the frame would otherwise sit
still: photos, type pages, graphics. Footage that already moves does not need it.
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scene")
    ap.add_argument("ranges", help="local frame ranges, e.g. 0:21,49:95")
    ap.add_argument("--f0", type=int, default=0, help="the scene's first frame in the film")
    ap.add_argument("--amp", type=float, default=12)
    ap.add_argument("--freq", type=float, default=3)
    ap.add_argument("--fps", type=float, default=30)
    a = ap.parse_args()
    s = open(a.scene).read()
    if "wiggleLayer(" in s:
        print("already has the wiggle:", a.scene)
        return
    m = re.search(r'<div id="root" data-composition-id="([^"]+)"[^>]*data-duration="([0-9.]+)"[^>]*>', s)
    if not m:
        sys.exit("no #root with data-composition-id and data-duration in " + a.scene)
    cid, dur_s = m.group(1), float(m.group(2))
    bg = re.search(r"#root\{background:([^;}]+)", s)
    bg = bg.group(1) if bg else "transparent"
    wid = f"{cid}-wg"
    # wrap the root's children: open after the root tag, close before the root's closing tag (the one before <script>)
    s = s[:m.end()] + (f'<div id="{wid}" class="layer" data-motion-blur="off" data-layout-allow-overflow '
                       f'style="position:absolute;inset:0;"><div style="position:absolute;inset:0;background:{bg};"></div>') + s[m.end():]
    i = s.index("<script")
    j = s.rindex("</div>", 0, i)
    s = s[:j] + "</div>" + s[j:]
    ranges = [[int(x) for x in r.split(":")] for r in a.ranges.split(",")]
    js = open(os.path.join(HERE, "wiggle.js")).read()
    call = (f'wiggleLayer(tl, "#{wid}", {ranges}, {a.f0}, {round(dur_s * a.fps)}, '
            f'{{amp: {a.amp}, freq: {a.freq}, fps: {a.fps}}});')
    k = s.index(f'window.__timelines["{cid}"]')
    s = s[:k] + js + "\n" + call + "\n" + s[k:]
    open(a.scene, "w").write(s)
    print(f"wiggle added to {a.scene}: frames {ranges}, ±{a.amp} px at {a.freq}/s")


if __name__ == "__main__":
    main()
