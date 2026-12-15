# Reference analysis for L11–L29 (second pass, frame by frame)

The user's rule for this pass:

- The MuhammadAli reel (https://www.instagram.com/reel/DgGB0i9znBM/) is the reference **purely for typography**.
- The XLIDES reel (https://www.instagram.com/reel/DgaMJS5TfRB/) is the reference **for the B-roll and everything behind the words**, including the opening cut-out animation. That animation is rebuilt with the user's Zuckerberg image.

Standing rules (saved to HyperFrames memory):

- **Videos only.** The one exception is an image the user supplies, here the Zuckerberg image. No photos, and no documentary photos with a pan or zoom.
- **No money B-roll, ever.**
- **No artificial zoom or pan, and no zoom-blur whips, on B-roll.**

## 1. MuhammadAli reel: typography only

The file is a Premiere screen recording. The edit is the program monitor (1080×608 inside the 1080×1920 recording) at 29.97 fps. It carries 24 fps content: every fifth frame repeats while things move. Measured at 1920 wide:

| | |
| --- | --- |
| Face | A clean grotesk; Inter Regular matches its ink ("licensing" = 427×107 px = Inter 118 px). |
| Colour | #DFDFDF, never pure white. |
| Halo | A broad soft white glow: brightness 59 → 40 → 27 → 15 → 6 at 4, 18, 36, 71 and 124 px from the letters. |
| Entrance | Exactly **one** bloom frame, then the word is sharp ("In" f1→f2, "2018" f3→f4, "Muhammad" f9→f10, "Ali" f18→f19, "the" f30→f31, "NBA" f33→f34). The bloom frame is a **solid, overexposed white bar the size of the word**, with soft edges and a wide glow. The letters are not readable in it. That pop is the "low-frame-rate" look. |
| Timing | Each word lands one frame before it is spoken. |
| Exit | The whole phrase disappears on a hard cut, often at a footage cut. A phrase holds across footage cuts. |
| Layout | Words spread over left, centre and right ("licensing … deals"), or run on in one line. Names run together ("MuhammadAli", "theNBA"). People's names can also stack in two lines centred on the person ("Gary / Vaynerchuk", "Scooter / Braun", the second line smaller). |
| Black frames | Connecting words sit alone on black ("with", "since", "licensing deals"), at the same size. |
| Opening | A 3×3 grid of thin white lines on black. The cells fill one per frame with different video clips, while "In" and "2018" bloom in the centre. Then a motion-blurred push into one cell, full frame. |
| Cut devices | A one-frame inverted cyan glitch box over a word (f29, "MuhammadAli"); 2–3-frame negatives. |
| Footage under the words | It keeps moving and cuts every 3–4 frames in bursts ("Scooter" over four different Scooter Braun videos in half a second). The words hold still on top. |

**Second reference (https://www.instagram.com/reel/DgieC1bTTP_/, 24 fps)**

- **Big key words:** 250 px-class semibold. The first frame is a bright horizontal streak with a red fringe. The word slides about 400 px left, decelerating and sharpening over about 5 frames, then keeps drifting.
- **Small words:** they use the same one-frame bloom.

## 2. XLIDES reel: B-roll, backgrounds, transitions

The file is 1916×1078 at a true 18 fps, 59.8 s and 1077 frames. Picture changes come about every 0.5–1.5 s, and bursts of 2-frame shots (0.11 s) mark key beats.

### The opening (0–2.33 s, "This guy was called the godfather…"), frame by frame

- **f0:** the portrait (an AI "Godfather" image of the man in a leather chair, dark room, blinds, smoke at the bottom), framed tight.
- **f1–f5:** the picture pulls back. The man and his chair flash solid glowing white on f1, f2, f4 and f5; f3 is normal. A white name label types in at the left of the subject: "Kanwal Rekhi" in black on a white box, "American businessman" smaller on a second box. About two letters a frame, then one; complete on f6.
- **f0–f24:** one continuous pull-back about the frame centre, scale(t) = 0.585 + 0.415·e^(−t/0.28 s). The label rides with the picture.
- **f17–f23:** a rough white paper border, about 20 px, like a hand-cut sticker, draws on around the man and the chair, starting at the chair's right side.
- **f25 (1.39 s):** a hard punch-in, ×1.645. The man is large and right of centre, the room behind him is blurred, the cut-out stays sharp, and the label is larger at the lower left.
- **f25–f40:** the picture slides 470 px left, easing out (τ ≈ 0.3 s); the label slides off the left edge.
- **f41:** a negative frame of the whole picture.
- **f42:** a negative zoom-blur into the head, cutting to the next shot.

### Through the rest of the reel

- **Footage:** almost all real video: the subject's interviews and talks, archive black-and-white city film, stock (factory robots, server racks, the globe, code, handshakes), and famous people's stage talks. Their few photos are framed as cards.
- **Black-and-white:** archive and some interviews are black-and-white; the rest is natural colour.
- **Vignette:** some footage is vignetted in the reel. **Not used here:** the user wants no dark oval anywhere.
- **Cards:**
  - a shot shrinks into a framed card on black and leaves upward while the next rises from below;
  - a small card grows from the centre to full frame;
  - photo cards on black have rough white edges, and dim cards wait at the sides;
  - black-and-white portrait cards assemble into a row on light grey (#ECECEC).
- **Transitions:** hard cuts, plus:
  - one- or two-frame white-silhouette flashes of the person (glowing white matte);
  - one- or two-frame negatives;
  - rack-focus blur (defocus out, cut, focus in);
  - an iris wipe of white rings;
  - a white flash frame.
- **Name labels:** white boxes with black tight grotesk, typing in ("after that", "Indian entrepreneurs|", "Ben Rekhi"). They invert in a negative frame.
- **Montages:** quick ones under one held word. Kanwal videos at 2 frames each; archive clips at about 5 frames each under a fixed "1993"; vintage Silicon Valley clips under "Silicon valley". **Lengths vary; they are never all the same.**
- **Overall:** text-only beats on plain black, the corner watermark, and fine grain.

## 3. What the rebuild takes from each

| From | Used for |
| --- | --- |
| MuhammadAli reel | Every caption: font, colour, halo, the saturated one-frame bloom, slots, run-on names, words on black. |
| Second reference | The three big slide-in words. |
| XLIDES reel | The Zuckerberg cut-out opening (exact moves and timing at its 18 fps cadence), name labels, cards on black, white-silhouette and negative flashes, rack focus, varied-length video bursts, plain black text beats, black-and-white archive look. |
| User's drives | Palmer videos, Anduril films, the Jamie Dimon / Larry Fink cinematic clips. Textures and overlays from "Overlays repo", "texture element" and "halftone textures". |
