# "If you're a Kanye West fan": the user's concert shots
93 frames, 3.1 s, 1920x1080, 30 fps, between "anywhere near him" and "But while the whole world". On the timeline it is `clips/fan` at 67.933 s, on layer 1.

**Where it comes from** (23 Dec 2026): the user laid music under film v5 themselves and put this in at frame 2294: Kanye from behind (4 frames), the same frame in negative (1), Kanye walking beside the globe (64), the stadium (24), over "If you're a Kanye West fan, you're not a fan of me, you're a fan of yourself". They sent it as a WhatsApp copy, 1024x576. The shots are in none of the Drive films, reels or uploads (all looked through, frame by frame), so the copy is the source: `scripts/build_fan.py` takes them out and brings them to 1080p. If the user sends the original clip, swap it in.

- The cold open's sharpening network gives the edges, brightness only: on this grey footage it would tint the shadows blue. The colours are the copy's own, minus what the export did to them (greys come out about 3 levels up in blue and red, 1 in green; fitted on seven frames of the film whose master we have).
- In their version the last 3 frames of the shot before ("him", the red figure) flash up again behind the stadium. They are out, picture and sound; their music is silent there.
- **Sound:** the quote belongs to the user's music track and is in `film/music-v1.flac` (not in the repo, which is public; `film/music.py` makes it from their video). On the board the clip carries it. In the version without music these 3.1 s are silent.
