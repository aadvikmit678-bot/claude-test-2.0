"""v14: the effects' event list, one line per thing seen (new timeline, seconds), for Real SFX's from_cues.py.

The user (v14): no music, "cinematic effects ... like clicks, flashes, ticks, keyboard typing, risers", sounds for
"each element, for example the caption and the transition", not slapped on, not overdone, risers into the big moments,
and (Frame.io on v13 f567) no whoosh on the name in their VR video. So:
- caption lines written word by word: one quiet keystroke as each word appears (the hero words get hits instead)
- the user's glowing words, logos and name tags: a soft tick
- flash and negative frames: a camera flash
- scene changes: a short whoosh; big turns: a riser into a hit (the VR reveal, "dollars", "Oculus", the strike,
  "We beat all of them", the last frame)
Times were read off the draft render (4 fps sheets), the scenes' own word entries (compositions/*.html) and the new
voiceover's word times.

    python3 -I tools/sfx_events.py > OUT.json
"""
import json
import sys

EV = []


def ev(t, kind, g=1.0, length=None, n=None, note=''):
    e = {'t': round(t, 3), 'type': kind, 'g': g}
    if length:
        e['len'] = length
    if n:
        e['n'] = n
    if note:
        e['notes'] = note
    EV.append(e)


def keys(times, g=0.5, note=''):
    for t in times:
        ev(t, 'key', g, note=note)


