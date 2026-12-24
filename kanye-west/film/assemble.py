"""The whole film as one file, exactly as the board's timeline plays it: the clip on the highest layer that is switched on shows and sounds, the voiceover starts where the board says.
usage: python3 assemble.py BOARD_DIR SOUND_DIR OUT.mp4 [mbps] [--list] [--music MUSIC.flac] [--voice VOICE.flac]
Writes OUT.mp4 (voices and effects) and, with the same picture to the bit, OUT-no-sound.mp4 and, with --music, OUT-music.mp4 (the user's music from music.py under it, at their level).
BOARD_DIR   the live documents, saved with ArtifactData (projects/kanye-west.json, projects/kanye-west/clips/*.json)
SOUND_DIR   the timeline copies of the clips (clip-*.mp4 from the cut-room skill's ingest.py): their sound is each part's effects at its level, without the voice
Pictures come from the parts' own best files (MASTER): always the finished render where words are laid over a baked picture, or they are missing (up to v9 "Kanye West had it all" was); the voice is film/vo-v6.flac, both recordings with their cuts and the room for the concert shots (cut_vo6.py); v13 has vo-v5.flac, up to v12 it was vo-v4.flac (cut_vo.py), which --voice FILE brings back. The sound of the user's concert shots (fan) belongs to their music: it is in music.py's file, and without music they are silent. Prints the running order and any moment without a picture."""
import glob, json, os, subprocess, sys
BOARD, SOUND, OUT = sys.argv[1:4]; MBPS = float(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4][0] != "-" else 8; MUSIC = sys.argv[sys.argv.index("--music") + 1] if "--music" in sys.argv else None; MUTE = {"fan"}; HERE = os.path.dirname(os.path.abspath(__file__)) + "/../"; FPS = 30
VOICE = sys.argv[sys.argv.index("--voice") + 1] if "--voice" in sys.argv else HERE + "film/vo-v6.flac"
MASTER = {"hated": ("edit-hated/renders/hated-%s.mp4", "clip-hated"), "back-2002": ("edit-2002/renders/back2002-%s.mp4", "clip-back2002"), "pink-polo": ("edit-polo/renders/polo-%s.mp4", "clip-polo"),
          "cold-open": ("edit-cold-open/renders/cold-open-%s.mp4", "clip-cold"), "cold-montage": ("edit-cold-open-montage/renders/cold-montage-%s.mp4", "clip-montage"), "cold-beat": ("edit-cold-open-beat/renders/cold-beat-%s.mp4", "clip-beat"), "opening": ("edit/renders/open-%s.mp4", "clip-opening"), "your-21s": ("edit-v6/assets/video/kanye-west-%s.mp4", "clip-v6"), "album": ("edit-fill/album/renders/album-%s.mp4", "clip-album"),
          "dropout": ("edit-dropout/assets/video/dropout.mp4", "clip-dropout"), "nike": ("edit-nike/renders/nike-%s.mp4", "clip-nike"), "yeezy": ("edit-yeezy/assets/video/yeezy.mp4", "clip-yeezy"), "the-350s": ("edit-350s/assets/video/350s.mp4", "clip-350s"),
          "cancel": ("edit-cancel/assets/video/kanye-cancel-v5.mp4", "clip-cancel"), "gone": ("edit-gone/renders/gone-%s.mp4", "clip-gone"), "comeback": ("edit-comeback/assets/video/kanye_comeback_v2_1080p60.mp4", "clip-comeback"), "fan": ("edit-fan/assets/video/fan-%s.mp4", "clip-fan"), "know": ("edit-fill/know/renders/know-%s.mp4", "clip-know")}
P = json.load(open(BOARD + "/projects/kanye-west.json")); C = {os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob(BOARD + "/projects/kanye-west/clips/*.json")}; L = P.get("layers") or {}
for k in C:                                                                 # a piece the user split off a clip has an id of its own: it plays the same file as the clip it was cut from
    if k not in MASTER: MASTER[k] = next((MASTER[j] for j in C if j in MASTER and C[k]["video"] in [C[j]["video"]] + [v["video"] for v in C[j].get("versions", [])]), None)     # or an earlier version of it
    assert MASTER[k] or C[k].get("off"), k + ": no file known for this clip"          # a scene that was dropped stays on the board switched off, without a file here
on = {k: c for k, c in C.items() if not c.get("off") and not (L.get(str(c["track"])) or {}).get("off")}; at0 = P["vo"].get("at", 0); end = max([at0 + P["vo"]["dur"]] + [c["at"] + c["out"] - c["in"] for c in on.values()]); N = round(end * FPS)


