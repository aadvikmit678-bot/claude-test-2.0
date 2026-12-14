# /// script
# requires-python = ">=3.10"
# dependencies = ["librosa>=0.10", "numpy", "scipy", "soundfile"]
# ///
"""Anduril reel score: a dark cinematic pulse, 128 BPM, 4/4, 32 beats = 15.0 s, D minor.

    MOTION_REEL_SKILL=<skill> uv run anduril-reel/audio/score.py

b0-8   intro: a low hit on frame 0, a drone, a ticking 16th clock and a tom heartbeat; one riser
       into the drop (the film's only riser: house rule, three at most per video).
b8     the drop: sub boom + crash. Half-time drums (kick on the 1 and the and-of-2, snare on 3),
b8-28  a 16th bass ostinato through Dm | Bb | Gm | A | Dm, a dark detuned pad, a low arpeggio.
b24-28 the build: the snare doubles, then a 16th roll into the end card.
b28    the end card: the last boom, drums out, the Dm chord rings to the end.

Writes anduril-reel/audio/music.wav and anduril-reel/beats.json (grid measured on the drum stem).
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal


def _skill_dir():
    if os.environ.get("MOTION_REEL_SKILL"):
        return Path(os.environ["MOTION_REEL_SKILL"])
    user = Path.home() / ".claude/skills/motion-reel"
    if (user / "scripts/dsp.py").exists():
        return user
    found = sorted((Path.home() / ".claude/plugins").glob("**/skills/motion-reel/scripts/dsp.py"))
    if found:
        return found[-1].parent.parent
    sys.exit("can't find the motion-reel skill: set MOTION_REEL_SKILL to the folder that holds its SKILL.md")


SKILL = _skill_dir()
sys.path.insert(0, str(SKILL / "scripts"))
import dsp  # noqa: E402
from dsp import (SR, Bus, adsr, bass_note, crash, filt, hat, kick, measure_beats, pad_chord,  # noqa: E402
                 pluck, reverb_ir, riser, saw, sidechain, sub_drop, sweep_filter, tvec)

HERE = Path(__file__).resolve().parent
FILM = HERE.parent
BPM = 128
BEAT = 60 / BPM
NB = 32
DUR = NB * BEAT                       # 15.0 s
N = int(SR * DUR)
dsp.seed(20261214)


def T(beats):
    return beats * BEAT


# ---------------------------------------------------------------- instruments the toolkit lacks

def tom(f0=110, length=0.5):
    n = int(length * SR)
    t = tvec(n)
    f = f0 * (1 + 0.6 * np.exp(-t / 0.03))
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.22)
    skin = filt(dsp.rng.standard_normal(n), "bandpass", [200, 1200]) * np.exp(-t / 0.02) * 0.25
    return np.tanh(1.5 * (body + skin)) * (1 - np.exp(-t / 0.001))


def snare(length=0.4):
    n = int(length * SR)
    t = tvec(n)
    tone = np.sin(2 * np.pi * 185 * t) * np.exp(-t / 0.05) * 0.6
    noise = filt(dsp.rng.standard_normal(n), "bandpass", [1500, 7000]) * np.exp(-t / 0.13)
    crack = filt(dsp.rng.standard_normal(n), "highpass", 3000) * np.exp(-t / 0.008) * 0.6
    return np.tanh(1.4 * (tone + noise * 0.8 + crack))


def boom(length=2.2):
    """The big hit: sub drop + a low tom + the kick's click (the crash is added on its own bus)."""
    x = sub_drop(length, 64, 28) * 0.9
    k = kick()
    x[: len(k)] += k * 0.8
    tm = tom(62, 1.2)
    x[: len(tm)] += tm * 0.6
    return np.tanh(1.3 * x)


def drone(notes, length, cutoff=(260, 900)):
    """Dark detuned-saw drone, slow attack (a pad_chord with a long swell)."""
    return pad_chord(notes, length, cutoff, attack=1.2, release=1.0, voices=5, detune=0.18)


