"""Collects the film's pictures, clips and sounds into the pack, as they look in the film but without text, lens or flashes.
usage: python3 tools/build_pack.py PACK STEP...     STEP: plates photos thumbs opening y2002 polo dropout yeezy gone nike album sfx     (each on its own, so that several can run side by side)
Needs the prepared footage of every part (their prep scripts): the folders in WORK below."""
import glob, importlib.util, os, shutil, subprocess, sys
import cv2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); K = os.path.abspath(HERE + "/../..") + "/"; PACK = os.path.abspath(sys.argv[1]); STEPS = sys.argv[2:]
S = os.environ.get("SCRATCH", "/tmp/claude-0/s/552539787023/scratchpad") + "/"; RAW = K + "../kanye-src/raw"
WORK = {"hated": S + "n1/w1", "2002": S + "n1/w3", "polo": S + "n1/w4", "dropout": S + "kwork/dc", "yeezy": S + "kwork/yz", "gone": S + "gone"}
A = PACK + "/assets/"


def script(path, *argv):
    """A part's build script as a module, without running its main part."""
    keep = sys.argv; sys.argv = [path, *argv]; sp = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], K + path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); sys.argv = keep; return m


def movie(path, frames, crf=17, alpha=False, fps=30):
    """float or 8-bit BGR(A) frames to an mp4 (or a WebM with a transparent ground); a key frame every ten, so that any frame can be reached quickly."""
    os.makedirs(os.path.dirname(path), exist_ok=True); p = None; n = 0
    for x in frames:
        x = np.clip(x + .5, 0, 255).astype(np.uint8) if x.dtype != np.uint8 else x; h, w = x.shape[:2]; h, w = h // 2 * 2, w // 2 * 2; x = np.ascontiguousarray(x[:h, :w])
        if p is None:
            enc = ["-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-crf", "20", "-b:v", "0", "-g", "10", "-row-mt", "1", "-auto-alt-ref", "0"] if alpha else ["-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-g", "10", "-bf", "0", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart"]
            p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-threads", "2", "-f", "rawvideo", "-pix_fmt", "bgra" if alpha else "bgr24", "-s", "%dx%d" % (w, h), "-r", str(fps), "-i", "-", *enc, "-threads", "2", path], stdin=subprocess.PIPE)
        p.stdin.write(x.tobytes()); n += 1
    p.stdin.close(); assert p.wait() == 0, path; print("%-52s %4d frames %6.2f MB" % (path.replace(PACK, ""), n, os.path.getsize(path) / 1e6), flush=True)


def jpg(path, x, q=95): os.makedirs(os.path.dirname(path), exist_ok=True); cv2.imwrite(path, np.clip(x + .5, 0, 255).astype(np.uint8) if x.dtype != np.uint8 else x, [cv2.IMWRITE_JPEG_QUALITY, q])


def png(path, x): os.makedirs(os.path.dirname(path), exist_ok=True); cv2.imwrite(path, np.clip(x + .5, 0, 255).astype(np.uint8) if x.dtype != np.uint8 else x, [cv2.IMWRITE_PNG_COMPRESSION, 9])


jpgs = lambda d: [cv2.imread(f) for f in sorted(glob.glob(d + "/*.jpg"))]


def plates():
    B = script("edit-hated/scripts/build_hated.py", WORK["hated"], "x"); rng = np.random.default_rng(1); dith = lambda x: x + rng.uniform(-.5, .5, x.shape).astype(np.float32); D = A + "backgrounds/"

    def crowd(n=204):                                                                     # there and back again, so that it loops; the grain runs on
        for g in range(n):
            t = (g if g <= n // 2 else n - g) * .155; i = int(t); q = B._bg(i) + (B._bg(i + 1) - B._bg(i)) * (t - i); l = B.LIT * (1 + .46 * q); yield np.clip(l + B.noise(g) * (1.0 + l * .045), 0, 255)[..., None] * np.float32([1.01, 1., .99])
    movie(D + "crowd-dark-loop.mp4", crowd(), 21); q = B._bg(6); png(D + "crowd-dark-still.png", dith((B.LIT * (1 + .46 * q))[..., None] * np.float32([1.01, 1., .99])))
    png(D + "spot-dark.png", dith(B.LIT[..., None] * np.float32([1.01, 1., .99]))); png(D + "page-pale.png", dith(B.PAGE * B.SHADE))
    movie(D + "globe-faint.mp4", ((112 * np.clip(B.luma(B.clip("globe", i)) / 235, 0, 1) ** .9)[..., None] * np.float32([1.01, 1., .99]) for i in range(B.count("globe"))), 15)
    movie(D + "crowd-source.mp4", (x.astype(np.float32) for x in jpgs(WORK["hated"] + "/cl/bg")), 15)
    Y = script("edit-yeezy/scripts/build_yeezy.py", WORK["yeezy"], K + "edit-yeezy/assets/fonts", "x", "0", "1")
    im = Y.lin(Y.PAPER + Y.FIB[..., None] * .55)
    for x, y, r, o in Y.SPECK: Y.disc(im, x, y, r, (38, 34, 32), o)
    png(D + "paper-warm.png", dith(Y.srgb(im)[..., ::-1])); png(D + "paper-blue.png", dith(Y.srgb(Y.lin(Y.BLUE + Y.FIB[..., None] * .5))[..., ::-1]))
    O = script("edit-dropout/scripts/build_dropout.py", WORK["dropout"], K + "edit-dropout/assets/fonts/InterDisplay-Medium.otf", "x"); png(D + "wall-white.png", dith(O.srgb(O.page(O.WALL))[..., ::-1]))
    L = script("edit-cold-open/scripts/look.py"); m = L.dots(6.03, 45, .035)[:, :, 0]; png(D + "overlay-dot-mesh.png", np.clip(m / m.max() * 255, 0, 255))
    for i in range(4): g = np.random.default_rng(60 + i).normal(0, 1, (640, 640)); png(D + "overlay-grain-%d.png" % (i + 1), np.clip(128 + g * 42, 0, 255).astype(np.float32))


def photos():
    B = script("edit-hated/scripts/build_hated.py", WORK["hated"], "x"); used = [f[1] for f in B.FACES] + ["vma"]; import json
    for n in used: jpg(A + "photos/%s.jpg" % n, cv2.imread("%s/st/%s.png" % (WORK["hated"], n)), 96)
    json.dump({"what": "where the face is in each picture: middle across, middle down, height, as shares of the picture. kit/scenes.py frames the card on it.", "faces": {n: B.FACE[n] for n in used}}, open(A + "photos/faces.json", "w"), indent=1)
    for n in ("suit", "grey", "teal", "young", "gold", "leather"): jpg(A + "photos/spare/%s.jpg" % n, cv2.imread("%s/st/%s.png" % (WORK["hated"], n)), 95)
    P = script("edit-hated/scripts/prep_faces.py", S + "mp/faces"); os.makedirs(S + "mp/faces/cut", exist_ok=True)
    for n, v in P.P.items():
        if v[3]: P.make(n); x = cv2.imread(S + "mp/faces/cut/%s.png" % n, -1); png(A + "cutouts/%s.png" % n, x)
    print(len(used), "portraits,", len(glob.glob(A + "cutouts/*.png")), "cut-outs")


def thumbs():
    B = script("edit-hated/scripts/build_hated.py", WORK["hated"], "x"); t = []
    for i, n in enumerate(B.NAMES): f = "%02d-%s.jpg" % (i, "".join(c if c.isalnum() else "-" for c in n.split("|")[0].lower()).strip("-").replace("--", "-")); jpg(A + "thumbnails/" + f, B.still("t%02d" % i), 93); t.append("%s\t%s" % (f, n.replace("|", "\t")))
    open(A + "thumbnails/titles.tsv", "w").write("file\ttitle\tline under it\n" + "\n".join(t) + "\n"); print(len(t), "thumbnails")


def opening():
    B = script("edit-hated/scripts/build_hated.py", WORK["hated"], "x"); used = sorted({n for P in (B.A, B.B) for v in P.values() for q in v for n in q[2:] if n}) + ["hands", "lean"]
    for n in used: movie(A + "clips/opening/%s.mp4" % n, (B.clip(n, i) for i in range(B.count(n))), 20)


def y2002():
    B = script("edit-2002/scripts/build_2002.py", WORK["2002"], "x")
    for d, name in (("a", "studio"), ("b", "corridor")):
        n = len(glob.glob("%s/%s/*.png" % (WORK["2002"], d))); F = [B.raw(d, i) for i in range(n)]; movie(A + "clips/back-in-2002/%s.mp4" % name, (x[..., :3] for x in F), 15); movie(A + "clips/back-in-2002/%s-matte.mp4" % name, (np.repeat(x[..., 3:], 3, 2) for x in F), 15); movie(A + "cutouts/%s-him.webm" % name, F, alpha=True)
    jpg(A + "clips/back-in-2002/card-mr.jpg", cv2.imread(WORK["2002"] + "/a/004.png")[70:430, 318:738], 95)
    for n in B.CARDS:
        if n != "MR": jpg(A + "clips/back-in-2002/card-%s.jpg" % n.lower(), cv2.imread("%s/st/%s.png" % (WORK["2002"], n)), 95)


def polo():
    B = script("edit-polo/scripts/build_polo.py", WORK["polo"], "x"); jpg(A + "photos/pink-polo.jpg", B.pic("polo"), 96)
    for n in ("stage", "roc", "guys", "desk", "him"): movie(A + "clips/pink-polo/%s.mp4" % n, (B.pic(n, i) for i in range(len(glob.glob("%s/cl/%s/*.jpg" % (WORK["polo"], n))))), 17)


def dropout():
    for d in sorted(glob.glob(WORK["dropout"] + "/*/")):
        n = os.path.basename(d[:-1]); F = jpgs(d)
        if F and n != "no_hot97": movie(A + "clips/college-dropout/%s.mp4" % n.replace("_", "-"), F, 18)


def yeezy():
    B = script("edit-yeezy/scripts/build_yeezy.py", WORK["yeezy"], K + "edit-yeezy/assets/fonts", "x", "0", "1"); os.makedirs(A + "cutouts/shoes", exist_ok=True)
    for i in (22, 15, 12, 17, 13, 23): jpg(A + "photos/square/portrait-%02d.jpg" % i, cv2.imread("%s/pic_%02d.png" % (WORK["yeezy"], i)), 96)
    for n in {s.strip("<") for s in B.ADI + B.YZY}: shutil.copy("%s/shoe_%s.png" % (WORK["yeezy"], n), A + "cutouts/shoes/%s.png" % n.lower())
    print(len(os.listdir(A + "cutouts/shoes")), "shoes")


def gone():
    B = script("edit-gone/scripts/build_gone.py", WORK["gone"], "x"); names = sorted(os.path.basename(d[:-1]) for d in glob.glob(WORK["gone"] + "/*/") if glob.glob(d + "*.jpg") and not os.path.basename(d[:-1]) in ("prev", "sign")); half = int(os.environ.get("HALF", "0"))
    for j, n in enumerate(names):
        if half and j % 2 != half - 1: continue
        movie(A + "clips/and-he-does/%s.mp4" % n.replace("_", "-"), (B.clip(n, i) for i in range(B.count(n))), 19)


def nike():
    B = script("edit-nike/scripts/build_nike.py", RAW, S + "mp/nike", "x"); B.prep()
    for i, (n, a, b) in enumerate((("hot97", 0, 13), ("radio1", 13, 23), ("yeezus-stage", 23, 48))): movie(A + "clips/nike/%s.mp4" % n, (B.shot(f) for f in range(a, b)), 17)


def album():
    B = script("edit-fill/scripts/build_fill.py", RAW, S + "mp/fill", "x"); B.prep(); movie(A + "clips/album/press-play.mp4", (B.tone(B.pic("play", g, (.165, .425, .50), 1.02), 8, 285, 1.12, 1.0) for g in range(20)), 17); movie(A + "clips/album/bear-waves.mp4", (B.tone(B.pic("bear", g, (.20, .02, .62), 1.10), 8, 232, .95, 1.05) for g in range(14)), 17)


def sfx():
    E, G = "/root/.claude/skills/sound-effects/sfx/", "/root/.claude/skills/ghost-editor/library/sfx/"; D = A + "sfx/"; os.makedirs(D + "finished-tracks", exist_ok=True)
    for n, f in {"shutter": S + "kwork/snd/shutter.wav", "tick": E + "tick/fs528561.ogg", "tick-dry": E + "tick/fs721514.ogg", "key-click": E + "kit/tick.ogg", "air-soft": E + "transition/fs-683096-woosh.ogg", "air-low": E + "whoosh/fs-169867-swoosh.ogg", "air-quick": E + "whoosh/fs-683101-quick-woosh.ogg", "air-short": E + "transition/fs-786514-swoosh-v2.ogg", "air-reversed": G + "cc0-whoosh-reverse.wav",
                 "low-soft-thud": E + "impact/kenney-impact-impactsoft-heavy-000.ogg", "low-hit": E + "impact/fs524817.ogg", "glitch": G + "cc0-glitch-hit.wav"}.items():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", D + n + ".wav"], check=True)
    for n, f in {"opening": "edit-hated/assets/audio/sfx-hated.wav", "back-in-2002": "edit-2002/assets/audio/sfx-2002.wav", "pink-polo": "edit-polo/assets/audio/sfx-polo.wav"}.items(): shutil.copy(K + f, D + "finished-tracks/%s.wav" % n)
    print(sorted(os.listdir(D)))


if __name__ == "__main__":
    for s in STEPS: globals()[s]()
