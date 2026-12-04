"""Cut the v5 sound effects for the cal-ai film from their downloads.

Usage (from cal-ai/):  ES=<folder with the Epidemic Sound WAVs> TEAM=<the Drive "SFX" folder> python3 -I tools/prep_sfx.py

Each effect is trimmed, faded (the fades are baked in, so an effect can start or stop mid-sound without a click),
resampled to 48 kHz stereo and written to assets/sfx/<name>.mp3 at 192 kb/s, like the earlier effects. Their
volumes and places are set in tools/build.py (SFX_VOL and the sfx() / sfx_at() calls), not here.

Epidemic Sound (the user's account, downloaded as WAV and saved under these names):
  cup01.wav    "Food & Drink, Glassware, Cup, Placed On Saucer 01"                       dde34522-7ae8-4c51-9992-7e5bfc4ad8e8
  foghorn.wav  "Boats, Horn, Light House, Blasts"                                         6b24294b-aa7d-4d68-8c65-5b6cf13f4391
  door.wav     "Doors, Wood, Front, Open, Internal"                                       5642b9a6-8e5f-4b67-b876-79a16695b916
  office.wav   "Ambience, Office, Walla, Phones Ringing, Low Activity 03"                a5a91733-0001-4f10-8b00-d31bf7ee0c71
  street.wav   "Ambience, Urban, City, Street, Pedestrians, Busy, Queen Street, Brisbane" f2d8b27a-1023-4141-822a-a53bf921c4a8
  siren.wav    "Vehicles, Siren, Ambulance, Siren Wailing, Clean, Medium, Distant"       81e3e155-5558-4420-aa12-2b6e44a85ca0
  bed.wav      "Bed, Person Getting Out"                                                  aca11952-36f4-4a72-ab3a-f79d79d2ffa8
The team's library (the Drive "SFX" folder, #39): cinematic_riser.wav and riser_layered.wav, for the film's end.
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ES, TEAM = os.environ.get("ES"), os.environ.get("TEAM")
if not ES or not TEAM:
    sys.exit("set ES (the Epidemic Sound WAVs) and TEAM (the Drive SFX folder)")

# the foghorn's note sits 25 cents sharp of the music's F (the track is in F major): played 1.4% slower, it is on it
PITCH = 2 ** (-25 / 1200)

# name, folder, file, in, out (None: to the end), fade in, fade out, pitch ratio[, gain in dB[, filter]]
JOBS = [
    ("cup", ES, "cup01.wav", 0.0, None, 0.0, 0.03, 1),           # the cup meets the saucer at 0.00 s
    ("foghorn", ES, "foghorn.wav", 0.10, 1.55, 0.02, 0.5, PITCH),  # one blast, its tail faded
    ("door", ES, "door.wav", 0.0, None, 0.0, 0.05, 1),           # the latch at 0.20 s, then the door swings
    ("office", ES, "office.wav", 1.44, 2.96, 0.05, 0.3, 1, 6, "highpass=f=1200,highpass=f=1200"),
    # a desk phone rings (from 0.10 s; 2.9 kHz): the office's walla under it is filtered out, so it does not muddy the voice
    ("street", ES, "street.wav", 73.90, 75.60, 0.15, 0.3, 1),    # a busy street, its steadiest 1.7 s
    ("siren", ES, "siren.wav", 4.40, 6.20, 0.45, 0.5, 1),        # one fall-and-rise of the wail
    ("bed", ES, "bed.wav", 0.0, 1.65, 0.0, 0.25, 1),             # the bed creaks (0.16 s), a foot on the floor (1.33 s)
    ("riser", TEAM, "cinematic_riser.wav", 0.0, 2.468, 0.0, 0.005, 1),   # up to its peak: the film ends on it
    ("riser_air", TEAM, "riser_layered.wav", 0.0, 2.100, 0.0, 0.005, 1),
]


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True, check=True).stdout
    return float(out)


for name, folder, fname, a, b, fi, fo, ratio, *more in JOBS:
    src = os.path.join(folder, fname)
    b = duration(src) if b is None else b
    length = (b - a) / ratio
    chain = [f"atrim=start={a}:end={b}", "asetpts=PTS-STARTPTS", "aformat=sample_rates=96000|48000"]
    if ratio != 1:
        rate = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
                                   "stream=sample_rate", "-of", "csv=p=0", src],
                                  capture_output=True, text=True, check=True).stdout)
        chain.append(f"asetrate={rate * ratio:.3f}")
    chain.append("aresample=48000")
    if fi:
        chain.append(f"afade=t=in:st=0:d={fi}")
    chain.append(f"afade=t=out:st={length - fo:.4f}:d={fo}")
    if len(more) > 1:
        chain.append(more[1])
    if more:   # a quiet recording, lifted
        chain.append(f"volume={more[0]}dB")
    # a file that peaks over -1.5 dBFS is turned down to it (several do, and MP3 adds a little), never up
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", src, "-af", ",".join(chain) + ",volumedetect",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    peak = float(err.split("max_volume:")[1].split("dB")[0])
    gain = min(0.0, -1.5 - peak)
    if gain < 0:
        chain.append(f"volume={gain:.2f}dB")
    out = os.path.join(HERE, "assets", "sfx", f"{name}.mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", ",".join(chain), "-ac", "2", "-ar", "48000",
                    "-c:a", "libmp3lame", "-b:a", "192k", out], check=True)
    print(f"{name}.mp3: {fname} {a:.2f}-{b:.2f} s, gain {gain:+.1f} dB -> {duration(out):.3f} s")
