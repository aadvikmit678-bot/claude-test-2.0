"""v15: the effects' event list, one line per thing seen (v15 timeline, seconds), for Real SFX's from_cues.py.

The user on v14: "Why have you added a lot of whoosh, whoosh, whoosh? Wherever there are flashes, typography is a bit
different, or wherever there are flashes or something comes, I want clicks, clicks, ticks, flicks. Add Mark Zuckerberg
with time ... I want you to put SFX for the captions also in specific scenes ... the typewriter part at less volume ...
In the starting, you have added a lot of whoosh ... The typography, too, has no SFX only ... you don't want to fill the
whole typography with SFX, but still, it lacks depth. The cinematic SFX that I'm talking about: flashes, camera
flashes, clicks." So, in v15:
- no whooshes but one (the reviewer: a swoosh on the photo wall's slide in the VR video); a card that slides in
  gets a short flick
- every flash, white frame and negative frame: a camera flash; a photo that appears or turns black and white: a
  shutter
- caption lines: a click on the words that carry the line (not "the", "a", "of"), panned a little toward where the
  word sits; glowing words, logos, numbers and name lines: a digital tick; type that is typed (the name tags, "Andur",
  "B o l t"): keystrokes on the frames the letters appear
- "That's where the story was supposed to end": a real typewriter under each line as it decodes, quiet
- risers only into the six big moments (DANGEROUS, the dollar, the VR reveal, Oculus, "weapons", "We beat all of
  them"); hits and low thumps under the hero words
The reviewer's Frame.io notes on v14 (f.io/V1Gyfs5q), which the user asked for too: start on a camera flash; a
glitch on DANGEROUS; a mechanical sound on the Facebook match cut; fast clicks on the iPhone photo match cut; a
swoosh on the movement; UI sounds on the glowing figures; a better riser and an impact on the blast; a riser with
an impact at the end.
Times are the frames the things appear on, read off the v15 draft (all frames at 24 fps where it matters, 12 fps
elsewhere), the flash frames measured (a frame much brighter than both neighbours) and the voice's word times.

    python3 -I tools/sfx_events.py > OUT.json
"""
import json
import os
import sys

EV = []


def ev(t, kind, g=1.0, note='', **x):
    """x: extras applied to the cue after from_cues (pan, max_dur, anchor, highpass)"""
    e = {'t': round(t, 3), 'type': kind, 'g': g}
    if note:
        e['notes'] = note
    if x:
        e['x'] = x
    EV.append(e)


def line(words, kind='click', g=0.45, span=(-0.3, 0.3)):
    """words of one caption line: [(t, word)], panned across the line from left to right"""
    n = len(words)
    for i, (t, w) in enumerate(words):
        p = span[0] + (span[1] - span[0]) * (i / (n - 1) if n > 1 else 0.5)
        ev(t, kind, g, f'"{w}"', pan=round(p, 2))


def keys(times, g=0.4, note=''):
    for t in times:
        ev(t, 'key', g, note)


