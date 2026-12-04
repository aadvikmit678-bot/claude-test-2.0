# Seth Sternberg / Honor: spec (v4, the user's notes on v3.2)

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

**v3.2:** the team's 10 comments on the v3 render (https://f.io/HfN3InZr), all but one about sound, and the user's
two notes: "remove all the transition SFX used in the video", and the user's own track "Every Living Breathing
Moment" as the music. The comments asked to remove the pen's scribbling and the sounds on "Series A", "Seth",
"broken" and "die", to add a cash register ding on "Google", and to show an ambulance on "die".

**v4:** the user's notes on the v3.2 render. The narrator back at normal speed. At 7 s, no zoomed-in face. A camera
click as Seth is introduced, and a digital camera click on the frame that highlights his mother. No paper-unfold
sound, and no bubble pops: a jet taking off, very low, under the line to his mom, and the Bay Area shown as its
world-famous landmarks. In place of the 2015 slide, people in masks walking around the world during COVID. And the
music used so the film ends on its high point.

**v5:** the user's notes on v4.1: "add SFX to this video", "at 1:12 play the BGM normally" (no jump in the track),
"add a riser at the end". The sound effects stay literal (what is on screen or said) and quiet, with nothing the team
has turned down: no transition sounds, pens, papers, pops, clicks, or sounds on "Series A", "broken" or "die".

**OUTPUT:** HyperFrames, 1920x1080 (16:9), 30 fps, 76.8 s (2304 frames). The last word ends at 75.01 s; the music
comes up under two risers that peak on the last frame, and the film stops in the track's breath just before its next
downbeat.

## Pace
Cuts counted the same way on every file: ffmpeg `scdet` (threshold 10) on a 320 px copy (hard cuts and flash frames
alike). The v3.2, v4.1 and v5 rows are measured on their renders (see `REVIEW.md`).

| Film | Length | Cuts | Mean shot | Median shot |
| --- | --- | --- | --- | --- |
| Reference 1, Not Another CEO (`DgKsS7oRsCD`, 9:16) | 59.1 s | 51 | 1.14 s | 0.88 s |
| Reference 2, the user's Dimon reel (`Dfr4A2KvsIj`, 16:9) | 83.6 s | 145 | 0.57 s | 0.37 s |
| v2 | 76.6 s | 93 | 0.81 s | 0.67 s |
| v3.2 | 68.6 s | 95 | 0.71 s | 0.60 s |
| v4.1 | 76.9 s | 100 | 0.76 s | 0.63 s |
| v5 | 76.8 s | 100 | 0.76 s | 0.63 s |

## Audio clock (narrated: the voice is the clock)
`tools/clock.py` is the source of truth; run it to print every word in film time.
- The narrator plays at normal speed (`vo.wav`; v3 played `vo_fast.wav` at 115%). His pauses longer than 0.12 s
  are cut down to 0.08 s, each cut inside the silence; his pieces butt together with 0.02–0.04 s gaps.
- Seth's lines stay at normal speed, cut to the words of the script at his own pauses.

| Film time | Source | What is said |
| --- | --- | --- |
| 0.00–9.96 | VO 0.00–10.48, 5 pieces | "Marc Andreessen backed his first company … We're not even raising money yet." |
| 10.00–11.64 | `seth_1` 4.16–5.80 | "No, no, no, we are doing your Series A." |
| 11.68–19.66 | VO 10.72–19.16, 5 pieces | "This is Seth Sternberg … walked out 18 months later." |
| 19.70–22.18 | `seth_2` 0.04–2.52 | "By the time I was at kind of 18 months at Google" |
| 22.20–24.50 | `seth_3` 4.26–6.56 | "I'm just like jealous." |
| 24.52–26.44 | `seth_2` 3.18–5.10 | "I just have to get back on the playing field." |
| 26.48–50.77 | VO 19.25–44.73, 12 pieces | "So when he picked company number two … they nearly quit." |
| 50.81–52.57 | `seth_4` 0.00–1.76 | "We actually thought we might have to shut the company down." |
| 52.61–59.48 | VO 44.84–51.95, 3 pieces | "They stayed. Then COVID hit … most likely to die from it." |
| 59.52–61.84 | `seth_5` 0.40–2.72 | "Oh my God, are we potentially k\*lling people?" |
| 61.86–65.32 | `seth_5` 4.46–7.92 | "You could k\*ll someone … you will k\*ll them if you don't." |
| 65.36–75.10 | VO 52.05–62.20, 6 pieces | "85% of their customers … the largest in-home care network in the world." |
| 75.10–76.80 | no voice | the music comes up 10 dB under two risers that peak on the last frame; the film stops 30 ms before the track's next downbeat. |

