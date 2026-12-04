"""The audio clock of the cal-ai film (v4): which audio plays when, in film seconds.

v4 (the team's notes on v3.2): the narrator back at normal speed (vo.wav; v3 played vo_fast.wav at 115%). Kept from
v3: pauses longer than 0.12 s cut down to 0.08 s (cuts sit inside the silence), pieces butted with 0.02-0.04 s gaps.
Seth's lines play at normal speed, cut to the words of the script (its "..." marks where), at real pauses.

Word times: the VO from tools/data/vo_words.json (Parakeet on the voiceover) divided by SPEED (1.0 now; at 1.15 they
matched a Parakeet pass on vo_fast.wav to a median 3 ms), Seth's pieces from
tools/data/pieces/*.json (Parakeet run on each cut piece of the levelled audio, so they sit on the
same timeline the film plays). Run this file to print every word in film time with its index.
"""
import json, os, wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FPS = 30
KEEP = 0.04          # silence kept on each side of a compressed pause
MIN_PAUSE = 0.12     # pauses longer than this get compressed
SPEED = 1.0          # the narrator at normal speed (v4; v3 played vo_fast.wav at 1.15)


def silences(wav, thresh_db=-40.0, min_len=0.10, hop=0.01):
    w = wave.open(wav)
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    n = int(hop * sr)
    rms = np.sqrt(np.convolve(x ** 2, np.ones(n) / n, mode="same")[::n] + 1e-12)
    quiet = 20 * np.log10(rms) < thresh_db
    out, start = [], None
    for i, q in enumerate(quiet):
        t = i * hop
        if q and start is None:
            start = t
        elif not q and start is not None:
            if t - start >= min_len:
                out.append((round(start, 3), round(t, 3)))
            start = None
    return out


VO_WAV = os.path.join(ROOT, "assets", "audio", "vo.wav" if SPEED == 1.0 else "vo_fast.wav")
# the narrator's sections between Seth's lines (seconds in the original vo.wav; divided by SPEED for vo_fast.wav)
VO_SECTIONS_SRC = {"v1": (0.0, 10.48), "v2": (10.72, 19.16), "v3": (19.25, 44.73), "v4": (44.84, 51.95), "v5": (52.05, 62.20)}
VO_SECTIONS = {k: (round(a / SPEED, 3), round(b / SPEED, 3)) for k, (a, b) in VO_SECTIONS_SRC.items()}
SETH = ["s1", "s2a", "s2b", "s2c", "s3", "s4a", "s4b"]
ORDER = ["v1", "s1", "v2", "s2a", "s2b", "s2c", "v3", "s3", "v4", "s4a", "s4b", "v5"]
GAP = {("s2a", "s2b"): 0.02, ("s2b", "s2c"): 0.02, ("s4a", "s4b"): 0.02}
GAP_DEFAULT = 0.04
END_HOLD = 0.32      # the film ends just after "in the world" (the user cut the closing quote card)


def vo_pieces(a, b, sil):
    """Split [a, b) of the VO at compressible pauses."""
    cuts = [(s, e) for (s, e) in sil if s > a + 0.05 and e < b - 0.05 and e - s > MIN_PAUSE]
    pieces, cur = [], a
    for s, e in cuts:
        pieces.append((cur, s + KEEP))
        cur = e - KEEP
    pieces.append((cur, b))
    return pieces


def build():
    sil = silences(VO_WAV)
    seth = {k: json.load(open(os.path.join(HERE, "data", "pieces", f"{k}.json"))) for k in SETH}
    vo_words = [dict(w, start=round(w["start"] / SPEED, 3), end=round(w["end"] / SPEED, 3))
                for w in json.load(open(os.path.join(HERE, "data", "vo_words.json")))]
    audio, words = [], []
    t = 0.0
    prev = None
    for seg in ORDER:
        if prev is not None:
            t += GAP.get((prev, seg), GAP_DEFAULT)
        if seg.startswith("v"):
            a, b = VO_SECTIONS[seg]
            pieces = vo_pieces(a, b, sil)
            starts = []
            for pa, pb in pieces:
                starts.append(t)
                t += pb - pa
            for i, ((pa, pb), t0) in enumerate(zip(pieces, starts)):
                audio.append({"id": f"{seg}_{i:02d}", "seg": seg, "src": os.path.basename(VO_WAV), "in": round(pa, 3), "out": round(pb, 3), "film": round(t0, 3)})
            # each word goes to the piece it overlaps most (ASR starts can sit a little before a pause ends)
            for w in vo_words:
                # a word belongs to the section its onset (+80 ms) falls in, so none plays twice
                if not (a - 0.1 <= w["start"] + 0.08 < b):
                    continue
                best, k = 0.0, None
                for i, (pa, pb) in enumerate(pieces):
                    ov = min(w["end"], pb) - max(w["start"], pa)
                    if ov > best:
                        best, k = ov, i
                if k is None:
                    continue
                pa, pb = pieces[k]
                s0 = starts[k] + max(w["start"], pa) - pa
                words.append({"seg": seg, "text": w["text"], "start": round(s0, 3),
                              "end": round(starts[k] + min(w["end"], pb) - pa, 3)})
        else:
            p = seth[seg]
            a, b = p["in"], p["out"]
            audio.append({"id": seg, "seg": seg, "src": f"{p['source']}.wav", "in": a, "out": b, "film": round(t, 3)})
            for w in p["words"]:
                words.append({"seg": seg, "text": w["text"], "start": round(t + w["start"] - a, 3),
                              "end": round(t + min(w["end"], b) - a, 3)})
            t += b - a
        prev = seg
    voice_end = round(t + 0.35, 3)          # just after the last spoken word
    duration = round(voice_end + END_HOLD, 3)
    return audio, words, voice_end, duration


AUDIO, WORDS, VOICE_END, DURATION = build()


def film_words():
    return WORDS


def seg_span(seg):
    xs = [a for a in AUDIO if a["seg"] == seg]
    return xs[0]["film"], round(xs[-1]["film"] + xs[-1]["out"] - xs[-1]["in"], 3)


if __name__ == "__main__":
    for seg in ORDER:
        a, b = seg_span(seg)
        print(f"{seg:4} film {a:6.2f}-{b:6.2f}")
    print(f"voice ends {VOICE_END}  duration {DURATION}  audio pieces {len(AUDIO)}")
    cur = None
    line = []
    for i, w in enumerate(WORDS):
        if w["seg"] != cur:
            if line:
                print("   " + " ".join(line))
            cur = w["seg"]
            line = []
            print(f"[{cur}]")
        line.append(f"{i}:{w['text']}@{w['start']:.2f}")
        if len(line) == 8:
            print("   " + " ".join(line))
            line = []
    if line:
        print("   " + " ".join(line))
