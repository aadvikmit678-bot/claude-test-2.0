"""v13: the user's own clips, cut to the 24 fps frames they fill on the new timeline (tools/timeline.py).

    python3 -I tools/prep6.py            # every clip (skips ones already made; --force to remake)

Each output frame k is the source frame on screen at its moment (floor of the source time), taken straight from the
source's own frames with ffmpeg's select filter: no resampling, no blend, the colours untouched (yuv in, yuv out).

- svr_user.mp4      the user's palmer_vr_60fps_v7 (v14; v6 before) ("His name is Palmer Luckey ... Oculus Rift"), new f533-748 (216
                    frames). Its sound is our voiceover with the pauses after "Luckey." and "sucks," cut; the timeline
                    makes the same cuts, so its t = 0 lands on new frame 533 exactly. Its last frame is held 2 frames.
- s14x_user.mp4     the user's palmer-anduril-color from the fighter jet (6.067 s, its frame 182), before
                    "weapons": timeline.X_LEN frames (v15: 29, to 7.23 s)
- s14w_after.mp4    the same clip's last 2 s (from 11.033 s), after the strike, until "Anduril": new f1190-1219
                    (30 frames: as much of it as there is room for before the name)
- u11/u13/u15/utail the user's l11-l29-v3 (its t = VO - 32.333 s) for the lines they named: "At 21, Zuckerberg
                    buys the whole thing for 2 billion dollars" (old f777-880), "Twenty-four, rich, a couple of
                    Lambos, never work again" (old f936-1033), "after the sword from Lord of the Rings that was broken
                    and forged again" (old f1217-1302) and the end, "Silicon Valley hated it ... military headsets with
                    him" (new f1517-1909). Where their next line's shot would start inside our frames, their last
                    frame before that cut is held instead (2 frames after "never work again", 7 after "again").
"""
import math, os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import prep as P  # noqa: E402

USER = os.path.join(P.SRC, 'user_v13')
VR = os.path.join(P.SRC, 'user_v14', 'palmer_vr_60fps_v7.mp4')   # v14: the user's v7 (photo flips held longer at
#                                                             1.9-3.0 s; else as v6): 1920x1080, 60 fps, 534 frames, bt709
AC = os.path.join(USER, 'palmer-anduril-color.mp4')          # 1920x1080, 30 fps, 391 frames, bt709
L11 = os.path.join(USER, 'l11-l29-v3.mp4')                   # 1920x1080, 30 fps, 1393 frames, bt709
ORGN = os.path.join(P.SRC, 'user_v14', 'orgn_media_0-60s.mp4')   # 1916x1078, 30 fps: Palmer's own words (v14)
MMH = os.path.join(P.SRC, 'user_v17', 'metromedia_bite_0-20.9s.mp4')  # 1916x1078, 24 fps from 0.125 s: his words (v17)
CLIPS = P.CLIPS
FPS = 24


def pick(src, frames, out, hold=0, scale=None):
    """out = the source's frames `frames` (indices), one per 24 fps frame, then the last one held `hold` more"""
    if os.path.exists(out) and not P.FORCE:
        return out
    sel = '+'.join(f'eq(n\\,{n})' for n in sorted(set(frames)))
    vf = f"select='{sel}',setpts=N/({FPS}*TB)"
    if scale:
        vf += f',scale={scale[0]}:{scale[1]}:flags=lanczos'

    if hold:
        vf += f',tpad=stop_mode=clone:stop={hold}'
    vf += ',format=yuv420p'
    P.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', vf, '-r', str(FPS), '-fps_mode', 'cfr', '-an',
           '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-g', '12',
           '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
           '-movflags', '+faststart', out])
    n = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                            'stream=nb_read_frames', '-of', 'csv=p=0', out], capture_output=True, text=True,
                           check=True).stdout.strip())
    want = len(set(frames)) + hold
    if n != want:
        raise SystemExit(f'{out}: {n} frames, wanted {want}')
    print('clip', os.path.basename(out), n, 'frames')
    return out


def on_screen(src_fps, start_frame, k):
    """the source frame on screen k/24 s after start_frame"""
    return start_frame + math.floor(k * src_fps / FPS + 1e-6)


