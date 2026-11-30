# ================================================================ 0-17.77 s (v6: the user's notes on v5)
# Every word on screen, on its frame, in reel DfMw6OWiKAF's stepped entrance. Uneven cuts (the Attention Compound
# reel), one- and two-frame flashes and negatives, no black holds. Footage, photos and every move at the full 30 fps;
# only the words step in (the user: the type is good, the pictures must not be low frame rate).
SH2 = "text-shadow:0 0 14px rgba(255,255,255,0.28),0 0 2px rgba(255,255,255,0.3);"   # a faint white glow, no black shadow
WT = "color:#FFFFFF;" + SH2
INKT = "color:#0B0B0B;"


def shade(c, k0, k1, a=0.3, z=40):
    """a light darkening over the clips so the white type reads on bright footage"""
    c.box(k0, k1, f"left:0;top:0;width:1920px;height:1080px;background:rgba(0,0,0,{a});", z, 6)


def cuts(c, k0, clips_, look=""):
    """clips back to back from local frame k0: [(file, frames)]; returns the end frame. Three or more are joined
    into one clip (build.bake), named after the scene and frame (two or more)"""
    if len(clips_) >= 2:
        name = f"run_{c.id[2:]}_{k0}"
        bake(name, clips_)
        n = sum(x[1] for x in clips_)
        c.video(f"assets/clips/{name}.mp4", k0, k0 + n, 1, look=look)
        return k0 + n
    k = k0
    for f, n in clips_:
        c.video(f"assets/clips/{f}.mp4", k, k + n, 1, look=look)
        k += n
    return k


def pics(c, k0, items, z=2, style=""):
    """stills back to back: [(file, frames)] (the LED and blob steps of the reel's animated photo)"""
    k = k0
    for f, n in items:
        c.img(f"assets/img/{f}", k, k + n, z, style)
        k += n
    return k


def paper(c, k0, k1, z=2):
    """the logo pages on paper with a moving grain (the user: texture, not flat white)"""
    c.img("assets/img/paper.jpg", k0, k1, z)
    g = c.img("assets/img/grain.png", k0, k1, z + 1, "mix-blend-mode:overlay;opacity:0.32;width:2100px;height:2100px;left:-90px;top:-510px;", cls="")
    import random
    r = random.Random(k0 * 31 + 7)
    for k in range(k0, k1):
        c.set(f"#{g}", f"{{x:{r.randint(-60, 60)},y:{r.randint(-60, 60)}}}", k)


def grainrun(c, k0, k1, seed, z=4, a=0.18, blend="screen"):
    """film grain over a black page, its offset changing every frame (texture, not flat black)"""
    g = c.img("assets/img/grain.png", k0, k1, z, f"mix-blend-mode:{blend};opacity:{a};width:2100px;height:2100px;left:-90px;top:-510px;", cls="")
    import random
    r = random.Random(seed)
    for k in range(k0, k1):
        c.set(f"#{g}", f"{{x:{r.randint(-60, 60)},y:{r.randint(-60, 60)}}}", k)
    return g


def topband(c, k0, k1, z=40):
    """a dark band falling from the top, so white type in the upper part of a bright picture reads"""
    c.box(k0, k1, "left:0;top:0;width:1920px;height:560px;background:linear-gradient(rgba(0,0,0,0.78),rgba(0,0,0,0.5) 55%,rgba(0,0,0,0));", z, 6)


def reveal(c, sel, k, n=12, mode="center", ease="power3.out"):
    """a logo opening out: from its centre ("center") or from its left edge ("left"), at the full frame rate"""
    start = "inset(0% 50% 0% 50%)" if mode == "center" else "inset(0% 100% 0% 0%)"
    c.tweens.append(f'tl.fromTo("{sel}",{{clipPath:"{start}"}},{{clipPath:"inset(0% 0% 0% 0%)",duration:{n / FPS:.4f},ease:"{ease}",immediateRender:false}},{sec(k)});')


def lowband(c, k0, k1, z=40):
    """a dark band rising from the bottom, so white type over a busy picture reads"""
    c.box(k0, k1, "left:0;top:540px;width:1920px;height:540px;background:linear-gradient(rgba(0,0,0,0),rgba(0,0,0,0.88) 62%);", z, 6)


