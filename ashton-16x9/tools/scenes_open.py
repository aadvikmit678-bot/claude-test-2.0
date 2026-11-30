# ================================================================ the opening, 0-17.77 s (v5: the user's notes on v4)
# Reel DfMw6OWiKAF's rule throughout: a line of type stays while the pictures under it keep changing (a cut every
# 7-12 frames, hard cuts and one-frame negatives, no zooms, no bouncing). Type is plain white with a soft shadow over
# footage (difference blend only on the black page with the white card, where the reel uses it). No wiggle.
# white type over footage gets a soft white glow (no black shadow); the shade() boxes keep it readable on bright shots
SH = "text-shadow:0 0 18px rgba(255,255,255,0.5),0 0 44px rgba(255,255,255,0.26),0 0 3px rgba(255,255,255,0.4);"


def shade(c, k0, k1, a=0.3, z=40):
    """a light darkening over the clips so the white type reads on bright footage"""
    c.box(k0, k1, f"left:0;top:0;width:1920px;height:1080px;background:rgba(0,0,0,{a});", z, 6)


def cuts(c, k0, clips_, look=""):
    """clips back to back from local frame k0: [(file, frames)]; returns the end frame"""
    k = k0
    for f, n in clips_:
        c.video(f"assets/clips/{f}.mp4", k, k + n, 1, look=look)
        k += n
    return k


# ================================================================ A: 0-48 "This Hollywood actor just turned"
# reel 0-1.57 s: a picture every 3-5 frames with negative patches and thin tracking boxes, then the line over moving
# pictures. Ours: interview frames and stages, the user's tracking-box overlay (the wavy smoke is gone), a clean
# close-up where the cut-out on mint was, then "Hollywood actor" over three of his films
a = comp("c_a", 0, 48, INK)
for n, k0, k1 in (("a1", 0, 4), ("a2", 4, 8), ("a3", 8, 11), ("a4", 11, 14), ("a5", 14, 17)):
    a.img(f"assets/img/{n}.jpg", k0, k1, 1, cls="full pop")
a.neg(2, 4, 96, 54, 864, 475)                  # reel f3-4
a.neg(7, 8, 960, 540, 960, 540)                # reel f9
a.neg(8, 9, 920, 540, 1000, 540)               # reel f10
a.video("assets/clips/ov_track.mp4", 0, 21, 45, "mix-blend-mode:screen;opacity:0.35;")
a.img("assets/img/sv_mark.png", 14, 17, 30, "left:170px;top:300px;width:420px;height:auto;", cls="")
a.neg(15, 17, 0, 410, 1920, 238)               # reel f18-19: the band across the mark
a.video("assets/clips/a6_pq.mp4", 17, 21, 1)
cuts(a, 21, [("a7_walk", 11), ("a8_lal", 8), ("a9_dude", 8)])
a.neg(21, 22, 0, 0, 1920, 1080, 85)
shade(a, 21, 48, 0.22)
hw = a.words(21, 48, [("Hollywood", 21, "font-size:112px;margin-right:24px;"), ("actor", 24)],
             "font-size:210px;font-weight:400;color:#FFFFFF;letter-spacing:-0.015em;" + SH,
             "top:460px;justify-content:flex-start;padding-left:690px;", 60)
a.row_flash(hw, 30, 2, "#F4F4F4", "#111111", "#FFFFFF")

