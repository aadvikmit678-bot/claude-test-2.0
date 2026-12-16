"""The voiceover. v14, the user: no music ("remove the background music ... just give it to me with the SFX"); the
effects are real recordings placed by tools/sfx.py (assets/audio/sfx.wav).

    python3 -I tools/audio.py

Writes assets/audio/vo.wav: the voiceover with the timeline's edits (tools/timeline.py), brought to -16 LUFS.
index.html plays vo.wav and sfx.wav. (Before v14 this also laid the Succession bed and an earshot bank of code-made
effects; both are gone.)
"""
import json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
AUD = os.path.join(ROOT, 'assets', 'audio')
WORK = os.path.join(ROOT, '..', 'palmer-src', 'work2', 'sfx')
MUSIC = os.path.join(ROOT, '..', 'palmer-src', 'music', 'succession.mp3')
sys.path.insert(0, HERE)
import timeline  # noqa: E402
FPS, TOTAL = 24, timeline.TOTAL
DUR = TOTAL / FPS
SR = 48000
MUSIC_IN = 1.42           # the track's first boom lands on frame 0

# (film frame, earshot bank id, align on 'onset' or 'peak', gain dB[, 'new']): frames are the original voice's,
# placed by tools/timeline.py; 'new' marks a frame already on the new timeline
CUES = [
    (1, 'glitch/mid', 'onset', -20),             # the mosaic hook
    (26, 'reverse_swell/short', 'peak', -15),    # DANGEROUS lands
    (71, 'whoosh_fast/whip', 'peak', -18),       # strobe into "and"
    (110, 'glitch/data', 'onset', -24),          # the photo grid fills ("dressed like")
    (120, 'shutter/snap', 'onset', -22),         # the rectangle flash into the beach
    (161, 'whoosh_fast/crisp', 'peak', -24),     # card 1 rises (the fast middle of the reference's rise)
    (182, 'whoosh_fast/crisp', 'peak', -24),     # card 2 slides in
    (197, 'whoosh_fast/crisp', 'peak', -24),     # card 3 pushes in
    (231, 'glitch/mid', 'onset', -22),           # "Facebook" lands, glitched (ref "sold")
    (283, 'whoosh_fast/whip', 'peak', -18),      # the flash into the user's montage
    (288, 'glitch/data', 'onset', -22),          # the montage's pixel-block reveal
    (359, 'cut_hit/punch', 'onset', -15),        # "dollars" lands
    (426, 'shutter/dslr', 'onset', -18),         # the first iPhone picture comes out of the box
    (446, 'glitch/crush', 'onset', -22),         # the negative frames before "money"
    (473, 'whoosh_big/jet', 'peak', -15),        # FIGHTER
    (485, 'glitch/burst', 'onset', -22),         # the dithered negative
    # ---- the user's VR video (new f533-748): its own picture, our cues on its events
    (570, 'whoosh_big/thump_deep', 'onset', -13),  # the name: the one boom (the VR video's "Palmer")
    (577, 'glitch/crush', 'onset', -21, 'new'),  # its cut to the wall of photos (its frame 110 at 60 fps)
    (674, 'cut_hit/sub', 'onset', -15),          # "sucks"
    (746, 'riser/dark', 'peak', -19),            # "Oculus"
    (749, 'cut_hit/sub', 'onset', -16, 'new'),   # the cut to "At 21"
    # ---- the second 30 s
    (883, 'glitch/data', 'onset', -22),          # the bar wipes, the line decodes
    (1044, 'glitch/burst', 'onset', -21),        # INSTEAD goes negative
    (1132, 'glitch/data', 'onset', -22),         # the one-frame montage
    (1156, 'impact/blast', 'onset', -14),        # the strike
    (1199, 'whoosh_big/jet', 'peak', -16),       # the mark lands, on "Anduril" (no fire before it)
    (1216, 'riser/dark', 'peak', -20),           # the badge traces itself
    (1307, 'whoosh_fast/crisp', 'peak', -24),    # card 1 rises
    (1355, 'whoosh_fast/crisp', 'peak', -24),    # card 2 slides in
    (1398, 'whoosh_fast/crisp', 'peak', -24),    # card 3 pushes in
    (1418, 'whoosh_big/jet', 'peak', -19),       # Fury
    (1484, 'cut_hit/sub', 'onset', -18),         # "it."
    # the user's own pictures for "At 21 ...", "24, rich ...", "after the sword ..." and the end carry no cues
]
MUSIC_OUT = (timeline.newf(922.5), timeline.newf(936.0))   # the music stops on "end" (ref: 37.8-38.65 s)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f'FAILED: {" ".join(cmd)[:300]}\n{r.stderr[-1500:]}')
    return r.stdout


