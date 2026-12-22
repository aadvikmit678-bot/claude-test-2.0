"""mark.png: the adidas three bars over the YEEZY wordmark, white on nothing. The bars are the brand's own vector; the wordmark is cut from
the adidas x YEEZY announcement in the footage (f03.png), squared up; the two letters his shoulder hides are its other Y and E.
python3 prep_mark.py PREP_DIR ADIDAS_SVG"""
import sys, re, subprocess, numpy as np, cv2, os
D, svg = sys.argv[1], sys.argv[2]
g = cv2.cvtColor(cv2.imread(D + "/f03.png")[360:700, 1180:1800], cv2.COLOR_BGR2GRAY); g = cv2.GaussianBlur(cv2.resize(g, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC), (0, 0), 3)
q = np.float32([(95, 131), (1148, 68), (1172, 590), (109, 622)]) * 2; w, h, p = 2100, 1000, 60; M = cv2.getPerspectiveTransform(q, np.float32([(p, p), (p + w, p), (p + w, p + h), (p, p + h)])); m = (cv2.warpPerspective(g, M, (w + 2 * p, h + 2 * p), flags=cv2.INTER_CUBIC, borderValue=255) < 95).astype(np.uint8)
n, l, s, _ = cv2.connectedComponentsWithStats(m); k = sorted([j for j in range(1, n) if s[j, 4] > 60000], key=lambda j: s[j, 0]); L = []
for j in k: x, y, a, b = s[j, :4]; L.append(((l[y:y + b, x:x + a] == j).astype(np.uint8), x, x + a))
E, Z, Y = L; e = E[0].copy(); row = e[int(e.shape[0] * .28)]; stem = int(np.where(row)[0][-1]) + 1; e[:, :stem] = 1; E = (e, E[1], E[2])      # the stem's left side, bitten by the shirt, made straight again
g1, g2 = Z[1] - E[2], Y[1] - Z[2]; row = []; x = 0
for (a, *_), gap in ((Y, g2), (E, g1), (E, g1), (Z, g2), (Y, 0)): row.append((cv2.resize(a, (a.shape[1], h), interpolation=cv2.INTER_NEAREST), x)); x += a.shape[1] + gap
word = np.zeros((h, x), np.uint8)
for a, x in row: word[:, x:x + a.shape[1]] |= a
word = cv2.copyMakeBorder(word, 40, 40, 40, 40, cv2.BORDER_CONSTANT).astype(np.float32); word = np.clip((cv2.GaussianBlur(word, (0, 0), 11) - .5) * 9 + .5, 0, 1)       # corners rounded as on the sign
import base64
js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1600,height:1600}});await p.setContent('<body style="margin:0;background:#000">'+require('fs').readFileSync(process.argv[2],'utf8').replace('<svg','<svg width="1600" height="1600" fill="#fff"')+'</body>');await p.screenshot({path:process.argv[3]});await b.close()})()"""
open(D + "/bars.js", "w").write(js); subprocess.run(["node", D + "/bars.js", svg, D + "/bars.png"], check=True); b = cv2.imread(D + "/bars.png", 0); ys, xs = np.where(b > 128); b = b[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.float32) / 255
ww = 1600; word = cv2.resize(word, (ww, round(word.shape[0] * ww / word.shape[1])), interpolation=cv2.INTER_AREA); bw = 900; b = cv2.resize(b, (bw, round(b.shape[0] * bw / b.shape[1])), interpolation=cv2.INTER_AREA); gap = 120; out = np.zeros((b.shape[0] + gap + word.shape[0], ww), np.float32); out[:b.shape[0], (ww - bw) // 2:(ww - bw) // 2 + bw] = b; out[-word.shape[0]:] = np.maximum(out[-word.shape[0]:], word); cv2.imwrite(D + "/mark.png", (out * 255).astype(np.uint8)); print(out.shape)