def push(c, iid, k0, k1, s0=1.0, s1=1.06):
    """a photo pushed in, smoothly at 30 fps"""
    c.smooth(f"#{iid}", k0, k1, "scale", s0, s1)


def ledrun(c, k0, k1, base, alt=None, z=1, style="", s=(1.0, 1.04)):
    """the reel's LED dots: one dot pattern, a second one shimmering over it, both slowly pushed in (30 fps)"""
    i1 = c.img(f"assets/img/{base}", k0, k1, z, style)
    c.smooth(f"#{i1}", k0, k1, "scale", s[0], s[1])
    if alt:
        i2 = c.img(f"assets/img/{alt}", k0, k1, z + 1, style + "opacity:0;")
        c.smooth(f"#{i2}", k0, k1, "scale", s[0], s[1])
        c.twinkle(f"#{i2}", k0, k1)


def lines2(c, k0, k1, l1, l2, s1=120, s2=170, top1=360, top2=500, w1=400, w2=700, blend=False, color=None, z=60):
    """the reel's two stacked lines: [(word, frame)] each; returns both ids"""
    col = color or WT

    def mk(ws, s, w, top):
        if not ws:
            return None
        items = [(t, k, "margin-right:0.24em;" if i < len(ws) - 1 else "") for i, (t, k) in enumerate(ws)]
        return c.words(min(k0, ws[0][1]), k1, items, f"font-size:{s}px;font-weight:{w};{col}", f"top:{top}px;", z, blend=blend)
    return mk(l1, s1, w1, top1), mk(l2, s2, w2, top2)


# ================================================================ A: 0-48 "This Hollywood actor just turned"
# the reel's first second: a still every 3-4 frames under the tracking boxes, negatives; then his films. v6: "This
# Hollywood actor" over the stills and films, "just turned" under it (it was missing), uneven cuts
a = comp("c_a", 0, 48, INK)
cuts(a, 0, [("op_cnbc", 7), ("op_sen", 7)], look="pop")       # v6.2: moving interviews, not stills (the user: it felt stuck)
a.neg(2, 4, 96, 54, 864, 475)                  # reel f3-4
a.neg(7, 8, 960, 540, 960, 540)                # reel f9
a.neg(8, 9, 920, 540, 1000, 540)               # reel f10
a.video("assets/clips/ov_track.mp4", 0, 21, 45, "mix-blend-mode:screen;opacity:0.22;")
a.video("assets/clips/a6_pq.mp4", 14, 21, 1)
cuts(a, 21, [("a7_walk", 12), ("a8_lal", 6), ("a9_dude", 9)])
a.neg(21, 22, 0, 0, 1920, 1080, 85)
shade(a, 0, 48, 0.24)
TA = f"font-size:146px;font-weight:400;{WT}"
a.words(2, 48, [("This", 2, "margin-right:0.24em;"), ("Hollywood", a.L("hollywood"), "letter-spacing:-0.01em;margin-right:0.24em;"),
                ("actor", a.L("actor"))], TA, "top:362px;", 60, smooth=True)
a.words(a.L("just"), 48, [("just", a.L("just"), "margin-right:0.24em;"), ("turned", a.L("turned"))], TA, "top:532px;", 60, smooth=True)
a.neg(28, 30, 520, 340, 640, 200, 86)          # the reel's patch over part of the line: the words go black inside it

# ================================================================ B: 48-117 "a $435 million"
# kept as the user asked ("this animation is correct"): the black page with the dotted $100 cards, "$435" typed in
# difference type, "million" in grey; v6 adds the small "a"; the cards drift smoothly
b = comp("c_b", 48, 117, INK, """
.cardw{position:absolute;background:#FAFAF8;object-fit:contain;}
.cardbig{padding:64px 92px 64px 104px;}
""")
stage = b.uid("s")
b.body.append(f'<div id="{stage}" class="layer">')
b.body.append('<img class="cardw cardbig" src="assets/img/b_card.png" style="left:652px;top:144px;width:641px;height:790px;">')
# v6.2, the user: the card holds too long; B-roll changes inside it (the money, Ashton) for the first three quarters,
# then Dario Amodei on video fills the frame, then "bet on Anthropic"
CARDWIN = "position:absolute;left:672px;top:164px;width:601px;height:750px;object-fit:cover;z-index:3;"
for f, k0_, k1_, lk in (("gm_c1", 16, 34, "bwd"), ("q_pq4", 34, 52, "bw")):
    b.body.append(f'<video id="c_b-cv{k0_}" class="clip {lk}" src="assets/clips/{f}.mp4" data-start="{sec(k0_)}" data-duration="{sec(k1_ - k0_)}" '
                  f'data-media-start="0" data-track-index="2" muted playsinline style="{CARDWIN}"></video>')