def read_wav(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def write_wav(path, a):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-',
                        '-c:a', 'pcm_s16le', path], input=a.astype(np.float32).tobytes(), capture_output=True)
    if p.returncode:
        raise SystemExit(p.stderr.decode()[-800:])


def sfx():
    os.makedirs(WORK, exist_ok=True)
    out = np.zeros((int(DUR * SR) + SR, 2), np.float32)
    for cue in CUES:
        f0, sid, align, gain = cue[:4]
        f = f0 if cue[4:] == ('new',) else timeline.newf(f0)
        wav = os.path.join(WORK, sid.replace('/', '_') + '.wav')
        if not os.path.exists(wav):
            run(['earshot', 'sfx', 'render', sid, '-o', wav])
        a = read_wav(wav)
        mono = np.abs(a).max(1)
        onset = int(np.argmax(mono > mono.max() * 0.05))
        peak = int(np.argmax(mono))
        at = int(f / FPS * SR) - (peak if align == 'peak' else onset)
        a = a * (10 ** (gain / 20)) / max(1e-6, mono.max())          # gain relative to full scale
        s0 = max(0, at)
        a = a[s0 - at:]
        n = min(len(a), len(out) - s0)
        out[s0:s0 + n] += a[:n]
    out = out[:int(DUR * SR)]
    fade = int(0.3 * SR)
    out[-fade:] *= np.linspace(1, 0, fade)[:, None]
    write_wav(os.path.join(AUD, 'sfx.wav'), out)
    print('sfx', len(CUES), 'cues, peak', round(20 * np.log10(np.abs(out).max() + 1e-9), 1), 'dBFS')


BITE_VOX = os.path.join(ROOT, '..', 'palmer-src', 'work2', 'v14', 'sep', 'htdemucs', 'orgn_0_9', 'vocals.wav')
# v17: Palmer's words without music, from the user (the sound of their metromedia.house video, sample-aligned with it)
BITE_SOUND = os.path.join(ROOT, '..', 'palmer-src', 'user_v17', 'metromedia_bite_0-20.9s.mp3')


def bite_audio(narr):
    """the splice's sound (tools/timeline.py, Q): the pause before Palmer speaks, then his two pieces on the picture's
    clock, set to the narrator's speech level; the first piece's sound stops before "So it's us ..." (left out)"""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', BITE_SOUND, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    mm = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    sec = lambda t: int(round(t * SR))
    speech = np.concatenate([mm[sec(0.17):sec(3.77)], mm[sec(10.2):sec(11.89)]])
    g = speech_rms(narr[sec(62.5):sec(66.5)]) / speech_rms(speech)
    fade = int(0.008 * SR)
    out = [np.zeros((sec(timeline.CUT_PIC + timeline.HOLD - timeline.CUT_VO), 2), np.float32)]
    for k, (_, b0, b1) in enumerate(timeline.BITE):
        piece = mm[sec(b0):sec(b1)].copy() * g
        if k == 0:                                       # silent from BITE_MUTE, a 20 ms fade into it
            m = sec(timeline.BITE_MUTE - b0)
            piece[m - int(0.02 * SR):m] *= np.linspace(1, 0, int(0.02 * SR))[:, None]
            piece[m:] = 0
        piece[:fade] *= np.linspace(0, 1, fade)[:, None]
        piece[-fade:] *= np.linspace(1, 0, fade)[:, None]
        out.append(piece)
    return np.concatenate(out)


def speech_rms(x):
    """the RMS of the speech in x (10 ms frames above -40 dBFS): to set a spliced voice to the narrator's level"""
    m = x.mean(1)
    n = len(m) // 480
    f = m[:n * 480].reshape(n, 480)
    r = np.sqrt((f * f).mean(1))
    r = r[r > 10 ** (-40 / 20)]
    return float(np.sqrt((r * r).mean())) if len(r) else 1.0


