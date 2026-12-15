"""v14: the effects, real recordings placed on the picture with Real SFX (.claude/skills/real-sfx), ducked under the
voiceover, written to assets/audio/sfx.wav (index.html plays vo.wav and sfx.wav).

    python3 -I tools/sfx.py RENDER.mp4        # a render of the current cut (its picture is read, its sound is not)
    python3 -I tools/sfx.py --old             # assets/audio/sfx_v13.wav: v13's effects on this cut (no music)

The sounds come from three places, each with its own folder in Real SFX's config (palmer-src/work2/v14/sfx, git-
ignored): the user's SFX pack (Drive, "main"), Openverse (five CC0 recordings, listed in openverse/CREDITS.json) and
earshot (a key tick, a breath riser and a title thump made from its public-domain recordings). Within each kind the
files are earshot's ranking of the pack's folders by how they sound (e.g. "a short clean airy whoosh, a fast
cinematic transition": Quick Whoosh 51, z 6.1), taken in turn. The events are tools/sfx_events.py.
"""
import json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
REPO = os.path.abspath(os.path.join(ROOT, '..'))
SKILL = os.path.join(REPO, '.claude', 'skills', 'real-sfx')
W = os.path.join(REPO, 'palmer-src', 'work2', 'v14', 'sfx')
VO = os.path.join(ROOT, 'assets', 'audio', 'vo.wav')
OUT = os.path.join(ROOT, 'assets', 'audio', 'sfx.wav')
sys.path.insert(0, HERE)
import sfx_events  # noqa: E402

# kind -> the files it takes in turn (ids in W/library_index.json), from earshot's ranking where one was made
MAP = {
    # three families in turn (the critique counts a family used 20 times as one sound): the quick whooshes, the
    # pack's own whoosh folder, the long whooshes (capped below)
    'whoosh': {'ids': [817, 107, 699, 838, 517, 679, 832, 112, 695, 847, 121, 716, 849, 109, 687, 777, 513, 662],
               'role': 'whoosh'},
    'hit': {'ids': [1276, 1191, 1241, 1215, 1234, 1226, 1237, 1219], 'role': 'hit'},
    'thump': {'ids': [1320, 1314, 1285, 392, 1297, 1307, 1330, 1318], 'role': 'hit'},
    'tick': {'ids': [305, 293, 307, 323, 330, 302, 328, 332, 301], 'role': 'glitch', 'max_dur': 0.35},
    'tickscan': {'ids': [313, 297, 315, 320, 321], 'role': 'glitch', 'max_dur': 0.35},
    'tickkey': {'ids': [395, 394, 391, 396], 'role': 'click'},
    'tickv4': {'ids': [236, 260, 241, 234], 'role': 'click'},
    'riser': {'ids': [977, 972, 1336, 964, 393, 987], 'role': 'riser'},
    'camera': {'ids': [410, 419, 417, 30, 418, 413], 'role': 'camera'},
    'drop': {'ids': [1335, 1338, 60, 496, 501], 'role': 'sub_drop'},
    'glitch': {'pick': {'role': 'glitch', 'query': 'MLSHV|Glitches/', 'max_dur': 0.7}},
}
KEYBOARD = '246,239,244,262'                 # the v1 keyboard of the pack's Botanica typing folder: its single strokes
# each riser lands its climax on its hit (event time -> (hit, file)): the build's length fits the moment
RISERS = {0.42: (0.96, 283), 12.75: (14.25, 393), 20.10: (21.96, 985), 28.05: (29.55, 211), 45.50: (47.40, 1336),
          69.30: (70.21, 341)}
CAPS = {'hit': 2.6, 'sub_drop': 2.5, 'camera': 0.7, 'whoosh': 2.0}  # long tails cut (faded) to clear the next line
THUMP_CAP = 1.4
# under a voice the low end belongs to the voice: only the big hits and the drops keep theirs (critique, low_end)
HIGHPASS = {'whoosh': 120, 'camera': 200, 'glitch': 150, 'click': 250, 'riser': 90}
TRIM_DB = -3.0                    # the whole layer (critique, balance: events +2 dB over the voice around them)
DEPTH = 'normal'                  # ducking under the voice (light let 9 sounds sit on words: critique, speech)
KEY_DB = 5.0                      # the keystrokes under the voice vanished after the ducking (critique, audibility)
FULL_RANGE = (0.00, 21.96, 37.02, 47.40, 47.52, 61.15)   # the hits and drops that keep their sub: the open, the VR reveal and
#                                                   the three in pauses; every other one starts at 180 Hz (low_end)
# moments the critique found on top of the voice, after the ducking: lowered by what it asked
SPEECH_DB = {0.75: -5, 19.69: -6, 23.62: -15, 26.62: -4, 37.25: -2, 38.75: -10, 50.07: -1, 78.29: -8}
# the low end on top of the voice's (critique, low_end): the open and the VR reveal keep their weight a little lower,
# the rest come down by what the check asked
LOW_DB = {0.00: -4, 21.96: -4, 19.06: -2, 19.44: -7, 29.55: -5, 37.02: -14, 37.25: -8, 47.40: -2, 61.15: -6, 78.29: -4}


