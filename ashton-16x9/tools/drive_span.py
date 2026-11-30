"""Fetch only the bytes of an MP4 on Drive that a few time spans need (closed Range requests still work when the
file's open-ended download quota is spent), into a sparse local copy that ffmpeg can seek in.

usage: python3 -I drive_span.py <drive id> <out.mp4> <t0>:<t1> [<t0>:<t1> ...]
"""
import struct
import subprocess
import sys

URL = "https://drive.usercontent.google.com/download?id={}&export=download&confirm=t"


def get(url, a, b):
    for _ in range(6):
        r = subprocess.run(["curl", "-s", "-f", "-r", f"{a}-{b}", url], capture_output=True, timeout=600)
        if r.returncode == 0 and len(r.stdout) == b - a + 1:
            return r.stdout
    raise SystemExit(f"range {a}-{b} failed")


def total_size(url):
    r = subprocess.run(["curl", "-s", "-D", "-", "-o", "/dev/null", "-r", "0-0", url], capture_output=True, text=True, timeout=120)
    for line in r.stdout.splitlines():
        if line.lower().startswith("content-range"):
            return int(line.split("/")[-1])
    raise SystemExit("no content-range")


def boxes(buf, a, b):
    while a + 8 <= b:
        size, typ = struct.unpack(">I4s", buf[a:a + 8])
        hdr = 8
        if size == 1:
            size = struct.unpack(">Q", buf[a + 8:a + 16])[0]
            hdr = 16
        elif size == 0:
            size = b - a
        yield typ.decode("latin1"), a + hdr, a + size
        a += size


def find(buf, a, b, path):
    for typ, s, e in boxes(buf, a, b):
        if typ == path[0]:
            return (s, e) if len(path) == 1 else find(buf, s, e, path[1:])
    return None


def track_tables(buf, s, e):
    hd = find(buf, s, e, ["mdia", "hdlr"])
    kind = buf[hd[0] + 8:hd[0] + 12].decode("latin1")
    md = find(buf, s, e, ["mdia", "mdhd"])
    ver = buf[md[0]]
    scale = struct.unpack(">I", buf[md[0] + (20 if ver == 1 else 12):md[0] + (24 if ver == 1 else 16)])[0]
    st = find(buf, s, e, ["mdia", "minf", "stbl"])

    def tab(name):
        return find(buf, st[0], st[1], [name])
    # sample times
    a, _ = tab("stts")
    n = struct.unpack(">I", buf[a + 4:a + 8])[0]
    times, t = [], 0
    for i in range(n):
        cnt, d = struct.unpack(">II", buf[a + 8 + 8 * i:a + 16 + 8 * i])
        for _ in range(cnt):
            times.append(t)
            t += d
    # sizes
    a, _ = tab("stsz")
    fixed, n = struct.unpack(">II", buf[a + 4:a + 12])
    sizes = [fixed] * n if fixed else list(struct.unpack(f">{n}I", buf[a + 12:a + 12 + 4 * n]))
    # chunk offsets
    co = tab("stco")
    if co:
        a = co[0]
        n = struct.unpack(">I", buf[a + 4:a + 8])[0]
        offs = list(struct.unpack(f">{n}I", buf[a + 8:a + 8 + 4 * n]))
    else:
        a = tab("co64")[0]
        n = struct.unpack(">I", buf[a + 4:a + 8])[0]
        offs = list(struct.unpack(f">{n}Q", buf[a + 8:a + 8 + 8 * n]))
    # sample -> chunk
    a, _ = tab("stsc")
    n = struct.unpack(">I", buf[a + 4:a + 8])[0]
    runs = [struct.unpack(">III", buf[a + 8 + 12 * i:a + 20 + 12 * i]) for i in range(n)]
    pos, si = [], 0
    for ci in range(len(offs)):
        spc = [r for r in runs if r[0] <= ci + 1][-1][1]
        o = offs[ci]
        for _ in range(spc):
            if si >= len(sizes):
                break
            pos.append(o)
            o += sizes[si]
            si += 1
    ss = tab("stss")
    sync = None
    if ss:
        n = struct.unpack(">I", buf[ss[0] + 4:ss[0] + 8])[0]
        sync = [x - 1 for x in struct.unpack(f">{n}I", buf[ss[0] + 8:ss[0] + 8 + 4 * n])]
    return kind, scale, times, sizes, pos, sync


def main():
    did, out, spans = sys.argv[1], sys.argv[2], [tuple(map(float, s.split(":"))) for s in sys.argv[3:]]
    url = URL.format(did)
    size = total_size(url)
    head = get(url, 0, 4095)
    # walk the top-level boxes to find moov (fetching it whole)
    a, moov = 0, None
    while a < size:
        hdr = get(url, a, a + 15) if a >= len(head) else head[a:a + 16]
        sz, typ = struct.unpack(">I4s", hdr[:8])
        if sz == 1:
            sz = struct.unpack(">Q", hdr[8:16])[0]
        if typ == b"moov":
            moov = (a, get(url, a, a + sz - 1))
            break
        a += sz
    ranges = [(0, min(size - 1, 1 << 17)), (moov[0], moov[0] + len(moov[1]) - 1)]
    buf = moov[1]
    for typ, s, e in boxes(buf, 8, len(buf)):
        if typ != "trak":
            continue
        kind, scale, times, sizes, pos, sync = track_tables(buf, s, e)
        for t0, t1 in spans:
            idx = [i for i, t in enumerate(times) if t0 - 0.5 <= t / scale <= t1 + 0.5]
            if not idx:
                continue
            i0 = idx[0]
            if sync is not None:
                i0 = max([k for k in sync if k <= i0] or [0])
            lo, hi = pos[i0], max(pos[i] + sizes[i] for i in idx)
            ranges.append((max(0, lo - (1 << 20)), min(size - 1, hi + (1 << 20))))
            print(f"  {kind} {t0}-{t1}s: samples {i0}-{idx[-1]}, bytes {lo}-{hi} ({(hi - lo) / 1e6:.1f} MB)")
    ranges.sort()
    merged = []
    for r in ranges:
        if merged and r[0] <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], r[1]))
        else:
            merged.append(r)
    with open(out, "wb") as f:
        f.truncate(size)
        for lo, hi in merged:
            step = 16 << 20
            for b0 in range(lo, hi + 1, step):
                b1 = min(hi, b0 + step - 1)
                f.seek(b0)
                f.write(get(url, b0, b1))
    print(f"wrote {out}: {sum(h - l + 1 for l, h in merged) / 1e6:.1f} MB of {size / 1e6:.1f} MB")


main()