# ================================================================ B: 48-128 "a $435 million bet on"
# reel 1.57-2.6 s: the red page (ours black) with a white card of a dotted drawing and two small cards drifting right;
# the big figure in difference type (light on the page, black where it crosses the card), a small grey word under it.
# Then, on "bet on", Sound Ventures' AI fund as CNBC showed it (OpenAI, Anthropic, Stability) with the reel's boxes
b = comp("c_b", 48, 128, INK, """
.cardw{position:absolute;background:#FAFAF8;object-fit:contain;}
.cardbig{padding:64px 92px 64px 104px;}
.ghost{position:absolute;border:2px solid rgba(201,249,184,0.3);}
""")
stage = b.uid("s")
b.body.append(f'<div id="{stage}" class="layer">')
b.body.append('<img class="cardw cardbig" src="assets/img/b_card.png" style="left:652px;top:144px;width:641px;height:790px;">')
b.body.append('<img class="cardw" src="assets/img/b_small0.png" style="left:219px;top:173px;width:212px;height:247px;">')
b.body.append('<img class="cardw" src="assets/img/b_small1.png" style="left:1529px;top:572px;width:267px;height:333px;">')
b.body.append("</div>")
b.tween(f'tl.fromTo("#{stage}",{{x:0}},{{x:46,ease:"none",duration:{sec(66)}}},0);')
b.video("assets/clips/ov_leak.mp4", 0, 38, 30, "mix-blend-mode:screen;opacity:0.22;")
L = b.lf
FUND = L(on("bet")) - 6                         # the fund graphic arrives just before "bet"
for k0, k1, st in ((FUND - 10, FUND - 6, "left:300px;top:420px;width:120px;height:120px;"), (FUND - 10, FUND - 4, "left:520px;top:700px;width:90px;height:90px;"),
                   (FUND - 8, FUND - 3, "left:1460px;top:300px;width:140px;height:110px;"), (FUND - 7, FUND - 2, "left:1700px;top:520px;width:70px;height:170px;")):
    b.box(k0, k1, st, 20, 6, "ghost")
DOL = "font-size:306px;font-weight:400;letter-spacing:-0.035em;color:#FFFFFF;"
dol = b.typed(L(53), FUND, [("$", L(53)), ("4", L(53)), ("3", L(75)), ("5", L(84))], DOL,
              "top:358px;justify-content:flex-start;padding-left:120px;", 60, blend=True)
b.typed_flash(dol, L(101), 2, MINT, INK, "#FFFFFF")
b.words(L(96), FUND, [("million", L(96))], "font-size:112px;font-weight:400;color:#B4B4B4;letter-spacing:-0.02em;",
        "top:611px;justify-content:flex-start;padding-left:440px;", 61, blend=True)
b.video("assets/clips/b_fund.mp4", FUND, 80, 2)
b.neg(FUND, FUND + 1, 0, 0, 1920, 1080, 85)
CAPS = "font-size:104px;font-weight:600;letter-spacing:0;color:#FFFFFF;"
bet = b.words(L(117), 80, [("BET", L(117))], CAPS, "top:410px;justify-content:flex-start;padding-left:1240px;", 62)   # beside "OpenAI", clear of the header and the names
b.flash(bet, ("BET",), L(117), 80 - L(117), MINT, INK)
onw = b.words(L(125), 80, [("ON", L(125))], CAPS, "top:410px;justify-content:flex-start;padding-left:1520px;", 62)
b.flash(onw, ("ON",), L(125), 80 - L(125), INK, "#FFFFFF")

# ================================================================ C: 128-151 "Anthropic"
# reel 2.64-3.54 s: the logo and its name on an off-white page, drifting left at a steady pace, then the blank page
c = comp("c_c", 128, 151, "#F6F6F4")
lock = c.uid("k")
c.body.append(f'<div id="{lock}" class="clip layer" data-start="0" data-duration="{sec(20)}" data-track-index="2" '
              'style="display:flex;align-items:center;justify-content:center;gap:34px;">'
              '<img src="assets/img/c_icon.png" style="width:176px;height:176px;">'
              '<img src="assets/img/c_word.png" style="height:66px;width:auto;"></div>')
c.tween(f'tl.fromTo("#{lock}",{{x:130}},{{x:-12,ease:"none",duration:{sec(20)}}},0);')

# ================================================================ D: 151-246 "into $7.5 billion dollars"
# reel 3.57-5.84 s: black-and-white cinema (6, 10, 14 frames) under a thin caption, then flipping money with
# negative flashes every one or two frames under the big line, black only for its last beat. Plain cuts, no whip.
d = comp("c_d", 151, 246, INK)
L = d.lf
d.video("assets/clips/d1_ipo.mp4", 0, 7, 1, look="bwn")
d.video("assets/clips/d2_turn.mp4", 7, 17, 1, look="bw")
d.video("assets/clips/d3_jobs.mp4", 17, 31, 1, look="bw")
d.video("assets/clips/d4_money.mp4", 31, 47, 1, "transform:translateX(-560px);", look="bwd")
d.video("assets/clips/d5_money.mp4", 47, 49, 1, "transform:translateX(-560px);", look="bwd")
cuts(d, 49, [("d6_money", 11), ("d7_money", 10), ("d8_money", 10)], look="bwd")
d.neg(33, 35, 0, 0, 1920, 1080, 85)
d.neg(44, 46, 96, 54, 634, 486, 85)
d.neg(51, 53, 922, 518, 998, 562, 85)          # reel f156-157
d.neg(60, 61, 0, 0, 1920, 1080, 85)
d.neg(66, 68, 0, 600, 1100, 480, 85)
d.neg(70, 71, 0, 0, 1920, 1080, 85)
d.neg(L(216), L(216) + 2, 0, 410, 1920, 258, 85)   # reel f165-166: the band
d.video("assets/clips/ov_leak.mp4", 31, 49, 46, "mix-blend-mode:screen;opacity:0.2;")
shade(d, 49, 80, 0.38)          # the bright banknotes under the white figure
d.words(L(155), L(164), [("into", L(155))], "font-size:100px;font-weight:400;color:#FFFFFF;letter-spacing:-0.02em;" + SH,
        "top:475px;", 60)
