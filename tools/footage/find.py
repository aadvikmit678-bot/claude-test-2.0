"""Find phrases in a whisper JSON (word-level if present, else segment-level).
Usage: find.py JSON "phrase" ...  -> m:ss.s start-end | segment text"""
import json, re, sys
d = json.load(open(sys.argv[1]))
segs = d["segments"]
def norm(x): return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9$' ]", " ", x.lower())).strip()
def ts(t): return f"{int(t//60)}:{t%60:04.1f}"
for ph in sys.argv[2:]:
    p = norm(ph); hits = 0
    for i, s in enumerate(segs):
        # search across this segment and the next to catch phrases split over a boundary
        two = segs[i:i+2]
        txt = norm(" ".join(x["text"] for x in two))
        if p in txt and not (i > 0 and p in norm(segs[i-1]["text"] + " " + s["text"]) and p not in norm(s["text"]) and p in norm(segs[i-1]["text"])):
            if p in norm(s["text"]) or (len(two) > 1 and p not in norm(two[1]["text"])):
                end = two[-1]["end"] if p not in norm(s["text"]) else s["end"]
                print(f"[{ph}] {ts(s['start'])}-{ts(end)} | {' '.join(x['text'].strip() for x in two)[:220]}")
                hits += 1
    if not hits: print(f"[{ph}] no match")