def run(cmd):
    env = dict(os.environ, REAL_SFX_CONFIG=os.path.join(W, 'config.json'),
               REAL_SFX_INDEX=os.path.join(W, 'library_index.json'))
    r = subprocess.run(cmd, cwd=SKILL, env=env, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f'FAILED {cmd[1]}:\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}')
    return r.stdout


def build(render):
    os.makedirs(os.path.join(W, 'work'), exist_ok=True)
    ev = os.path.join(W, 'work', 'events.json')
    json.dump(sorted(sfx_events.EV, key=lambda e: e['t']), open(ev, 'w'), indent=0)
    mp = os.path.join(W, 'work', 'map.json')
    json.dump(MAP, open(mp, 'w'), indent=1)
    cues = os.path.join(W, 'work', 'cues.json')
    print(run(['python3', 'scripts/from_cues.py', ev, '--video', render, '--out', cues, '--ui', 'library',
               '--map', mp, '--kind', f'key=slices:{KEYBOARD}']).strip().splitlines()[-1])
    c = json.load(open(cues))
    for x in c['cues']:
        r = x.get('role')
        if r == 'riser':
            k = min(RISERS, key=lambda a: abs(a - x['t']))
            hit, i = RISERS[k]
            x.update(t=hit, id=i, anchor='peak', label=f'riser into {hit}')
        if r in CAPS:
            x['max_dur'] = CAPS[r]
        label = str(x.get('label', ''))
        if r == 'hit' and label.startswith('thump'):
            x['max_dur'] = THUMP_CAP
            x['highpass'] = 160
        if r in HIGHPASS and 'highpass' not in x:
            x['highpass'] = HIGHPASS[r]
        if r in ('hit', 'sub_drop') and not label.startswith('thump') and \
                not any(abs(t - x['t']) < 0.02 for t in FULL_RANGE):
            x['highpass'] = 180
        if label.startswith('key'):
            x['gain_db'] = round(x.get('gain_db', 0.0) + KEY_DB, 2)
        if label.startswith('tick'):
            x['anchor'] = 'start'                      # a tick lands with its first sound
        g = TRIM_DB + next((d for t, d in SPEECH_DB.items() if abs(t - x['t']) < 0.02), 0.0)
        if r in ('hit', 'sub_drop'):
            g += next((d for t, d in LOW_DB.items() if abs(t - x['t']) < 0.02), 0.0)
        x['gain_db'] = round(x.get('gain_db', 0.0) + g, 2)
    c['cues'].sort(key=lambda x: x['t'])
    c['keep_audio'] = 'auto'
    json.dump(c, open(cues, 'w'), indent=1)
    out = run(['python3', 'scripts/mix.py', cues, '--out', os.path.join(W, 'result', 'film_sfx.mp4'), '--voice-safe',
               '--voice-depth', DEPTH, '--base-audio', VO])
    print('\n'.join(l for l in out.splitlines() if l.startswith(('base', 'loudness', 'cues:'))))
    res = json.load(open(os.path.join(W, 'result', 'film_sfx_resolved_cues.json')))
    if res['loudness']['gain_db']:       # a gain on the sum moves the voice and the effects alike: the master evens it
        print('note: the mix gained', res['loudness']['gain_db'], 'dB on the sum; the stems keep their balance')
    shutil.copy(res['sfx_ducked'], OUT)
    print('wrote', OUT)


def old():
    """v13's effects (an earshot bank, tools/audio.py CUES) placed on this cut, without the music; the boom on the
    name in the user's VR video left out (their note on v13, f567)"""
    import audio, timeline
    vr = timeline.VR_START - 533                       # v13's VR video started at f533; its 'new' cues follow it
    audio.CUES[:] = [c if c[4:] != ('new',) else (c[0] + vr,) + tuple(c[1:]) for c in audio.CUES
                     if c[:2] != (570, 'whoosh_big/thump_deep')]
    keep = audio.AUD
    audio.AUD = os.path.join(W, 'old')
    os.makedirs(audio.AUD, exist_ok=True)
    audio.sfx()
    audio.AUD = keep
    shutil.copy(os.path.join(W, 'old', 'sfx.wav'), os.path.join(ROOT, 'assets', 'audio', 'sfx_v13.wav'))
    print('wrote assets/audio/sfx_v13.wav')


if __name__ == '__main__':
    if sys.argv[1:2] == ['--old']:
        old()
    else:
        build(os.path.abspath(sys.argv[1]))