b.body.append('<img class="cardw" src="assets/img/b_small0.png" style="left:219px;top:173px;width:212px;height:247px;">')
b.body.append('<img class="cardw" src="assets/img/b_small1.png" style="left:1529px;top:572px;width:267px;height:333px;">')
b.body.append("</div>")
b.smooth(f"#{stage}", 0, 69, "x", 0, 46)
b.video("assets/clips/ov_leak.mp4", 0, 38, 30, "mix-blend-mode:screen;opacity:0.22;")
# the last quarter (v6.2, the user: "keep it 3/4 of the part and then use Dario's video and then into Anthropic"):
# Dario Amodei talking, over the whole frame; the mint box flashes on "$435" on the cut
K_DARIO = 52
b.video("assets/clips/dario_b.mp4", K_DARIO, 69, 20)
shade(b, K_DARIO, 69, 0.36)
ba = b.words(0, 69, [("a", 0)], "font-size:112px;font-weight:400;color:#B4B4B4;", "top:250px;justify-content:flex-start;padding-left:150px;", 61, blend=True, smooth=True)
DOL = "font-size:306px;font-weight:400;letter-spacing:-0.035em;color:#FFFFFF;"
dol = b.typed(b.L("four"), 69, [("$", b.L("four")), ("4", b.L("four")), ("3", b.lf(75)), ("5", b.lf(84))], DOL,
              "top:358px;justify-content:flex-start;padding-left:120px;", 60, blend=True)
bm = b.words(b.L("million"), 69, [("million", b.L("million"))], "font-size:116px;font-weight:400;color:#B4B4B4;",
             "top:611px;justify-content:flex-start;padding-left:440px;", 61, blend=True, smooth=True)
# over the video the line is plain white with the glow (difference type only works on the black page)
b.set(f"#{dol}", "{mixBlendMode:'normal'}", K_DARIO)
b.set(f"#{dol}t", f"{{textShadow:'{SH2[12:-1]}'}}", K_DARIO)
for ids_ in (ba, bm):
    b.set(f"#{ids_['@row']}", "{mixBlendMode:'normal'}", K_DARIO)
    b.set(f"#{ids_['@t']}", f"{{color:'#FFFFFF',textShadow:'{SH2[12:-1]}'}}", K_DARIO)
b.typed_flash(dol, K_DARIO, 2, MINT, INK, "#FFFFFF", blend=False)

# ================================================================ B2: 117-155 "bet on Anthropic"
# the user's call: after the $435 animation, the Anthropic IPO video (not the CNBC picture). The podium, the whole
# stage with the ANTHROPIC wordmark (letterboxed so the word reads whole), then the logo on the white page drifting
# left (the reel's ChatGPT mark)
b2 = comp("c_b2", 117, 155, INK)
b2.video("assets/clips/ipo_med.mp4", 0, 11, 1)
b2.video("assets/clips/ipo_wide.mp4", 11, 24, 1)
b2.neg(11, 12, 0, 0, 1920, 1080, 85)
b2.words(0, 24, [("bet", 0, "margin-right:0.24em;"), ("on", b2.L("on"))], f"font-size:170px;font-weight:500;{INKT}",
         "top:430px;justify-content:flex-start;padding-left:150px;", 60, smooth=True)   # black on the sky, clear of the speaker and the wordmark