# ---- the hook: "This is the most DANGEROUS man in Silicon Valley"
ev(0.042, 'flash', 0.85, 'the film starts on a camera flash (the reviewer): the mosaic and the white pixel frame')
ev(0.042, 'hit', 0.45, 'a deep hit under it')
ev(0.125, 'ticks', 0.4, 'the mosaic resolves', max_dur=0.2)
ev(0.417, 'click', 0.55, '"is"', pan=0.25)
ev(0.542, 'click', 0.5, '"the"', pan=0.25)
ev(0.625, 'glitch', 0.4, 'the white glitch block')
ev(0.708, 'click', 0.55, '"most"', pan=0.25)
ev(0.875, 'riser', 0.65, 'into DANGEROUS')
ev(0.875, 'hit', 0.8, 'DANGEROUS', max_dur=0.7)
ev(0.875, 'glitch', 0.7, 'DANGEROUS flickers on, off, on (the reviewer: glitch sfx)', max_dur=0.22)
ev(1.542, 'glitch', 0.45, 'the "man" bar, the grey block, the grey frame')
ev(1.708, 'flash', 0.8, 'the white frame')
ev(1.958, 'tick', 0.6, '"Silicon Valley" in its boxes', pan=0.15)
ev(2.958, 'flash', 0.75, 'the strobe: white')
ev(3.042, 'flash', 0.55, 'white again: "and"')
# ---- and he walks into the Pentagon
ev(3.896, 'tick', 0.55, '"Pentagon"', pan=0.25)
# ---- dressed like: the grid builds like a burst of press cameras
ev(4.604, 'flash', 0.7, 'the grid: "dressed" flashes in')
ev(4.688, 'shutter', 0.5, 'a cell')
ev(4.812, 'shutter', 0.45, 'a cell')
ev(4.896, 'flash', 0.55, '"like"')
ev(4.938, 'shutter', 0.4, 'the last cell')
ev(4.979, 'flash', 0.7, 'the rectangle flash into the beach')
# ---- he's headed to the beach
ev(5.646, 'tick', 0.5, '"beach"', pan=0.3)
# v17: the picture behind the line in three versions (tools/scenes2.py BEACH_STYLE). The line and its sounds stay
# v16's in all three (the flash into it: the white panels in the squares); the moves of each version get theirs
BEACH_STYLE = os.environ.get('BEACH_STYLE', 'squares')
if BEACH_STYLE == 'squares':
    ev(5.354, 'bflick', 0.45, 'the whip pan to the top-right square (f129)')
    ev(6.062, 'bglitch', 0.4, 'the negative block down the beach (f146)')
    ev(6.479, 'bglitch', 0.4, 'the smeared glitch out (f156)')
elif BEACH_STYLE == 'split':
    ev(5.396, 'bflash', 0.6, 'the negative frame: the frame divides (f130)')
    ev(6.396, 'bflick', 0.45, 'the strip opens at the seam (f154)')
# ---- Flip-flops, shorts, Hawaiian shirt: the cards
ev(6.688, 'flick', 0.55, 'card 1 rises')
ev(6.771, 'thump', 0.4, '"Flip-flops" lands')
ev(6.771, 'click', 0.5, '"Flip-flops"')
ev(7.104, 'flick', 0.5, 'card 2 slides in')
ev(7.604, 'click', 0.5, '"shorts"', pan=0.2)
ev(7.771, 'shutter', 0.45, 'card 1 turns black and white')
ev(7.979, 'flick', 0.5, 'card 3 slides in')
ev(8.188, 'click', 0.5, '"Hawaiian"', pan=0.3)
ev(8.354, 'shutter', 0.4, 'card 2 turns black and white')
ev(8.604, 'click', 0.5, '"shirt"', pan=0.3)
# ---- Facebook fired him at 24
ev(9.229, 'tick', 0.6, 'the Facebook logo lands')
ev(9.292, 'glitch', 0.45, '"Facebook" glitches over it')
ev(9.542, 'flash', 0.75, 'the white frame, the grey logo')
ev(9.625, 'click', 0.5, 'the blue logo on black')
ev(9.792, 'ticks', 0.45, 'the headlines flick by', max_dur=0.8)
ev(10.708, 'mech', 0.6, 'the match cut lands on "fired": a slide projector clacks (the reviewer: mechanical sfx)')
ev(10.708, 'thump', 0.35, 'under it')
ev(11.167, 'flash', 0.8, 'white: "Now,"')
# ---- Now his weapons company is worth $61 billion dollars
ev(11.458, 'ticks', 0.4, 'the picture builds in blocks', max_dur=0.25)
ev(11.792, 'shutter', 0.4, 'the photo: Palmer')
ev(11.958, 'click', 0.5, '"weapons"', pan=-0.3)
ev(12.125, 'shutter', 0.4, 'the photo: the Anduril sign')
ev(12.542, 'flash', 0.55, 'the negative jet')
ev(12.875, 'click', 0.45, '"worth"', pan=0.25)
ev(12.958, 'shutter', 0.4, 'the photo: the explosion')
ev(13.042, 'tick', 0.6, '"$61"', pan=0.25)
ev(13.583, 'tick', 0.55, '"billion"', pan=0.25)
ev(13.958, 'riser', 0.75, 'into the dollar')
ev(13.958, 'flash', 0.8, 'white: the dollar bill')
ev(13.958, 'hit', 0.6, 'the dollar bill')
ev(14.375, 'glitch', 0.5, '"dollars" pixelates in')
ev(14.542, 'thump', 0.45, '"dollars" settles')
# ---- So how does a kid who fixed broken iPhones for pocket money
ev(15.896, 'tick', 0.55, '"kid" glows', pan=0.1)
ev(16.562, 'click', 0.45, '"broken"', pan=0.0)
ev(17.021, 'shutter', 0.5, 'the iPhones photo')
# the reviewer: "fast clicks for matchcut sfx": every photo that changes in place (frames 413, 415, 417, 427, 439)
for t_ in (17.208, 17.292, 17.375, 17.792, 18.292):
    ev(t_, 'click', 0.5, 'the photo changes', pan=0.3)
