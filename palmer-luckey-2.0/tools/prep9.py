"""v15: the Anduril card for S15, from Anduril's own film.

The reviewer on v14 (Frame.io): "anduril animation looks simple and ai maybe it can be better". The mark now comes on
"Anduril" as Anduril's own end card: the last card of their film "Anduril Fight Unfair" (palmer-src/raw), the
wordmark centred, its tagline decoding above it, from its first frame (source frame 686, 28.612 s at 23.976 fps),
18 frames at 24 fps, untouched.

    python3 -I tools/prep9.py
"""
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
SRC = os.path.join(ROOT, '..', 'palmer-src', 'raw', 'Anduril Fight Unfair.mp4')
OUT = os.path.join(ROOT, 'assets', 'clips', 's15_card.mp4')
FIRST, N = 686, 18


def card():
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-vf',
                    f"select='between(n,{FIRST},{FIRST + N - 1})',setpts=N/24/TB,format=yuv420p", '-r', '24',
                    '-frames:v', str(N), '-an', '-c:v', 'libx264', '-crf', '12', '-preset', 'slow',
                    '-movflags', '+faststart', OUT], check=True)
    print('wrote', OUT)


if __name__ == '__main__':
    card()