def clips():
    # the VR video: 216 frames, t = k/24 -> its 60 fps frame floor(2.5 k), the last (533) held for k = 214, 215
    vr = [on_screen(60, 0, k) for k in range(214)]
    assert vr[-1] == 532 and len(set(vr)) == 214
    pick(VR, vr + [533], os.path.join(CLIPS, 'svr_user.mp4'), hold=1)
    # from 6.067 s (the fighter jet, frame 182), X_LEN frames (v15: 29, to the instrument panel at 7.23 s; v14 ran
    # 48 frames to the PULSAR box at 8 s, and the pause before "weapons" was too long)
    x = [on_screen(30, 182, k) for k in range(timeline.X_LEN)]
    pick(AC, x, os.path.join(CLIPS, 's14x_user.mp4'))
    # its last 2 s from 11.033 s (frame 331): 30 frames, to frame 367 (the cyan point-of-view shot)
    a = [on_screen(30, 331, k) for k in range(30)]
    pick(AC, a, os.path.join(CLIPS, 's14w_after.mp4'))
    # the user's l11-l29-v3, on our frames: the source frame on screen at each frame's voiceover time
    def at(t, last=None):
        k = math.floor(t * 30 + 1e-6)
        return min(k, last) if last is not None else k
    # (u13 is prep8's since v14: their frames, then the car and boat rebuilt clean for the centred words)
    for name, f0, f1, last in (('u11', 777, 881, None), ('u15', 1217, 1296, 648)):
        fr = [at(f / FPS - timeline.L11_OFF, last) for f in range(f0, f1)]
        held = len(fr) - len(set(fr))
        pick(L11, sorted(set(fr)), os.path.join(CLIPS, f'{name}.mp4'), hold=held)
    tail()


def tail(out=os.path.join(CLIPS, 'utail.mp4')):
    """the end on new frames: the user's clip to "toe to toe", Palmer's own words from their metromedia.house video
    (v17: his first frame held for the pause, "We were competing against Northrop Grumman, Lockheed Martin, and
    Boeing.", "And guess what, we beat all of them."), then their clip again from "Peter Thiel's". Each run of frames
    is cut from its source, then the runs are joined."""
    if os.path.exists(out) and not P.FORCE:
        return out
    n = timeline.TOTAL - timeline.TAIL_START
    src = {'l11': (L11, None, 30, 0.0), 'orgn': (ORGN, (1920, 1080), 30, 0.0),     # (path, scale, fps, first frame s)
           'mmh': (MMH, (1920, 1080), 24, timeline.MM_T0)}
    runs, cum = [], 0.0
    for part in timeline.TAIL_PARTS:
        name, a, b = part[:3]
        runs.append((name, a, cum, cum + (b - a), part[3:] == ('hold',)))
        cum += b - a
    groups = []
    for k in range(n):
        t = k / FPS
        name, a, c0, c1, hold = next(r for r in runs if t < r[3] - 1e-9) if t < runs[-1][3] else runs[-1]
        _, _, fps, t0 = src[name]
        f = math.floor(((a if hold else a + t - c0) - t0) * fps + 1e-6)
        if groups and groups[-1][0] == (name, c0):
            groups[-1][1].append(f)
        else:
            groups.append(((name, c0), [f]))
    parts = []
    for j, ((name, _), fr) in enumerate(groups):
        path, scale = src[name][:2]
        p_ = os.path.join(CLIPS, f'_tail{j}.mp4')
        held = len(fr) - len(set(fr))
        assert fr == sorted(fr), name
        pick(path, sorted(set(fr)), p_, hold=held, scale=scale)
        parts.append(p_)
    lst = os.path.join(CLIPS, '_tail.txt')
    open(lst, 'w').write(''.join(f"file '{p_}'\n" for p_ in parts))
    P.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags',
           '+faststart', out])
    for p_ in parts + [lst]:
        os.remove(p_)
    print('clip utail.mp4', n, 'frames from', [(g[0][0], len(g[1])) for g in groups])
    return out


if __name__ == '__main__':
    clips()