BIG = "font-size:156px;font-weight:400;letter-spacing:-0.025em;color:#FFFFFF;" + SH
d.typed(L(164), 95, [("$", L(164)), ("7", L(164)), (".", L(177)), ("5", L(186))], BIG, "top:434px;", 60)
d.words(L(201), 95, [("billion", L(201), "margin-right:0.24em;"), ("dollars", L(216))], BIG, "top:565px;", 60)

# ================================================================ E: 246-306 "His name is Ashton Kutcher"
# reel 5.87-7.61 s: six film clips (7-12 frames) under a small line and a big bold/medium name. Ours: six clean
# interviews, his face in full view (The Tonight Show, CNBC, Prime Quadrant, ET, CONAN), natural colour
e = comp("c_e", 246, 306, INK)
L = e.lf
cuts(e, 0, [("e_f1", 10), ("e_cnbc1", 10), ("e_pq1", 10), ("e_et1", 10), ("e_conan1", 10), ("e_pq2", 10)])
shade(e, 0, 60, 0.26)
e.words(0, 60, [("his", 0, "margin-right:0.24em;"), ("name", L(252), "margin-right:0.24em;"), ("is", L(264))],
        "font-size:100px;font-weight:400;color:#F2F2F2;letter-spacing:-0.015em;" + SH, "top:372px;", 60)
e.words(L(272), 60, [("Ashton", L(272), "font-weight:700;margin-right:0.22em;"), ("Kutcher", L(281), "font-weight:500;")],
        "font-size:150px;color:#FFFFFF;letter-spacing:-0.025em;" + SH, "top:482px;", 61)

# ================================================================ F+G: 306-358 "You might know him as / Michael Kelso"
# reel 7.64-9.61 s: a line typed big with a box over the typing, then the name big. Ours over That '70s Show itself,
# playing: the credits and the gang under the typing (dimmed), then Kelso close up, with Fez, at the diner as
# "Michael Kelso" is said. No title card until the show is named.
g = comp("c_fg", 306, 358, INK)
L = g.lf


def chars(word, k):
    return [(ch, k + i) for i, ch in enumerate(word)]


cuts(g, 0, [("k1_credits", 12), ("k6_couch", 10), ("k2_smile", 11), ("k5_fez", 10), ("k4_diner", 9)])
shade(g, 0, 22, 0.5)
shade(g, 22, 52, 0.22)
TY = "font-size:200px;font-weight:400;letter-spacing:-0.025em;color:#FFFFFF;" + SH
g.typed(0, 22, chars("you", L(306)) + [(" ", L(310))] + chars("might", L(310)), TY, "top:330px;", 60)
t2 = g.typed(0, 22, chars("know", L(315)) + [(" ", L(320))] + chars("him", L(320)) + [(" ", L(323))] + chars("as", L(323)),
             TY, "top:510px;", 60)
g.typed_flash(t2, 15, 2, MINT, INK, "#FFFFFF", blend=False)
g.words(22, 52, [("Michael", L(328), "font-weight:500;margin-right:0.22em;"), ("Kelso", L(339), "font-weight:700;")],
        "font-size:190px;color:#FFFFFF;letter-spacing:-0.025em;" + SH, "top:420px;", 60)

