# Palmer Luckey: the first 30 seconds, in the GTA 6 leak reel's style

The reference is the Metro Media House–style reel "GTA 6 sold 53 million copies in its very first week",
analysed frame by frame in `reel-analysis/gta6-leak-mmh-style/ANALYSIS.md`. GTA frame numbers below (`gf`) point at
the device being copied. Our frames (`f`) are 0-based at 24 fps.

- **Format:** 1920×1080, 24 fps. 777 frames = 32.375 s: voiceover lines L01–L10, ending after "Oculus Rift."
  (31.85 s), before "At 21" (32.45 s).
- **Voiceover:** the delivered file at its natural speed, brought from −26.6 to −17 LUFS (`assets/audio/vo.wav`).
  Word times come from forced alignment (`tools/align.py` → `tools/words.json`, about 20 ms), not Whisper, which
  drifts 0.1–0.4 s here.
- **Music:** only the Succession main title theme (extended intro), from its first boom (track 1.42 s) at f0,
  ducked 9 dB under the voice by its envelope (60 ms down, 350 ms back up): −31 LUFS overall, about 16 dB under the
  speech, rising in the pauses; faded over the last 0.3 s (`tools/audio.py`).
- **Sound effects:** sparse, as in the reference (about one every 3 s):
  - a click when a card or frame lands;
  - a whoosh on fast moves;
  - a glitch tick on glitches;
  - one boom on the name;
  - a camera flash on the one photo moment;
  - no "glow ting", at most 3 risers.
  They sit on their own track, so they can be muted.
- **Pictures:** video first; photos only where no video exists (the cracked-iPhone photo, the old VR helmet drawing).
- **Render** in SDR (`hyperframes render --sdr`). HDR sources (the Iron Man 4K clip is HDR10) are tone-mapped to
  BT.709 in `tools/prep.py`; otherwise the renderer promotes the whole film to HDR and drops every blend mode.
- **Master:** `tools/master.py` brings the mix to −14 LUFS, −1 dBTP, as the reference (−14.1 LUFS, −0.5 dBTP).
- **Footage looks** are baked in `tools/prep.py`: crops that remove channel bugs and burned text, B&W plates,
  pixel mosaic, dither, the cool green money grade and the vignette. No grain anywhere (the reference has σ = 0).

## The look (from the reference, as numbers)

Measured on the reference at full resolution (`reel-analysis/gta6-leak-mmh-style/`), not estimated.

