#!/usr/bin/env python3
"""Candidate sheet: each clip as a strip of frames with the reel's title in place, to judge framing, gaze and light.

    python3 tools/sheet.py out.jpg 5-rules 8 "IMG_0934.MOV|2.3|3.2" "51_IMG_0171_1_1.mov|9|10|1.25|1|0.4|265"

Each clip is file|from|to, then optionally zoom|yc|px|nits (nits only for HDR originals, see build_reel.py).
Under every frame: its time, mean brightness and warmth (red over blue in the mid tones), to set beside the reference's.
"""
import concurrent.futures as cf, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw
import build_reel as B

W, H = 270, 480


def frame(a):
    src, t, z, yc, px, nits = a
    m = B.probe(src)
    cw = min(m["w"], m["h"] * W / H) / z
    ch = cw * H / W
    x, y = (min(max(c * full - part / 2, 0), full - part) for c, full, part in ((px, m["w"], cw), (yc, m["h"], ch)))
    vf = f"crop={int(cw)}:{int(ch)}:{int(x)}:{int(y)},scale={W}:{H}:flags=lanczos,"
    if m["hlg"]:
        vf += (f"zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl={nits},format=gbrpf32le,zscale=p=bt709,"
               "tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", src, "-frames:v", "1", "-vf", vf + "format=rgb24",
                          "-f", "rawvideo", "-"], capture_output=True).stdout
    if len(raw) < W * H * 3:
        return Image.new("RGB", (W, H), "maroon")
    im = Image.frombytes("RGB", (W, H), raw)
    c = np.asarray(im).astype(float).reshape(-1, 3)
    l = c @ [.2126, .7152, .0722]
    mid = c[(l > 70) & (l < 200)].mean(0) if ((l > 70) & (l < 200)).any() else [1, 1, 1]
    ImageDraw.Draw(im).text((5, H - 14), f"{t:.2f}s  mean {l.mean():.0f}  warm {mid[0] / mid[2]:.2f}", fill="yellow")
    return im


def main(out, reel, n, *clips):
    n, jobs = int(n), []
    for c in clips:
        f, a, b, *r = c.split("|")
        z, yc, px, nits = [float(v) for v in r] + [1, .5, .5, 340][len(r):]
        jobs += [(B.source(f), float(a) + (float(b) - float(a)) * i / max(n - 1, 1), z, yc, px, nits) for i in range(n)]
    with cf.ThreadPoolExecutor(6) as ex:
        ims = list(ex.map(frame, jobs))
    svg = os.path.join(B.HERE, reel, "title.svg")
    if os.path.exists(svg):                                 # the title, rasterised once in Chromium
        png = os.path.join(tempfile.mkdtemp(), "t.png")
        js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:%d,height:%d}});"
              "await p.setContent('<body style=\"margin:0\">'+require('fs').readFileSync(process.argv[1],'utf8').replace('<svg ','<svg width=\"%d\" height=\"%d\" '));"
              "await p.screenshot({path:process.argv[2],omitBackground:true});await b.close()})()" % (W, H, W, H))
        B.run(["node", "-e", js, svg, png])
        T = Image.open(png).convert("RGBA")
        for im in ims:
            im.paste(T, (0, 0), T)
    S = Image.new("RGB", (n * (W + 4), len(clips) * (H + 4)), "white")
    for i, im in enumerate(ims):
        S.paste(im, ((i % n) * (W + 4), (i // n) * (H + 4)))
    S.save(out, quality=90)
    print(out, S.size)


if __name__ == "__main__":
    main(*sys.argv[1:])