ev(17.458, 'flash', 0.75, 'white: "for"')
ev(17.604, 'click', 0.45, '"pocket"', pan=-0.1)
ev(17.958, 'flash', 0.6, 'the negative')
ev(18.042, 'click', 0.5, '"money"', pan=0.1)
# ---- end up building FIGHTER JETS for the most powerful military on earth
ev(18.688, 'click', 0.45, '"building"', pan=0.2)
ev(18.979, 'flash', 0.6, 'the negative jet')
ev(19.062, 'hit', 0.8, 'FIGHTER (its tail ends before "jets")', max_dur=0.45)
ev(19.438, 'hit', 0.6, 'JETS')
ev(19.562, 'glitch', 0.45, 'the dithered negative', max_dur=0.2)
line([(20.146, 'powerful'), (20.646, 'military')], g=0.42, span=(0.05, 0.3))
ev(20.729, 'flash', 0.65, 'the negative flash')
ev(21.229, 'click', 0.45, '"on", the globe', pan=-0.15)
ev(21.604, 'flash', 0.45, 'the rings flash')
ev(21.729, 'flash', 0.6, 'the rings go white')
ev(21.958, 'riser', 0.8, 'into the reveal')
# ---- the user's VR video: no boom on the name (their note on v13), clicks and ticks on its type
ev(21.958, 'hit', 0.85, 'the VR video opens on white')
ev(21.958, 'flash', 0.6, 'its white frame')
ev(22.083, 'glow', 0.45, 'Palmer appears with his glowing outline')
ev(22.15, 'click', 0.42, '"His name"', pan=-0.3)
ev(22.833, 'tick', 0.55, '"Palmer" lands')
ev(23.25, 'tick', 0.5, '"Luckey"')
ev(23.667, 'flash', 0.7, 'the blue negative')
ev(23.75, 'glitch', 0.5, '"Palmer Luckey" splits')
ev(23.833, 'shutter', 0.5, 'the photo card')
ev(23.917, 'click', 0.45, '"At 17"')
ev(24.25, 'shutter', 0.35, 'a photo')
ev(24.583, 'shutter', 0.35, 'a photo')
ev(24.833, 'shutter', 0.35, 'a photo')
ev(25.271, 'click', 0.42, '"every VR headset"')
ev(26.833, 'tick', 0.55, '"sucks"')
ev(26.833, 'thump', 0.35, 'under "sucks"')
ev(27.417, 'flick', 0.45, 'the card goes')
ev(27.583, 'shutter', 0.45, 'the workbench photo')
ev(27.708, 'click', 0.4, '"builds"')
ev(28.208, 'swoosh', 0.45, 'the wall of photos slides in (the reviewer: swoosh sfx on movement)')
ev(28.875, 'click', 0.42, '"garage"')
ev(29.583, 'riser', 0.55, 'into the headset')
ev(29.583, 'shutter', 0.55, 'the headset photo')
ev(29.583, 'hit', 0.45, 'the headset')
ev(29.792, 'tick', 0.55, '"Oculus"')
ev(30.042, 'tick', 0.55, '"Rift"')
# ---- At 21, Mark Zuckerberg buys the whole thing for $2 billion (their clip): the name tag typed in time
ev(30.979, 'glow', 0.6, 'the cut to him, "At 21": his white silhouette glows (the reviewer: ui sfx on character glow)')
keys([31.063, 31.104], 0.4, 'the name tag types: Mark Zucke')
ev(31.146, 'glow', 0.5, 'the white silhouette again')
keys([31.188, 31.229], 0.4, 'Mark Zuckerberg, CEO of Facebook')
ev(31.896, 'tick', 0.6, '"Zuckerberg"')
ev(31.958, 'glow', 0.45, 'the white outline draws round him')
ev(32.396, 'tick', 0.5, '"buys" blooms')
ev(32.771, 'tick', 0.5, '"whole" blooms')
ev(33.083, 'tick', 0.5, '"thing" blooms')
ev(33.25, 'flash', 0.8, 'the blue negative')
ev(33.417, 'click', 0.5, '"for" on black')
ev(33.625, 'tick', 0.6, '"$2" streaks in')
ev(34.042, 'tick', 0.6, '"billion" streaks in')
# ---- That's where the story was supposed to end. (the decode, now resolved on "end.")
ev(35.333, 'tick', 0.45, 'the dot')
ev(35.625, 'type', 0.6, 'line 1 decodes (35.63-36.08): a typewriter, quiet (its loudest stroke 10 dB under the voice)',
   max_dur=0.46)