# ---- the hook: "This is the most DANGEROUS man in Silicon Valley"
ev(0.00, 'hit', 0.9, note='the open: a deep hit under the mosaic')
ev(0.02, 'glitch', 0.6, note='the mosaic resolving')
ev(0.25, 'tickv4', 0.5, note='"this"'); ev(0.50, 'tickv4', 0.5, note='"is the"'); ev(0.75, 'tickv4', 0.5, note='"most"')
ev(0.42, 'riser', 0.7, length=0.5, note='into DANGEROUS')
ev(0.96, 'hit', 1.0, note='DANGEROUS slams in')
ev(1.50, 'tickv4', 0.45, note='"man"'); ev(2.00, 'tickv4', 0.45, note='"Silicon Valley"')
ev(2.96, 'camera', 0.6, note='the strobe into "and"'); ev(2.98, 'whoosh', 0.7, length=0.45, note='into the walk')
# ---- the walk, the grid, the beach
keys([3.10, 3.15, 3.27, 3.56, 3.77, 3.90], note='and he walks into the Pentagon')
ev(4.58, 'camera', 0.7, note='the grid: cells flash in'); ev(4.70, 'camera', 0.5); ev(4.82, 'camera', 0.45)
ev(4.65, 'tick', 0.5, note='"dressed" blooms'); ev(4.90, 'tickscan', 0.5, note='"like" blooms')
ev(5.00, 'camera', 0.8, note='the rectangle flash into the beach frame'); ev(5.00, 'whoosh', 0.5, length=0.35)
keys([5.04, 5.10, 5.35, 5.44, 5.65], note="he's headed to the beach")
ev(6.55, 'whoosh', 0.6, length=0.5, note='to the cards')
# ---- the three cards
ev(6.70, 'whoosh', 0.7, length=0.4, note='card 1 rises: Flip-flops'); ev(6.79, 'thump', 0.55)
ev(7.55, 'whoosh', 0.65, length=0.4, note='card 2: shorts')
ev(8.21, 'whoosh', 0.65, length=0.4, note='card 3: Hawaiian shirt')
# ---- Facebook fired him at 24
ev(9.25, 'glitch', 0.8, note='Facebook lands, glitched'); ev(9.25, 'hit', 0.6)
ev(9.75, 'glitch', 0.5, note='the headline'); ev(10.08, 'tickv4', 0.4); ev(10.46, 'tick', 0.4, note='the headlines flick by')
ev(10.75, 'whoosh', 0.5, length=0.6, note='the pull-back to the line')
ev(11.17, 'camera', 0.7, note='flash to white: "Now,"'); ev(11.17, 'whoosh', 0.55, length=0.35)
# ---- $61 billion dollars
ev(11.45, 'glitch', 0.5, note='the picture builds in blocks')
keys([11.30, 11.75, 11.85, 12.07, 12.50, 12.74], note='Now, his weapons company is worth')
ev(12.54, 'camera', 0.5, note='the negative jet'); ev(12.98, 'tickkey', 0.6, note='"$61"'); ev(13.50, 'tickscan', 0.6, note='"billion"')
ev(12.75, 'riser', 0.8, length=1.5, note='into "dollars"')
ev(14.00, 'hit', 0.85, note='the dollar bill'); ev(14.25, 'glitch', 0.55, note='"dollars" glitches in')
ev(15.28, 'whoosh', 0.55, length=0.5, note='to the kid')
# ---- the kid, the iPhones, pocket money
keys([15.35, 15.48, 15.60, 15.77, 15.95, 16.06, 16.23, 16.56, 17.02], note='So how does a kid who fixed broken iPhones')
ev(17.12, 'camera', 0.7, note='the iPhone card'); ev(17.70, 'tickv4', 0.4, note='the photos flip')
keys([17.44, 17.60, 18.02], note='for pocket money')
ev(17.96, 'glitch', 0.5, note='the negative before "money"')
ev(18.44, 'whoosh', 0.55, length=0.4, note='to the jets')
# ---- fighter jets for the most powerful military on earth
keys([18.44, 18.56, 18.69], note='end up building')
ev(19.06, 'whoosh', 0.7, length=0.8, note='FIGHTER'); ev(19.06, 'hit', 0.85); ev(19.44, 'hit', 0.7, note='JETS')
ev(19.58, 'glitch', 0.55, note='the dithered negative')
keys([19.69, 19.81, 19.94, 20.15, 20.65, 21.23, 21.44], note='for the most powerful military on earth')
ev(20.10, 'riser', 0.8, length=1.85, note='into the reveal')
ev(21.96, 'hit', 0.9, note='the VR video opens (white)'); ev(21.96, 'camera', 0.6)
# ---- the user's VR video: nothing on the name (their note); its cuts, its card, its lines
ev(23.62, 'camera', 0.5, note='to the photo card'); ev(24.00, 'tick', 0.4); ev(24.50, 'tickkey', 0.4, note='its photos flip')
keys([24.75, 25.45, 26.30], g=0.45, note='he decides / every VR headset / on the market')
ev(26.62, 'thump', 0.6, note='"sucks"')
ev(28.05, 'riser', 0.6, length=1.5, note='into "Oculus"'); ev(29.55, 'hit', 0.6, note='Oculus'); ev(30.00, 'tick', 0.5, note='Rift')
ev(30.95, 'whoosh', 0.5, length=0.4, note='to "At 21"'); ev(30.97, 'drop', 0.6)
# ---- At 21, Zuckerberg buys the whole thing for $2 billion (their clip)
ev(31.00, 'tickkey', 0.45, note='"At 21" blooms')
ev(33.62, 'tickscan', 0.5, note='"$2"'); ev(34.05, 'tick', 0.5, note='"billion"')
ev(35.25, 'whoosh', 0.5, length=0.35, note='the bar wipes in')
# ---- That's where the story was supposed to end.
ev(35.62, 'key', 0.45, length=0.45, n=6, note='the line decodes'); ev(36.30, 'key', 0.45, length=0.6, n=7)
ev(37.02, 'drop', 0.7, note='"end.", just after the word lands')
# ---- 24, rich, a couple of Lambos, never work again (their clip, our centred line)
ev(37.25, 'thump', 0.6, note='"24"'); ev(38.17, 'tickscan', 0.45, note='"rich"')
ev(38.75, 'whoosh', 0.6, length=0.5, note='the cars'); ev(39.25, 'tickv4', 0.4, note='"of Lambos"')
ev(40.02, 'camera', 0.6, note='the negative flash, "never" blooms'); ev(40.23, 'tickscan', 0.5, note='"work"')
ev(40.48, 'whoosh', 0.55, length=0.4, note='the boat, "again"'); ev(40.48, 'tick', 0.5)
# ---- But INSTEAD of retiring to a beach, Palmer takes his flip-flops into the Pentagon
ev(41.30, 'hit', 0.85, note='INSTEAD'); ev(41.75, 'glitch', 0.55, note='INSTEAD goes negative')
keys([41.85, 41.95, 42.27, 42.44, 42.52], g=0.45, note='of retiring to a beach')
ev(43.15, 'whoosh', 0.45, length=0.35, note='to the stage'); keys([43.17, 43.48, 43.73, 43.85], g=0.45)
ev(44.46, 'whoosh', 0.5, length=0.4, note='the Pentagon'); ev(44.50, 'thump', 0.55); keys([44.46, 44.60, 44.85], g=0.45)
# ---- and starts building weapons (their clip), the strike
keys([45.40, 45.52, 45.85], g=0.45, note='and starts building')
ev(45.50, 'riser', 0.85, length=1.9, note='into the strike')
ev(47.40, 'hit', 1.0, note='"weapons": the strike'); ev(47.52, 'drop', 0.8)
keys([48.31, 48.44, 48.65, 48.77], g=0.45)
# ---- Anduril
ev(49.27, 'hit', 0.9, note='the mark lands on "Anduril"'); ev(49.50, 'tickkey', 0.5, note='the name types')
# ---- after the sword ... broken and forged again (their clip)
ev(50.45, 'tickscan', 0.45, note='"sword"')
ev(51.90, 'tick', 0.5, note='"broken"')
ev(52.50, 'tickscan', 0.5, note='"forged"'); ev(53.00, 'tickv4', 0.45, note='"again"')
# ---- Built drones that hunt on their own. Towers that never sleep. Fighter jets with no pilots.
ev(53.36, 'whoosh', 0.6, length=0.45, note='card 1 rises')
keys([53.38, 53.65, 54.18], g=0.45, note='Built drones that')
keys([54.27, 54.52, 54.60, 54.85], g=0.6, note='B o l t, typed')
ev(55.06, 'tickkey', 0.45, note='the Anduril tag')
ev(55.42, 'whoosh', 0.6, length=0.45, note='card 2 slides in'); keys([55.50, 55.94, 56.15, 56.30], g=0.45)
ev(56.19, 'thump', 0.55, note='Sentry')
ev(57.38, 'whoosh', 0.6, length=0.45, note='card 3 slides in'); keys([57.46, 57.60, 57.76, 58.10, 58.24], g=0.45)
keys([57.73, 57.90, 58.06], g=0.4, note='Sentry retypes')
ev(58.15, 'thump', 0.55, note='Fury')
ev(59.16, 'whoosh', 0.45, length=0.4, note='to black')
# ---- And one brain running all of it.
keys([59.30, 59.52, 59.69, 60.10, 60.56, 60.72, 60.90], g=0.5)
ev(61.15, 'drop', 0.7, note='after "it."')
# ---- the end (their clip, Palmer's own words, ...)
ev(61.46, 'whoosh', 0.55, length=0.4, note='Silicon Valley'); ev(61.50, 'glitch', 0.45)
ev(62.12, 'tickkey', 0.45, note='"hated it"'); ev(63.78, 'tickscan', 0.45, note='"care"')
ev(65.70, 'thump', 0.55, note='Palmer, in his own words')
ev(66.25, 'tickkey', 0.5, note='NORTHROP GRUMMAN'); ev(67.25, 'tickkey', 0.5, note='LOCKHEED MARTIN'); ev(68.25, 'tickkey', 0.5, note='BOEING')
ev(68.75, 'tickscan', 0.45, note='"guess what"')
ev(69.30, 'riser', 0.7, length=0.9, note='into "We beat all of them"')
ev(70.21, 'hit', 0.85, note='the white flash after "them"'); ev(70.21, 'camera', 0.6)
ev(70.50, 'tickkey', 0.4, note='Peter Thiel'); ev(71.25, 'whoosh', 0.45, length=0.4, note='Founders Fund')
ev(72.00, 'tickkey', 0.4, note='the Anduril building')
ev(73.92, 'whoosh', 0.45, length=0.4, note='started rolling in')
ev(75.53, 'thump', 0.6, note='"Zuckerberg?" (its file arrives 0.24 s into it)')
ev(77.25, 'tickv4', 0.4, note='military')
ev(78.29, 'hit', 0.85, note='the last frame: "him"'); ev(78.29, 'drop', 0.6)

if __name__ == '__main__':
    EV.sort(key=lambda e: e['t'])
    json.dump(EV, sys.stdout, indent=0)
    print(f'{len(EV)} events', file=sys.stderr)
