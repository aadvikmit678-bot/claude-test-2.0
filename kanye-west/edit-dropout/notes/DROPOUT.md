# Part 2: "The College Dropout and becomes a star overnight ... he came back bigger"
1920x1080, 30 fps, 244 frames (8.13 s), voiceover from 21.98 s. Copies Dgp4RAaocEg 0-5.64 s. Final: `renders/dropout-v1.mp4`.
On the board it is v2: the same picture without the two whooshes at 1.0 and 1.7 s ("remove whossh from here"). The user dislikes whooshes.

0-17 grid flash over the bleachers; 18-35 polaroid; 36-51 "and becomes"; 52-91 "a star | plaque | overnight"; 92-130 single words on black;
131-132 signal glitch; 133-176 wall of the people who said no; 177-199 polaroid "to Kanye West"; 200-243 wall "he came back bigger".

Rebuild: `prep_dropout.py FOOTAGE OUT`, `build_dropout.py CLIPS FONT OUT 0 244` (`ONLY=1,2` for single frames), `sound_dropout.py EARSHOT_DIR`,
then `python3 mk.py edit-dropout dropout 244 21.98 0.62 "title"` from `kanye-west/`.