# ================================================================ H: 358-432 "the dim-witted guy from That '70s Show"
# reel 9.64-11.68 s: the spaced small caps over a moving crowd with negative flashes, then bold caps over a second
# moving shot. Ours: a montage of Kelso (four pictures, eight frames each, a negative at every cut), the gang in the
# basement on "That '70s", then the show's own title card with Kelso on "Show" (the title is the word)
h = comp("c_h", 358, 432, INK)
L = h.lf
cuts(h, 0, [("h_lip", 8), ("h_party", 8), ("h_sling", 8), ("h_couch", 9)])
for k in (8, 16, 24):
    h.neg(k, k + 1, 0, 0, 1920, 1080, 85)
shade(h, 0, 33, 0.3)
h.words(0, 33, [("THE", 0), ("DIM-WITTED", 0), ("GUY", 0), ("FROM", 0)],
        "font-size:100px;font-weight:600;letter-spacing:0.01em;color:#FFFFFF;width:1500px;display:flex;justify-content:space-between;" + SH,
        "top:470px;", 60, fade=False)
h.video("assets/clips/h_gang2.mp4", 33, 51, 1)
h.neg(33, 34, 0, 0, 1920, 1080, 85)
shade(h, 33, 51, 0.24)
h.words(33, 51, [("THAT", 33, "margin-right:0.22em;"), ("’70S", L(397))],
        "font-size:170px;font-weight:700;letter-spacing:-0.02em;color:#FFFFFF;" + SH, "top:440px;", 60)
h.video("assets/clips/h_title.mp4", 51, 74, 1)

# ================================================================ I: 432-460 "But in real life"
# reel 11.71-13.28 s: the page with small caps and a box as the first lands, then words set wide. Ours: "BUT IN" on
# black with its box, then "REAL" and "LIFE" over him with founders and investors, a new photo every five frames
i_ = comp("c_i", 432, 460, INK)
L = i_.lf
for n, k0 in (("rl1", 8), ("rl2", 13), ("rl3", 18), ("rl4", 23)):
    i_.img(f"assets/img/{n}.jpg", k0, min(k0 + 5, 28), 1)
shade(i_, 8, 28, 0.42)
CAPS = "font-size:120px;font-weight:600;letter-spacing:0;color:#FFFFFF;" + SH
bi = i_.words(0, 8, [("BUT", 0, "margin-right:0.3em;"), ("IN", L(436))], CAPS, "top:460px;", 60)
i_.flash(bi, ("BUT",), 0, 2, MINT, INK)
for text, w, x in (("REAL", "real", 560), ("LIFE", "life", 1060)):
    i_.words(L(on(w)), 28, [(text, L(on(w)))], CAPS, f"top:460px;justify-content:flex-start;padding-left:{x}px;", 60)

# ================================================================ J: 460-533 "he's one of the smartest investors in tech"
# reel 13.31-15.82 s (and 27-30 s: "Not a CEO / behind a logo" over interview after interview): a talk-show clip under
# the first words, then the big line over a new interview every eight frames. No dot matrix, no overlay, no rays
j = comp("c_j", 460, 533, INK)
L = j.lf
j.video("assets/clips/j_conan.mp4", 0, 10, 1)
j.video("assets/clips/j_pqwide.mp4", 10, 17, 1)
cuts(j, 17, [("j_sv1", 8), ("j_pq3", 8), ("j_cnbc2", 8), ("j_sv2", 8), ("j_et2", 8), ("j_sen2", 8), ("j_sv3", 8)])
for k in (33, 57):
    j.neg(k, k + 1, 0, 0, 1920, 1080, 85)
shade(j, 0, 73, 0.3)
j.words(0, 17, [("he’s", 0, "margin-right:0.2em;"), ("one", L(466))],
        "font-size:138px;font-weight:700;letter-spacing:-0.025em;color:#FFFFFF;" + SH,
        "top:171px;justify-content:flex-start;padding-left:125px;", 60)
j.words(L(469), 17, [("of", L(469), "margin-right:0.22em;"), ("the", L(471))],
        "font-size:100px;font-weight:400;letter-spacing:-0.015em;color:#EDEDED;" + SH,
        "top:318px;justify-content:flex-start;padding-left:254px;", 61)
LINE = "font-size:156px;font-weight:500;letter-spacing:-0.025em;color:rgba(255,255,255,0.93);" + SH
j.words(L(477), 73, [("smartest", L(477), "margin-right:0.22em;"), ("investors", L(491))], LINE, "top:382px;", 60)
j.words(L(506), 73, [("in", L(506), "margin-right:0.22em;"), ("tech", L(509))], LINE, "top:530px;", 60)