## Music and sound
- **Music:** "Every Living Breathing Moment" (the user's upload; it replaced v3's "Power Pulse"). The track drops out
  and comes back in four times (track 60.98, 69.08, 76.54, 83.42 s). It enters at track 12.2 s so the last and
  biggest re-entry lands on "Today" (71.22 s); the others land on "so broken", "the homes" and in Seth's "you will
  k\*ll them if you don't".
- **Straight through** (v5, the user's note): one `<audio>` clip plays the track uncut from 12.2 s to 89.0 s. v4's
  jump at 1:12 (track 84.91 → 97.42, to land the track's final hit after the last word) is gone.
- **The ending** (v5): the film stops at 76.80 s (track 89.00), inside the track's 0.1 s breath before its next
  downbeat (track 89.03), so it ends on the build, not on a cut-off note. Two of the team's risers (cinematic_riser
  and riser_layered, trimmed to their peaks) start at 74.33 and 74.70 s so both peak on the last frame; they are
  heard from about 75.15 s, just after "world." (75.01). The lane lifts the music 10 dB as the voice ends (0.09 →
  0.30 over 75.05–75.45 s). The mix rises from −26 LUFS (momentary) in the breath after "world" to −14 at 76.4 s,
  about the voice's own level. A 20 ms fade on the music and a 5 ms fade at each riser's end: no click at the stop.
- **Music level:** gain 0.11, about −29 LUFS in the mix. The track opens sparse, so a lane (`MUSIC_LANE` in
  `tools/build.py`) holds it at 0.30 to 21.5 s, steps it down through the build ("jealous" to "rules") and eases it
  to 0.085 under "most likely to die" and "Oh my God", where the voice is 2 dB quieter. It sits 8–18 dB under the
  voice (3 s short-term), 9–15 dB for most of the film. 0.2 s fade in.
- **25 sound effects**, all on words and on-screen actions:
  - an impact on the opening frame;
  - low hits on "second" and "jealous";
  - cinematic hits on "Millions" and "Today";
  - impacts on "COVID hit", "k\*lling" and "Honor";
  - a cash register on "Google" (Epidemic Sound: the drawer, then the bell on the word);
  - a clock under the rolling "18" and the year count;
  - digital ticks under the 100M and 85% counters;
  - a camera shutter (the team's) on the white flash as "Seth" is named (v4);
  - a digital camera click on his mom's first, brightest white flicker (v4, Epidemic Sound);
  - a jet taking off, very low (0.25), under the line from San Francisco to Connecticut (v4, Epidemic Sound);
  - v5 (Epidemic Sound, cut by `tools/prep_sfx.py`): a cup set on its saucer on "breakfast" (3.13 s); a desk phone
    ringing over the office shot (43.08–44.60 s, high-passed so the office's walla does not muddy the voice); one
    foghorn blast under the Golden Gate Bridge (from 44.55 s, tuned 25 cents down to the music's F); a front door,
    its latch on the house cut and its swing into the hug (46.68 s); a busy city street under the three masked crowds
    (54.66–56.34 s); a distant siren that fades in to the ambulance and away under "Oh my God" (58.29–60.09 s, a
    pre-lap, not a hit on "die"); a bed creak on the feet shot and a footstep on "out of bed" (69.44 s);
  - the two risers at the end (v5, the team's).

  v5's levels (K-weighted, against the voice's 3 s short-term): the cup, the door and the phone ring 10–12 dB under
  the voice at their loudest; the bed, the foghorn, the siren and the street 15–18 dB under. Each pokes out of the
  mix in its own band (the cup at 4 kHz, the ring at 3 kHz, the siren at 800 Hz, the door and the bed below 250 Hz).
  Typing on the phone was tried and dropped: it is masked by the voice unless it is about 10 dB under it, and it is
  a click sound like the Meebo clicks the team turned down.

  Each is placed so its transient lands one frame after its word (`SFX_PEAK` in `tools/build.py`).
- **No transition sounds** (the user's v3.2 note): no whooshes, swings, flashes, riser, glitch or sub drops.
  No pen on the rules page, and no sound on "Series A", "broken" or "die" (the team's notes on v3). v4 removed the
  paper on the rules page and the pops on the map pins; the shutter on "Seth" is the camera click the user asked for.
  v5's risers are the one exception, at the end only, because the user asked for them.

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
  the camera visits the page five times and the page keeps what was written while it was off screen. The first rule
  holds through "better", so it is read, not flashed.
- **Millions of people** (#23): 60 portraits (Higgsfield) in a 10 x 6 grid through a barrel lens, from one face out
  to all of them (`assets/clips/faces.mp4`).
- **The mom** (#28): the punch-in on her has a heavy vignette, and her cut-out silhouette (`tools/make_mom_mask.py`)
  flickers white for 5 frames.
- **The globe** (#29–#33): on the dark ground, an orthographic globe (`tools/make_globe.mjs`: Natural Earth land,
  US states) that the camera enters from the whole sphere, 64 x 88 px pins, "Seth / San Francisco" and "Mom /
  Connecticut" outside the line, "2,600 miles" above its peak, and the line itself a charcoal brush stroke drawn with
  p5.brush (`tools/make_arc.cjs`), uncovered along its length with cubic-bezier(0.22, 1, 0.36, 1), a jet taking off
  under it.
- **The Bay Area** (v4): three world-famous landmarks in 0.96 s under "in the Bay Area": the Golden Gate Bridge
  (0.36 s, from 2 frames before "in"), Alcatraz (0.30 s) and the Transamerica Pyramid (0.30 s, on "Area"); Pexels
  stock, each pushing 1.04 → 1.08, graded `dim`. "Bay Area" blooms in on "Bay" at 200 px Instrument Serif, centred
  low over them.
- **"So broken, they nearly quit"** (#38): one take in colour, a 4-frame digital glitch on "broken", then black and white.
- **The user's edit presets** where their moments match: `name-mosaic` ("This is Seth Sternberg"),
  `founder-squares` (out of Seth's lines, 4 times), `counter-roll` ("85%"), `crisis-date-grid` ("Then COVID hit").
- **COVID** (v4, in place of Seth's 2015 slide): "the whole business was sending a person into the homes" over
  people in masks walking through London (Oxford Street at night), Hong Kong (a crossing) and Nara (a crowded
  street), 0.64, 0.64 and 0.40 s, in black and white like the rest of the COVID section.
- **"most likely to die from it"** (#41 #8, and the team's note on v3): one centred lockup, "die" at 380 px. "most
  likely to" sits on the dark rag-paper ground. On "die" it cuts to an ambulance at night (Higgsfield, GPT Image 2.6),
  pushing 1.03 → 1.08. The van sits in the right third with its red lights on the wet street, so the type sits on the
  dark street and house.
- **Honor** (#46): the real Honor sign, as video, after its rack focus lands, the word moved to the centre of the frame.
- **The end card** (#9 #10): "is the / largest / in-home care network / in the / world" as one left-aligned lockup
  on the dark ground, the footage in a panel at the right (Seth on stage, a CarePro's hands, Seth smiling).

## LOOK
- **Ground:** the footage; two Higgsfield textures (dark plaster `ground_a`, dark rag paper `ground_b`) wherever
  there is no footage: the type beats, the chart, the globe, the end card. No flat black frame.
- **Ink:** every caption warm white #FBF8EC with a soft white glow. No black or dark text anywhere. **Accent:** Honor
  yellow #F5B81C (v3's underline on the slide; unused since v4); Meebo blue #19A7DA for the users line.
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
- Eased moves where the team asked: the hook push and the globe entry (expo.out), the globe line
  (cubic-bezier(0.22, 1, 0.36, 1)), the chart line (power3.inOut).
- Sans words blur in (0.24 s, expo.out); serif words land with a 2-frame white flash, hero words with a bloom.
  Seth's "shut the company down" and "k\*ll them if you don't" show dim and light word by word (karaoke).
- A word stays up 0.3 s after it lands unless the next line starts sooner: a line leaves 2 frames before the next
  spoken word, so the last word of a fast phrase can be up for only a few frames (v3 at 115%: 3–6 frames for
  "someone" and "bed"; v4 at normal speed gives them more).
  A line leaves in a 3-frame cascade, a lockup leaves whole, and a karaoke line shows only once the line before it
  has gone.

## BANNED
- Black shadows, scrims or dark plates behind text; dark or black text.
- Photo cards ("polaroids"), paper cards, monospace type, quote marks, flat black frames.
- Pop, bounce or slide-up text; slides or tilts between shots.
- Burned-in subtitles, channel bugs and lower thirds from the sources.
- Text over a speaker's face. A source moment shown twice.

## QA frames
v4, the moments it changed: 7.95, 8.5, 12.03, 12.06, 12.4, 33.0, 37.62, 38.0, 39.3, 40.0, 44.7, 45.1, 45.4, 47.1,
47.8, 54.8, 55.5, 56.1, 74.5, 75.5, 76.5. The whole render was then looked at 2 frames a second (`REVIEW.md`).
v3.2's list (its timing, at 115%) is in git at `c375c08`.
