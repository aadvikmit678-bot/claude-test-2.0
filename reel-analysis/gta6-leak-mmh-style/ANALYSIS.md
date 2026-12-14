# Reel analysis: "GTA 6 sold 53 million copies in its very first week" (Metro Media House style)

Source: https://www.instagram.com/reel/DgrNN8aPHGM/

- Posted by Prasoon Pandey (@prasoonnnnnnnn) on 8 Dec 2026.
- Caption: "Wanted to try the fast paced/@editbymmh editing style ⚡ … [Didn't care to fact check so don't believe shit in the video, it's just an editing showcase]", tagged #aftereffects.
- 1920×1080 (16:9), **24 fps**, 1,468 frames, 61.2 s, VP9. Stereo AAC 48 kHz at −14.1 LUFS, true peak −0.5 dBTP.

How it was measured:
- Every frame was read: all 1,468, on 62 sheets of one second each.
- 1:1 crops of every texture.
- A cut and flash detector, plus a held-frame detector (identical to the frame before), over all frames.
- A camera tracker over all frames: scale, pan and roll from frame to frame (ORB features + RANSAC).
- Bounding boxes of the type, frame by frame, through its animations.
- Noise, vignette and colour measured on flat areas.
- Word timings: whisper small.en.
- Voice and music separated with Demucs. Then the beat grid, levels and an earshot listen of the music-and-SFX stem.

Frame numbers are 0-based at 24 fps: frame *n* starts at *n*/24 s.

Images are in `img/`:
- `frames_01…31.jpg`: every frame, 2 s a sheet; "=" marks a frame identical to the one before.
- `device_*.jpg`: each technique, frame by frame.
- `texture_01…10.jpg`: 1:1 crops.
- `sound_timeline.jpg`: spectrogram, voice and music levels, beats, cuts, SFX and phrases.

## Transcript (word times from whisper, checked against the screen)

> **0.00** Grand Theft Auto 6 sold 53 million copies in its very first week. **5.24** That's 4.7 billion dollars.
> **7.76** Yet the multi-billion dollar company behind it all is completely scrambling. **12.08** All because of one
> notorious hacker and an army of relentless modders. **16.42** On launch day, November 19th, the leaker known as
> Cyberleak ripped a massive 209 GB Xbox build of GTA 6 and dumped it online, **25.42** unlocking the main executable file
> just four days later. **28.26** Take-Two Interactive tried to lock down the internet, firing off over 3,000 DMCA
> takedowns to wipe out the open-source projects porting it to Windows. **37.16** They were too late. **38.66** At first,
> the unofficial PC build was a broken slideshow crawling at just two frames per second. **44.52** Only seven days later,
> it was pushing past 40 FPS on PC, already outperforming base consoles. **51.68** Rockstar wanted PC players to wait
> until 2027 so they could double-dip. **55.70** Instead, the internet cracked their biggest launch wide open in under
> two weeks.