def tick():
    n = int(0.03 * SR)
    t = tvec(n)
    return filt(dsp.rng.standard_normal(n), "bandpass", [4000, 9000]) * np.exp(-t / 0.004)


# ---------------------------------------------------------------- the arrangement

CHORDS = [  # (from beat, pad notes, bass root)
    (8, ["D3", "F3", "A3"], "D2"),
    (12, ["Bb2", "D3", "F3"], "Bb1"),
    (16, ["G2", "Bb2", "D3"], "G1"),
    (20, ["A2", "C#3", "E3"], "A1"),
    (24, ["D3", "F3", "A3"], "D2"),
]


def chord_at(b):
    cur = CHORDS[0]
    for c in CHORDS:
        if b >= c[0]:
            cur = c
    return cur


def octave(note, k):
    return note[:-1] + str(int(note[-1]) + k)


def main():
    drums, perc, bass, pad, arp, fx = (Bus(DUR, BPM) for _ in range(6))

    # ---- intro b0-8: hit on frame 0, drone, ticking clock, tom heartbeat, the one riser
    fx.add(boom(2.6), 0, 0.75)
    pad.add(drone(["D2", "A2", "D3"], T(8.6), (180, 700)), 0, 0.55)
    for i in range(32):                                   # 16th ticks, b0-8, slowly louder
        b = i * 0.25
        perc.add(tick(), b, 0.05 + 0.10 * (b / 8) * (1.0 if i % 4 == 0 else 0.6), pan=0.25 if i % 2 else -0.25)
    for b, f, g in ((0, 70, 0.9), (2.5, 82, 0.45), (4, 70, 0.8), (6.5, 82, 0.5), (7, 98, 0.55), (7.5, 110, 0.6)):
        drums.add(tom(f, 0.6), b, g, pan=-0.1 if f > 80 else 0)
    for b2 in range(8, 16):                               # a muffled 8th pulse under the intro's 2nd half
        bass.add(bass_note("D1", BEAT / 2 * 0.7, 240), b2 / 2, 0.35)
    fx.add(riser(T(3.0)), 8 - 3.0, 0.30)                   # ends ON the drop

    # ---- the drop b8 and the groove b8-28
    fx.add(boom(2.4), 8, 1.0)
    fx.add(crash(2.2), 8, 0.35)
    for bar in range(2, 7):                               # bars 2..6 = b8..28
        b0 = bar * 4
        drums.add(kick(), b0, 1.0)
        drums.add(kick(), b0 + 1.5, 0.75)
        drums.add(snare(), b0 + 2, 0.7)
        if bar >= 5:                                      # the build doubles the snare
            drums.add(snare(), b0 + 3, 0.45)
            drums.add(kick(), b0 + 3.5, 0.6)
        if bar % 2 == 1 and bar < 6:                      # tom fill closing every second bar
            drums.add(tom(98, 0.4), b0 + 3.5, 0.5, pan=0.15)
            drums.add(tom(82, 0.45), b0 + 3.75, 0.55, pan=-0.15)
        for k in range(4):
            perc.add(hat(), b0 + k + 0.5, 0.16, pan=0.3)
            perc.add(tick(), b0 + k + 0.25, 0.06, pan=-0.3)
            perc.add(tick(), b0 + k + 0.75, 0.06, pan=-0.3)
    for i in range(8):                                    # 16th snare roll into the end card, b26-28
        b = 26 + i * 0.25
        drums.add(snare(0.2), b, 0.15 + 0.45 * (i / 8) ** 1.5, pan=0.05)
    drums.add(tom(110, 0.4), 27.5, 0.6)
    drums.add(tom(90, 0.45), 27.75, 0.7)

    # bass ostinato: 16ths, accent on the beat, octave pop on the 3rd sixteenth
    for i in range(8 * 4, 28 * 4):
        b = i / 4
        root = chord_at(b)[2]
        note = octave(root, 1) if i % 4 == 2 else root
        g = 0.62 if i % 4 == 0 else (0.42 if i % 4 == 2 else 0.34)
        bass.add(bass_note(note, BEAT / 4 * 0.8, 700 if i % 4 == 0 else 450), b, g)

    # pad: one chord per bar, a slow filter opening across the groove
    for start, notes, _ in CHORDS:
        lift = (start - 8) / 16
        pad.add(pad_chord(notes, T(4.2), (500 + 500 * lift, 1100 + 900 * lift), attack=0.04, release=0.3,
                          voices=5, detune=0.14), start, 0.42)
    # a low arpeggio on 8ths, chord tones climbing, b12-28
    for i in range(24, 56):
        b = i / 2
        notes = chord_at(b)[1]
        nt = octave(notes[i % 3], 2)
        arp.add(pluck([nt], 0.2, 1600), b, 0.10 + 0.05 * ((b - 12) / 16), pan=0.35 if i % 2 else -0.35)

    # ---- the end card b28: last boom, drums out, Dm rings to the end
    fx.add(boom(3.0), 28, 1.0)
    fx.add(crash(3.0), 28, 0.3)
    pad.add(pad_chord(["D2", "A2", "D3", "F3", "A3"], T(4.4), (1600, 300), attack=0.01, release=1.2,
                      voices=5, detune=0.16), 28, 0.6)
    bass.add(bass_note("D1", T(3.6), 300), 28, 0.6)

    # ---- mix: kick pump on bass + pad, a short dark reverb, the grid measured on the drums
    kick_t = [T(b * 4) for b in range(2, 7)] + [T(b * 4 + 1.5) for b in range(2, 7)] + [T(8), T(28)]
    pump = sidechain(sorted(kick_t), bass.x.shape[1], 0.45, 0.12)
    ir = reverb_ir(1.8, 0.5)
    wet_src = pad.x * 0.3 + drums.x * 0.18 + arp.x * 0.5 + fx.x * 0.1
    wet = np.stack([signal.fftconvolve(wet_src[c], ir[c])[: wet_src.shape[1]] for c in range(2)])
    bed = (drums.x * 0.9 + perc.x * 0.7 + bass.x * pump * 0.85 + pad.x * pump * 0.7 + arp.x * 0.8
           + fx.x * 0.85 + wet * 0.4)
    bed = np.stack([filt(ch, "highpass", 26) for ch in bed])[:, :N]
    bed /= np.abs(bed).max() + 1e-9
    bed *= 0.5
    fade = int(0.6 * SR)
    bed[:, -fade:] *= np.linspace(1, 0, fade) ** 2
    sf.write(HERE / "music.wav", bed.T, SR, subtype="PCM_24")

    # the grid: the half-time groove fools the beat tracker (it hears 85 bpm), so a guide stem of a
    # click on every beat, placed through the same Bus arithmetic as every instrument, is measured
    guide = Bus(DUR, BPM)
    for b in range(NB + 1):
        guide.add(kick(), b, 1.0 if b % 4 == 0 else 0.6)
    grid_src = guide.x[:, :N].mean(axis=0)
    grid = measure_beats(grid_src, SR, BPM, n_beats=NB + 1)
    grid["downbeats"] = [b for i, b in enumerate(grid["beats"]) if i % 4 == 0]
    grid["sections"] = [{"name": "intro", "beat": 0}, {"name": "main", "beat": 8}, {"name": "end", "beat": 28}]
    mono = bed.mean(axis=0)
    bar_s = grid["period"] * 4
    grid["bar_energy"] = [round(float(np.sqrt(np.mean(mono[int(i * bar_s * SR):int((i + 1) * bar_s * SR)] ** 2) + 1e-12)), 4)
                          for i in range(NB // 4)]
    grid["duration"] = round(DUR, 3)
    grid["designed_bpm"] = BPM
    grid["source"] = "anduril-reel/audio/score.py: dark pulse, D minor; grid measured on a beat-click guide stem"
    (FILM / "beats.json").write_text(json.dumps(grid, indent=1))
    print(f"music.wav {DUR:.2f}s; grid {grid['bpm']} bpm, offset {grid['offset'] * 1000:.1f} ms, "
          f"{grid['fit_inliers']} inliers, rms {grid['fit_residual_ms']} ms")


if __name__ == "__main__":
    main()
