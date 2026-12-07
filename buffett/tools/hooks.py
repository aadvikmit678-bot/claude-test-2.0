"""Version A's hook versions, cut from version A's render, its stems and its sound-effects sheet.

A r8 (the user on 7 Dec: "I want you to make two versions: with the 'What is your favorite all-time song' opening, and
one that I have uploaded in the frame ... The rest of the video will be completely the same for both"): version 2 is
the r8 film itself (the cold open made fast); version 1 is "song" below, cut from the r8 render: the song question
whole ("song? Warren?" and "It's undoubtedly, it's My Way"), the sung "I did it my way" in one-line groups, then
"Warren Buffett was the greatest investor" on, "60 years" into "Through all of it". No music in the first part (the
user: "Don't put any BGM in the first part"): the sung line's band fades in the hook's last 0.30 s, so the oracle
clip's "Warren" comes in clear; My Way's instrumental is back from "Through all of it", as the film has it there.
Its sound effects are tools/sfx8.py's sheet on its own clock ("song"). The descriptions below are r7's.

  test  "Testing. One million, two million." (Buffett's mic check at the Terry College, written "Testing / 1 million /
        2 million" in the cold open's type) in place of the cold open, then straight to "Warren Buffett was the greatest
        investor of all time". Its own project, ../buffett_v3a_test (BUFFETT_HOOK=test: tools/edl3.py, prep.py,
        build_v3.py), checked like A; its first HEAD seconds are rendered from a copy of that project beside it with
        the root's data-duration at 2.5 (the renderer leaves out media outside the project's parent folder), the
        rest is r7's frames, which that project repeats 5.77 s sooner. Its mix is prep.py's (mix_v3a_test.wav and stems).
  song  "What is your favorite all-time song?" "it's My Way" and the sung "I did it my way" (r7's c_favs and c_myway)
        as the hook, cut from the middle; then "Warren Buffett ..." on, "60 years" into "Through all of it". Under the
        question and answer nothing but the two voices: Demucs's voice stem of the Yahoo clip (its room and bed out),
        no effects. Two mixes: "bed", My Way's instrumental back from "Through all of it" as r7 has it; "nobed", no
        music after the hook.

usage (from buffett/, version A r7's stems in STEMS: mix_v3a_{voice,music}.wav):
  python3 -I tools/hooks.py video song R7.mp4 OUT.mp4
  python3 -I tools/hooks.py video test R7.mp4 HEAD.mp4 OUT.mp4
  python3 -I tools/hooks.py audio song STEMS FAVS_VOCALS.wav FAVS_VOCALS_AT OUT_DIR
  python3 -I tools/hooks.py sheet test|song R7_SHEET.json OUT.json VIDEO BASE.wav VOICE.wav
"""
import json
import math
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ["BUFFETT_V3"] = "A"
os.environ.pop("BUFFETT_HOOK", None)            # r7's own clock
import edl as E  # noqa: E402
import edl3  # noqa: E402

FPS, SR = E.FPS, 48000
ST, R7_TOTAL = E.START, E.TOTAL
HEAD = edl3.snap(edl3.TEST_A[1] - edl3.TEST_A[0])          # the "Testing" hook: 2.20 s
HOOK = ST["c_same"] - ST["c_favs"]                          # the song hook: c_favs and c_myway, 8.07 s
MID = ST["c_favs"] - ST["c_oracle"]                         # "Warren Buffett ..." to "60 years"


def segments(v):
    """(r7 from, r7 to, the version's time of r7 from); "head" for the test hook's own frames"""
    if v == "test":
        return [("head", HEAD, 0.0), (ST["c_oracle"], R7_TOTAL, HEAD)]
    return [(ST["c_favs"], ST["c_same"], 0.0), (ST["c_oracle"], ST["c_favs"], HOOK),
            (ST["c_same"], R7_TOTAL, HOOK + MID)]


def total(v):
    return sum((HEAD if a == "head" else b - a) for a, b, _ in segments(v))


def to_version(v, t):
    for a, b, at in segments(v):
        if a != "head" and a - 1e-6 <= t < b - 1e-6:
            return at + t - a
    return None


# ---------------------------------------------------------------------------------------------------------- video
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "14", "-maxrate", "21M", "-bufsize", "42M", "-pix_fmt",
       "yuv420p", "-profile:v", "high", "-bf", "0", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc",
       "bt709", "-color_range", "tv", "-movflags", "+faststart"]


