"""Cut every select in catalogue/selects.json from the downloaded sources into assets/selects/<id>.mp4:
1080x1920, constant frame rate (60 if the source is 50 fps or more, else 30), standard colour (BT.709), no sound.

usage: python3 -I tools/prep_selects.py SOURCES_DIR [--only id1,id2] [--force]
SOURCES_DIR holds <key>.mp4 for each source in catalogue/sources.json (tools/fetch.cjs writes it)."""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src_dir = sys.argv[1]
only = set(sys.argv[sys.argv.index('--only') + 1].split(',')) if '--only' in sys.argv else None
force = '--force' in sys.argv
sources = {s['key']: s for s in json.load(open(os.path.join(HERE, 'catalogue/sources.json')))['sources']}
selects = json.load(open(os.path.join(HERE, 'catalogue/selects.json')))
out_dir = os.path.join(HERE, 'assets/selects')
os.makedirs(out_dir, exist_ok=True)


def probe(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                        'stream=width,height,avg_frame_rate,color_transfer,color_primaries:stream_side_data=rotation',
                        '-of', 'json', path], capture_output=True, text=True)
    s = json.loads(r.stdout)['streams'][0]
    n, d = s['avg_frame_rate'].split('/')
    rot = 0
    for sd in s.get('side_data_list', []) or []:
        rot = int(sd.get('rotation', 0) or 0)
    w, h = s['width'], s['height']
    if abs(rot) in (90, 270):
        w, h = h, w
    return w, h, (float(n) / float(d) if float(d) else 30), s.get('color_primaries'), s.get('color_transfer')


done = 0
for sel in selects:
    if only and sel['id'] not in only:
        continue
    dst = os.path.join(out_dir, sel['id'] + '.mp4')
    if os.path.exists(dst) and not force:
        continue
    src = os.path.join(src_dir, sel['src'] + '.mp4')
    w, h, fps, prim, trc = probe(src)
    vf = []
    if prim == 'bt2020' or trc == 'arib-std-b67':
        # Frame.io's 1080 copies of the iPhone HDR clips hold SDR-looking pixels with BT.2020/HLG tags:
        # convert the primaries to BT.709 and keep the tone curve (checked by eye against a tone-mapped version).
        vf.append('colorspace=all=bt709:iall=bt2020:itrc=bt709:fast=1')
    if w / h > 9 / 16 + 0.01:          # wider than 9:16 (the 3:4 clips): crop the centre
        vf.append('crop=trunc(ih*9/16/2)*2:ih')
    vf.append('scale=1080:1920:flags=lanczos')
    out_fps = 60 if fps >= 50 else 30
    vf.append(f'fps={out_fps}')
    vf.append('setsar=1')
    cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f"{sel['in']:.3f}", '-to', f"{sel['out']:.3f}", '-i', src,
           '-vf', ','.join(vf), '-an', '-c:v', 'libx264', '-preset', 'fast', '-crf', '18', '-pix_fmt', 'yuv420p',
           '-g', str(out_fps), '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
           '-movflags', '+faststart', dst]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print('FAILED', sel['id'], r.stderr[-300:])
        continue
    done += 1
    print(f"{sel['id']:24} {sel['out'] - sel['in']:5.1f}s {out_fps}fps from {w}x{h} {os.path.getsize(dst) / 1e6:5.1f} MB")
print('cut', done)
