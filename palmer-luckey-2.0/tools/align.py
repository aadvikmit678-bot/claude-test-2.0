"""Forced alignment of the voiceover to its script (about 20 ms): wav2vec2 character CTC (facebook/wav2vec2-base-960h
via transformers) + a Viterbi path over the CTC trellis (the torchaudio tutorial's algorithm, in numpy).
Whisper's own word times drift by 0.1-0.4 s on this voiceover; the cuts and captions use these instead.
    python3 -I tools/align.py   ->  tools/words.json  [{"w", "start", "end"}, ...] in seconds
"""
import json, os, re, subprocess
import numpy as np, torch
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor

HERE = os.path.dirname(os.path.abspath(__file__))
VO = os.path.join(HERE, '..', 'assets', 'audio', 'vo.mp3')
SCRIPT = os.path.join(HERE, 'script.txt')
SAY = {'24': 'TWENTY FOUR', '24.': 'TWENTY FOUR', '61': 'SIXTY ONE', '17': 'SEVENTEEN', '21': 'TWENTY ONE',
       '2': 'TWO', 'VR': 'VEE AR', 'Twenty-four': 'TWENTY FOUR', 'Flip-flops': 'FLIP FLOPS', 'toe-to-toe': 'TOE TO TOE'}

def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def main():
    words = open(SCRIPT).read().split()
    proc = Wav2Vec2Processor.from_pretrained('facebook/wav2vec2-base-960h')
    model = Wav2Vec2ForCTC.from_pretrained('facebook/wav2vec2-base-960h').eval()
    vocab = proc.tokenizer.get_vocab(); blank = vocab['<pad>']; sep = vocab['|']
    audio = load(VO)
    with torch.inference_mode():
        logits = model(torch.from_numpy(audio)[None]).logits[0]
    em = torch.log_softmax(logits, -1).numpy()            # (T, C)
    sec_per_frame = len(audio) / 16000 / em.shape[0]
    # tokens: | w1 | w2 | ... |
    toks, owner = [sep], [-1]
    for i, w in enumerate(words):
        key = w.strip(',.?!"')
        say = SAY.get(key, SAY.get(w, key)).upper().replace('-', ' ').replace('’', "'")
        for part in say.split():
            for ch in re.sub(r"[^A-Z']", '', part):
                toks.append(vocab[ch]); owner.append(i)
            toks.append(sep); owner.append(-1)
    T, J = em.shape[0], len(toks)
    tr = np.full((T, J), -np.inf, np.float64)
    tr[0, 0] = em[0, toks[0]] if False else 0.0
    tr[1:, 0] = np.cumsum(em[1:, blank])
    tr[-J + 1:, 0] = np.inf
    tk = np.array(toks)
    for t in range(T - 1):
        tr[t + 1, 1:] = np.maximum(tr[t, 1:] + em[t, blank], tr[t, :-1] + em[t, tk[1:]])
    # backtrack
    t, j = T - 1, J - 1
    path = [(j, t)]
    while j > 0:
        stayed = tr[t - 1, j] + em[t - 1, blank]
        changed = tr[t - 1, j - 1] + em[t - 1, tk[j]]
        t -= 1
        if changed > stayed: j -= 1
        path.append((j, t))
    path = path[::-1]
    span = {}
    for j, t in path:
        i = owner[j]
        if i < 0: continue
        a, b = span.get(i, (t, t)); span[i] = (min(a, t), max(b, t))
    out = [{'w': w, 'start': round(span[i][0] * sec_per_frame, 3), 'end': round((span[i][1] + 1) * sec_per_frame, 3)}
           for i, w in enumerate(words) if i in span]
    json.dump(out, open(os.path.join(HERE, 'words.json'), 'w'), indent=0)
    for o in out[:120]: print(f"{o['start']:7.3f} {o['end']:7.3f} {o['w']}")

main()
