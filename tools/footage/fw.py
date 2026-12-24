#!/usr/bin/env python3
"""fw.py OUT_DIR MODEL [--words] FILE [FILE ...]: faster-whisper transcripts in openai-whisper's JSON shape
({"text", "segments": [{"start", "end", "text"}]}), so tools/footage/tx.py and find.py read them.
int8 on the CPU, voice-activity filter on (skips music beds), files already done are skipped. With --words every segment also gets
"words": [{"start", "end", "word"}]. PROMPT in the environment (names, product words) helps the spelling of names."""
import json
import os
import subprocess
import sys
import time

import numpy as np
from faster_whisper import WhisperModel


def load_audio(f):
    """16 kHz mono float32 samples, decoded by ffmpeg (faster-whisper's own reader needs another PyAV)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)

out, name, files = sys.argv[1], sys.argv[2], sys.argv[3:]; words = "--words" in files; files = [f for f in files if f != "--words"]
os.makedirs(out, exist_ok=True)
model = WhisperModel(name, device="cpu", compute_type="int8", cpu_threads=os.cpu_count())
for f in files:
    key = os.path.splitext(os.path.basename(f))[0]
    dst = os.path.join(out, key + ".json")
    if os.path.exists(dst) and os.path.getsize(dst) > 0:
        continue
    t = time.time()
    segs, info = model.transcribe(load_audio(f), language="en", beam_size=1, vad_filter=True, condition_on_previous_text=False, word_timestamps=words, initial_prompt=os.environ.get("PROMPT") or None)
    rows = [dict({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text}, **({"words": [{"start": round(w.start, 2), "end": round(w.end, 2), "word": w.word} for w in s.words]} if words else {})) for s in segs]
    json.dump({"text": "".join(r["text"] for r in rows), "segments": rows, "language": "en"}, open(dst, "w"))
    print("%s %.0fs audio in %.0fs" % (key, info.duration, time.time() - t), flush=True)
print("FW_DONE", flush=True)
