"""Carve the H.264 video NAL units out of an MP4 whose index (moov) is missing.
MP4 video samples are runs of [4-byte length][NAL]; audio chunks sit between them. Walk each run; where it breaks,
scan forward for the next spot where a run of at least 3 plausible NALs starts (slice NALs must begin with
first_mb_in_slice = 0, i.e. their first payload bit set). Writes an Annex-B stream (start codes) without SPS/PPS.
usage: python3 -I carve264.py IN.mp4 OUT.264 [start_offset]"""
import sys

src, dst = sys.argv[1], sys.argv[2]
start = int(sys.argv[3]) if len(sys.argv) > 3 else 52
d = open(src, "rb").read()
n = len(d)
VALID = {1, 5, 6, 9}


def nal_ok(i):
    if i + 6 > n:
        return 0
    L = int.from_bytes(d[i:i + 4], "big")
    if not 2 <= L <= 4_000_000 or i + 4 + L > n:
        return 0
    h = d[i + 4]
    t = h & 31
    if h & 0x80 or t not in VALID:
        return 0
    if t == 5 and not (h >> 5) & 3:
        return 0
    if t in (1, 5) and not d[i + 5] & 0x80:
        return 0
    if t in (6, 9) and (h >> 5) & 3:
        return 0
    return L


def run_len(i, need):
    k = 0
    while k < need:
        L = nal_ok(i)
        if not L:
            return k
        i += 4 + L
        k += 1
    return k


out = open(dst, "wb")
i, nals, skipped, gaps = start, 0, 0, 0
types = {}
while i < n - 6:
    L = nal_ok(i)
    if L and run_len(i, 2) >= 1:
        t = d[i + 4] & 31
        types[t] = types.get(t, 0) + 1
        out.write(b"\x00\x00\x00\x01" + d[i + 4:i + 4 + L])
        nals += 1
        i += 4 + L
        continue
    # broken run: search ahead for a run of >= 3 NALs
    j = i + 1
    while j < n - 6 and run_len(j, 3) < 3:
        j += 1
    skipped += j - i
    gaps += 1
    i = j
out.close()
print(f"{nals} NALs, types {types}, {gaps} gaps, {skipped / 1e6:.1f} MB skipped (audio)")
