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
