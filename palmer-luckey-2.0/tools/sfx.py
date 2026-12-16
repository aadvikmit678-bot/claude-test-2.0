"""v15: the effects, real recordings placed on the picture with Real SFX (.claude/skills/real-sfx), under the voiceover,
written to assets/audio/sfx.wav (index.html plays vo.wav and sfx.wav).

    python3 -I tools/sfx.py RENDER.mp4        # a render of the current cut (its picture is read, its sound is not)
    python3 -I tools/sfx.py --old             # assets/audio/sfx_v13.wav: v13's effects on this cut (no music)

The sounds come from the user's SFX pack (Drive, "main" in Real SFX's config, palmer-src/work2/v14/sfx, git-ignored),
with Openverse (CC0, openverse/CREDITS.json) and earshot (a breath riser, a key tick, a title thump) as extras. The
events are tools/sfx_events.py. v15 (the user on v14: no whooshes; clicks, ticks, flicks and camera flashes on the
flashes and the type, the type heard): the kinds below are the user's palette, each a few files of one family taken in
turn, chosen by earshot (CLAP ranking of the pack for "a camera flash firing, a quick bright pop and a shutter click",
"a crisp short single click", "a short digital tick as a word appears on screen", AudioSet tags) and by their
envelopes: the camera flashes are the pack's camera folders (AudioSet "single-lens reflex camera" 0.2-0.9), the
ticks single strokes of Mountain Audio's data readout, the clicks a mouse and a Mac click, the typewriter the pack's
own (Computer/Typewriter.mp3, no bell).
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

# kind -> the files it takes in turn (ids in W/library_index.json)
MAP = {
    # every flash, white frame and negative: ShotWithFlash, Camera Flash 10, camera-shutter, Camera Flash 5,
    # Camera Flash 2 (alt), Shutter Click
    'flash': {'ids': [23, 12, 30, 418, 18, 14], 'role': 'camera', 'max_dur': 0.6},
    # a photo that appears or turns black and white: the soft Crunch Click and camera-shutter-6305
    'shutter': {'ids': [410, 417, 489, 414], 'role': 'camera', 'max_dur': 0.45},   # + Shutter 2, Shutter Zenit
    # caption words: mac click, Mouse Click 01, 1 Click Mouse (its first click), a Botanica v4 keystroke; filed as
    # interface sounds: one language that repeats on purpose (the critique's variety rule counts them so)
    'click': {'ids': [421, 65, 101, 236], 'role': 'ui', 'max_dur': 0.07},   # (Click-3: its first click is soft;
    #                                     Switch Click: 0.32 s of silence before it, longer than the 0.07 s kept)
    # glowing words, logos, numbers: one stroke of the data readout (Sound 6, 3, 5) or the bright flicker (19)
    'tick': {'ids': [53, 67, 293, 68], 'role': 'data', 'max_dur': 0.055},
    # a run of the readout (the mosaic resolving, the headlines flicking, an outline drawing): its length per event
    'ticks': {'ids': [67, 53], 'role': 'data'},
    # a card sliding in, a photo flipping: Quick Whoosh 115 cut to its 0.15 s snap, Suction Pop 7
    'flick': {'ids': [851, 471], 'role': 'pop', 'max_dur': 0.16},
    'glitch': {'ids': [305, 307, 309, 319, 301], 'role': 'glitch', 'max_dur': 0.35},
    # the decode: the pack's typewriter recordings (Computer/Typewriter, SFX_1/Typewriter 3), quiet
    'type': {'ids': [504, 495], 'role': 'typing'},
    # the reviewer's notes on v14 (Frame.io): the match cut on "fired" (ES_Slide Projector 9: its clack, then the
    # slide's drop at 0.6 s on the frame), the glowing figures (HUD Electronic interface 1, Sci-Fi 35), the one swoosh
    # (Quick Whoosh 105, on the photo wall's slide), the blast (Impact 88: a deep cinematic boom, held through the
    # pause after "weapons.")
    'mech': {'ids': [473], 'role': 'foley', 'max_dur': 0.9},
    'glow': {'ids': [75, 557], 'role': 'ui', 'max_dur': 0.55},
    'swoosh': {'ids': [806], 'role': 'whoosh', 'max_dur': 0.5},
    'boom': {'ids': [1234], 'role': 'hit', 'max_dur': 1.8, 'fade_out': 0.7, 'highpass': 60},
    # several families in turn, each with an early peak (it lands on its frame): Impact 52, Hit 1, ES_PE Hit 271,
    # Hit 6, Hit Impact (with fx) 9, Impact 82, HIT 7, Impact 11
    'hit': {'ids': [1276, 498, 488, 1282, 278, 1241, 50, 1215], 'role': 'hit'},
    'thump': {'ids': [1320, 1314, 1285, 392, 1297, 1307, 1330, 1318], 'role': 'hit'},
    'riser': {'ids': [977, 972, 1336, 964, 393, 987], 'role': 'riser'},
    'drop': {'ids': [1335, 1338, 60, 496, 501], 'role': 'sub_drop'},
    # v17, the moves of each version of "he's headed to the beach" (BEACH_STYLE): kinds of their own, one file each,
    # so every later flick, glitch and flash keeps its file (the ids of a kind take turns in time order) and, with
    # keep_level, its level (a role's sounds are levelled to their median): the rest of the track stays v16's
    'bflick': {'ids': [851], 'role': 'pop', 'max_dur': 0.16},          # a whip pan, the strip opening: the snap
    'bglitch': {'ids': [305, 309], 'role': 'glitch', 'max_dur': 0.35},  # the negative block, the glitch out
    'bflash': {'ids': [12], 'role': 'camera', 'max_dur': 0.6},          # the negative frame: the frame divides
}
BEACH_KINDS = ('bflick', 'bglitch', 'bflash')
KEYBOARD = '246,239,244,262'                 # the v1 keyboard of the pack's Botanica typing folder: its single strokes
# each riser lands its climax on its moment (moment -> (file, extras)): the build's length fits the moment. The blast
# (the reviewer: "better riser"): Riser 13 at twice its speed (3.65 s), its build from "Palmer takes his flip-flops"
RISERS = {0.875: (283, {}), 13.958: (393, {}), 21.958: (985, {}), 29.583: (211, {}),
          46.75: (968, {'fit_dur': 3.65}), sfx_events.NEG: (341, {}), 77.771 + sfx_events.BITE_SHIFT: (51, {})}
CAPS = {'hit': 1.2, 'sub_drop': 2.5}  # tails cut (faded) to clear the next words (v15: the hits' 2.6 s tails sat on
#                                       the voice: critique, speech)
THUMP_CAP = 1.4
# under a voice the low end belongs to the voice: only the big hits and the drops keep theirs
HIGHPASS = {'camera': 200, 'glitch': 150, 'click': 250, 'ui': 250, 'data': 300, 'pop': 300, 'typing': 200, 'riser': 90}
TRIM_DB = 0.0                     # the whole layer
DEPTH = 'light'                   # v15: the type must be heard (v14's normal ducking took the keystrokes out)
KEY_DB = 3.0                      # keystrokes are quiet single strokes
# the type heard (the user on v14: "The typography, too, has no SFX only"): measured in the mix, the clicks and ticks
# sat a median 4-5 dB under the voice's level around them (the first stroke of a readout is its softest); lifted so
# their peaks sit about at it, short and bright above the voice's band
TYPE_DB = {'click': 5.0, 'tick': 5.0, 'ticks': 3.0, 'key': 3.0, 'glow': 3.0}
FULL_RANGE = (0.042, 21.958, 37.083, 46.75, 60.604, 77.771 + sfx_events.BITE_SHIFT)   # the hits and drops that keep their sub: the
#                                       open, the VR reveal, the drops in pauses, the strike, the end; others from 180 Hz
# sounds the critique found on top of the voice after the ducking, (moment, kind) -> dB: lowered by what it asked or a
# little less where the moment needs its weight (the blast: its tail swells in the pause after "weapons.")
SPEECH_DB = {(0.875, 'glitch'): -5, (0.875, 'hit'): -6, (9.625, 'click'): -4, (10.708, 'thump'): -3, (13.958, 'flash'): -6,
             (14.542, 'thump'): -5, (18.979, 'flash'): -6, (19.438, 'hit'): -7, (19.562, 'glitch'): -12,
             (20.146, 'click'): -2, (37.083, 'drop'): -6, (46.75, 'boom'): -12, (49.208, 'tick'): -8, (51.125, 'flash'): -4,
             (61.583, 'flash'): -2, (77.771, 'hit'): -13, (77.771, 'drop'): -10}
# the low end on top of the voice's (critique, low_end; masking.py --lowend): the big moments keep some of their weight
LOW_DB = {(0.042, 'hit'): -9, (0.875, 'hit'): -9, (19.062, 'hit'): -4, (19.438, 'hit'): -5, (21.958, 'hit'): -11,
          (29.583, 'hit'): -8, (37.083, 'drop'): -7, (41.333, 'hit'): -1, (46.75, 'boom'): -4, (60.604, 'drop'): -9,
          (77.771, 'hit'): -5}
# v17: the end moved by the bite's new length (tools/sfx_events.py, BITE_SHIFT): its moments' keys move with it
SPEECH_DB = {((t + sfx_events.BITE_SHIFT) if t > 69.7 else t, k): d for (t, k), d in SPEECH_DB.items()}
LOW_DB = {((t + sfx_events.BITE_SHIFT) if t > 69.7 else t, k): d for (t, k), d in LOW_DB.items()}
THUMP_HP = 180                    # the thumps knock without a sub (the check measures 30-140 Hz)
START = ('click', 'tick', 'ticks', 'flick', 'key', 'type', 'bflick')   # these land with their first sound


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
    evs = [e for e in sfx_events.EV if e.get('x')]
    for x in c['cues']:
        r = x.get('role')
        label = str(x.get('label', ''))
        kind = label.split(' ')[0]
        # the event's own extras (pan toward the word, the length of a run): the cue with its time and kind
        e = next((e for e in evs if e['type'] == kind and abs(e['t'] - x['t']) < 0.002), None)
        if e is not None:
            evs.remove(e)
            x.update(e['x'])
        if r == 'riser':
            hit = min(RISERS, key=lambda a: abs(a - x['t']))
            i, extra = RISERS[hit]
            # keep_level: the role levelling lifted the DANGEROUS riser 6 dB onto the word (critique, speech)
            x.update(t=hit, id=i, anchor='peak', label=f'riser into {hit}', keep_level=True, **extra)
        if r in CAPS and kind not in ('boom',) and 'max_dur' not in (e or {}).get('x', {}):
            x['max_dur'] = CAPS[r]
        if kind == 'thump':
            x['max_dur'] = THUMP_CAP
            x['highpass'] = THUMP_HP
            x['mono'] = True                           # one channel: the thump at 37.25 lost 6 dB folded to mono
        if r in HIGHPASS and 'highpass' not in x:
            x['highpass'] = HIGHPASS[r]
        if r in ('hit', 'sub_drop') and kind != 'thump' and not any(abs(t - x['t']) < 0.02 for t in FULL_RANGE):
            x['highpass'] = 180
        if kind == 'key':
            x['gain_db'] = round(x.get('gain_db', 0.0) + KEY_DB, 2)
        if kind in TYPE_DB:
            x['gain_db'] = round(x.get('gain_db', 0.0) + TYPE_DB[kind], 2)
        if kind in START:
            x['anchor'] = 'start'                      # lands with its first sound
        g = TRIM_DB + next((d for (t, k), d in SPEECH_DB.items() if abs(t - x['t']) < 0.02 and k == kind), 0.0)
        g += next((d for (t, k), d in LOW_DB.items() if abs(t - x['t']) < 0.02 and k == kind), 0.0)
        if kind in ('flash', 'shutter', 'bflash'):
            x['mono'] = True                           # a camera is one point (a flash at 38.75 lost 7 dB in mono)
        if kind in BEACH_KINDS:
            x['keep_level'] = True
        x['gain_db'] = round(x.get('gain_db', 0.0) + g, 2)
    if evs:
        raise SystemExit(f'events whose extras found no cue: {[(e["t"], e["type"]) for e in evs]}')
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