| | |
|---|---|
| Grounds | black `#08090B`, paper `#F0EFEB` |
| Type colour | `#F7F8F3` (measured 247, 248, 243) |
| Typeface | Helvetica Neue Medium for everything: captions, hero words, numbers, labels (the reference's "first", "4.7 billion", "the Multibillion" and "known" all fit Medium at −0.068 em, not Bold) |
| Spread captions | 78 px, −0.06 em, baseline y 568. The line is laid out once, centred across x 240–1680 with gaps of 110–340 px between words; each word cuts in at its place, full strength, 2 frames before it is said. No commas or full stops |
| Bottom-edge line (cards) | the same type on baseline y 1012 |
| Hero words | −0.068 em: "Pentagon" 290 px, "beach" 360 px, "61 billion" 450 px, "Palmer Luckey" 437 px condensed to 71 % (the reference's "November 19th"), "his weapons company" 200 px bottom-left |
| Label box | black box, 90 px text, padding 12 px top, 30 px sides |
| Lockup | 78 px small words, 160 px big word, centred on y 540; pulls back to 0.871 over 9 frames while the small words close from 149 to 39 px (the reference's f70–79) |
| Small money lines | 148 px, −0.08 em ("is worth", "dollars", like "That's") |
| Selection box | 2 px white outline, 16 px square white handles |
| Cut-out outline | 14 px, yellow, staircase edges (the matte is pixelated in 6 px steps before it is dilated) |
| Flashes | single frames: white, black, negative (difference blend), desaturated, overexposed, bleached first frame |

## How things arrive and move (the user's rule, and the reference's)

- **No zoom, push, pull or pan of our own.** Footage holds its frame. What moves is the footage itself, the cuts and
  the reference's own devices.
- **Caption words cut in** on one frame at full strength. No fade, no slide, no blur-in (measured: every spread word
  in the reference goes from nothing to full brightness in one frame).
- **Hero words resolve from pixels** in three frames: big blocks (22 px), small blocks (8 px), sharp (the reference's
  "first" f99–101 and "week" f107–110).
- **Stretch on entry** where the reference does it: held tall, then snapped down in steps, no overshoot ("billion"
  2× for 5 frames; "sucks" 3× for 3 frames; "17" rising 1.34× and relaxing over 6 frames).
- **Motion blur only on fast moves**, along the move and sized to the speed (the reference's f942 smears at
  152 px a frame, its slow moves are crisp). Here only the clones knocked away on "sucks" move that fast.
- **The box grows the photo** on ones over 9 frames; the people grow with it (629 → 809 px in the reference) and keep
  that size through the tilted card and the strip.

## Shot list

| Scene | Frames | Voiceover | Device (`gf`) | Footage |
|---|---|---|---|---|
| S1 hook | 0–74 | "This is the most dangerous man in Silicon Valley" | Pixel-mosaic portrait resolving on twos, inverted threshold frame f2, pixel words dropping in, glitch blocks (gf1–18). White silhouette of the hero alternating with the word stack (gf19–22). DANGEROUS lands stretched **behind Palmer** (cut-out). Glitch slice, "man" label box, square greyscale card, greyscale frame, overexposed white, then the word alone flying into depth (gf31–39). "in Silicon Valley" set like a found headline over the second shot with the highlight sweeping across it, then the black lockup pulling back 14 % (gf70–77) and a W/B/W/B strobe (gf78–81). | Jake Paul vlog 3:59.2 (Palmer, Roadrunner behind); 2:22.0 (arms crossed, looking up) |
| S2 walk | 75–157 | "and he walks into the Pentagon dressed like he's headed to the beach" | Spread words on black, selection box on "walks", the walk growing out of the box: B&W plate + colour cut-out with yellow stepped outline. The box flies up into a tilted card on "Pentagon", the plate becoming the Pentagon, then drops into a strip; Palmer walks out of the strip over PENTAGON. "beach" lands top-right as the strip opens on palm trees (gf82–119). | The Circuit 12:30.5 (hallway walk, shorts and flip-flops); 8:08 (the Pentagon); 5:01 / 5:03.6 (palms, his Autopia car) |
| S3 outfit | 158–227 | "Flip-flops, shorts, Hawaiian shirt" | The reference's cover wall: three rounded cards land in place, each as a blank white card for one frame first, then its clip (nothing slides); the spoken words run along the bottom edge, one under each card (gf226–247, gf1176). | 60 Minutes floor sign "no open toe shoes"; The Circuit 1:27 (shorts and flip-flops); 60 Minutes AU (the Hawaiian shirt) |
| S4 fired | 228–286 | "Facebook fired him at 24" | The Facebook wordmark held over Zuckerberg (The Social Network) like the reference's logo over its key art, alone on black, flying into depth (gf23–38); then the headline flip-book: a page every 2 frames with "fired" on one spot, the "Facebook" label box and caret, the highlight sweeping across "fired" (gf40–69). Then black, "fired him at **24**" pulling back 14 % (gf70–79), and the strobe carrying "Now" (gf78–81). | The Social Network 1:30; The Circuit 5:51 (CNET headline), WSJ 1:43.5 / 1:45; your 12 headline screenshots once they're taken |
| S5 worth | 287–383 | "Now his weapons company is worth 61 billion dollars" | White silhouette of the next shot, the shot inside it, pixel dissolve (gf181–189); "his weapons company" heavy white, bottom-left, word by word (gf190–199). Then the money macro flip-book (a shot every 3–5 frames, cool green, soft, vignetted): "$61" typed, BILLION pixel → 2× tall for 5 frames → two steps down (gf121–179), "dollars", and the type bending away like a sheet (gf174–180). | Anduril hangar doors 5.8 s; "Create Opportunities" $1-bill macros; the counting machine |
| S6 kid | 384–457 | "So how does a kid who fixed broken iPhones for pocket money" | Young Palmer's Kickstarter face with the face-tracking reticle and blinking translucent cyan box on "kid" (gf463–479); the soldering bench on "fixed"; on "iPhones" the selection box snaps onto the word and a card grows out of it on black, a repair photo every 3 frames, a camera flash on the first (gf86–99); on "for pocket money" the ground cuts to paper with black type, and 1-bit pixel bills land as grey blocks first, on twos (gf784–811); a white stamp of the Fury (gf461). | WSJ 1:31.6–1:33.4; your iPhone-repair photos |
| S7 jets | 458–550 | "end up building fighter jets for the most powerful military on earth" | One-frame threshold silhouette of the Fury (gf411); FIGHTER, then JETS, in wide type across the top and a dithered negative flip (gf736–757); a cut every 5–7 frames for the military; a globe icon with halftone rings and white inversions on "earth" (gf592–610). | Jake Paul vlog 0:24.8 / 0:25.2 (Fury taxi, flight); Secret Tech Lab 2:56.3 (take-off); Fight Unfair 17.5–20.0; The Circuit 15:38 (F-16s) |
| S8 name | 551–600 | "His name is Palmer Luckey" | Colour cut-out, yellow stepped outline, B&W plate, one frame of white plate, PALMER then LUCKEY huge **behind** him, then the exit triplet: negative, greyscale, overexposed white with black type (gf412–440). One boom. | Jake Paul vlog 0:54.0 (both arms up) |
| S9 seventeen | 601–689 | "At 17, he decides every VR headset on the market sucks" | "17" pixel → condensed, rising 1.34× tall and relaxing over 6 frames (gf504–518). The Army VR simulator in 1-bit dither on twos. A row of 8 headset clones going from 1-bit white to colour (gf325–343). On "sucks" they fall with physics (precomputed), while SUCKS lands 3× tall, squashes to normal and erodes into blocks (gf248–263). | The Circuit 7:22 (soldier in a VR headset); 7:21 (old VR helmet drawing) |
| S10 Oculus | 690–776 | "so he builds his own in his parents' garage, Oculus Rift" | The forge and sparks for "builds his own", young Palmer with his prototype for "garage", then black: a dot builds the Oculus mark and its letters one a frame (gf865–872), "Rift", and the cut on a flash: one white frame, one overexposed frame, black (your call: no light rays). | Iron Man cave 6.6 / 12.0 (tone-mapped from its HDR source); The Circuit 5:14.6 (young Palmer with the Rift prototype); the Oculus SVG |

## Banned

- Bounce, elastic or overshoot.
- Crossfades between worlds.
- Any zoom, push, pull or pan we add ourselves, slow or fast.
- Fades or blur-ins on words.
- Idle wobble or float.
- Grain.
- Any channel bug or burned caption on screen.
- Commas and full stops in captions.
- A picture changing more than 200 ms away from a spoken word (except the 1-frame punctuation).

## v6: the user's notes on v5 (chat and the Frame.io review), as built

Renders at 60 fps (root `data-fps` 60), laid out on the reference's 24 fps grid. Cuts, cut-ins and held steps stay
on that grid; every move gets a value on each 60 fps frame, through the reference's own per-frame positions
(`Scene.path`, monotone cubic), smeared along its speed where it is fast. Sources shot at 30 / 25 fps keep their rate.

| Where | Note | Built |
| --- | --- | --- |
| S1 f0-11 | the glitch on Palmer ends earlier | mosaic f1-6 (with the reference's 16 px dot clusters), clean from f7 |
| S1 f12-16 | the GTA glitch rectangles and flashes | the reference's three panels at its sizes: grey with a white dot cluster (f12), near-white (f15), white (f16) |
| S1 f20-24 | no zoom-out of "this is the most", and it does not come back | the stack holds, gone at f21; f21/f23 white DANGEROUS flashes over the shot |
| S1 f41-45 | DANGEROUS exits on a normal cut; no black | plain cut at f42 to the arms-crossed shot |
| S1 f42-70 | "man in Silicon Valley" zooms out while it is said, on the video | from "Silicon" (2.04 s) the line pulls back to 87 % over 14 frames; strobe f71-74 on plain paper/black |
| S2 | a normal video of him walking, with the text | the Circuit walk (749.3 s) at normal speed, both spread lines; no box, cut-out or strip |
| S3 | the reference's "Pc Build" cards (f936-1182) | card 1 rises from the bottom edge; card 2 slides in from the right as card 1 narrows and goes grey; card 3 pushes in, three columns; progress per frame copied from the reference. Flip-flops: Shawn Ryan wide (192.6 s); shorts: the 60 Minutes studio portrait (83.8 s); Hawaiian shirt: unchanged |
| S4 | one "Facebook", no wordmark, nothing flying | the label lands like "sold" (slice, box) over Zuckerberg and stays; the flip-book of the two real headlines, full frame, "fired" centred, the highlight from a thin bar at the F; "him at 24" box slides in; lockup "Facebook fired him at 24" pulls back as one |
| S5 | the user's montage in full, only its money b-roll cut | montage f0-82 ("Now, his weapons company is worth $61 billion"), then our money flip-book with only "dollars": pixel blocks, 2x tall, 1.45x, rest, the panoramic widen, black |
| S6 f12 | no blue reticle, something from the reference | the reference's "Leaker" (f445-448): tall white card, stretched word, card, word at rest (italic serif) |
| S6 f40-72 | the iPhone box grows big slowly, pictures come from inside, more pictures, no white frame | box grows on twos (6 steps), first picture grows out of its centre, then a new picture every 2 frames (12 pictures) |
| S7 | the globe in the centre, between "on" and "earth" | globe and rings at (960, 540), the two words 440 px apart around it |
| S8 | "Palmer Luckey" lands like "November 19th" (f404-440) | "His name is" on the plain shot; white frame with his stepped black silhouette; name on a black plate behind the cut-out; white plate; grey halftone plate; "Luckey" appended; exit negative / desaturated / overexposed |
| S9 | the old "At 17" was bad; the clones part in the centre | "At" small and "17" a centred hero word resolving from pixel blocks; the clone row and its line centred |
| S10 | a video, not the still | the 2012 Kickstarter clip (WSJ 1:31.3, his workshop) under "in his parents' garage" |

### Final check (v8)

Every chat note and every Frame.io comment re-checked on the decoded 60 fps file, next to the reference frame by frame
(hook f0-24, "sold 53 Million copies" f31-81, the cards f936-1182, "4.7 billion dollars" f151-180, "November 19th"
f404-440, "Leaker" f443-448, "first" f97-101) and across the whole film every 6th frame. Fixed on the way:
- card 1's picture holds still while it narrows, as the reference's; it is pushed along by the incoming card only once
  that card reaches the flip-flops (cards 2 and 3 travel with their right edge, as the reference's card 2 does)
- the card rise starts on the reference's first sliver
- "dressed like he's headed to the beach" sits inside 240-1680 like every other line
- timing: no GSAP set before 0 (a negative position shifted the whole S3 timeline 2 frames late), and clips that run to
  a scene's end reach past it (at 60 fps the last quarter frame of a scene showed one black frame at every boundary
  on an even film frame)

## v9: corrections after v8 (the user)

| Note | Built |
| --- | --- |
| 60 fps felt too fast: back to the original frame rate | renders at 24 fps (the reference's); every move steps through the reference's own per-frame positions |
| no zoom-out on "man in Silicon Valley"; the difference rectangle back | the line holds still over the arms-crossed shot; the difference rectangle sweeps across "Silicon Valley" |
| the shorts card was half black; use a video | TED 4:47-4:50, full body on stage in shorts, fills the card |
| the Facebook wordmark first, then the other "Facebook" | wordmark over Zuckerberg f0-7, then the label lands (slice, box, grey card, white) and stays; never both |
| the lockup zoomed out and joined in; it was a match cut | a match cut to black: the three words exactly where they sat on the pages, held still |
| "dollars": written where the reference writes "4.7 billion", big, coming in the way that line does, no expand | "dollars" at 450 px, centred on that line's baseline (706); it lands like the reference's "billion" (f151-159): coarse pixel blocks, finer blocks, the smooth word 3.4x tall for three frames, 1.45x for three, at rest; then it holds still until black |
| the iPhone pictures only after the square was full | the pictures are inside the square while it grows, a new one every 2 frames |
| "Palmer Luckey" distorted, the halftone grain bad: back to the original | the original S8: B&W plate, cut-out and name on one clock, the original yellow outline; S7's white silhouette frame before it |

## v12: the next 30 seconds (film f777-1496, VO 32.4-62.4 s)

Lines L11-L19 on the devices of the reference's second half (ref f766-1467), each measured frame by frame at full
resolution and rebuilt with this story's words and footage. The film is now 1497 frames (62.375 s) at 24 fps.

| Scene | Film frames | Line | The reference's device (ref frames) | Picture |
| --- | --- | --- | --- | --- |
| S11 | 777-880 | "At 21, Zuckerberg buys the whole thing for 2 billion dollars." | "At first" drops in, the line scrolls up as one body with a rounded card, a row of words under the card, a giant figure over it with the spoken words as labels (f922-1061) | Circuit 5:29-5:34, Zuckerberg on stage, then in the Rift |
| S12 | 881-935 | "That's where the story was supposed to end." | a blue square stretches into a gradient bar that wipes across; the line decodes behind it out of scrambled letters; the music stops on the last word (f889-921) | type on the reference's dark ground |
| S13 | 936-1033 | "24. Rich. A couple of Lambos. Never work again." | a shot arrives growing from 0.72 to 1 in seven frames with a word on its centre, replaced in place; a line appended on the next shot; captions either side of a cut-out with a stepped cyan outline (f812-851, f1325-1342) | 60 Minutes 8:01 on stage; the user's two Lamborghini photos (no Lamborghini footage exists); Circuit 5:03 driving |
| S14 | 1034-1178 | "But instead of retiring to a beach, Palmer takes his flip-flops into the Pentagon and starts building weapons." | "INSTEAD" from a slit to the full frame with the last shot inside its letters and two negative frames (f1343-1360); a one-frame montage under a jumping label, 1-bit frames, a dithered picture, a three-frame dissolve; four words cut in on one row, held (f1361-1425) | Circuit 5:01 palms; TED 2:34 full body, flip-flops; Circuit 8:08 the Pentagon; factory stills from WSJ, the Arsenal film, Circuit and the Bolt film; Bolt 2:02, the strike |
| S15 | 1179-1302 | "He names the company Anduril, after the sword from Lord of the Rings that was broken and forged again." | the next picture arrives through its own shapes (f1222-1230, ours f1170-1178 over S14); a zoom through it into a giant glowing mark that pulls back to a small white one; a rounded square traces itself in neon round it (f1231-1251); words set round the badge with their heads to the centre, each larger, each arriving out of focus from outside the frame while the camera pulls back; the frame racks out of focus (f1252-1281); a card pulls back to half its size in five frames, hangs, rushes in, drifts across its headline and dives into its photo, which becomes the shot (f1282-1325) | a real fireball plate; the Anduril logo's own symbol; the Andúril replica cut out of the user's photo, over real sparks |
| S16 | 1303-1441 | "Built drones that hunt on their own. Towers that never sleep. Fighter jets with no pilots." | the card carousel: card 1 rises, card 2 slides in while card 1 narrows and turns grey, card 3 the same; a row under the cards; a giant figure over the newest card with the spoken words as labels; the figure leaves letter by letter, cut by the card's edge, and is typed small into the card's corner (f943-1221) | Bolt 0:49-0:55; Sentry (Circuit 10:56, montage 2 0:01-0:03, WSJ 2:08); Fury (montage 2 0:36-0:39) |
| S17 | 1442-1496 | "And one brain running all of it." | black; one row of words on baseline 539, each cut in before it is said and held, white type with a bloom (f1426-1467) | type on black, as the reference ends |

### Measured values (in `tools/scenes3.py`, `tools/prep3.py`, `tools/prep4.py`, `tools/prep5.py`, `tools/cards.py`)

- Type is Helvetica Neue Medium throughout, tracked -0.065 to -0.075 em: hero words 152 px with their ink centred on
  (959, 538); the appended line 102 px on baseline 567, 133 px between words; side captions 66 px on baseline 560; the
  four-word row 61 px on baseline 539 at x 248, 549, 1260, 1553; the last row 72 px on baseline 539, x 244-1670.
- Words cut in one or two frames before they are spoken and hold still. The reference animates type only where these
  scenes do: the drop of "At" and the giant glyphs, the decode, the typed read-outs and first ring word, the ring's
  words arriving, the figure and labels on cards 2 and 3.
- The reference's lens over the second half: nothing inside 500 px of the centre; toward the corners the picture dims
  to 76 %, 30 % of it becomes a soft copy (sigma 5.5 px) with red displaced up-left and blue down-right by 4 px.
- The ring: badge rim 196 px; the ring's scale per frame 2.136, 2.09, 2.045, 1.98, 1.93, 1.836, 1.745, 1.645, 1.536,
  1.427, 1.30, 1.173, 1.127, 1.09, 1.045, 1.027, 1.01, 1 (ref f1252-1267), then 0.93, 0.85, 0.77, 0.70, 0.65 while it
  racks out of focus. Ours holds on the badge and its name until the next word is due, then makes that same move.
- The card: its width on the frame 1330, 977, 794, 716, 673, 637, 631, 631, 636, 645, 659, 679, 705, 737, 779, 836,
  896, 980 px with turns of +1.5 to -9.2 degrees, then the close-up at 1.62-1.83x drifting from x 1322 to 540.
- The cards: 62-1858 x 59-897, radius 16; two cards 62-945 | 975-1858; three 62-643 | 669-1251 | 1277-1858. The figure
  on card 2 drops 93, 50, 35, 25, 19, 14, 10, 6, 4, 1 px (ref "40"); the one on card 3 rises 43, 29, 20, 15, 10, 7, 4,
  3, 2, 1 px under a mark that climbs 171 px from the card's middle (ref "30" and its logo); their labels rise.
- The last row's bloom is a sum of blurs of the type (sigma 8, 14, 30, 60, 100, 160 px at gains 0.168, 0.183, 0.276,
  0.22, 0.96, 0.185), fitted to ref f1456 with an rms error of 1.6 levels; it is baked, because a CSS shadow that
  wide comes out in bands.

### Nothing here moves on its own

No zoom, push or pan that is not the reference's: S13's shot arrival (seven frames), the ring's pull-back and the
card's moves are the reference's own, on its own per-frame values. One device was left out on purpose: the
reference's 18 % pull-back and roll on the cut-out shot (f1325-1331).

### Stills

The only stills are the two Lamborghini photographs (the user's; there is no Lamborghini footage), the sword on the
card (the user's photo of the replica, cut out; it comes alive with real sparks) and the one-frame montage, which
is stills in the reference too.

### Sound

The Succession main title runs on under the voice (ducked 9 dB), stops on "end" and comes back with the next line
(the reference stops its music on the same device, 37.8-38.65 s). Seventeen more effects on things seen. Mastered to
-14 LUFS.

### Rebuilding it

```
python3 -I tools/prep3.py && python3 -I tools/prep4.py && python3 -I tools/prep5.py   # clips and pictures
python3 -I tools/audio.py                                                             # voice, music, effects
python3 -I tools/build.py                                                             # compositions and index.html
```

`assets/fonts/` (not in git) needs Helvetica Neue and, for the card's headline, Barlow Condensed Bold (Google Fonts,
Open Font License).

### Credits to carry if this is published

Lamborghini photographs and the sword photograph: Wikimedia Commons, see `sources.txt` in the user's image folders
(the sword photo by Bea.miau, CC0; the Lamborghini photos' authors are listed there). Stock fire and sparks: Mixkit
and Pixabay, from the user's stock folders.

## v13: the user's notes on v12, their own footage, the whole voiceover (79.6 s, 1910 frames)

The voice is still the clock, edited in one table (`tools/timeline.py`) that places every scene and every effect:
the pauses after "24." (9 frames) and "on earth?" (8) cut; the two pauses the user's VR video cuts ("Luckey." 0.27 s,
"sucks," 0.16 s); a 2 s beat before "weapons" for the user's clip; and Palmer's own words from the user's
l11-l29-v3 ("Northrop Grumman, Lockheed Martin and Boeing. We beat all of them.") spliced over "Lockheed, Boeing and
Northrop Grumman. And guess what? He beats all of them." so their pictures stay in sync. Each user clip was matched
to the voice sample-exactly; each is cut to our 24 fps frames by taking the source frame on screen at that moment.

- S2 "and he walks into the Pentagon" stays; "dressed like" is the opening of the user's reel DgGB0i9znBM: a 3x3 grid
  pulling back about its middle cell at the reel's own rate (1 -> 0.861 in 10 frames), nine Palmer photos in
  Hawaiian shirts (GDC 2016, Web Summit 2018 twice, CES 2026 twice, Collision 2019 twice, DIB 2026, the official
  portrait), each cell white, then negative, then the photo; "dressed" and "like" land as a bloom then sharp in a halo
  fitted to the reel's "In 2018". Then the user's l01 rectangle flash (two teal frames, light panels), then their l01
  frame at 0:05 made big: Palmer full length on the left (Steve Jurvetson's photo, CC BY 2.0, cut out), their floating
  beach on the right, a warm pale ground with a 5.5 % grain, the words dark.
- S3: "Flip-flops", "shorts", "Hawaiian / shirt" stand on their cards and ride with them; each leaves letter by letter
  as the next card comes, cut by its card's edge, then is typed small into its card's corner (S16's device).
- S4: "Facebook" lands the way the reference's "sold" does (ref f31-39: the stretched box and its glitch, the box, the
  grey card, the grey frame, white, black with the logo, the logo falling away), beside Facebook's "f" so the word is
  never on screen twice; the pages and the highlight as before, the right box 50 px from the highlight; as "24" comes,
  black, and the line pulls back at the reference's own per-frame values (ref f70-79), its flash and its last frame.
- S6: "kid" lands like the reference's "Leaker" in our type; the iPhones are four tight crops of the phones alone,
  upright, no hands; "for pocket money" is the reference's "DMCA TAKEDOWNS" (the word at the top, dropped to the row,
  money icons printing in, two negative frames, each word re-centring the row, the slow push, the ghost); the card and
  the icons wiggle very slightly (the user's wiggle preset at 2.5-3 px).
- S7 ends on "on earth" (its silhouette frame gone); S8-S10 are the user's palmer_vr_60fps_v6.
- The user's l11-l29-v3, exactly, for "At 21 ... 2 billion dollars", "Twenty-four, rich, a couple of Lambos, never
  work again", "after the sword ... broken and forged again" and the end ("Silicon Valley hated it ... military
  headsets with him"). Where their next line's shot would begin inside our frames, their last frame is held.
- S14: "of retiring to a beach" evenly spaced (as "Palmer takes his flip-flops"); after the montage (which now
  dissolves into it) the user's palmer-anduril-color 6.067-8 s, the strike on "weapons", then a plain cut to that
  clip's last 2 s until "Anduril" (no fire); the Anduril mark lands on the word, "Anduril" typed level under it.

### Rebuilding it

```
python3 -I tools/prep6.py && python3 -I tools/prep7.py     # the user's clips cut to our frames; S2 and S6 pictures
python3 -I tools/prep3.py && python3 -I tools/prep4.py      # (as before: the montage, the mark and the badge)
python3 -I tools/audio.py && python3 -I tools/build.py
```

The user's clips (not in git) go in `palmer-src/user_v13/`.

## v14: the user's Frame.io notes on v13, no music, real cinematic effects (78.75 s, 1890 frames)

Timing (`tools/timeline.py`, one table as before): 6 frames of the pause after "shirt." and 8 after "end." cut; 27
frames before "weapons" for the user's anduril clip in place of our BUILD montage; 7 after "again." cut, with no held
frame; and the bite after "toe to toe" is now Palmer's own words from their Origin Media video (orgn.media, 0-60 s):
"Northrop Grumman, Lockheed Martin, and Boeing." + "And guess what? We beat all of them.", its music taken out with
demucs (vocals stem), set to the narrator's speech level. The VR video is the user's v7 (the photo flips at 1.9-3.0 s
held longer; same length and timing as v6).

- S2 grid: the five cells the user marked (top left, top middle, middle right, bottom middle, bottom right) repeated
  shirts; they are moving clips now, each a different shirt: The Circuit's white bird print (95.6 s), the blue and gold
  tropical print at Anduril (jakepaul 120.5 s), the olive leaf print at the Moonshots mic (billionaires 201.0 s), the
  lime shirt at a bar (zuck_fired 31.0 s), the pink 80s print with 60 Minutes (min60_auto 282.0 s); crops keep the
  channels' marks out (`tools/prep7.py`, `VIDEO_CELLS`).
- S2 beach: Palmer moves: TED's stage-left wide shot (637.33 s on, the figure in the user's own l01), cut out with
  HyperFrames remove-background, in profile facing the floating beach, his weight shifting; the blue-lit audience his
  matte took in behind his hip (first 8 frames) keyed out against the next clean frames (`prep7.walk`).
- S4: from its first black frame the devices pull back smoothly (12 frames, ease-out) instead of the stepped loop.
- S6: the broken-iPhones card stays on the right through "for pocket money"; the words sit in the left box.
- u13 "never work again", together at the centre: their car and boat shots (The Circuit 218 s and 1445 s) rebuilt
  clean from the source, frame for frame, in their look (`tools/prep8.py`): their zoom (1920/1760 about the top
  left), their grade (a cubic per shot), their grain (mono, fixed per source frame) and their halftone screen (a square
  lattice, period 2.509 px at 22.5 degrees, fixed to the frame, strongest in the mid-tones; phase coherence 0.999),
  their negative flash; the words in their caption style (Helvetica Neue Roman 125 px, one bloom frame, then a soft
  glow; both fitted to their glow's falloff), on the frames their words came in.
- S14 "of retiring to a beach", s14x "and starts building", s14w "He names the company": centred lines.

### Sound (no music)

The user: "remove the background music ... just give it to me with the SFX", cinematic, "clicks, flashes, ticks,
keyboard typing, risers", nothing sprayed on, levels set against the voice. Real recordings only, placed with Real SFX
(`tools/sfx_events.py` the events, `tools/sfx.py` the pipeline): one quiet keystroke as each caption word appears (a
single keyboard, the pack's v1 typing recordings sliced), soft ticks on the user's glowing words, logos and name tags
(text flickers, scan flickers, earshot key ticks), camera flashes on flash and negative frames, short whooshes on scene
changes, risers into the big turns (the VR reveal, "dollars", "Oculus", the strike, "We beat all of them"), deep hits
on the hero words, drops in the pauses; none on the name in their VR video (their note on v13). Sources: the user's SFX
pack (Drive), five CC0 recordings from Openverse (Freesound: AudioPapkin, Reg1n0ld, Rizzard, yottasounds; the list is
`palmer-src/work2/v14/sfx/openverse/CREDITS.json`) and three earshot sounds made from its public-domain recordings
(a key tick, a breath riser, a title thump). earshot also ranked the pack's folders by how they sound; each kind takes
its top files in turn. Ducked under the voice (Real SFX voice-safe, normal); the hits and drops under speech start at
180 Hz, the open, the VR reveal and the drops in pauses keep their sub. Effects -24 LUFS against the voice's -16.3;
critique (round 8): hook 10, sync 10 (66/66 on their frames), coverage 9.7, pacing 9.3, hierarchy 10, balance 10,
speech 8.5, audibility 7.7, mono 10; variety and low end score low by their own definitions (every "Impact (n)" of the
pack is one family; the low-end check reads the un-ducked track and flags the hits kept full on purpose).

A second render keeps v13's effects only (`tools/sfx.py --old`: the earshot bank cues on this cut, without the boom on
the name), no music, no new effects: `assets/audio/sfx_v13.wav`.

### Rebuilding it

```
python3 -I tools/prep6.py && python3 -I tools/prep7.py && python3 -I tools/prep8.py   # clips, S2 cells and walk, u13
python3 -I tools/audio.py && python3 -I tools/build.py                                 # the voice, the page
npx hyperframes render --quality draft -o renders/draft.mp4 && python3 -I tools/sfx.py renders/draft.mp4
```

New sources (not in git): `palmer-src/user_v14/` (orgn_media_0-60s.mp4, palmer_vr_60fps_v7.mp4, the SFX pack).

## v15-v16: the user's notes on v14, the reviewer's Frame.io notes (f.io/V1Gyfs5q), the type heard (78.21 s, 1877 frames)

Timing (`tools/timeline.py`): the pause before "weapons" is 8 frames (v14: 27; the user: "I don't want this much
longer pause"), so the user's anduril piece from "and starts building" is 29 frames; the reviewer: "blast moment
should stay a lil longer on screen cuz of its build up before", so 6 frames are inserted after "weapons." and the
strike holds 23 frames (v14: 17), the voice pausing 0.79 s with it.

- S6: the broken-iPhones photos show the whole phone (`tools/prep7.py`, `IP_CROPS`), not just the cracked glass.
- S12 "That's where the story was supposed to end." and S15 "Anduril,": unchanged from v14 (the reviewer's notes
  on them were tried in v15 and taken back at the user's word: "I want original only"). One correction in S12: its
  second line resolves "END." on the voice's "end." and holds 6 frames (`tools/fx4.py`, `LINE_OFFS`: steps at
  0-19 frames, final at 21, was 27); in v14 the pause cut after "end." had taken its last 8 frames, so it stopped on
  the scramble "TO Efph". The strips are v14's, byte for byte.

### Sound

The user on v14: too many whooshes ("In the starting, you have added a lot of whoosh"); "clicks, clicks, ticks,
flicks" wherever there are flashes or type or something comes; captions with sound in specific scenes; the typewriter
quieter; the type had no sound ("it lacks depth"); "flashes, camera flashes, clicks". So: no whooshes but one; a camera
flash on every flash, white and negative frame (31); a shutter when a photo appears or turns black and white (16); a
click on the words that carry each caption line, panned toward where the word sits (49); a digital tick on glowing
words, logos, numbers and name lines (54); keystrokes where type is typed (the name tags, "B o l t", the retyped tags);
the pack's own typewriters (Computer/Typewriter.mp3, SFX_1/Typewriter 3.mp3, no bell) under S12's two decoding
lines, quiet (each run's loudest stroke 10 dB under the voice's level).
Measured in the mix against the voice around them, the clicks and ticks now peak at the voice's level (median 0 dB;
v14's keystrokes had sat 15 dB under it after the ducking, which is why they were not heard); lighter ducking
(Real SFX voice-safe, light).

The reviewer's notes, as built: the film starts on a camera flash; a glitch on DANGEROUS (kept short so the word is
clear); a slide projector's clack on the Facebook match cut (the headlines stop on "fired"); fast clicks on the iPhone
photos that change in place; one swoosh on the photo wall's slide in the VR video; UI sounds (HUD Electronic
interface 1, Sci-Fi 35) on the glowing figures (Palmer's outline, Zuckerberg's silhouette twice and his outline, Peter
Thiel's silhouette); a longer riser into the blast (the pack's Riser 13 at twice its speed, its 3.2 s build from
"Palmer takes his flip-flops") and Impact 88, a deep cinematic boom, on the explosion's first frame (46.75 s), held
through the pause; a riser into the last cut with a hit and the fall.

Critique (Real SFX, final): hook 10, sync 9.6 (120/126 on their frames; the rest under a riser's crest), hierarchy 10,
headroom 10, loudness 10, balance 10, audibility 8.8, mono 10; speech 4.0 (three sounds within 3 dB under the voice,
all on purpose: the reviewer's glitch on DANGEROUS and boom on the blast, the Facebook logo's click); pacing 5.5 (the
type carries sound now, at the user's request); variety and low end low by their own definitions (31 camera flashes of
one family; the big moments keep part of their weight).

The second render keeps v13's effects only (`tools/sfx.py --old`), on this cut, no music: `assets/audio/sfx_v13.wav`.

### Rebuilding it

```
python3 -I tools/prep6.py && python3 -I tools/prep7.py && python3 -I tools/prep8.py && python3 -I tools/fx4.py decode
python3 -I tools/audio.py && python3 -I tools/build.py
npx hyperframes render --quality draft -o renders/draft.mp4 && python3 -I tools/sfx.py renders/draft.mp4
```

## v17: "he's headed to the beach" in three versions; the jet at 0:21 out (78.21 s, 1877 frames)

The user on v16: the beach frame (f120-157, 5.00-6.54 s) "is very very bad". Three versions of its picture,
`BEACH_STYLE` (an environment variable read by `tools/scenes2.py` and `tools/sfx_events.py`): `squares` (default),
`split`, `clip`. The user: "Don't change the typography in any 3. Typography should be original only": the line
"he's headed to the beach" is v16's (`beach_caption`: dark, word by word, baseline 420, x 650-1790); then, for the
third version only, "at the center, written in white" (below).
And on 0:21: "Remove this clip also and extend the previous clip only to cover this. Don't add any new clip": S7's
jet under "military" (`s7_fly`, f505-509) is out; the static fire before it runs on over its 5 frames (12 frames from
0.04 s, its shot unbroken through the 15 baked).

### 1. squares: their reference Dc803cWhYln, 5.67-8.0 s (its frames 136-192, 24 fps)

Measured: a 2x2 grid of four shots, abutting; white panels, then the pictures washed, then clean; the grid pushing in
from its top-left corner (1.03-1.10); one smeared frame and the top-left square lands at 1.44 and keeps pushing
(1.47-1.54); a three-frame whip pan to the top-right square, smeared along the move; a slow push there, held by that
corner; a two-frame whip down to the bottom-right; a negative block (183); a two-frame pull back to the whole grid
through a negative block (184-185); the grid held; a smeared glitch out (190-192). The square being read fills about
75 % of the frame. Here in 38 frames, each square landing on its words:

| k (f120+k) | scale, held by | smear (px) | |
|---|---|---|---|
| 0-3 | 1.0, 1.0, 1.02, 1.08 | 0-2 | top two white, then washed; bottom two white, washed; clean |
| 4-5 | 1.30, 1.45 top-left | 14, 3 | the push; lands on "headed" (5.20 s) |
| 6-8 | 1.47-1.505 | 0 | |
| 9-11 | 1.515, 1.52, 1.52 top-right | 20, 64, 10 (x) | the whip; lands on "to" (5.44 s) |
| 12-15 | 1.53-1.56 | 0 | |
| 16-17 | 1.565, 1.57 bottom-right | 64, 10 (y) | the whip down; lands on "beach" (5.74 s) |
| 18-26 | 1.58-1.63 | 0 | k26: a negative block down the beach (x 1530-1720) |
| 27-28 | 1.28, 1.06 centre | 12, 4 | the pull back, through a negative block (x 820-1040) |
| 29-35 | 1.05-1.03 | 0 | the whole grid |
| 36-37 | 1.03 | 36, 90 (x) | the glitch out |

Their words in the squares are not used (the line stays v16's). The squares (`tools/prep10.py`, 1536x864 each): Palmer
walking up to his beach house with Emily Chang (The Circuit 368.75 s, cropped 175,200 1555x875), Palmer on his boat's
deck against the sky (The Circuit 1620.3 s, cropped 0,0 1210x680), a Hawaiian shirt on a stage (The Circuit 366.2 s),
the beach. The negative blocks are white in difference blend, set on the clip itself.

The line is dark ink, so the two top squares, which it crosses, are chosen and framed for it to read. Measured on
every frame of the camera's path, the contrast of the ink with the picture under each word (median at least 4.5:1,
under a quarter of it darker than 3:1), with the first squares tried (the walk at 368.25 s full width, his floral
shirt at BlueChip on a black factory) and with these:

| | top-left hold | top-right hold | bottom-right hold | whole grid |
|---|---|---|---|---|
| first squares | 0/8 | 0/20 | 48/50 | 7/35 |
| these | 8/8 | 20/20 | 48/50 | 35/35 |

On the walk, "he's" falls on the street between the two of them and "headed" on the cars beside her, not on her navy
sweater; on the deck, the words are on the sky, his face at the square's right edge.

### 2. split: their reference Dg-fjk4o3X1, 4.16-5.24 s (its frames 104-131, 25 fps)

Measured: a negative frame; the frame divided, one shot each side, a soft seam (105-110); a thin white line with a
soft glow lands on the seam (111), bright 8 frames, dimming over 3; a strip opens at the seam and widens until it fills
the frame (122-131). Here: v16's frame (the warm ground, the grain, Palmer walking, the flash into it), without the
floating beach; on "to" a negative frame (f130), then the beach on the right half (f131, 960x1080), panning 240 px
eased over 1.4 s; the line lands with "beach" (f136, 4 px, white, glow 5/16/38 px), dims over f151-153; the strip opens
onto black over f154-157 (60, 240, 640, 1360 px), into the cards.

### 3. clip

The user's own clip, uploaded with v17 (`palmer-src/user_v17/beach_walk_hf.mp4`: Palmer walking a beach, a coconut in
his hand; 1920x1080, 24 fps, 73 frames, one shot): full frame from its start, without its sound (`s2_user_beach.mp4`,
its colour tags kept); v16's flash into it. The user on this version: the line "at the center, written in white": the
film's own caption over footage (white #F7F8F3, HN Medium 78 px, spread across the centre, x 240-1680, baseline 568),
its words cutting in on the same frames as before. Its sound is unchanged.

### Sound

The line's sounds stay v16's in all three (the camera flash into the part at 4.979 s, the tick on "beach"). Each
version's moves get theirs: squares, a snap on the whip right (Quick Whoosh 115 cut to 0.15 s), a glitch on the
negative block and one on the glitch out; split, a camera flash on the negative frame and the snap on the strip; clip,
nothing added. They are kinds of their own (`bflick`, `bglitch`, `bflash`), one file each, and keep their level: a
kind's files take turns in time order and a role's sounds are levelled to their median, so adding to flick, glitch or
flash would have changed the sounds after them. The rest of the track is v16's: the effects stem of `clip` is v16's
sample for sample; `squares` and `split` differ from it only between 5.0 and 7.0 s.

Measured in the mix (peak in the ducked stem against the voice's level around it): the whip's snap +0.2 dB (where the
captions' clicks sit, under "headed to"), the negative block's glitch +4.2 dB and the glitch out +2.4 dB (in the pause
after "beach."), the negative frame's flash +8.7 dB (the film's camera flashes: median peak -13.2 dBFS, this one -11.1),
the strip's snap -17.4 dBFS in the pause (the card flicks: median -17.7). Critique (Real SFX), all three versions: hook
10, sync 9.6, hierarchy 10, headroom 10, loudness 10, balance 10, audibility 8.8, mono 10; speech 4.0 on v16's three
moments only (the reviewer's glitch on DANGEROUS, the Facebook logo's click, the boom on the blast).

Mastering: the voice and the effects are mixed onto each version's picture (lossless) and mastered by
`tools/master.py`, which now measures its file and makes it again with the ceiling 0.2 dB lower while the true peak
is over -1 dBTP (with the lossless mix, loudnorm's dynamic gain sent one click of `split` at 17.8 s to -0.4 dBTP).
The three files: 1877 frames, 78.208 s, 24 fps; -14.2 LUFS and -1.4 dBTP (`squares`, `split`), -14.1 LUFS and
-1.3 dBTP (`clip`).

### Credits to carry if this is published

The beach in the squares and the split: "Plage d'Isola Rossa - 2017 - vagues" by Benoît Prieur, Wikimedia Commons,
CC0 (`palmer-src/stock/CREDITS.json`).

### Rebuilding it

```
python3 -I tools/prep10.py
BEACH_STYLE=squares python3 -I tools/build.py          # or split, clip
npx hyperframes render --quality delivery --sdr -o renders/v17-squares-pre.mp4
BEACH_STYLE=squares python3 -I tools/sfx.py renders/v17-squares-pre.mp4
```
Then the voice and `assets/audio/sfx.wav` onto the render's picture (amix, normalize=0) and `tools/master.py`.

## v18: Palmer's own words at the end, from the user's metromedia.house video (79.42 s, 1906 frames)

The user: "change the clip of 'we are competing against Northrop Grumman ...' This is the one without background
music. Use this. When he says 'toe to toe,' I want some subtle pause, and then start this video ... Then a bit of a
subtle pause, and 'guess what? We beat all of them.'" Not "So it's us toe-to-toe with the big guys, saying we are
going to build ...": "toe-to-toe is already in our line voiceover". Their video (`palmer-src/user_v17/
metromedia_bite_0-20.9s.mp4`, 1916x1078, 24 fps, its first frame at 0.125 s; its own captions and logos) for the
picture, its sound without the music (the .mp3, sample-aligned with it: cross-correlation 0.5 ms) for the sound
(`tools/timeline.py`, Q; `tools/prep6.py`, `tail`; `tools/audio.py`, `bite_audio`):

| new s | picture | sound |
|---|---|---|
| to 64.942 | the user's clip to "He goes toe to toe" (its frame 1021: "with" blooms in on 1022) | the narrator to the end of "toe to toe" (65.030; "with" goes) |
| 64.942-65.275 | Palmer's first frame, held 8 frames | silence: 0.28 s with his first breath |
| 65.275-69.275 | their video 0.125-4.125 s: "We were competing against", the Northrop Grumman (1.208 s), Lockheed Martin (2.208 s) and Boeing (3.208 s) logos | "We were competing against Northrop Grumman, Lockheed Martin, and Boeing." stops at 3.88 s ("So it's us ..." starts at 3.93) |
| 69.275-71.025 | their video 10.125-11.875 s: "and guess what", "we beat all of them", its negative frame | 0.39 s silence, then "And guess what? We beat all of them." |
| from 71.025 | the user's clip from "Peter Thiel's" | the narrator from "Peter Thiel's" |

The end is 1.23 s longer (29.5 frames): 1906 frames. Palmer's voice is set to the narrator's speech level. The effects:
a thump on the cut to him; ticks on "We were competing against", on each logo as it lands, on "guess", "we beat"; a
click on "all of them"; the riser, the hit and a camera flash on the negative frame; everything after moves by 1.23 s
(`tools/sfx_events.py`, `BITE_SHIFT`; `tools/sfx.py` moves the risers and levels of the last cut with it). All three
beach versions get the new end.
