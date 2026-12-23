"""The film's voiceover: the recording with single pauses taken out and room made for the user's concert shots, all in whole frames so that the picture can follow.
usage: python3 cut_vo.py      reads ../edit-yeezy/assets/audio/vo.mp3 (the whole recording, 81.633 s), writes vo-v4.flac
To cut another pause: add a line to CUTS, take the same frames out of the picture there, and move everything behind it on the timeline (clips, words, `vo`)."""
import os, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SR, F, X = 48000, 1600, 480                             # a frame is 1600 samples; every cut is closed with a 10 ms cross-fade
CUTS = ((6.442, 10),                                                                                        # "… sneaker line" | "Kanye West had it all": 0.38 s of silence, 0.05 s left. The user: "There's a subtle pause after that … I want you to remove that pause"
        (53.141, 12),                                                                                       # "So they drop him" | "Within a week". The user: "This pause after "drop him" should be cut"
        (63.6667, 3))                                                                                       # "anywhere near him" | "But": the last 3 frames of that shot flashed up again behind the concert shots in the user's own version
ROOM = {63.6667: 93}                                                                                        # frames of silence put in at a cut: "If you're a Kanye West fan …" plays there
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", HERE + "/../edit-yeezy/assets/audio/vo.mp3", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32); out, at = [], 0
for t, n in CUTS:
    i = round(t * SR); j = i + n * F; w = np.linspace(0, 1, X); out.append(a[at:i]); at = j + X
    if t in ROOM: out += [a[i:i + X] * (1 - w), np.zeros(ROOM[t] * F - X), a[j:j + X] * w]                  # out, silence, in
    else: out.append(a[i:i + X] * (1 - w) + a[j:j + X] * w)
b = np.concatenate(out + [a[at:]]); assert len(b) == len(a) + (sum(ROOM.values()) - sum(n for _, n in CUTS)) * F
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "flac", "-sample_fmt", "s32", HERE + "/vo-v4.flac"], input=b.astype(np.float32).tobytes(), check=True); print("vo-v4.flac: %.4f s, %d cuts, %d frames of room" % (len(b) / SR, len(CUTS), sum(ROOM.values())))
