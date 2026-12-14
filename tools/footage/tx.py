"""Print a whisper JSON transcript compactly: mm:ss text, segments merged up to ~25 s."""
import json, sys
d = json.load(open(sys.argv[1]))
buf, t0 = [], None
for s in d["segments"]:
    if t0 is None:
        t0 = s["start"]
    buf.append(s["text"].strip())
    if s["end"] - t0 > 25:
        print(f"{int(t0 // 60)}:{t0 % 60:04.1f} " + " ".join(buf)); buf, t0 = [], None
if buf:
    print(f"{int(t0 // 60)}:{t0 % 60:04.1f} " + " ".join(buf))