def video(v, r7, out, head=None):
    """the version's picture: r7's frames in the version's order (and the test hook's own head), one encode at r7's
    settings (CRF 14, 21 Mb/s at most, BT.709), no sound"""
    ins, chains = [], []
    for k, (a, b, _) in enumerate(segments(v)):
        if a == "head":
            ins += ["-i", head]
            chains.append(f"[{k}:v]trim=start_frame=0:end_frame={round(HEAD * FPS)},setpts=PTS-STARTPTS[v{k}]")
            continue
        s = math.floor(a)                                  # an exact whole-second seek, then exact frames
        fa, fb = round(a * FPS) - s * FPS, round(b * FPS) - s * FPS
        ins += ["-ss", str(s), "-i", r7]
        chains.append(f"[{k}:v]trim=start_frame={fa}:end_frame={fb},setpts=PTS-STARTPTS[v{k}]")
    n = len(chains)
    graph = ";".join(chains) + ";" + "".join(f"[v{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=0[v]"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y"] + ins + ["-filter_complex", graph, "-map", "[v]",
                    "-r", str(FPS)] + ENC + [out], check=True)
    frames = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                                 "stream=nb_read_packets", "-of", "csv=p=0", out],
                                capture_output=True, text=True, check=True).stdout.strip())
    want = round(total(v) * FPS)
    print(f"{out}: {frames} frames ({frames / FPS:.4f} s), the cut wants {want}")
    assert frames == want, (frames, want)


# ---------------------------------------------------------------------------------------------------------- audio
def rd(path, ss=None, t=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error"] + (["-ss", f"{ss:.6f}"] if ss is not None else []) + \
          (["-t", f"{t:.6f}"] if t else []) + ["-i", path, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


def wr(path, x):
    tmp = path + ".f32"
    x.astype(np.float32).tofile(tmp)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", tmp,
                    "-c:a", "pcm_s16le", path], check=True)
    os.remove(tmp)


def fade(x, a=0.010, b=0.030):
    x = x.copy()
    na, nb = int(a * SR), int(b * SR)
    if na:
        x[:na] *= np.linspace(0, 1, na)[:, None]
    if nb:
        x[-nb:] *= np.linspace(1, 0, nb)[:, None]
    return x


def place(dst, at, x):
    i = int(round(at * SR))
    m = max(0, min(len(x), len(dst) - i))
    dst[i:i + m] += x[:m]


def cut(x, a, b):
    return x[int(round(a * SR)):int(round(b * SR))]


def soft(mix, lim=10 ** (-3.0 / 20)):
    """prep.build_audio_v3's peak catcher (A r6: under -3 dBFS)"""
    a_ = np.abs(mix)
    over = a_ > 0.7 * lim
    mix[over] = np.sign(mix[over]) * (0.7 * lim + 0.3 * lim * np.tanh((a_[over] - 0.7 * lim) / (0.3 * lim)))
    return mix


def lufs(path):
    out = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", path, "-af", "loudnorm=print_format=json", "-f",
                          "null", "-"], capture_output=True, text=True).stderr
    return float(json.loads(out[out.rindex("{"):out.rindex("}") + 1])["input_i"])


