"""Measure each select in assets/selects: frame rate, length, and how bright it is behind the text in four bands
(80th percentile of brightness in a 720x300 band centred at y 560, 740, 900 and 1060), written to catalogue/selects.json.
usage: python3 -I tools/measure.py [--only id1,id2]"""
import json, os, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
only = set(sys.argv[sys.argv.index('--only') + 1].split(',')) if '--only' in sys.argv else None
p = os.path.join(ROOT, 'catalogue', 'selects.json')
sel = json.load(open(p))
CENTERS = [560, 740, 900, 1060]
for s in sel:
    if only and s['id'] not in only:
        continue
    f = os.path.join(ROOT, 'assets', 'selects', s['id'] + '.mp4')
    if not os.path.exists(f):
        print('missing', f)
        continue
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=avg_frame_rate:format=duration',
                        '-of', 'json', f], capture_output=True, text=True)
    j = json.loads(r.stdout)
    n, d = j['streams'][0]['avg_frame_rate'].split('/')
    s['fps'] = round(float(n) / float(d))
    s['seconds'] = round(float(j['format']['duration']), 2)
    acc = {c: [] for c in CENTERS}
    for k in range(5):
        t = s['seconds'] * (k + 0.5) / 5
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', f, '-frames:v', '1', '-vf', 'scale=108:192,format=gray',
                              '-f', 'rawvideo', '-'], capture_output=True).stdout
        if len(raw) != 108 * 192:
            continue
        im = np.frombuffer(raw, np.uint8).reshape(192, 108) / 255
        for c in CENTERS:
            acc[c].append(float(np.percentile(im[(c - 150) // 10:(c + 150) // 10, 18:90], 80)))
    s['band_luma'] = {str(c): round(float(np.mean(v)), 3) for c, v in acc.items() if v}
    print(s['id'], s['fps'], s['seconds'], s['band_luma'])
json.dump(sel, open(p, 'w'), indent=1, ensure_ascii=False)