paper(b2, 24, 38)
lock = b2.uid("k")
b2.body.append(f'<div id="{lock}" class="clip layer" data-start="{sec(24)}" data-duration="{sec(14)}" data-track-index="2" '
               'style="z-index:5;display:flex;align-items:center;justify-content:center;gap:34px;">'
               f'<img id="{lock}i" src="assets/img/c_icon.png" style="width:176px;height:176px;">'
               f'<img id="{lock}w" src="assets/img/c_word.png" style="height:66px;width:auto;"></div>')
# the user: the slide looked bad. The mark pops in, the name opens out from its left, the lockup breathes in a touch
b2.tweens.append(f'tl.fromTo("#{lock}i",{{scale:0.55,rotation:-14,opacity:0}},{{scale:1,rotation:0,opacity:1,duration:{9 / FPS:.4f},ease:"back.out(1.6)",immediateRender:false}},{sec(24)});')
reveal(b2, f"#{lock}w", 27, 10, "left")
b2.smooth(f"#{lock}", 24, 38, "scale", 1.0, 1.04, "none")

# ================================================================ D: 155-246 "into $7.5 billion dollars"
# black-and-white cinema under "into", then flipping money with negatives under the figure, cut unevenly and kept
# moving through the voice's pause (v5's black hold is gone)
d = comp("c_d", 155, 246, INK)
# v6.2, the user: the 0:05 frames felt stuck. The still IPO shot and the flash-lit Jobs premiere are gone, and the
# money is from 30 fps sources (the old money file was 24 fps with 40% repeated frames)
d.video("assets/clips/d2_turn.mp4", 0, 12, 1, look="bw")
cuts(d, 12, [("nm_a", 18), ("gm_b1", 16), ("gm_c1", 15), ("nm_b", 15), ("gm_b2", 15)], look="bwd")
d.neg(12, 13, 0, 0, 1920, 1080, 85)
d.neg(46, 48, 922, 518, 998, 562, 85)
d.neg(d.L("dollars"), d.L("dollars") + 2, 1010, 400, 910, 290, 85)   # the patch over part of the line
d.neg(76, 77, 0, 0, 1920, 1080, 85)
d.video("assets/clips/ov_leak.mp4", 12, 30, 46, "mix-blend-mode:screen;opacity:0.2;")
shade(d, 12, 91, 0.38)
d.words(0, 9, [("into", 0)], f"font-size:120px;font-weight:400;{WT}", "top:470px;", 60, smooth=True)
# v6.2, the user: "7.5 billion dollars to be written in one line". "$7.5" is still typed in, "billion" and "dollars"
# arrive on their frames, all on one line
d.words(d.L("seven"), 91, [([("$", d.L("seven")), ("7", d.L("seven")), (".", d.lf(177)), ("5", d.lf(186))], d.L("seven"), "margin-right:0.24em;"),
                           ("billion", d.L("billion"), "margin-right:0.24em;"), ("dollars", d.L("dollars"))],
        f"font-size:184px;font-weight:400;letter-spacing:-0.03em;{WT}", "top:446px;", 60, smooth=True)

# ================================================================ E: 246-306 "His name is Ashton Kutcher"
# six clean interviews, cut unevenly (13, 6, 10, 15, 5, 11 frames)
e = comp("c_e", 246, 306, INK)
cuts(e, 0, [("e_f1", 13), ("e_cnbc1", 6), ("e_pq1", 10), ("e_et1", 15), ("e_conan1", 5), ("e_pq2", 11)])
e.flashbox(29, 30, "#FFFFFF", 0.7)
shade(e, 0, 60, 0.26)
lines2(e, 0, 60, [("his", 0), ("name", e.L("name")), ("is", e.L("is_"))], [], 120, 0, 372)
e.words(e.L("ashton"), 60, [("Ashton", e.L("ashton"), "font-weight:700;margin-right:0.22em;"), ("Kutcher", e.L("kutcher"), "font-weight:500;")],
        f"font-size:176px;{WT}", "top:500px;", 61)
e.neg(48, 50, 980, 470, 760, 230, 86)          # the patch over "Kutcher"

# ================================================================ F+G: 306-358 "You might know him as / Michael Kelso"
# That '70s Show playing: the credits and the gang under the typing (the reel's typed line with its box), then Kelso
g = comp("c_fg", 306, 358, INK)


