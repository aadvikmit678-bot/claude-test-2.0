# Part 3: "So he walked to Adidas and Yeezy went nuclear"
1920x1080, 30 fps, 93 frames (3.10 s), voiceover from 31.70 s. Copies DeubjvURpH8 0-2.2 s. Final: `renders/yeezy-v3.mp4`.
On the board it is v4: the same picture without any whoosh ("remove whoosh sfx").
v3 is v2 with one more frame, so that it meets the next part (34.80 s) without a black frame between them.

The voiceover fits the reel's clock 1:1, so seconds 0-1.52 play the reel's frames 0-37 as they are: three portraits, then the burst on "Adidas".
1.52-1.88 the blue brand page (coloured pieces, then the mark) on "Yeezy"; 1.88 "went"; 2.16 the same burst with Yeezys on "nuclear".
Every table in `build_yeezy.py` is a measurement of the reel (dots, picture, type size, object scale).
The wordmark is cut from the adidas x YEEZY sign in the footage; the two letters his shoulder hides are the sign's own other Y and E.

Rebuild: `prep_yeezy.py`, `prep_mark.py PREP ADIDAS_SVG`, `build_yeezy.py PREP assets/fonts OUT 0 93`, `sound_yeezy.py EARSHOT_DIR`,
then `python3 mk.py edit-yeezy yeezy 93 31.70 0.62 "title"` from `kanye-west/`.