The on-screen captions say "bass consoles." (the edit's typo). The voice is a clean, even narrator at 2.7 words a second.
Its only real pauses fall between sentences:
- 1.26 s at 50.42–51.68, filled by the flamingo zoom-through;
- 0.82 s at 37.84–38.66, the music stop;
- 0.78 s at 36.38–37.16.

## The style in ten rules (what makes it look like this)

1. **Every phrase gets its own device, and the picture changes on the words, not on the beat.** 39 of the 52 picture
   changes land within 200 ms of a word starting. Only 31% sit within a frame of a half-beat, which is chance level.
2. **Most of the film is graphics on a flat ground.** 62% of all frames have plain #08090B black or #F0EFEB paper
   corners. Footage sits inside it as cards, cut-outs, flip-books and letter mattes.
3. **Nothing just appears: each element grows out of something already on screen.** A word grows a photo, letters
   grow a logo, a logo is traced into the next logo, a card's photo becomes the next shot, an effects explosion becomes
   real footage of one (§2B).
4. **Type is the protagonist.** Small spoken words are appended one by one across the frame (30–54 px tall). The key
   word of each line becomes a hero word 340–500 px tall, or full width. At 2.7 spoken words a second, the screen is
   always reading along.
5. **Arrivals stretch and snap, not bounce.** Hero words land stretched 1.3–5.4× along their direction of travel. They
   settle in 1–8 frames, often in steps, with zero overshoot anywhere in the reel (§2A).
6. **Camera moves are expo-out on arrival and expo-in on exit.** For example, the boardroom pushes in 46% in 5 frames,
   most of it in the first two. Exits accelerate into the cut. Rolls are small (1–5°) (§2F).
7. **Single-frame punctuation between ideas:**
   - white/black strobe inversions;
   - a 1-frame threshold silhouette of the next shot;
   - negative, desaturated and overexposed exit frames;
   - blank white cards before images land (§2C).
8. **Texture is digital, not filmic.** There is **no grain at all** (noise σ = 0.00 on flat areas; held frames are
   pixel-identical). The texture comes from:
   - pixel mosaic, 1-bit dither and halftone dots;
   - pixel-stepped mattes;
   - glow, colour fringing and depth of field;
   - a strong vignette (§2I).
9. **Time is played with.**
   - Graphic stretches animate **on twos**; footage plays on ones.
   - Typed lines hold perfectly still between keystrokes.
   - The footage itself drops to **2 fps** when the voice says "a broken slideshow crawling at just two frames per
     second".
10. **Sound is a ducked bed.**
    - The music is a 112.3 bpm electronic groove 18–20 dB under the voice.
    - Sparse whooshes, swells and glitch ticks mark the transitions.
    - One deliberate 0.85 s full stop before "At first".
    - A sub drop on the last word.

---

## 1. The whole reel, beat by beat

Abbreviations: **cut-out** = subject cut out of the footage. **B&W plate** = the same footage in black and white behind
it. **Spread** = words appended left to right across one line, one per spoken word.

| Frames | Time (s) | Voice | Picture and motion | Type | Exit / transition |
|---|---|---|---|---|---|
| 0 | 0.00 | – | black | – | – |
| 1–3 | 0.04–0.13 | "Grand" | GTA VI sunset as a **pixel mosaic** (≈24 px blocks, 4–5 pink tones, a sparse grid of dark dots); f2 **inverted to grey threshold** | "grand" in pixel letters at the top (black on f2, white on f3) | – |
| 4–11 | 0.17–0.46 | "Theft" | mosaic still resolving, dot cluster top right | "grand" slides down into place; "theft" enters from the right edge, cropped | – |
| 12–18 | 0.50–0.75 | "Auto 6" | clean video; **glitch blocks** (grey/white rectangles holding a 1-bit dithered copy of the picture) | "auto" rises from below the frame edge, oversized, then settles; the stack re-centres | – |
| 19–22 | 0.79–0.92 | – | a **solid white "VI" silhouette** (f19, f21) alternates with the shrinking word stack (f20, f22), on ones | – | – |
| 23–30 | 0.96–1.25 | – | full-colour GTA VI logo lands, held over the sunset | – | – |
| 31–39 | 1.29–1.63 | "sold" | glitch slice through the logo; f33 a **square greyscale card** inside the frame; f34 frame greyscale; f35 overexposed white; f36–37 logo alone on black; f38 logo **flies away** (shrinks, tilts); f39 gone | black **label box "sold"** (white lower case) left of the logo, kept | logo flies into depth |
| 40–69 | 1.67–2.88 | "53 million" | **headline flip-book**: a new news headline every 2–3 frames (about 15 changes, white and dark sites alternating, some repeated), each aligned so "53 Million" sits on the same spot; shallow depth of field, strong vignette, blue/orange fringes | "sold" box + caret; a **highlight box sweeps** across "53 Million" letter by letter (black box on white pages, white box on dark ones) | – |
| 70–77 | 2.92–3.21 | "copies" | black | "sold **53 Million** copies" (small / big / small) pulls back 14% (ease-out) | – |
| 78–81 | 3.25–3.38 | "in" | **strobe**: white, black, white, black, one frame each | the caption inverts with each flash; "in" replaces it on f80 | – |
| 82–88 | 3.42–3.67 | "its very" | black | "in", a white pixel that becomes "its" (glitch boxes), "very"; "its" gets a **selection box with corner handles** (f88) | – |
| 89–96 | 3.71–4.00 | – | **a photo grows out of the "its" box**: B&W plate, Lucia and Jason as colour cut-outs with a **yellow pixel-stepped outline**; the handles stay | words stay over it | – |
| 97–98 | 4.04–4.08 | – | the box flies up into a near-full-frame **perspective-tilted card** (trapezoid, handles on) | – | – |
| 99–119 | 4.12–4.96 | "first week" | the card drops into a **wide strip** across the bottom; the cut-outs **walk out of the strip** toward camera, over the type | "first" top-left (pixel edges, then sharp) f99; "week" top-right f107; "in its very" small | f120: 1-frame high-key/solarised flash |
| 121–179 | 5.04–7.46 | "That's 4.7 billion dollars." | **macro US $1 bill flip-book**: a new shot every 2–5 frames (seal, Washington, serial number, Treasury seal, "ONE", eyes, signature, "IN GOD WE TRUST"), desaturated cool green, soft, vignetted | "That's" f121; "4" f128, "4." f137, "4.7" f144 (typed); "billion" **pixel blocks → ~2× tall (f151–155) → two steps to normal (f156, f159)**; "dollars." f163 | f174–179: the type **bends like a curling sheet**, more each frame |
| 180 | 7.50 | – | black, 1 frame | – | – |
| 181–189 | 7.54–7.88 | "Yet" | f181, f183: a **white trapezoid = the next skyscraper's silhouette**; f184–187 the tower shows inside that shape on black; f187–189 the city arrives through a **pixel-block dissolve** | "Yet" centred | – |
| 190–199 | 7.92–8.29 | "the multi-billion" | towers; f192 the **Take-Two boardroom** (T2 on its wall screen), pushing in **+46% in 5 frames** (ease-out) | "the" → "the Multi" → "the Multibillion" (heavy white, bottom-left) | – |
| 200–225 | 8.33–9.38 | "dollar company behind" | **match cut**: the screen's T2 becomes a flat black logo on warm paper at the same spot; the logo pushes in, tilts, gains a **pixelated RGB split**, pulls back | caption turns black; "Marketcap $45.07 B" (f201), "Share price $240.78" (f205); the caption slides off right (f206–211) | – |
| 226–247 | 9.42–10.29 | "it all" | black, white logo; a **wall of about 20 game covers** builds card by card, **each landing as a blank white card for 1–2 frames first**; the tilted wall pulls back to 49% while sliding 944 px | – | – |
| 248–257 | 10.33–10.71 | "is completely" | the wall **bursts into separate cards** floating in 3-D depth | "completely" lands **~3× tall** (f248–250), squashes to normal by f254 | – |
| 254–268 | 10.58–11.17 | (scram-) | a **neon green stock-chart line** (#1DE51F, glowing) draws on, peaks, then plunges **red** (#C60B1C) | "completely" **erodes from the left into blocks** (f257–263); white pixel blocks gather top right (f267–268) | – |
| 269–285 | 11.21–11.88 | "scrambling." | a **stock explosion in an orange dither** bursts around the word, then **becomes real GTA VI footage of an explosion** with Lucia in the foreground (f276–285) | "Scram / bling" in two broken pieces (f269), then blue-grey "Scrambling" | f286 cut to black |
| 286–313 | 11.92–13.04 | "All because of one" | black; **four tiny corner brackets** | **pixel-font** caption appended inside the brackets: "all", "all because", "all because of", "all because of one"; "one" becomes a **solid white redaction bar** (f309) | – |
| 314–324 | 13.08–13.50 | "notorious hacker" | the bar collapses to a square; a **1-bit dithered pixel hacker** draws itself in; white glitch rectangles; **on twos** | – | – |
| 325–343 | 13.54–14.29 | "and an army" | **white inversions** (f325–326, f329–330); a **row of 8 clones** of the Cyberleak mascot going from 1-bit white to full colour (white → teal → green → blue); on twos | – | – |
| 344–361 | 14.33–15.04 | "of relentless" | a **1-bit skull with a yellow outline** slides in from the right, jaw open, with **echo trails** (yellow → orange → red), and swallows the clones | – | – |
| 362–391 | 15.08–16.29 | "modders." | white inversion (f362–365) reveals a **wallpaper of tiny dithered skulls**; then black with the wallpaper faint | "Relentless" in a **condensed serif** wiped in from behind the skull (f366); "Relentless Modders" (f375); the inversion **squeezes** it (f379–382); a beat pulse (f384–385) | – |
| 392–410 | 16.33–17.08 | "On launch day," | GTA VI dirt bike leaping off an elevated rail line at golden hour; the plate **slides up 448 px into place in 7 frames**, then stops dead | "On" "launch" "day" **spread** at mid-height | **f411: 1 frame of white with the next shot's subjects as a black pixel silhouette** |
| 412–437 | 17.17–18.21 | "November 19th," | Lucia and Jason in the convertible: **colour cut-outs, yellow outline, B&W plate**; f413 one frame with the plate turned white | "November" **behind their heads** (f412); "19th" added (f426) | **f438 negative, f439 desaturated, f440 overexposed white with black type** |
| 441–462 | 18.38–19.25 | "the leaker known as" | stock hooded hacker before monitors; grey **data bars** flicker; pulls back 30% with a 1.5° roll | "the"; "Leaker": **white card (f445), 5.4× tall (f446), white card (f447), bold italic serif at normal size (f448)**; "known", "as" spread | **f461: a white silhouette of the next subject stamped over the shot**; f462 back |
| 463–479 | 19.29–19.96 | "Cyberleak" | the mascot cut out on black with a white diagonal slab; its illustrated scene arrives behind; push-in; a **face-tracking reticle** (white corner brackets + a blinking translucent cyan box) | – | f480–482: **vertical-slice wipe** while the pan **accelerates** left (11 → 92 px a frame) |
| 481–503 | 20.04–20.96 | "ripped a massive" | black with a faint dark dithered texture | **blackletter types on** letter by letter (~2 frames a letter): "Ripped" "a" "massive", spread | – |
| 504–530 | 21.00–22.08 | "209 GB" | – | dashed line (f504); **font swap** to dot-matrix mono (f505); "209" pixel/LCD → super-condensed, **rising stretched 1.34× and relaxing in 6 frames** (f509–518); "GIGABYTE" pixel → extended → condensed (f513–517) | – |
| 531–554 | 22.13–23.08 | "Xbox build" | the **XBOX logo grows inside the letters** of "GIGABYTE"; an **ink blob eats the type**; the logo glows green (#78F810) alone | – | – |
| 555–586 | 23.13–24.42 | "of GTA 6" | the **VI outline draws on** around the Xbox logo (neon pink → orange stroke with glow) while the Xbox logo fades; the VI fills; "grand theft auto" writes in | – | f587–591: **twirl morph** into a globe |
| 592–610 | 24.67–25.42 | "and dumped it online," | white globe icon; **halftone-dot rings** ripple outward; white inversions f605, f608–609; f610 empty | – | – |
| 611–678 | 25.46–28.25 | "unlocking the main executable file just four days later." | near-black with a soft central glow | typed: "unlocking the [**Main** **Executable** **file**]", the code words in **green / blue / orange mono** inside white brackets, each with a glow; **backspaces** to "[Main]"; the brackets then hold a tiny turning file icon; "just four days later." | – |
| 679–701 | 28.29–29.21 | "Take-Two Interactive" | warm paper; the T2 logo **grows from a dot**, spinning upright; a **mouse cursor** flies in and lands (f687–695); f696–697 inverted; f700–701 the logo **shatters into glitch fragments** | – | – |
| 702–735 | 29.25–30.63 | "tried to lock down the internet," | near-black: **Google browser windows** pop in at every depth around a big cursor (near ones blurred), turning into dark-red **"404" windows** (#661011); f714–716 a glitch tear; f734–735 bleached white | – | – |
| 736–757 | 30.67–31.54 | "firing off" | the many-armed gunman meme (a man with "wings" of guns before a silver car); f738–739 negative; push-in **+43% over 13 frames** | "FIRING" in **wide display type behind his head** (f741) | f754–757: the frame flips to a **dithered B&W negative** |
| 758–783 | 31.58–32.63 | "over 3,000" | dithered negative | "3000" in **chunky pixel digits** rising from the bottom edge (f763–773) | – |
| 784–811 | 32.67–33.79 | "DMCA takedowns" | warm paper; **1-bit pixel icons** (a skeleton serving a document) pop in, each as grey blocks first; black inversion (f795–798); on twos | "DMCA" (f784), then "DMCA TAKEDOWNS" (f799); a **ghost echo** above as it moves (f810–811) | – |
| 812–828 | 33.83–34.50 | "to wipe out the" | Tony Stark's snap (Endgame) arriving as a **framed inset** that scales to fill; push-in +36% in 5 frames, then hold | **one word at a time, centred**: "to", "wipe", "out", "the" | – |
| 829–851 | 34.54–35.46 | "open-source projects" | Whiplash: J.K. Simmons conducting, warm amber, shallow focus | "open" "source" "projects" spread | f852: 1 black frame |
| 853–884 | 35.54–36.83 | "porting it to Windows." | black | "porting" **typed while shrinking**, "it", "to"; a **cyan dot builds the Windows logo pane by pane** (f865–872); a light streak sweeps in | f885–888: the logo **blooms into cyan light rays** |
| 889–921 | 37.04–38.38 | "They were too late." | dark; a blue light square stretches into a **glowing gradient bar** (#5B84CE → #E152AA → #EFA36F) sliding right | the line **decodes behind the bar** (random letters resolving): "THEY WERE TOO LATE." in wide-tracked caps; **the music stops** (37.8–38.65) | – |
| 922–942 | 38.42–39.25 | "At first," | black | "At" (f922); "first" **drops onto the line** (f928–933, steps of 43/15/10/4/2 px, no overshoot); the line **accelerates up and out** (19 → 152 px a frame) | the next card rises from below and pushes it out |
| 943–1073 | 39.29–44.71 | "the unofficial PC build was a broken slideshow crawling at just two frames per second." | a **rounded "Pc Build" card** playing GTA VI prison footage **at ~2 fps** (each picture held 10–12 frames) | a bottom-edge spoken line, spread; a **huge "2 FPS"** with small labels "two frames per second" under it | – |
| 1074–1161 | 44.75–48.38 | "Only seven days later, it was pushing past 40 FPS on PC," | **carousel**: a second card slides in from the right; card 1 turns **B&W** with a "2 FPS" readout; card 2 plays smooth PC gameplay with a **fake GPU-warning console** | bottom line "Only seven days later", then "it was pushing past"; "40" + "Frames per second" over card 2 | – |
| 1162–1221 | 48.42–50.88 | "already outperforming base consoles." | a third card (PS5) pushes in; the row re-flows into three columns | the "40 FPS" readout types on; "30 / Frames per second" over the PS5 card; bottom line "already outperforming bass consoles." | f1222–1230: **flamingo shapes from the next artwork sweep in as mattes**, colour-cycling |
| 1231–1250 | 51.29–52.08 | "Rockstar" | **zoom-through** the GTA VI illustration (radial blur), into a **giant glowing pink star** that pulls back to a small white star on navy; a rounded square **traces itself with light** into the R★ badge | – | – |
| 1251–1281 | 52.13–53.38 | "wanted PC players to wait until 2027" | navy, the badge at the centre | words placed **around a rotating ring**: "wanted", "PC", "players", "to", and a huge defocused "wait" in front; the ring rotates and pulls back; the frame **racks out of focus** | – |
| 1282–1324 | 53.42–55.17 | "so they could" | an IGN thumbnail ("GTA 6 reportedly set for PC Q1 2027") **pulls back fast** into a tilted card floating on navy, hangs, **rushes back in**, drifts across the headline and **dives into its photo** | – | – |
| 1325–1342 | 55.21–55.92 | "double-dip." | the photo becomes the shot: Lucia skydiving, cut out with a **boiling cyan outline** (#1794C6; its shape changes every frame); her parachute opens | "they could double dip." spread | – |
| 1343–1360 | 55.96–56.67 | "Instead," | black | "INSTEAD" from a **5% slit to full frame**, with the **skydive footage inside the letters** and the skydiver on top; f1358–1359 negative | – |
| 1361–1383 | 56.71–57.63 | "the internet cracked" | **SYSTEM CRASH montage**, 1–2 frames each: code pages, digit grids, retro OS dialog bars, pixel monsters; a creepy creature (f1380), a **dithered grinning face** (f1381–1382) that **dissolves** into the next shot | – | – |
| 1384–1425 | 57.67–59.38 | "their biggest launch wide open" | GTA VI night street, a car explodes; push +17%, then settles | "their" "biggest" "wide" "open" spread | – |
| 1426–1467 | 59.42–61.17 | "in under two weeks." | black, soft vignette | **glowing** white words spread: "in" "under" "two" "weeks."; held 0.9 s to the end | the end: no logo, no end card |

---

## 2. The devices, and how each is built

### A. Stretch-on-entry type (`img/device_stretch_entry.jpg`)

Hero words arrive **stretched along their travel** and settle by **holding, then snapping**: stepped, not sprung.

| Word | Frames | Measured |
|---|---|---|
| "Leaker" | 445–448 | white card, then **5.4× tall** (644 px vs 118), then white card, then normal; one frame each |
| "billion" | 150–159 | pixel blocks, then frame-filling (≈2×) **held 5 frames**, then 574 px for 3 frames, then 496 px |
| "209" | 508–518 | pixel/LCD digits, then condensed; rises (top 473 → 460 → 441 → 420), **1.34× tall**, relaxing from the bottom over 6 frames (659 → 625 → 545 → 537 → 518 → 499 → 492 px) |
| "completely" | 248–254 | **≈3× tall** for 3 frames, normal by f254 |
| "INSTEAD" | 1343–1345 | the other way round: **5% tall** for 2 frames, then full frame |
| "Relentless Modders" | 379–382 | squeezed narrow and heavy inside a white inversion |

Build: scale-Y keyframes with **holds** (GSAP `steps()` or discrete keys), often under a pixelate that drops its block
size in the same steps. No spring, no overshoot.

### B. Motion graphics that grow out of the picture (`img/device_emerge.jpg`)

This is what makes it feel like animation rather than editing. Almost every new element is born from something on
screen, so the eye never "jumps":

1. **A word grows a photo.** A selection box with corner handles snaps onto the word "its" (f88). The photo grows out
   of the box (f89–96), flies up as a perspective card (f97–98), then drops into a strip (f99). The cut-out people then
   walk *out* of the strip over the type (f100–119).
2. **Letters grow a logo.** The XBOX logo grows inside the letters of "GIGABYTE" (f531–535). An ink blob spreads from
   it and eats the type (f536–541).
3. **Footage hands over to graphics.** The T2 logo on the boardroom's wall screen becomes the flat T2 graphic at the
   same spot (match cut f199 → f200).
4. **A dot becomes a logo.** A dot on paper becomes the T2 logo, spinning upright (f679–686). A cyan dot builds the
   Windows logo pane by pane (f865–872), then the logo blooms into light (f885–888).
5. **One logo is traced around the last.** The neon VI outline draws itself around the Xbox logo, which fades
   (f555–563). Then the logo twirls into a globe icon (f587–592).
6. **An effect becomes footage.** A dithered stock explosion bursts around "Scrambling", then becomes the real
   footage of an explosion (f270–285).
7. **The next image arrives through its own shapes.** Flamingo shapes from the next artwork sweep in as mattes
   (f1222–1230). The zoom through that artwork ends in a star (f1231–1234). The star shrinks and is traced into the
   R★ badge (f1235–1250).
8. **A picture inside a picture becomes the shot.** The camera dives into the news card's photo, which becomes the
   next shot (f1320–1325).
9. **The next shot's shape arrives first.** A 1-frame silhouette of the next shot (f411), a white stamp of the next
   subject (f461), and the skyscraper's white trapezoid (f181, f183), whose shape the tower then appears inside.
10. **A graph line hands over to the next word.** The chart line turns red at its peak and plunges; the next word
    builds out of white pixel blocks (f254–269).

### C. Single-frame punctuation (`img/device_flash_matte.jpg`)

- **Strobe inversion carrying a caption change:** white, black, white, black, one frame each (f78–81). Also single or
  paired inversions: f325, f329, f362, f379, f605, f608–609, f696–697, f795–798.
- **Threshold silhouette of the next shot:** pure white with the subjects in black, 1 frame (f411).
- **White stamp of the next subject over the current shot:** 1 frame (f461).
- **Exit triplet:** colour negative, then desaturated, then overexposed white with black type (f438–440).
- **Colour negatives:** f738–739, f754–757 (dithered), f1358–1359. A high-key solarised frame (f120). A bleached
  frame (f734–735).
- **Blank white cards** for 1–2 frames before content: the cover wall (f227–243) and the "Leaker" card (f445, f447).

### D. Colour cut-outs with stepped outlines (`img/device_cutout_cards.jpg`, `texture_02`, `texture_04`, `texture_10`)

- The subject stays **in colour**; the same footage behind them is **B&W** (f97–119, f412–437).
- The outline is 12–15 px, with **pixel-stepped (staircase) edges**: the matte is pixelated before it is stroked.
  - **Yellow** #EDCA17, or #EBE919 on the convertible shot.
  - Later **cyan** #1794C6, which **boils**: its thickness and shape change every frame (f1325–1342).
- **Type sits between the plate and the subject:**
  - "first week" (f99–119) and "November 19th" (f412–437) behind heads;
  - "FIRING" behind his head (f744–753);
  - the skydiver on top of the "INSTEAD" letters, which have the same footage inside them (f1345–1357).

### E. Cards, carousels and mock UI

**Cards and the carousel:**
- **Selection boxes:** white square corner handles about 20 px.
- **Perspective cards and strips.**
- **Rounded video cards:** corner radius about 30 px, a thin dark margin, a tiny "Pc Build" label top-left inside.
- **The carousel:** the next card pushes in from the right, the big number travels *with* its card, and the row
  re-flows narrower as cards are added.
- **Before/after:**
  - The old card turns B&W and keeps stuttering at 2 fps; the new card plays smooth, in colour.
  - Readouts type on ("40 FPS").
  - A fake GPU-warning console sits over the gameplay.

**Mock UI:**
- **Browser windows:** retro Google windows popping in at every depth, turning into red 404 windows.
- **SYSTEM CRASH:** grey retro OS dialog bars.
- **Face reticle:** white corner brackets with a blinking translucent cyan box.
- **Caption brackets:** corner marks around the pixel-font line.
- **Label boxes:** the black "sold" box.
- **Highlight sweep:** a box running over the found headlines.
- **The neon stock line.**

### F. Camera (measured from frame to frame; `img/device_camera_type.jpg`)

| Move | Frames | Curve |
|---|---|---|
| Boardroom push | 192–197 | ×1.157, 1.334, 1.387, 1.426, 1.455, hold: **+46% in 5 f, 73% of it in the first 2** (expo-out) |
| "FIRING" push | 740–753 | +4.5%, +8%, then +3.5% falling steadily to +1.4% a frame: **+43% in 13 f** (ease-out) |
| Tony Stark push | 812–817 | +16%, +7%, +4%, +3%, +2%, then hold, with a −1° roll |
| Hacker pull | 441–449 | −8%, −16%, then −0% to −4% a frame, settling at 0.69 by f449, roll +1.5° |
| "53 Million" pull | 70–77 | −4%, −3.5%, −2%, −1.5%, −3%, −0.2%: −14% |
| Skydive pull | 1325–1331 | about −3% a frame for 5 frames, then hold: −18% |
| News card | 1282–1299 | **pull back to 0.49 in 5 f, hang 3 f, then accelerate in** (+0.4% → +13% a frame) and keep going into the next shot |
| Mascot pan | 466–479 | **accelerates** 11 → 92 px a frame into the slice wipe |
| "At first" exit | 936–942 | **accelerates** up: 19, 26, 36, 50, 78, 152 px a frame |
| Bike plate | 392–399 | slides up about 64 px a frame for 7 frames, then **stops dead** |

Graphic scenes hold the camera still between arrivals. Every move is expo-out (arriving) or expo-in (leaving), with no
overshoot. The word ring rotates as it pulls back. Depth of field: near words, cards and windows are blurred. The ring
racks out of focus (f1274–1281). The news card is shot like a physical object: soft edges, focus falloff, colour
fringes.

### G. Captions: nine systems, one rule

Words appear **on or up to 0.2 s before** the spoken word ("That's" 0.20 s early, "billion" 0.13 s, "completely"
0.19 s, "Yet" 0.22 s), never late. They clear at phrase ends.

1. **Spread line:** small white grotesk, 30–54 px letters, one word per spoken word, appended left to right with wide
   gaps. At mid-height, or along the bottom edge in the card section. The most common system.
2. **One word centred**, each replacing the last (Tony Stark, f816–828).
3. **Big glyph + small spoken labels:** "2 FPS" with "two frames per second" under it; "sold **53 Million** copies";
   "That's **4.7 billion** dollars."
4. **Typed on:**
   - "porting", about a letter a frame, shrinking as it types;
   - blackletter, about 2 frames a letter;
   - code words in syntax colours that backspace;
   - a pixel-font line inside corner brackets.
5. **Decoding scramble** behind a moving light bar ("THEY WERE TOO LATE.").
6. **Font cycling:** one line goes blackletter → dot-matrix → pixel → condensed (f481–518).
7. **Hero words:** full-width or full-height, behind the subject ("November 19th" is 1,864 px wide).
8. **Highlight sweep** over found text (the headline flip-book).
9. **Radial ring** of words around a logo (f1251–1281).

### H. Time

- Graphic stretches animate **on twos**: f310–391 and f774–811 alternate new and repeated frames.
- Footage plays on ones.
- Typed lines **hold perfectly still** between keystrokes (f287–308, f611–678, f1446–1467).
- Strobes run on ones.
- The B-roll **drops to ~2 fps** to act out "a broken slideshow" (f960–1061).

### I. Texture (`img/texture_01…10.jpg`)

**No grain anywhere:** noise σ = 0.00 on flat paper, black and navy, and held frames are identical. The texture is all
digital:
- **Pixel mosaic:** about 24 px blocks, posterised to 4–5 tones, with a sparse grid of dark dots (f1–12). Pixel-block
  builds and dissolves on type and images (f151, f187–189, f446, f1345).
- **1-bit dither / stipple:** the hacker, clones, skull, skull wallpaper, negative (f758), crash face (f1381), and the
  explosion (orange palette, f273).
- **Halftone dots:** the rings (f600) and dot panels (f1364). **Pixelated RGB split** on the T2 logo (f212–220).
- **Pixel-stepped mattes and outlines** (§2D).
- **Optics:**
  - depth of field on cards, windows and headlines;
  - blue/orange colour fringes on blurred text;
  - glows: neon outlines, the light bar, code words, end captions.
- **Vignette:** on paper the corners are 191 against 237 at the centre (−19%). Dark scenes are lit from the centre
  (end 9 vs 27; code 13 vs 37; navy 23 vs 35).

**Grounds:**

| Ground | Colour |
|---|---|
| Black | #08090B |
| Warm paper | #F0EFEB |
| Navy | #1A1E27 |
| Code black | #0B0F10 |

### J. Type families

| Use | In the reel | Our option (free unless noted) |
|---|---|---|
| Captions, numbers, most hero words | bold grotesk (Helvetica Neue / Neue Haas Grotesk) | Helvetica Neue if licensed, else Inter / Inter Tight |
| "209", "INSTEAD" | super-condensed heavy grotesk (Druk-like) | Druk XX Condensed (paid), or Anton / League Gothic |
| "GIGABYTE", "FIRING" | extended wide grotesk | Archivo Expanded (our house face), or Druk Wide (paid) |
| "Relentless Modders" | condensed serif | Instrument Serif (house face) |
| "Leaker" | bold italic serif | Instrument Serif Italic |
| "Ripped a massive" | blackletter | UnifrakturMaguntia |
| Dot-matrix line | LED dots | Doto |
| "all because of one", "3000", "404" | bitmap pixel font | Silkscreen, Pixelify Sans, Press Start 2P |
| "[Main Executable file]", "THEY WERE TOO LATE." | monospace | JetBrains Mono, IBM Plex Mono |

### K. Colour

Accents, each used for one scene only:

| Accent | Colour |
|---|---|
| Cut-out outline, yellow | #EDCA17 |
| Cut-out outline, cyan | #1794C6 |
| Chart line, rising / falling | #1DE51F / #C60B1C |
| Code text, green / blue / orange | #4FB382 / #277F97 / #BE7F2D |
| "404" windows | #661011 |
| Light bar | #5B84CE → #E152AA → #EFA36F |
| Rockstar badge glow | #CE7730 → #BA4489 |
| Xbox green | #78F810 |
| GTA VI fill | #D94D8C / #EE8B3D / #335A9B |

Everything else is white type on black, or black type on paper.

---

## 3. Sound (`img/sound_timeline.jpg`)

- **Voice:** −17.3 dBFS RMS, steady, 2.7 words a second. Pauses only between sentences; the longest is 1.26 s
  (50.42–51.68).
- **Music:** a 112.35 bpm electronic / glitch-hop bed (beat every 0.534 s), steady tempo the whole way.
  - Measured on the drum stem: drums, bass and other each about −36 dBFS, about **18–20 dB under the voice**.
  - Louder in the second half (−26 to −30 from 40 s).
  - Tech-house flavour in the first 3 s.
- **Stops:** the bed drops to −53 dB at **37.8–38.65 s** (after "They were too late."), a 0.85 s silence, before "At
  first". A short tail drop at 60.9 s.
- **SFX** (from the music-and-SFX stem): sparse and quiet, always on a picture event.

| Time | Event | On screen |
|---|---|---|
| 0.00 | reverse swell + glitch tick | the hook |
| 13.55 | whoosh | the white inversion |
| 18.59 | boom (the loudest low hit, −20 dB) | the "Leaker" card |
| 22.97 | 0.75 s swell | into the VI |
| 29.52, 29.84 | whooshes | shatter, then the windows |
| 31.97, 32.87 | whooshes | "3000", "DMCA" |
| 39.28 | hit | the card rising |
| 39.94 | swell | – |
| 44.38 | stab | the carousel |
| 57.26–57.55 | glitch / typing | the crash creature |
| 59.46 | hit | the end words |
| 60.36 | sub drop | "weeks." |

- **Sync:** cut to the **voice**. 39 of 52 picture changes are within 200 ms of a word start; beat alignment is at
  chance level.
- **Master:** −14.1 LUFS integrated, −0.5 dBTP.

## 4. Why it works

1. **You see every noun as you hear it.** Each fact gets a literal picture or graphic on its own word (53 million →
   headlines, billion → money, Take-Two → its logo and share price, army → clones, 3,000 → the number). So 2.7 words a
   second stay readable.
2. **Continuity makes 50 devices feel like one move.** Elements are born from what is already on screen (§2B), and
   exits accelerate into the next arrival, so a minute of constant change never feels like a slideshow.
3. **Contrast of rhythm:**
   - 2–5-frame flip-books and 1-frame strobes against perfectly still typed lines on black;
   - a 0.85 s silence before the turn ("At first");
   - footage that acts out the words (the 2 fps slideshow).
4. **A tight palette:** two grounds, white type, one accent a scene. That keeps the chaos coherent.

---

## 5. Recipe: this style for the Palmer Luckey edit

The Palmer voiceover (`palmer-luckey/vo_lines.tsv`, 29 lines, 79.8 s) has the same shape: a provocative hook, a chain of
facts each wanting its own picture, logos and numbers, a twist. Footage picks come from `palmer-luckey/CATALOGUE.md`.
GTA frame references point at the device to copy.

| Line | Words | Device (GTA frames) | Footage / assets |
|---|---|---|---|
| L01 | "This is the most dangerous man in Silicon Valley," | **Hook**: a pixel-mosaic, posterised, dithered portrait resolving to clean while the words build with glitch blocks (f1–23); "dangerous" as the hero word | 60 Min US 1:23.7 studio portrait (Hawaiian shirt, Roadrunner, black ground) |
| L02 | "…walks into the Pentagon dressed like he's headed to the beach." | **Colour cut-out, yellow stepped outline, B&W plate, type behind him** (f97–119): Palmer walking, "Pentagon" behind | Circuit 8:09 Pentagon → TED 0:03–0:07 full body |
| L03 | "Flip-flops, shorts, Hawaiian shirt." | **Selection box grows a photo out of each word** (f84–99), three times, a click each | 60 Min US 10:18.6 floor sign; TED 2:10 full body; 60 Min AU shirt close-up |
| L04 | "Facebook fired him at 24." | **Headline flip-book with a highlight sweep** (f40–69) across "Fired" | **Need**: 8–12 headline screenshots that all show "fired Palmer Luckey" (CNET is in Circuit 5:51) |
| L05 | "Now his weapons company is worth 61 billion dollars." | **Money flip-book + typed number + stretched "billion"** (f121–179), exit by the bend warp | Option A: money macro shots (need stock). Option B: the hangar doors opening on the Fury (Anduril 16 s) |
| L06 | "So how does a kid who fixed broken iPhones…" | **Face-tracking reticle with the cyan box** (f469–479) on the teenage photo; a 1-bit pixel iPhone icon | 60 Min US 7:43.5 workbench photo (gap: no iPhone repair footage) |
| L07 | "…end up building fighter jets for the most powerful military on earth?" | **White silhouette matte of the next shot, then the shot inside its shape, then a pixel dissolve** (f181–189) | Anduril 16 s, the Fury head-on with the US flag |
| L08 | "His name is Palmer Luckey." | **"November 19th" device**: cut-out with outline, **name behind his head**, exit triplet negative/desaturated/white (f412–440) | Jake Paul 0:50.8, arms up |
| L09 | "At 17, he decides every VR headset on the market sucks," | typed "17"; **1-bit dithered old VR helmets** (f316–343) | Circuit 7:21–7:27 old VR illustration and simulator |
| L10 | "…builds his own in his parents' garage, Oculus Rift." | **A dot builds the logo** (f865–888) for Oculus, blooming into light; "garage" as a spread word | WSJ 1:32.5 bench, the Rift sketches |
| L11 | "At 21, Zuckerberg buys the whole thing for 2 billion dollars." | **Screen-to-graphic match cut with stats** (f192–225): Facebook logo on paper, "Price $2 B", "Date 25 Mar 2014" | WSJ 1:37 "Facebook buys Oculus for $2 Billion" card; Circuit 5:33 Zuckerberg in the Rift |
| L12 | "That's where the story was supposed to end." | **Cover wall, each card landing white first** (f226–247): the magazine covers; then **the music stops** for ~0.8 s on "end" (like 37.8 s) | 60 Min US 8:06.5 covers (TIME, Forbes, Popular Mechanics) |
| L13 | "Twenty-four, rich, a couple of Lambos, never work again." | **Rounded cards carousel** (f943–1221), one toy per card with labels | Autopia car, Humvee, patrol boat, eVTOL (gap: no Lamborghini) |
| L14 | "But instead of retiring to a beach," | **"INSTEAD" slit to full-frame letters with the beach footage inside** (f1343–1360) | Circuit 5:03 palms at sunset |
| L15 | "…takes his flip-flops into the Pentagon and starts building weapons." | **Boiling cyan cut-out** (f1325–1342), then a **vertical-slice wipe** with an accelerating pan (f466–482) into forge sparks | DIB fireside photo; Iron Man cave 0:11–0:13 |
| L16 | "He names the company Anduril," | **The logo grows inside the letters, an ink blob eats the type** (f531–554) | the Anduril logo (vector) |
| L17 | "…the sword from Lord of the Rings that was broken and forged again." | **"broken" erodes into blocks** (f257–263); a **VFX element that becomes footage** (f269–285): sparks, then molten metal | Iron Man cave 0:17 / 0:21.8 (gap: the sword itself) |
| L18 | "Built drones that hunt on their own." | **Dithered stock explosion, then the real strike** (f269–285) | Bolt 2:00.5–2:07, the pickup explodes |
| L19 | "Towers that never sleep." | **Reticle + data bars** (f441–479) on a night Sentry | Sentry at Calexico photo; montage 2 0:01.3 |
| L20 | "Fighter jets with no pilots." | **Wide hero type behind the jet + dithered negative flip** (f736–783) | Jake Paul 0:24.8 Fury taxi and flight |
| L21 | "And one brain running all of it." | **Globe icon with halftone rings** (f592–610), then the **code-bracket line** "[Lattice]" in syntax colours (f611–678) | WSJ 1:56–2:06 Lattice graphic |
| L22 | "Silicon Valley hated it," | **Browser-window storm turning to red errors** (f702–735), using protest headlines | Circuit 14:51 protest; Bloomberg/Google headlines |
| L23 | "but Palmer didn't care." | **One word centred at a time** (f812–828) over the shrug | 60 Min AU 10:39 |
| L24 | "…toe to toe with Lockheed, Boeing and Northrop Grumman." | **Three-card carousel** (f1074–1221), one prime per card | 60 Min US 6:39.8 logo card; the logos (vector) |
| L25 | "And guess what? He beats all of them." | **Skull-swallows-clones device** (f344–361): the Anduril logo with yellow → orange → red echo trails sweeps over the three logos; then the Fury under the flag | 60 Min US 11:37–12:18 |
| L26 | "Peter Thiel's Founders Fund backed the company" | **Floating news card that dives into its photo** (f1282–1325) | Circuit 9:15 Thiel with cash; a Founders Fund headline (need) |
| L27 | "and military contracts started rolling in." | **1-bit pixel icons storm on paper** (f784–811) + **pixel number** (f758–783) | Circuit 10:45 factory floor; Bloomberg contract headline |
| L28 | "And Zuckerberg?" | **Strobe inversion** (f78–81) + one centred word | 60 Min US 8:38 Zuckerberg under the Oculus Go |
| L29 | "He came back to build military headsets with him." | **Glowing spread words on black, held to the end** (f1426–1467) after the EagleEye shots | TED 5:28.4 EagleEye; night-vision demo |

House rules from the master prompt still apply:
- three risers at most;
- the same SFX across versions;
- clicks when frames land;
- impacts only on the big reveals;
- no "glow ting" on name reveals.

### Building it in HyperFrames

- **Image effects** are shader passes on media layers:
  - pixel mosaic with a stepped block size;
  - posterise, ordered/Bayer and error-diffusion dither, threshold;
  - halftone dots, pixelated RGB split, colour negative.
- **Cut-outs** are mattes made locally (background removal / SAM). The outline is the matte dilated, pixelated and
  filled; "boil" re-seeds the dilation every frame.
- **Stepped motion** uses GSAP `steps()` or hold keyframes. Graphic scenes are put on twos by quantising their time to
  1/12 s. Flip-books are image sequences.
- **Render** at 1920×1080, 24 fps, like the reference.

---

## 6. What I need to build the Palmer edit in this style

**Already in hand.** In the Drive folder "Palmer Lucky" (see `palmer-luckey/CATALOGUE.md`):
- footage for every line, with gaps or stand-ins on L05, L06, L10, L13, L17, L25, L26 and L29;
- the voiceover (`Palmer luckey.mp3`, 79.8 s);
- 139 photos.

The files aren't in this cloud session, so I'll download them again. The one broken file
(`Anduril - The Startup Reshaping Geopolitics.mp4`) needs re-uploading.

**Missing pictures** (the catalogue's gaps, plus what this style adds):

| For | Need |
|---|---|
| L04 headline flip-book | 8–12 real articles that all show "fired Palmer Luckey": links are enough, and I'll screenshot them in light and dark mode |
| L05 money flip-book | macro money footage (stock), if you want it exactly like the GTA reel; otherwise the hangar reveal |
| L06 | an iPhone-repair clip (hands, tiny screws, a cracked screen) |
| L13 | a Lamborghini shot, or agree to use his Autopia car, Humvee, boat and eVTOL |
| L17 | the sword (Narsil reforged as Andúril, *The Return of the King*): a still or a clip |
| L26 | a Founders Fund headline or logo |
| L29 | the Meta × Anduril announcement (a headline or logo) |
| Effect hand-offs (L17, L18) | an explosion, fire and sparks on black or with alpha (stock), and a light-leak / flare pack |

**Logos** (transparent SVG or PNG, or tell me to fetch the official ones):
- Anduril (symbol and wordmark);
- Oculus (2014 era), Facebook (2014 wordmark), Meta;
- Lockheed Martin, Boeing, Northrop Grumman;
- Founders Fund;
- optional: Lattice, U.S. Air Force, TED.

**Sound:**
- **Music:** a 110–115 bpm electronic / glitch-hop bed that can stop dead for about 0.8 s. A file, Epidemic Sound
  through your connector, or I shortlist three.
- **SFX:** where your `real-sfx` libraries are (whooshes, reverse swells, glitch ticks, clicks, camera shutter, booms,
  sub drops). Otherwise earshot and CC0 sounds.

**Fonts:** if you own Helvetica Neue / Neue Haas Grotesk or Druk (Condensed, Wide), send the files. Otherwise I'll use
free stand-ins: Inter, Anton or League Gothic, Archivo Expanded, Instrument Serif, UnifrakturMaguntia, Doto, Silkscreen
and JetBrains Mono.

**Decisions:**
1. **Length.** The reference is 61 s; your voiceover is 79.8 s. Keep it all (about 29 devices), or trim to about 60 s?
2. **Frame rate.** 24 fps like the reference, or 30 like your other edits?
3. **Palmer's own soundbites** (catalogue §3): cut them in, or voiceover only like the reference?
4. **The number on screen.** The script says $61 billion; the folder's only figure is WSJ's $8.48B (2023). Which
   number do we show?
5. **Outline colour.** Yellow, then cyan, as in the reference, or one colour throughout?

**What I make myself, without your input:**
- every type animation;
- the pixel, dither, halftone, glitch and negative effects;
- strobes and matte flashes;
- cut-out mattes and stepped outlines;
- cards, carousels and mock UI (selection boxes, reticles, browser and error windows, crash dialogs, consoles);
- neon lines, glows and light bars;
- 1-bit pixel icons;
- the word ring;
- all camera moves.
