"""Master the render's sound to the reference's loudness (-14 LUFS integrated, -1 dBTP), video copied as is.

    python3 -I tools/master.py renders/v4.mp4 renders/palmer_30s_v4.mp4
"""
import json, re, subprocess, sys

src, out = sys.argv[1], sys.argv[2]
r = subprocess.run(['ffmpeg', '-v', 'info', '-nostats', '-i', src, '-af',
                    'loudnorm=I=-14:TP=-1.0:LRA=7:print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
d = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', r.stderr, re.S).group(0))
af = (f"loudnorm=I=-14:TP=-1.0:LRA=7:measured_I={d['input_i']}:measured_TP={d['input_tp']}:"
      f"measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true,"
      f"aresample=48000")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-map', '0:v', '-map', '0:a', '-c:v', 'copy', '-af', af,
                '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out], check=True)
print('in', d['input_i'], 'LUFS ->', out)
