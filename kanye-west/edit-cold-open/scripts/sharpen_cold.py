"""The user's 720p clip of the speech, brought to the sharpness of its 4K twin.
Film 13 of the Drive folder is the same recording enlarged to 4K; it covers all but two phrases. A small network learns from the frames both have what the enlargement does to exactly this man in exactly
this light, and is then run over every frame of the user's clip, so the whole speech has one source and one sharpness.
usage: python3 sharpen_cold.py train WORK TWIN_DIR SECONDS | python3 sharpen_cold.py run WORK
WORK/src/NNNN.jpg: frames of the clip (1280x720); WORK/pairs.json: [part, twin frame, clip frame, difference]; TWIN_DIR/part/NNNN.jpg: the twin at 2560x1440; writes WORK/net.pt, WORK/big/NNNN.jpg (2560x1440)"""
import glob, json, os, sys, time
import cv2
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
torch.manual_seed(5); rng = np.random.default_rng(5); X0, X1, Y1 = 176, 1104, 616                                                # the part of the frame he can ever be in, above the Recording Academy's mark


class Net(nn.Module):
    def __init__(s, c=32, n=6):
        super().__init__(); s.a = nn.Conv2d(3, c, 5, padding=2); s.b = nn.ModuleList([nn.Sequential(nn.Conv2d(c, c, 3, padding=1), nn.ReLU(True), nn.Conv2d(c, c, 3, padding=1)) for _ in range(n)]); s.c = nn.Conv2d(c, 12, 3, padding=1); nn.init.zeros_(s.c.weight); nn.init.zeros_(s.c.bias)

    def forward(s, x):
        y = h = F.relu(s.a(x))
        for b in s.b: h = h + b(h)
        return F.interpolate(x, scale_factor=2, mode="bicubic", align_corners=False) + F.pixel_shuffle(s.c(h + y), 2)


T = lambda a: torch.from_numpy(a.astype(np.float32).transpose(2, 0, 1) / 255)


def train(work, twin, secs):
    P = [p for p in json.load(open(work + "/pairs.json")) if p[3] < 2.3]; test = [p for p in P if p[0] == "c" and 80 <= p[1] < 92][::4]; P = [p for p in P if not (p[0] == "c" and 74 <= p[1] < 98)]; rng.shuffle(P); P = [(p[0], int(p[1]), int(p[2])) for p in P[:150]]
    D = [(cv2.imread("%s/src/%04d.jpg" % (work, n))[:Y1, X0:X1], cv2.imread("%s/%s/%04d.jpg" % (twin, p, m))[:2 * Y1, 2 * X0:2 * X1]) for p, m, n in P]; V = [(T(cv2.imread("%s/src/%04d.jpg" % (work, n))[:Y1, X0:X1])[None], T(cv2.imread("%s/%s/%04d.jpg" % (twin, p, m))[:2 * Y1, 2 * X0:2 * X1])[None]) for p, m, n, _ in test]
    net = Net(); o = torch.optim.Adam(net.parameters(), 1e-3); t0 = time.time(); i = 0; S = 52; psnr = lambda a, b: float(-10 * torch.log10(((a - b)[..., 60:900, 400:1300] ** 2).mean()))
    while time.time() - t0 < secs:
        for g in o.param_groups: g["lr"] = 1e-3 * max(.04, .5 * (1 + np.cos(np.pi * min(1, (time.time() - t0) / secs))))
        L, Hh = [], []
        for _ in range(12):
            a, b = D[rng.integers(len(D))]; y, x = (int(rng.integers(20, 300)), int(rng.integers(230, 560))) if rng.random() < .8 else (int(rng.integers(0, Y1 - S)), int(rng.integers(0, X1 - X0 - S))); L.append(T(a[y:y + S, x:x + S])); Hh.append(T(b[2 * y:2 * y + 2 * S, 2 * x:2 * x + 2 * S]))
        a, b = torch.stack(L), torch.stack(Hh); q = net(a); d = q - b; loss = d.abs().mean() + .6 * ((d[..., 1:, :] - d[..., :-1, :]).abs().mean() + (d[..., 1:] - d[..., :-1]).abs().mean()); o.zero_grad(); loss.backward(); o.step(); i += 1
        if i % 200 == 0:
            with torch.no_grad(): print("%4d steps, %3.0f s: loss %.4f, unseen frames %.2f dB (plain enlargement %.2f dB)" % (i, time.time() - t0, float(loss), np.mean([psnr(net(a), b) for a, b in V]), np.mean([psnr(F.interpolate(a, scale_factor=2, mode="bicubic"), b) for a, b in V])), flush=True)
    torch.save(net.state_dict(), work + "/net.pt"); print("trained", i, "steps")


def run(work):
    net = Net(); net.load_state_dict(torch.load(work + "/net.pt")); net.eval(); os.makedirs(work + "/big", exist_ok=True); L = [int(x) for x in open(work + "/need.txt").read().split()]
    with torch.no_grad():
        for n in L:
            a = cv2.imread("%s/src/%04d.jpg" % (work, n)); y = cv2.resize(a, (2560, 1440), interpolation=cv2.INTER_CUBIC); z = net(T(a[:Y1, X0:X1])[None])[0].numpy().transpose(1, 2, 0) * 255; y[:2 * Y1, 2 * X0:2 * X1] = np.clip(z, 0, 255).round(); cv2.imwrite("%s/big/%04d.jpg" % (work, n), y, [1, 98])
    print(len(L), "frames")


if __name__ == "__main__": torch.set_num_threads(int(os.environ.get("THREADS", 3))); train(sys.argv[2], sys.argv[3], float(sys.argv[4])) if sys.argv[1] == "train" else run(sys.argv[2])