ev(36.125, 'tick', 0.35, 'the second dot')
ev(36.5, 'type', 0.13, 'line 2 decodes (36.50-37.00): the other recording, louder in itself', max_dur=0.5)
ev(37.0, 'click', 0.5, '"END." resolves')
ev(37.083, 'drop', 0.6, 'after "end." (its arrival measured 65 ms early at 37.021)')
# ---- 24, rich, a couple of Lambos, never work again (their clip)
ev(37.25, 'tick', 0.6, '"24" blooms')
ev(37.25, 'thump', 0.45, 'under "24"')
ev(38.167, 'tick', 0.55, '"rich" blooms')
ev(38.75, 'flash', 0.45, 'the small flash')
ev(39.25, 'click', 0.45, '"of Lambos"')
ev(40.021, 'flash', 0.65, 'the negative flash: "never"')
ev(40.229, 'tick', 0.5, '"work"')
ev(40.479, 'tick', 0.5, '"again": the boat')
# ---- But INSTEAD of retiring to a beach, Palmer takes his flip-flops into the Pentagon
ev(41.333, 'hit', 0.8, 'INSTEAD')
ev(41.75, 'flash', 0.6, 'INSTEAD flashes negative')
ev(42.521, 'click', 0.42, '"beach": the palms', pan=0.15)
ev(43.854, 'click', 0.45, '"flip-flops": the stage', pan=0.25)
ev(44.833, 'tick', 0.55, '"Pentagon"', pan=0.3)
# ---- and starts building (their clip) ... weapons
ev(45.417, 'flash', 0.65, 'the jet on white: "and"')
ev(45.583, 'shutter', 0.45, 'the documents')
ev(45.854, 'click', 0.45, '"building"')
ev(46.0, 'tick', 0.4, 'the blueprint')
ev(46.167, 'tick', 0.35, 'the red frame')
ev(46.583, 'tick', 0.4, 'the instruments')
ev(46.604, 'click', 0.5, '"weapons": the strike')
ev(46.75, 'riser', 0.85, 'into the blast: a long build from "Palmer takes his flip-flops" (the reviewer: better riser)')
ev(46.75, 'boom', 0.9, 'the blast: the explosion\'s first frame (the reviewer: impact sfx on blast)')
# ---- He names the company Anduril
ev(47.354, 'flash', 0.6, 'the blue negative')
ev(47.979, 'click', 0.42, '"the company": the jet')
ev(48.542, 'hit', 0.8, 'the Anduril mark')
keys([48.667, 48.708, 48.75, 48.792], 0.4, 'Anduril types')
ev(48.958, 'tick', 0.45, 'the mark in its square')
# ---- after the sword from Lord of the Rings that was broken and forged again (their clip)
ev(49.292, 'click', 0.45, '"after"')
ev(49.542, 'tick', 0.45, '"sword"')
ev(49.958, 'click', 0.45, '"from": the ring')
ev(50.125, 'tick', 0.5, '"Lord"')
ev(50.542, 'tick', 0.5, '"Rings"')
ev(50.875, 'flash', 0.7, 'the blue negative: "that"')
ev(51.125, 'tick', 0.5, '"broken"')
ev(51.708, 'tick', 0.5, '"forged"')
ev(52.125, 'tick', 0.5, '"again"')
# ---- Built drones that hunt on their own. Towers that never sleep. Fighter jets with no pilots.
ev(52.542, 'click', 0.45, '"Built"', pan=-0.3)
ev(52.75, 'flick', 0.5, 'card 1 rises')
keys([53.479, 53.729, 53.812, 54.062], 0.5, 'B o l t, typed')
ev(54.271, 'tick', 0.4, 'the Anduril tag')
ev(54.417, 'flick', 0.5, 'card 2 slides in')
ev(54.75, 'click', 0.45, '"Towers"', pan=-0.3)
keys([55.188, 55.521, 55.646], 0.3, 'the Bolt tag retypes')
ev(55.396, 'thump', 0.55, 'Sentry')
ev(55.396, 'tick', 0.5, 'Sentry')
ev(56.5, 'flick', 0.5, 'card 3 slides in')
ev(56.583, 'click', 0.42, '"Fighter"', pan=-0.3)
keys([56.938, 57.104, 57.271], 0.3, 'the Sentry tag retypes')
ev(57.354, 'thump', 0.55, 'Fury')
ev(57.354, 'tick', 0.5, 'Fury')
# ---- And one brain running all of it.
line([(58.5, 'And'), (60.167, 'it.')], g=0.42, span=(-0.2, 0.2))
ev(58.917, 'tick', 0.5, '"brain"', pan=-0.05)
ev(60.354, 'drop', 0.65, 'after "it."')
# ---- the end (their clip, Palmer's own words, ...)
ev(60.771, 'click', 0.45, '"Silicon Valley"')
ev(61.333, 'flash', 0.7, 'the negative flash: "hated"')
ev(62.354, 'tick', 0.45, '"but" blooms')
ev(62.688, 'tick', 0.5, '"didn\'t" blooms')
ev(63.021, 'tick', 0.5, '"care" blooms')
ev(63.688, 'click', 0.4, '"He"')
ev(64.438, 'tick', 0.45, '"toe"')
# (v17: Palmer's own words are placed below, on the user's metromedia.house video; "with" is no longer said)
ev(69.583, 'glow', 0.5, 'the white silhouette: Peter Thiel')
keys([69.625, 69.688, 69.75], 0.4, 'his name tag types')
ev(69.771, 'click', 0.45, '"Peter"')
ev(70.354, 'click', 0.45, '"Founders": the building')
ev(70.688, 'tick', 0.5, '"Fund" blooms')
ev(71.104, 'click', 0.45, '"backed": the Anduril building')
ev(71.354, 'tick', 0.45, '"the company"')
ev(72.292, 'flash', 0.55, 'the helicopter flashes in')
ev(72.354, 'tick', 0.5, '"contracts" blooms')
ev(73.021, 'tick', 0.5, '"started" blooms')
ev(73.688, 'tick', 0.45, '"in"')
ev(74.5, 'flash', 0.65, 'the streak: Zuckerberg')
ev(74.604, 'ticks', 0.4, 'the streak resolves', max_dur=0.15)
ev(74.771, 'thump', 0.55, '"Zuckerberg" lands')
ev(74.771, 'tick', 0.55, '"Zuckerberg"')
ev(75.938, 'click', 0.42, '"He came back"')
ev(76.229, 'tick', 0.45, '"to build" blooms')
ev(76.438, 'flash', 0.55, '"military" flashes on the visor')
ev(76.938, 'click', 0.45, '"headsets": the soldier')
ev(77.521, 'riser', 0.6, 'into the last cut (the reviewer: a riser with impact at the end)')
ev(77.521, 'hit', 0.85, 'the last cut: "him"')
ev(77.521, 'drop', 0.6, 'the fall to the end')