def chars(word, k):
    return [(ch, k + i) for i, ch in enumerate(word)]


cuts(g, 0, [("k1_credits", 14), ("k6_couch", 6), ("k2_smile", 12), ("k5_fez", 7), ("k4_diner", 13)])
shade(g, 0, 22, 0.5)
shade(g, 22, 52, 0.22)
TY = f"font-size:200px;font-weight:400;letter-spacing:-0.025em;{WT}"
g.typed(0, 22, chars("you", 0) + [(" ", g.L("might"))] + chars("might", g.L("might")), TY, "top:330px;", 60)
t2 = g.typed(0, 22, chars("know", g.L("know")) + [(" ", g.L("him"))] + chars("him", g.L("him")) + [(" ", g.L("as_"))] + chars("as", g.L("as_")),
             TY, "top:510px;", 60)
g.typed_flash(t2, 15, 2, MINT, INK, "#FFFFFF", blend=False)
g.words(22, 52, [("Michael", g.L("michael"), "font-weight:500;margin-right:0.22em;"), ("Kelso", g.L("kelso"), "font-weight:700;")],
        f"font-size:196px;{WT}", "top:420px;", 60)

# ================================================================ H: 358-432 "the dim-witted guy from That '70s Show"
# Kelso on video (uneven: 10, 5, 11, 7 frames, a negative at each cut), the gang in the basement on "That '70s", the
# show's own title card on "Show"
h = comp("c_h", 358, 432, INK)
cuts(h, 0, [("h_lip", 10), ("h_party", 5), ("h_sling", 11), ("h_couch", 7)])
for k in (10, 15, 26):
    h.neg(k, k + 1, 0, 0, 1920, 1080, 85)
shade(h, 0, 33, 0.3)
h.words(0, 33, [("THE", 0), ("DIM-WITTED", h.L("dim")), ("GUY", h.L("guy")), ("FROM", h.L("from_"))],
        f"font-size:104px;font-weight:600;letter-spacing:0.01em;{WT}width:1500px;display:flex;justify-content:space-between;",
        "top:470px;", 60, drift=False)
h.video("assets/clips/h_gang2.mp4", 33, 51, 1)
h.neg(33, 34, 0, 0, 1920, 1080, 85)
shade(h, 33, 51, 0.24)
h.words(33, 51, [("THAT", 33, "margin-right:0.22em;"), ("’70S", h.L("seventy"))],
        f"font-size:176px;font-weight:700;letter-spacing:-0.02em;{WT}", "top:440px;", 60)
h.video("assets/clips/h_title.mp4", 51, 74, 1)

# ================================================================ I+J: 432-533 "But in real life, he's one of the smartest investors in tech"
# one continuous part, as the Attention Compound reel cuts his interviews: six takes of uneven length (14, 9, 22, 6,
# 17, 33 frames) with two-frame flashes and a negative between them; the line stays while they change
ij = comp("c_ij", 432, 533, INK)
cuts(ij, 0, [("j_pqwide", 14), ("j_sv1", 9), ("j_conan2", 28), ("j_cnbc2", 17), ("j_sv3", 33)])   # v6.2: no 6-frame ET flash at 0:16
ij.flashbox(14, 16, "#FFFFFF", 0.8)
ij.neg(51, 52, 0, 0, 1920, 1080, 85)
ij.flashbox(68, 70, "#FFFFFF", 0.8)
shade(ij, 0, 101, 0.3)
ij.words(0, 28, [("But", 0, "margin-right:0.24em;"), ("in", ij.L("in1"), "margin-right:0.24em;"), ("real", ij.L("real"), "margin-right:0.24em;"),
                 ("life,", ij.L("life"))], f"font-size:156px;font-weight:400;{WT}", "top:450px;", 60)
lines2(ij, 28, 101, [("he’s", 28), ("one", ij.L("one")), ("of", ij.L("of")), ("the", ij.L("the2")), ("smartest", ij.L("smartest"))],
       [("investors", ij.L("investors")), ("in", ij.L("in2")), ("tech", ij.L("tech"))], 124, 176, 352, 500, 400, 700)
ij.neg(86, 88, 260, 470, 820, 230, 86)         # the patch over "investors"
