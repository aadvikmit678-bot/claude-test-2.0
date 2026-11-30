"""The audio clock of the cal-ai film: which source plays when, in film seconds.

Each segment: (id, source, src_in, src_out, film_start). Word times come from the
Parakeet transcripts in tools/data/. Run it to print every word in film time.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))

# id, source wav, source in, source out, film start
SEGMENTS = [
    ("v1", "vo",     0.00, 10.42,  0.00),
    ("s1", "seth_1", 4.06,  5.875, 10.54),
    ("v2", "vo",    10.70, 19.03, 12.50),
    ("s2", "seth_2", 0.05,  5.28, 21.03),
    ("s3", "seth_3", 0.00,  6.70, 26.36),
    ("v3", "vo",    19.18, 44.62, 33.31),
    ("s4", "seth_4", 0.00,  3.125, 58.85),
    ("v4", "vo",    44.78, 51.88, 62.18),
    ("s5", "seth_5", 0.10,  8.25, 69.43),
    ("v5", "vo",    52.08, 62.15, 77.88),
]
END_CARD = 88.35          # the quote card starts here (no voice under it)
DURATION = 95.0


def words(src):
    name = "vo_words.json" if src == "vo" else f"{src}_words.json"
    return json.load(open(os.path.join(HERE, "data", name)))


def film_words():
    out = []
    for sid, src, a, b, f0 in SEGMENTS:
        for w in words(src):
            if w["start"] >= a - 0.02 and w["start"] < b - 0.05:
                out.append({"seg": sid, "text": w["text"],
                            "start": round(f0 + w["start"] - a, 3),
                            "end": round(f0 + min(w["end"], b) - a, 3)})
    return out


if __name__ == "__main__":
    for sid, src, a, b, f0 in SEGMENTS:
        print(f"{sid:3} {src:7} src {a:6.2f}-{b:6.2f}  film {f0:6.2f}-{f0 + b - a:6.2f}")
    cur = None
    line = []
    for w in film_words():
        if w["seg"] != cur:
            if line: print("   " + " ".join(line))
            cur = w["seg"]; line = []
            print(f"[{cur}]")
        line.append(f"{w['text']}@{w['start']:.2f}")
        if len(line) == 9:
            print("   " + " ".join(line)); line = []
    if line: print("   " + " ".join(line))