def audio_song(stems, voc_path, voc_at, out_dir):
    """the song hook's sound from r7's stems: the voice and the music moved with the picture; under the question and
    answer the separated voices in place of the clip's own sound (each at the gain that matches r7's voice there, found
    by projection after a +-20 ms alignment); the music faded under the cut out of the hook (0.30 s) and, for "bed",
    back in from "Through all of it" (0.80 s: My Way's instrumental resumes where r7 has it there)"""
    os.makedirs(out_dir, exist_ok=True)
    voice, music = rd(f"{stems}/mix_v3a_voice.wav"), rd(f"{stems}/mix_v3a_music.wav")
    n = int(round(total("song") * SR))
    v, mh, mb = (np.zeros((n, 2), np.float32) for _ in range(3))
    for a, b, at in segments("song"):
        place(v, at, fade(cut(voice, a, b), 0.005, 0.005))
    hook_music = cut(music, ST["c_favs"], ST["c_same"])
    place(mh, 0.0, fade(hook_music, 0.0, 0.30))
    place(mb, HOOK + MID, fade(cut(music, ST["c_same"], R7_TOTAL), 0.80, 0.0))
    # the question and the answer: Demucs's voice of the Yahoo clip (favs.mp4) where r7 has the clip's own sound
    voc = rd(voc_path)
    W = int(0.02 * SR)
    for at, key, s0, s1, _, _ in E.DIALOGUE:
        if key != "favs":
            continue
        ref = cut(voice, at, at + s1 - s0).mean(1)
        i0 = int(round((s0 - voc_at) * SR))
        best = max(range(-W, W + 1), key=lambda j: float(np.dot(ref, voc[i0 + j: i0 + j + len(ref)].mean(1))))
        piece = voc[i0 + best: i0 + best + len(ref)]
        g = float(np.dot(ref, piece.mean(1)) / (np.dot(piece.mean(1), piece.mean(1)) + 1e-12))
        a = at - ST["c_favs"]
        i = int(round(a * SR))
        v[i:i + len(piece)] = fade(piece * g)               # in place of r7's piece (the clip's room and bed out)
        print(f"  {key} {s0:.2f}-{s1:.2f} at {a:.3f}: Demucs voice {best / SR * 1000:+.1f} ms, gain {20 * np.log10(g):+.1f} dB")
    ul = np.zeros((n, 2), np.float32)               # the user's mill clip's own effects, where the mill clip now is
    sys.path.insert(0, HERE)
    place(ul, to_version("song", ST["c_mill"]), fade(rd(os.path.join(os.path.dirname(HERE), "assets/user/bh_mill_sfx.wav")),
                                                      0.002, 0.03))
    wr(f"{out_dir}/mix_v3a_song_voice.wav", v)
    for name, m in (("song", mh + mb), ("song_nobed", mh)):
        wr(f"{out_dir}/mix_v3a_{name}_music.wav", m)
        wr(f"{out_dir}/mix_v3a_{name}.wav", soft(v + m))
        wr(f"{out_dir}/mix_v3a_{name}_base_clipsfx.wav", soft(v + m + ul))
        print(f"  mix_v3a_{name}.wav: {lufs(f'{out_dir}/mix_v3a_{name}.wav'):.1f} LUFS")


# ---------------------------------------------------------------------------------------------------------- sheet
def sheet(v, src, out, video_path, base, voice):
    """r7's sound-effects sheet (tools/sfx_cues.py -> real-sfx from_cues -> tools/sfx_pin.py) on the version's clock.
    test: the cold open's own effects out (the click at 2.03, the whoosh to its B-roll); the riser into the title hit
    stays (it rises under "1 million" into the cut). song: nothing under the question and answer (the whoosh into it,
    the riser under "it's My Way"); the clicks of "my" and "way" stay; the whoosh out of "way" goes (the title hit has
    that cut); r7's whoosh into the question goes with its flash, which now leads "60 years" into "Through all of it\""""
    s = json.load(open(src, encoding="utf-8"))
    cues = []
    for c in s["cues"]:
        t, lab = c["t"], c.get("label", "")
        if v == "test":
            if t < ST["c_oracle"] - 1.4:
                continue
            nt = t - ST["c_oracle"] + HEAD
        else:
            if abs(t - ST["c_favs"]) < 0.02 and lab.startswith("whoosh"):
                nt = HOOK + MID                             # c_stake's flash out, into "Through all of it"
            elif abs(t - ST["c_same"]) < 0.02 and lab.startswith("whoosh"):
                continue
            elif ST["c_favs"] <= t < ST["c_same"]:
                if t < ST["c_myway"]:
                    continue
                nt = t - ST["c_favs"]
            else:
                nt = to_version("song", t)
                if nt is None:
                    continue
        cues.append(dict(c, t=round(nt, 4)))
    s["cues"] = sorted(cues, key=lambda c: c["t"])
    s["video"] = video_path
    s["base_audio"] = [{"file": base, "keep_level": True}, {"file": voice, "key_only": True}]
    json.dump(s, open(out, "w", encoding="utf-8"), indent=1)
    print(f"{out}: {len(s['cues'])} cues of r7's {len(json.load(open(src))['cues'])}")


if __name__ == "__main__":
    what, v = sys.argv[1], sys.argv[2]
    assert v in ("test", "song"), v
    print(f"{v}: {total(v):.4f} s; segments " + ", ".join(
        f"{'head' if a == 'head' else f'r7 {a:.4f}-{b:.4f}'} at {at:.4f}" for a, b, at in segments(v)))
    if what == "video":
        video(v, sys.argv[3], sys.argv[-1], head=sys.argv[4] if v == "test" else None)
    elif what == "audio":
        assert v == "song"
        audio_song(sys.argv[3], sys.argv[4], float(sys.argv[5]), sys.argv[6])
    elif what == "sheet":
        sheet(v, *sys.argv[3:8])
    else:
        sys.exit(__doc__)
