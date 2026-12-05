"""Level the voiceover and Seth's podcast lines for the cal-ai film.

Usage (from cal-ai/):  SRC=<folder with the Drive files> VO=<path to david_1.mp3> python3 -I tools/prep_audio.py
        or, to remake only the 115% voiceover from vo.wav:  python3 -I tools/prep_audio.py --fast

Every file is brought to about -16 LUFS integrated with peaks held under -1.5 dBFS,
resampled to 48 kHz mono WAV, and written to assets/audio/:
  1. an optional clean-up chain (the podcast lines are webcam audio with a high crest
     factor: 80 Hz high-pass, light FFT denoise, a 3:1 speech compressor);
  2. a measured gain to -16 LUFS;
  3. a brick-wall limiter at -1.9 dBFS (only the odd transient touches it).
"""
import os, re, subprocess, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.environ.get("SRC")
VO = os.environ.get("VO")
SPEED = 1.15   # v3: the team's note - the voiceover at 115%, pitch kept (rubberband), Seth's lines untouched
FAST_ONLY = "--fast" in sys.argv
if not FAST_ONLY and (not SRC or not VO):
    sys.exit("set SRC (Drive folder) and VO (voiceover mp3)")

TARGET = -16.0
PRE_SETH = "highpass=f=80,afftdn=nf=-42,acompressor=threshold=-26dB:ratio=3:attack=5:release=120:makeup=4dB"
JOBS = [] if FAST_ONLY else [(VO, "vo.wav", "anull")] + [
    (os.path.join(SRC, f"seth_{i}.mp4"), f"seth_{i}.wav", PRE_SETH) for i in range(1, 6)
]


def loudness(path, chain):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af",
                          chain + ",ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    summary = err[err.rindex("Summary:"):]
    return float(re.search(r"I:\s+(-?[\d.]+) LUFS", summary).group(1))


def make_fast_vo():
    """vo_fast.wav: vo.wav sped to SPEED with rubberband (keeps the pitch), brought back to vo.wav's loudness."""
    src = os.path.join(HERE, "assets", "audio", "vo.wav")
    out = os.path.join(HERE, "assets", "audio", "vo_fast.wav")
    stretch = f"rubberband=tempo={SPEED}:pitchq=quality"
    gain = loudness(src, "anull") - loudness(src, stretch)
    chain = f"{stretch},volume={gain:.2f}dB,alimiter=limit=0.80:attack=4:release=60:level=disabled,aresample=48000"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ac", "1", "-af", chain, "-c:a", "pcm_s16le", out], check=True)
    print(f"vo_fast.wav: x{SPEED}, gain {gain:+.1f} dB -> {loudness(out, 'anull'):.1f} LUFS")


if FAST_ONLY:
    make_fast_vo()
    sys.exit()

for src, name, pre in JOBS:
    gain = TARGET - loudness(src, pre)
    chain = f"{pre},volume={gain:.2f}dB,alimiter=limit=0.80:attack=4:release=60:level=disabled,aresample=48000"
    out = os.path.join(HERE, "assets", "audio", name)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-ac", "1", "-af", chain,
                    "-c:a", "pcm_s16le", out], check=True)
    print(f"{name}: gain {gain:+.1f} dB -> {loudness(out, 'anull'):.1f} LUFS")

make_fast_vo()