def vo_edit(a):
    """the voiceover with the v13-v17 edits (tools/timeline.py): cuts, inserted beats and the splice (Palmer's own
    words, v17 from the user's metromedia.house video without its music, set to the narrator's level), each joint faded
    over 8 ms"""
    fade = int(0.008 * SR)
    out, pos = [], 0
    for op in sorted(timeline.OPS, key=lambda o: o[1]):
        kind, t0, n = op[:3]
        i0 = int(round(t0 * SR))
        seg = a[pos:i0].copy()
        seg[-fade:] *= np.linspace(1, 0, fade)[:, None]
        out.append(seg)
        if kind == 'cut':
            pos = int(round((t0 + n) * SR))
        elif kind == 'insert':
            out.append(np.zeros((int(round(n * SR)), 2), np.float32))
            pos = i0
        else:                                                    # splice (v17: tools/timeline.py, Q)
            piece = bite_audio(a)
            assert abs(len(piece) / SR - op[3]) < 2 / SR, (len(piece) / SR, op[3])
            out.append(piece)
            pos = int(round((t0 + n) * SR))
        nxt = a[pos:pos + fade].copy()
        a[pos:pos + fade] = nxt * np.linspace(0, 1, fade)[:, None]
    out.append(a[pos:])
    return np.concatenate(out)


def vo_norm():
    """the voiceover as delivered is quiet (-26.6 LUFS): edited (vo_edit), then brought to -16 LUFS, peaks under
    -1.5 dBTP"""
    a = vo_edit(read_wav(os.path.join(AUD, 'vo.mp3')))
    tmp = os.path.join(WORK, '_vo_edit.wav')
    write_wav(tmp, a)
    run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af',
         'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', str(SR), '-ac', '2', '-c:a', 'pcm_s16le', os.path.join(AUD, 'vo.wav')])


def lufs_of(a):
    tmp = os.path.join(WORK, '_lufs.wav')
    write_wav(tmp, a)
    r = subprocess.run(['ffmpeg', '-v', 'info', '-nostats', '-i', tmp, '-af', 'ebur128', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    import re
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])


def music(target=-31.0, duck_db=-9.0):
    """the bed from the track's first boom; ducked under the voice by its envelope (attack 60 ms, release 350 ms)
    so it sits about 16 dB under the voice and rises in the gaps; faded over the last 0.3 s"""
    m = read_wav(MUSIC)[int(MUSIC_IN * SR):int((MUSIC_IN + DUR) * SR)]
    v = read_wav(os.path.join(AUD, 'vo.wav'))[:len(m)].mean(1)
    if len(v) < len(m):
        v = np.pad(v, (0, len(m) - len(v)))
    win = int(0.04 * SR)
    env = np.sqrt(np.convolve(v * v, np.ones(win) / win, mode='same'))
    speech = env > 10 ** (-42 / 20)
    want = np.where(speech, 10 ** (duck_db / 20), 1.0)
    g = np.empty_like(want)
    a_att, a_rel = np.exp(-1 / (0.06 * SR)), np.exp(-1 / (0.35 * SR))
    cur = 1.0
    for i in range(len(want)):                       # one-pole follower: quick to duck, slow to come back
        k = a_att if want[i] < cur else a_rel
        cur = k * cur + (1 - k) * want[i]
        g[i] = cur
    out = m * g[:, None]
    out *= 10 ** ((target - lufs_of(out)) / 20)
    a, b = int(MUSIC_OUT[0] / FPS * SR), int(MUSIC_OUT[1] / FPS * SR)       # the stop: 50 ms out, 60 ms back in
    fo, fi = int(0.05 * SR), int(0.06 * SR)
    out[a - fo:a] *= np.linspace(1, 0, fo)[:, None]
    out[a:b] = 0
    out[b:b + fi] *= np.linspace(0, 1, fi)[:, None]
    fade = int(0.3 * SR)
    out[-fade:] *= np.linspace(1, 0, fade)[:, None]
    write_wav(os.path.join(AUD, 'music.wav'), out)
    print('music bed', round(len(out) / SR, 3), 's')


def levels():
    """integrated loudness of each stem and of the sum"""
    def lufs(args):
        r = subprocess.run(['ffmpeg', '-v', 'info', '-nostats'] + args + ['-af', 'ebur128', '-f', 'null', '-'],
                           capture_output=True, text=True).stderr
        i = r.rfind('I:')
        return r[i:i + 20].split('\n')[0].strip()
    for n in ('vo.wav', 'sfx.wav'):
        print(n, lufs(['-i', os.path.join(AUD, n)]))


if __name__ == '__main__':
    os.makedirs(WORK, exist_ok=True)
    vo_norm()
    if not os.path.exists(os.path.join(AUD, 'sfx.wav')):
        write_wav(os.path.join(AUD, 'sfx.wav'), np.zeros((int(DUR * SR), 2), np.float32))   # until tools/sfx.py runs
    levels()
