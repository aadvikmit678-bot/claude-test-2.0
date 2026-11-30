#!/usr/bin/env python3
"""Average the sub-frames scripts/render.mjs streams in (the motion blur of a 360-degree shutter), in float.

stdin: a stream of records, each a 16-byte header (sample index, film frame, samples in that frame, byte length;
little-endian uint32) followed by that many bytes of JPEG. When a film frame has all its samples, its mean is written
to <out dir>/f%04d.jpg (8-bit, rounded once; JPEG q96 to keep the disk small).

Run: python3 -I tools/accumulate.py <out dir>
"""
import os
import struct
import sys

import cv2
import numpy as np

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
acc = {}
src = sys.stdin.buffer
written = 0
while True:
    head = src.read(16)
    if len(head) < 16:
        break
    _, film, n, length = struct.unpack("<IIII", head)
    data = src.read(length)
    img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if n == 1:
        cv2.imwrite(f"{out}/f{film:04d}.jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 96])
        written += 1
        continue
    a = acc.get(film)
    if a is None:
        a = acc[film] = [np.zeros(img.shape, np.float32), 0]
    a[0] += img
    a[1] += 1
    if a[1] == n:
        cv2.imwrite(f"{out}/f{film:04d}.jpg", np.clip(a[0] / n + 0.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 96])
        del acc[film]
        written += 1
print(f"accumulate: wrote {written} frames, {len(acc)} incomplete", file=sys.stderr)
sys.exit(1 if acc else 0)