# The strike holds 6 frames longer (tools/timeline.py, W): the events from the after-clip on were read on the cut
# before the hold; they move by it here.
HOLD_AT, HOLD = 47.3, 6 / 24
for e_ in EV:
    if e_['t'] >= HOLD_AT:
        e_['t'] = round(e_['t'] + HOLD, 3)

# v17, the user: Palmer's own words from their metromedia.house video, with a beat before and between (tools/timeline.py,
# Q): the end after them moves by the bite's new length; the bite's own sounds are read off its picture (its clock: its
# first frame at 0.125 s): the cut to him, "We were competing against", the three logos as they land, "and guess what",
# "we beat all of them", its negative frame
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline  # noqa: E402
B1_V16 = 69.795                                    # v16: the end of the bite, where their clip resumes ("Peter")
T_CUT = timeline.new_t(timeline.CUT_PIC)           # the cut to Palmer
P1 = T_CUT + timeline.HOLD                         # his first piece (its 0.125 s)
P2 = P1 + timeline.BITE[0][2] - timeline.BITE[0][1]   # the second (its 10.125 s)
B1 = P2 + timeline.BITE[1][2] - timeline.BITE[1][1]
BITE_SHIFT = round(B1 - B1_V16, 3)
for e_ in EV:
    if e_['t'] >= B1_V16 - 0.05:
        e_['t'] = round(e_['t'] + BITE_SHIFT, 3)
at1 = lambda c: P1 + c - timeline.BITE[0][1]
at2 = lambda c: P2 + c - timeline.BITE[1][1]
NEG = round(at2(11.833), 3)                        # its negative frame, on the end of "them"
ev(T_CUT, 'thump', 0.5, 'the cut to Palmer, his own words')
ev(at1(0.292), 'tick', 0.5, '"We were competing against"')
ev(at1(1.208), 'tick', 0.5, 'the Northrop Grumman logo')
ev(at1(2.208), 'tick', 0.5, 'the Lockheed Martin logo')
ev(at1(3.208), 'tick', 0.5, 'the Boeing logo')
ev(at2(10.25), 'tick', 0.5, '"guess"')
ev(at2(11.125), 'tick', 0.55, '"we beat"')
ev(at2(11.5), 'click', 0.45, '"all of them"')
ev(NEG, 'riser', 0.7, 'into "We beat all of them"')
ev(NEG, 'hit', 0.85, 'the negative frame after "them"')
ev(NEG, 'flash', 0.7, 'the negative frame')

if __name__ == '__main__':
    EV.sort(key=lambda e: e['t'])
    json.dump(EV, sys.stdout, indent=0)
    print(f'{len(EV)} events', file=sys.stderr)