def top(t):
    s = [(c["track"], c["at"], k) for k, c in on.items() if c["at"] - 1e-4 <= t < c["at"] + c["out"] - c["in"] - 1e-4]; return max(s)[2] if s else None


runs = []
for n in range(N):
    k = top(n / FPS)
    if runs and runs[-1][2] == k: runs[-1][1] = n + 1
    else: runs.append([n, n + 1, k])
for a, b, k in runs: print("%7.3f - %7.3f  %-10s %s" % (a / FPS, b / FPS, k or "BLACK", "" if not k else "from %.3f s of it" % (C[k]["in"] + a / FPS - C[k]["at"])))
if "--list" in sys.argv: sys.exit()
I, V, A = [], [], []
for a, b, k in runs:
    d = (b - a) / FPS
    if not k: V.append("color=black:s=1920x1080:r=30:d=%.5f,format=yuv420p[v%d]" % (d, len(V))); A.append("anullsrc=r=48000:cl=stereo,atrim=duration=%.5f[a%d]" % (d, len(A))); continue
    c = C[k]; s = max(0, c["in"] + a / FPS - c["at"]); i = len(I) // 2       # inputs come in pairs: a picture, then its sound
    I += ["-i", HERE + MASTER[k][0].replace("%s", c["ver"])]; V.append("[%d:v]fps=60,trim=start=%.5f:duration=%.5f,setpts=PTS-STARTPTS,fps=30,scale=1920:1080:in_color_matrix=bt709:out_color_matrix=bt709,format=yuv420p,setsar=1,tpad=stop_mode=clone:stop_duration=1,trim=duration=%.5f,setpts=PTS-STARTPTS[v%d]" % (i, s, d, d, len(V)))
    I += ["-i", os.path.join(SOUND, "%s-%s.mp4" % (MASTER[k][1], c["ver"]))]; A.append("[%d:a]aresample=48000,atrim=start=%.5f:duration=%.5f,asetpts=PTS-STARTPTS,volume=%s,apad,atrim=duration=%.5f,afade=t=in:d=0.004,afade=t=out:st=%.5f:d=0.004[a%d]" % (i + 1, s, d, c.get("vol", 1) if c.get("sound") and k not in MUTE else 0, d, d - .004, len(A)))
n = len(runs); vo = len(I) // 2; I += ["-i", VOICE]
G = ";".join(V + A) + ";" + "".join("[v%d]" % i for i in range(n)) + "concat=n=%d:v=1:a=0[v];" % n + "".join("[a%d]" % i for i in range(n)) + "concat=n=%d:v=0:a=1[fx];[%d:a]aresample=48000,aformat=channel_layouts=stereo,adelay=%d:all=1,volume=%s[vo];[fx][vo]amix=inputs=2:duration=longest:normalize=0,atrim=duration=%.5f,volume=6.4dB,alimiter=limit=0.89:level=0:attack=2:release=60[a]" % (n, vo, round(at0 * 1000), 0 if P["vo"].get("muted") else P["vo"].get("vol", 1), N / FPS)
open(OUT + ".filter.txt", "w").write(G)
subprocess.run(["ffmpeg", "-v", "error", "-y"] + I + ["-filter_complex_script", OUT + ".filter.txt", "-map", "[v]", "-r", "30", "-c:v", "libx264", "-preset", "fast", "-b:v", "%.1fM" % MBPS, "-maxrate", "%.1fM" % (MBPS * 1.8), "-bufsize", "%.1fM" % (MBPS * 2.5), "-g", "60", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-an", OUT + ".v.mp4", "-map", "[a]", "-c:a", "pcm_f32le", OUT + ".wav"], check=True); os.remove(OUT + ".filter.txt")
end = OUT[:-4]; mux = lambda out, *a: subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUT + ".v.mp4", *a, "-map", "0:v", "-c:v", "copy", "-movflags", "+faststart", out], check=True)
mux(OUT, "-i", OUT + ".wav", "-map", "1:a", "-c:a", "aac", "-b:a", "256k"); mux(end + "-no-sound.mp4")
if MUSIC: mux(end + "-music.mp4", "-i", OUT + ".wav", "-i", MUSIC, "-filter_complex", "[2:a]volume=3dB[m];[1:a][m]amix=inputs=2:duration=first:normalize=0,volume=-1dB,alimiter=limit=0.89:level=0:attack=2:release=60:latency=1[a]", "-map", "[a]", "-c:a", "aac", "-b:a", "320k")
os.remove(OUT + ".v.mp4"); os.remove(OUT + ".wav")
print("wrote", OUT, "%d frames, %.3f s, %.1f MB" % (N, N / FPS, os.path.getsize(OUT) / 1e6))
