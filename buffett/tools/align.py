"""Forced alignment of every spoken word in the Buffett film (to about 20 ms), so each caption lands on its word.

The method is the BlackRock edit's (blackrock-open/tools/align.py): the transcript is aligned to the sound with
torchaudio's character CTC model WAV2VEC2_ASR_BASE_960H and torchaudio.functional.forced_align. Whisper's own word
times were up to 0.3 s late here.

    python3 tools/align.py <scratch>/wb            # writes tools/words/<piece>.json (seconds in the piece's file)

Needs torch + torchaudio; the film's other scripts read the JSON and don't need torch.
"""
import json
import os
import re
import subprocess
import sys

import numpy as np
import torch
import torchaudio
import torchaudio.functional as AF

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = f"{HERE}/words"

# how a written word is said
SAY = {
    "Buffett": "BUFFET", "$150": "ONE HUNDRED FIFTY", "McDonald's": "MC DONALD'S", "drive-thru,": "DRIVE THROUGH",
    "$20": "TWENTY DOLLAR", "trillion-dollar": "TRILLION DOLLAR", "longtime": "LONG TIME", "$10,000": "TEN THOUSAND DOLLAR",
    "1965": "NINETEEN SIXTY FIVE", "$600": "SIX HUNDRED", "60": "SIXTY", "1958": "NINETEEN FIFTY EIGHT",
    "$31,500.": "THIRTY ONE THOUSAND FIVE HUNDRED DOLLARS", "99%": "NINETY NINE PER CENT", "all-time": "ALL TIME",
    "sleepwalk": "SLEEP WALK",
}
SCALE = {"billion,": "BILLION DOLLARS", "million": "MILLION DOLLARS"}

VO = ("Warren Buffett was the greatest investor of all time. The Oracle of Omaha. A man worth around $150 billion, "
      "who still counted his change at a McDonald's drive-thru, with a cherry coke in one hand and a $20 flip phone "
      "in the other. The same man took Berkshire Hathaway, a failing textile mill, and turned it into a "
      "trillion-dollar empire with his longtime partner, Charlie Munger. A $10,000 investment in Berkshire in 1965 "
      "grew into a stake worth over $600 million over the next 60 years. Through all of it, he never changed. He "
      "lived in the same house he bought in 1958 for $31,500. He drove himself to work and wrote his own letters to "
      "shareholders. Same Cadillac, same cherry coke for decades. And in the end, he pledged more than 99% of his "
      "fortune to charity. In the last of his letters, he wrote this. \"Kindness is costless, but also priceless.\" "
      "He taught the world how to invest, but more than that, he taught us how to live.").split()
# the job clip; "you, you jump" is said with the word twice
JOB = ("The world is a great movie to watch, but you don't want to sleepwalk through life. The important thing to do "
       "is to look for the job you would take if you didn't need a job. And life is wonderful then. I mean, you "
       "know, you, you jump out of bed in the morning because you're really looking forward").split()
CONSIDER = ("I'd like to know, we all consider you to be the financial business experts, and we look to you and "
            "follow your lead, but when you need advice, who do you go to?").split()
FUNNY = "Well, usually I look in the mirror.".split()
BEST1 = "The best thing you can do is to be exceptionally good at something.".split()
BEST2 = "So the best investment, by far, is anything that develops yourself.".split()
TEST = "Testing. One million, two million.".split()
FAVS = "What is your favorite all-time song? It's undoubtedly, it's My Way.".split()


def spoken(words):
    out = []
    for i, w in enumerate(words):
        key = w.strip().strip('"')
        prev = words[i - 1] if i else ""
        if key in SCALE and prev.startswith("$"):
            say = SCALE[key]
        else:
            say = SAY.get(key, SAY.get(key.strip(",.?!"), key))
        parts = [re.sub(r"[^A-Z']", "", p) for p in say.upper().replace("’", "'").split()]
        out.append([p for p in parts if p])
    return out


def load(path, t0=None, t1=None):
    cmd = ["ffmpeg", "-v", "error"]
    if t0 is not None:
        cmd += ["-ss", str(t0)]
    cmd += ["-i", path]
    if t1 is not None:
        cmd += ["-t", str(t1 - (t0 or 0))]
    raw = subprocess.run(cmd + ["-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


_MODEL = None


def align(x, words):
    global _MODEL
    bundle = torchaudio.pipelines.WAV2VEC2_ASR_BASE_960H
    if _MODEL is None:
        _MODEL = bundle.get_model().eval()
    idx = {c: i for i, c in enumerate(bundle.get_labels())}
    with torch.inference_mode():
        em, _ = _MODEL(torch.from_numpy(x)[None])
        lp = torch.log_softmax(em, -1)
    step = len(x) / 16000 / lp.shape[1]
    toks, owner = [], []
    for wi, parts in enumerate(spoken(words)):
        for p in parts:
            if toks:
                toks.append(idx["|"])
                owner.append(-1)
            for ch in p:
                toks.append(idx[ch])
                owner.append(wi)
    ali, sc = AF.forced_align(lp, torch.tensor([toks], dtype=torch.int32), blank=0)
    spans = AF.merge_tokens(ali[0], sc[0].exp())
    assert len(spans) == len(toks), (len(spans), len(toks))
    out = []
    for wi, w in enumerate(words):
        mine = [s for s, o in zip(spans, owner) if o == wi]
        out.append({"text": w, "start": round(mine[0].start * step, 3), "end": round(mine[-1].end * step, 3),
                    "score": round(float(np.mean([s.score for s in mine])), 3)})
    return out


if __name__ == "__main__":
    S = os.path.abspath(sys.argv[1])
    JOBS = {   # piece -> (audio file, offset of the file in its source, words)
        "vo": (f"{S}/vo/vo.mp3", 0.0, VO),
        "job": (f"{S}/sep/out/htdemucs/job_mix/vocals.wav", 0.0, JOB),
        "consider": (f"{S}/sep/out/htdemucs/consider_mix/vocals.wav", 0.0, CONSIDER),
        "funny": (f"{S}/dtw/funny.wav", 285.90, FUNNY),
        "best1": (f"{S}/dtw/best1.wav", 64.87, BEST1),
        "best2": (f"{S}/dtw/best2.wav", 123.80, BEST2),
        "test": (f"{S}/dtw/test.wav", 258.70, TEST),
        "favs": (f"{S}/dtw/favs.wav", 15.25, FAVS),
    }
    os.makedirs(OUT, exist_ok=True)
    for name, (audio, off, words) in JOBS.items():
        if len(sys.argv) > 2 and name not in sys.argv[2:]:
            continue
        res = align(load(audio), words)
        for r in res:            # source time, for the edit (the piece's file starts at `off` in its source)
            r["src_start"], r["src_end"] = round(r["start"] + off, 3), round(r["end"] + off, 3)
        json.dump(res, open(f"{OUT}/{name}.json", "w"), indent=0)
        weak = [f"{r['text']}({r['score']})" for r in res if r["score"] < 0.35]
        print(f"{name}: {len(res)} words, mean {np.mean([r['score'] for r in res]):.2f}; weak: {' '.join(weak)}")
        print("   " + "  ".join(f"{r['text']}@{r['src_start']:.2f}" for r in res))
