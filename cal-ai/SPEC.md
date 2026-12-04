# Seth Sternberg / Honor: spec (v3, the team's notes)

**GOAL:** the viewer ends on "the largest in-home care network in the world" understanding why a founder who
already won (Meebo, sold to Google) chose the hardest possible second company, nearly lost it twice, and stayed. It
plays as a fast documentary reel, not as a slideshow with subtitles.

**THE v3 BRIEF:** the team's 51 Frame.io comments on v2 (https://f.io/omey7089), with the user's four answers:
censor with an asterisk (k\*ll, k\*lling); the narrator at 115%; AI images made with Higgsfield; and "let the green
color be" (read as: keep the chart line in Meebo blue). In short, the comments asked for:
- no photo cards or "polaroids" (#14 #22 #38 #49), video where there was a still (#34 #35 #36 #6 #37), no repeated
  shot (#15);
- white text with a subtle glow, never black (#20 #45), bigger and bolder (#2 #5), tighter line spacing (#17 #44),
  aligned stacks (#26 #27 #51), fewer quote-style cards (#18 #19), better type on key moments (#1 #16 #3 #8 #9 #10);
- the hook: a box motion-tracked to Marc Andreessen's head, one name tag, a fast-then-slow zoom (#11 #12 #13);
- the chart in the film's style (#50), the rules as an AI-generated document whose text is revealed, no monospace
  (#21 #24), the faces as a fisheye grid (#23), a globe on a plain ground with bigger pins, a label clear of the
  line and an eased brush-drawn line (#29–#33), a white flicker or vignette on the mom (#28), normal → glitch →
  black and white (#38), a texture instead of pure black (#41 #8), Honor as video with the logo centred (#46);
- the team's own SFX library (#39), a faster pace with the voiceover at 115% (#48), the ending removed (#47).
#25 (the mom shot) and #40 (the gran shot) said keep.

**OUTPUT:** HyperFrames, 1920x1080 (16:9), 30 fps, 68.57 s (2057 frames), ending 0.67 s after "in the world".

## Pace
Cuts counted the same way on every file: ffmpeg `scdet` (threshold 10) on a 320 px copy (hard cuts and flash frames
alike). The v3 row is measured on its render (see `REVIEW.md`).

| Film | Length | Cuts | Mean shot | Median shot |
| --- | --- | --- | --- | --- |
| Reference 1, Not Another CEO (`DgKsS7oRsCD`, 9:16) | 59.1 s | 51 | 1.14 s | 0.88 s |
| Reference 2, the user's Dimon reel (`Dfr4A2KvsIj`, 16:9) | 83.6 s | 145 | 0.57 s | 0.37 s |
| v2 | 76.6 s | 93 | 0.81 s | 0.67 s |

## Audio clock (narrated: the voice is the clock)
`tools/clock.py` is the source of truth; run it to print every word in film time.
- The narrator plays at 115% (`vo_fast.wav`, made with rubberband, pitch kept). His pauses longer than 0.12 s are
  cut down to 0.08 s, each cut inside the silence; his pieces butt together with 0.02–0.04 s gaps.
- Seth's lines stay at normal speed, cut to the words of the script at his own pauses.

| Film time | Source | What is said |
| --- | --- | --- |
| 0.00–8.70 | VO (115%) 0.00–9.11, 5 pieces | "Marc Andreessen backed his first company … We're not even raising money yet." |
| 8.74–10.38 | `seth_1` 4.16–5.80 | "No, no, no, we are doing your Series A." |
| 10.42–17.42 | VO 9.32–16.66, 4 pieces | "This is Seth Sternberg … walked out 18 months later." |
| 17.46–19.94 | `seth_2` 0.04–2.52 | "By the time I was at kind of 18 months at Google" |
| 19.96–22.26 | `seth_3` 4.26–6.56 | "I'm just like jealous." |
| 22.28–24.20 | `seth_2` 3.18–5.10 | "I just have to get back on the playing field." |
| 24.24–45.55 | VO 16.74–38.90, 10 pieces | "So when he picked company number two … they nearly quit." |
| 45.59–47.35 | `seth_4` 0.00–1.76 | "We actually thought we might have to shut the company down." |
| 47.39–53.39 | VO 38.99–45.17, 3 pieces | "They stayed. Then COVID hit … most likely to die from it." |
| 53.43–55.75 | `seth_5` 0.40–2.72 | "Oh my God, are we potentially k\*lling people?" |
| 55.77–59.23 | `seth_5` 4.46–7.92 | "You could k\*ll someone … you will k\*ll them if you don't." |
| 59.27–67.90 | VO 45.26–54.09, 4 pieces | "85% of their customers … the largest in-home care network in the world." |
| 67.90–68.57 | no voice | the end card holds; the music fades out over the last 0.6 s. |

## Music and sound
- **Music:** "Power Pulse" by Christoffer Moe Ditlevsen (the user's Epidemic Sound account), 130 BPM. It enters at
  track 14.40 s so its climax (track 78.9 s) lands on "Today" (64.50 s). Volume 0.2, 0.6 s fade out.
- **97 sound effects from the team's library** (the Drive "SFX" folder; #39): whooshes and swings on most cuts,
  cinematic hits on the key words ("Seth", "Series A", "COVID hit", "die", "Today", "Honor"), a clock under the
  rolling "18" and the year count, digital ticks under the 100M and 85% counters, paper and pencil under the rules
  page, pops on the map pins, shutters on the caregiver burst, a flash on the mom's flicker, a glitch hit and a low
  hit on "broken", a riser into "Today". Each is placed so its transient lands one frame after its cut or word
  (`SFX_PEAK` in `tools/build.py`); the pencil plays from 0.68 s, where its file's sound starts. None on the cuts out
  of Seth's lines and none on the Meebo screens (the user's v2 notes).

## Set pieces
- **The hook** (#11 #12 #13): Marc Andreessen's head tracked frame by frame (`tools/track_marc.py`, OpenCV template
  matching, smoothed), a thin warm-white box locked to it, one name tag "Marc Andreessen" under it, the camera pushing
  1.04 → 1.22 with expo.out (fast, then settling).
- **The users chart** (#50): on the dark rag-paper ground, a 5 px Meebo-blue line with a soft glow, a small white
  head dot (no yellow), a white counter 0 → 100,000,000 with "users" in serif, axis labels at 50% white, no tracked
  "MEEBO USERS" label. 2005–2012 are Meebo's launch and its sale; the curve between is illustrative, not data.
- **"18 months later"** (#1 #16): one lockup, the 18 rolling up from 1 in Instrument Serif 400 with "months / later"
  set tight beside it.
- **The rules page** (#21 #24): a handwritten page made with Higgsfield (GPT Image 2.6), and the same page with its
  ink lifted out (`tools/make_plates.py`). Each line is uncovered left to right behind a soft edge while it is said;
  the camera visits the page five times and the page keeps what was written while it was off screen.
- **Millions of people** (#23): 60 portraits (Higgsfield) in a 10 x 6 grid through a barrel lens, from one face out
  to all of them (`assets/clips/faces.mp4`).
- **The mom** (#28): the punch-in on her has a heavy vignette, and her cut-out silhouette (`tools/make_mom_mask.py`)
  flickers white for 5 frames.
- **The globe** (#29–#33): on the dark ground, an orthographic globe (`tools/make_globe.mjs`: Natural Earth land,
  US states) that the camera enters from the whole sphere, 64 x 88 px pins, "Seth / San Francisco" and "Mom /
  Connecticut" outside the line, "2,600 miles" above its peak, and the line itself a charcoal brush stroke drawn with
  p5.brush (`tools/make_arc.cjs`), uncovered along its length with cubic-bezier(0.22, 1, 0.36, 1). "Bay Area" is the
  same globe 3.4x closer on San Francisco.
- **"So broken, they nearly quit"** (#38): one take in colour, a 4-frame digital glitch on "broken", then black and white.
- **The user's edit presets** where their moments match: `name-mosaic` ("This is Seth Sternberg"),
  `founder-squares` (out of Seth's lines, 4 times), `counter-roll` ("85%"), `crisis-date-grid` ("Then COVID hit").
- **Seth's 2015 slide** as a negative (white type on near-black) for "sending a person into the homes", its
  "Old world" line underlined in Honor yellow on "sending" with cubic-bezier(0.22, 1, 0.36, 1).
- **"most likely to die from it"** (#41 #8): one centred lockup on the dark plaster ground, "die" at 380 px.
- **Honor** (#46): the real Honor sign, as video, after its rack focus lands, the word moved to the centre of the frame.
- **The end card** (#9 #10): "is the / largest / in-home care network / in the / world" as one left-aligned lockup
  on the dark ground, the footage in a panel at the right (Seth on stage, a CarePro's hands, Seth smiling).

## LOOK
- **Ground:** the footage; two Higgsfield textures (dark plaster `ground_a`, dark rag paper `ground_b`) wherever
  there is no footage: the type beats, the chart, the globe, the end card. No flat black frame.
- **Ink:** every caption warm white #FBF8EC with a soft white glow. No black or dark text anywhere. **Accent:** Honor
  yellow #F5B81C (the underline on the slide); Meebo blue #19A7DA for the users line.
- **No shadows behind text** (the user's note): no plates, no dark text-shadow. Where a shot is bright under white
  type, the shot itself is graded down (`dim`, `dark`), and the caption moves to a calm part of the frame.
- **Type:** TeX Gyre Heros Bold 76 px for the running words; Instrument Serif 172 px for key words, Instrument Serif
  Italic 132 px for the narrator's quoted line and "actual"; hero words 230–400 px. Lines set tight (sans 1.02, serif
  0.9, hero 0.86 line height), stacks left- or right-aligned to x 200 / 1720 at the bottom (112 px up), centred only
  for lockups. Never serif and sans in one line; no commas or full stops in captions; no quote marks.
- **Grade:** contrast +0.16, highlights −0.16, saturation −0.2, warm +0.05, vignette 0.34, grain 0.07, scanlines 0.08,
  chromatic aberration 0.03 (from `jpm-dimon/compositions/s01.html`), with `dim`, `dark`, black-and-white, `mom`
  (heavy vignette) and `glitch` variants.

## MOTION
- Hard cuts landing 2 frames before the spoken word. One slow push per shot, or hard punch-ins (a one-frame set,
  then a slow drift). On Seth the punch-ins are centred on his face and carry it right, away from the captions.
- Eased moves where the team asked: the hook push and the globe entry (expo.out), the globe line and the slide
  underline (cubic-bezier(0.22, 1, 0.36, 1)), the chart line (power3.inOut).
- Sans words blur in (0.24 s, expo.out); serif words land with a 2-frame white flash, hero words with a bloom.
  Seth's "shut the company down" and "k\*ll them if you don't" show dim and light word by word (karaoke).
- Every word stays up at least 0.3 s after it lands; a line leaves in a 3-frame cascade, a lockup leaves whole.

## BANNED
- Black shadows, scrims or dark plates behind text; dark or black text.
- Photo cards ("polaroids"), paper cards, monospace type, quote marks, flat black frames.
- Pop, bounce or slide-up text; slides or tilts between shots.
- Burned-in subtitles, channel bugs and lower thirds from the sources.
- Text over a speaker's face. A source moment shown twice.

## QA frames
0.1, 0.6, 1.85, 3.0, 4.3, 6.8, 8.55, 9.6, 9.9, 10.9, 11.6, 12.7, 13.6, 14.3, 15.2, 16.6, 17.2, 18.5, 20.4, 21.6,
23.6, 24.5, 25.9, 26.9, 28.0, 29.0, 30.0, 32.6, 33.6, 34.06, 34.2, 35.26, 35.6, 36.4, 37.6, 39.8, 40.6, 42.0, 43.2,
44.3, 45.3, 46.2, 47.8, 48.4, 48.9, 50.6, 51.4, 53.3, 55.3, 57.6, 58.6, 59.8, 61.7, 62.6, 64.2, 64.7, 65.15, 66.3,
67.6, 68.4.
