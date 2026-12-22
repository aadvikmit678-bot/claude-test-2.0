"""Forced alignment of a stretch of the voiceover to its script (about 20 ms): wav2vec2 character CTC + Viterbi.
    python3 -I tools/align.py script_open.txt 0 13.6 words_open.json
Script words may carry what is said: 1.7=ONE_POINT_SEVEN. Writes [{"w","start","end"}] in seconds of the full voiceover.
"""
import json, os, re, subprocess, sys
import numpy as np, torch
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
HERE = os.path.dirname(os.path.abspath(__file__))
VO = os.path.join(HERE, '..', 'assets', 'audio', 'vo_full.mp3')
script, t0, t1, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', VO, '-ss', str(t0), '-to', str(t1), '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(raw, np.float32).copy(); audio = (audio - audio.mean()) / (audio.std() + 1e-7)
words = open(os.path.join(HERE, script)).read().split()
proc = Wav2Vec2Processor.from_pretrained('facebook/wav2vec2-base-960h')
model = Wav2Vec2ForCTC.from_pretrained('facebook/wav2vec2-base-960h').eval()
vocab = proc.tokenizer.get_vocab(); blank, sep = vocab['<pad>'], vocab['|']
with torch.inference_mode(): logits = model(torch.from_numpy(audio)[None]).logits[0]
em = torch.log_softmax(logits, -1).numpy(); spf = len(audio) / 16000 / em.shape[0]
toks, owner, show = [sep], [-1], []
for i, w in enumerate(words):
    disp, _, say = w.partition('='); show.append(disp)
    for part in (say or disp).upper().replace('_', ' ').replace('-', ' ').split():
        for ch in re.sub(r"[^A-Z']", '', part): toks.append(vocab[ch]); owner.append(i)
        toks.append(sep); owner.append(-1)
T, J = em.shape[0], len(toks); tk = np.array(toks)
tr = np.full((T, J), -np.inf); tr[0, 0] = 0; tr[1:, 0] = np.cumsum(em[1:, blank]); tr[-J + 1:, 0] = np.inf
for t in range(T - 1): tr[t + 1, 1:] = np.maximum(tr[t, 1:] + em[t, blank], tr[t, :-1] + em[t, tk[1:]])
t, j = T - 1, J - 1; path = [(j, t)]
while j > 0:
    stay = tr[t - 1, j] + em[t - 1, blank]; chg = tr[t - 1, j - 1] + em[t - 1, tk[j]]; t -= 1
    if chg > stay: j -= 1
    path.append((j, t))
span = {}
for j, t in path:
    i = owner[j]
    if i >= 0: a, b = span.get(i, (t, t)); span[i] = (min(a, t), max(b, t))
res = [{'w': show[i], 'start': round(t0 + span[i][0] * spf, 3), 'end': round(t0 + (span[i][1] + 1) * spf, 3)} for i in range(len(words)) if i in span]
json.dump(res, open(os.path.join(HERE, out), 'w'), indent=0)
for r in res: print(f"{r['start']:7.3f} {r['end']:7.3f}  k{r['start']*16:6.1f}  {r['w']}")
