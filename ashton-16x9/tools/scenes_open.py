# ================================================================ A: 0-48 "This Hollywood actor just turned"
# reel 0-1.57 s (SHOTLIST.md): a still every 3-5 frames (an interview close-up, seated on a stage, a hearing, a stage,
# the subject beside the company's mark) under smoke, photo-negative patches and thin tracking boxes; the subject cut
# out on a flat colour; then a held portrait with a small word and a big word ("in AI"). Ours: frames from Ashton's
# interviews and stages, Sound Ventures' mark, the cut-out on mint, the A Lot Like Love walk, "Hollywood actor".
a = comp("c_a", 0, 48, INK)
a.wig = [(0, 21)]
for n, k0, k1 in (("a1", 0, 4), ("a2", 4, 8), ("a3", 8, 11), ("a4", 11, 14), ("a5", 14, 17)):
    a.img(f"assets/img/{n}.jpg", k0, k1, 1, cls="full pop")
smoke = a.img("assets/img/smoke.png", 0, 6, 40, "width:2600px;height:1080px;object-fit:fill;mix-blend-mode:screen;opacity:0.38;", cls="")
a.tween(f'tl.fromTo("#{smoke}",{{x:-520}},{{x:-180,ease:"none",duration:{sec(6)}}},0);')
a.neg(2, 4, 96, 54, 864, 475)                  # reel f3-4
a.neg(7, 8, 960, 540, 960, 540)                # reel f9
a.neg(8, 9, 920, 540, 1000, 540)               # reel f10
a.video("assets/clips/ov_track.mp4", 8, 21, 45, "mix-blend-mode:screen;opacity:0.5;")
a.img("assets/img/sv_mark.png", 14, 17, 30, "left:170px;top:300px;width:420px;height:auto;", cls="")
a.neg(15, 17, 0, 410, 1920, 238)               # reel f18-19: the band across the mark
a.box(17, 21, f"left:0;top:0;width:1920px;height:1080px;background:{MINT};", 2, 2)
cut = a.img("assets/img/a6_cut.png", 17, 21, 3, "left:700px;top:80px;width:auto;height:1000px;", cls="")
a.tween(f'tl.fromTo("#{cut}",{{x:0,y:0}},{{x:22,y:-10,ease:"none",duration:{sec(4)}}},{sec(17)});')
a.img("assets/img/smoke.png", 19, 23, 40, "width:2600px;height:1080px;left:-300px;object-fit:fill;mix-blend-mode:screen;opacity:0.4;", cls="")
a.video("assets/clips/a7_walk.mp4", 21, 48, 1, "", 0.0)
a.video("assets/clips/ov_film.mp4", 21, 26, 44, "mix-blend-mode:screen;opacity:0.45;")
wash = a.box(21, 24, "left:0;top:0;width:1920px;height:1080px;background:#FFFFFF;", 35, 2)
a.tween(f'tl.fromTo("#{wash}",{{opacity:0.38}},{{opacity:0,ease:"none",duration:{sec(3)}}},{sec(21)});')
hw = a.words(21, 48, [("Hollywood", 21, "font-size:100px;margin-right:20px;"), ("actor", 24)],
             "font-size:210px;font-weight:400;color:#F2F2F2;letter-spacing:-0.06em;",
             "top:460px;justify-content:flex-start;padding-left:780px;", 60, blend=True)
a.row_flash(hw, 30, 2, "#F4F4F4", "#111111")

# ================================================================ B: 48-128 "a $435 million bet on"
# reel 1.57-2.6 s: the red page (ours black) with a white card of a dotted drawing and two small cards drifting right;
# a big word in difference type (light on the page, black where it crosses the card), a small grey word under it, a
# box flash, then small caps that land with a box ("THE", "CODE"); faint light streaks and thin outline squares
b = comp("c_b", 48, 128, INK, """
.cardw{position:absolute;background:#FAFAF8;object-fit:contain;}
.cardbig{padding:64px 92px 64px 104px;}
.ghost{position:absolute;border:2px solid rgba(201,249,184,0.3);}
""")
b.wig = [(0, 80)]
stage = b.uid("s")
b.body.append(f'<div id="{stage}" class="layer">')
b.body.append('<img class="cardw cardbig" src="assets/img/b_card.png" style="left:652px;top:144px;width:641px;height:790px;">')
b.body.append('<img class="cardw" src="assets/img/b_small0.png" style="left:219px;top:173px;width:212px;height:247px;">')
b.body.append('<img class="cardw" src="assets/img/b_small1.png" style="left:1529px;top:572px;width:267px;height:333px;">')
b.body.append("</div>")
b.tween(f'tl.fromTo("#{stage}",{{x:0}},{{x:46,ease:"none",duration:{sec(80)}}},0);')
b.video("assets/clips/ov_leak.mp4", 0, 38, 30, "mix-blend-mode:screen;opacity:0.26;")
b.video("assets/clips/ov_leak.mp4", 40, 78, 30, "mix-blend-mode:screen;opacity:0.2;transform:scaleX(-1);")
for k0, k1, st in ((69, 73, "left:300px;top:420px;width:120px;height:120px;"), (69, 75, "left:520px;top:700px;width:90px;height:90px;"),
                   (71, 76, "left:1460px;top:300px;width:140px;height:110px;"), (72, 77, "left:1700px;top:520px;width:70px;height:170px;")):
    b.box(k0, k1, st, 20, 6, "ghost")
L = b.lf
DOL = "font-size:306px;font-weight:400;letter-spacing:-0.07em;color:#FFFFFF;"
dol = b.typed(L(53), L(117), [("$", L(53)), ("4", L(53)), ("3", L(75)), ("5", L(84))], DOL,
              "top:358px;justify-content:flex-start;padding-left:120px;", 60, blend=True)
b.typed_flash(dol, L(101), 2, MINT, INK, "#FFFFFF")
b.words(L(96), L(117), [("million", L(96))], "font-size:105px;font-weight:400;color:#A6A6A6;letter-spacing:-0.05em;",
        "top:611px;justify-content:flex-start;padding-left:440px;", 61, blend=True)
CAPS = "font-size:89px;font-weight:500;letter-spacing:-0.02em;color:#FFFFFF;"
bet = b.words(L(117), 80, [("BET", L(117))], CAPS, "top:464px;justify-content:flex-start;padding-left:380px;", 62, blend=True)
b.flash(bet, ("BET",), L(117), 2, MINT, INK)
onw = b.words(L(125), 80, [("ON", L(125))], CAPS, "top:464px;justify-content:flex-start;padding-left:900px;", 62, blend=True)
b.flash(onw, ("ON",), L(125), 2, INK, "#FFFFFF")

# ================================================================ C: 128-151 "Anthropic"
# reel 2.64-3.54 s: the logo and its name on an off-white page, drifting left at a steady pace, then the blank page
c = comp("c_c", 128, 151, "#F6F6F4")
c.wig = [(0, 23)]
lock = c.uid("k")
c.body.append(f'<div id="{lock}" class="clip layer" data-start="0" data-duration="{sec(20)}" data-track-index="2" '
              'style="display:flex;align-items:center;justify-content:center;gap:34px;">'
              '<img src="assets/img/c_icon.png" style="width:176px;height:176px;">'
              '<img src="assets/img/c_word.png" style="height:66px;width:auto;"></div>')
c.tween(f'tl.fromTo("#{lock}",{{x:130}},{{x:-12,ease:"none",duration:{sec(20)}}},0);')

# ================================================================ D: 151-246 "into $7.5 billion dollars"
# reel 3.57-5.84 s: black-and-white cinema (6, 10 and 14 frames, the last whipping in) under a thin caption in
# difference type, flipping money with a negative flash, a negative patch and an overexposed edge, a second money
# shot burnt out, then two big lines alone on black with an inverted patch and an inverted band.
# Ours: Anthropic's listing at Nasdaq (the user's IPO video), Ashton in A Lot Like Love, Ashton at the Jobs premiere
d = comp("c_d", 151, 246, INK)
d.wig = [(49, 95)]
L = d.lf
d.video("assets/clips/d1_ipo.mp4", 0, 7, 1, look="bwn")
d.video("assets/clips/d2_turn.mp4", 7, 17, 1, look="bw")
j3 = d.video("assets/clips/d3_jobs.mp4", 17, 31, 1, look="bw")
d.tween(f'tl.fromTo("#{j3}",{{x:260,scale:1.3}},{{x:0,scale:1,ease:"power3.out",duration:{sec(4)}}},{sec(17)});')
d.video("assets/clips/d4_money.mp4", 31, 47, 1, "transform:translateX(-560px);", look="bwd")
d.neg(33, 35, 0, 0, 1920, 1080, 85)
d.neg(44, 46, 96, 54, 634, 486, 85)
d.box(46, 47, "left:0;top:0;width:1920px;height:1080px;background:linear-gradient(90deg,rgba(255,255,255,0) 30%,rgba(255,255,255,0.9) 100%);", 84, 5)
d.video("assets/clips/d5_money.mp4", 47, 49, 1, "transform:translateX(-560px);", look="bwd")
d.box(47, 49, "left:0;top:0;width:1920px;height:1080px;background:rgba(255,255,255,0.5);", 84, 5)
d.video("assets/clips/ov_leak.mp4", 31, 49, 46, "mix-blend-mode:screen;opacity:0.22;")
d.words(L(155), L(164), [("into", L(155))], "font-size:72px;font-weight:400;color:#FFFFFF;letter-spacing:-0.05em;",
        "top:475px;", 60, blend=True)
BIG = "font-size:148px;font-weight:400;letter-spacing:-0.06em;color:#FFFFFF;"
d.typed(L(164), 95, [("$", L(164)), ("7", L(164)), (".", L(177)), ("5", L(186))], BIG, "top:434px;", 60, blend=True)
d.words(L(201), 95, [("billion", L(201), "margin-right:0.22em;"), ("dollars", L(216))], BIG, "top:565px;", 60, blend=True)
d.neg(51, 53, 922, 518, 998, 562, 85)          # reel f156-157
d.neg(L(216), L(216) + 2, 0, 410, 1920, 258, 85)   # reel f165-166: the band

# ================================================================ E: 246-306 "His name is Ashton Kutcher"
# reel 5.87-7.61 s: dark teal film clips (7, 7, 9, 11, 7, 7 frames, then black) under a big line in bold and medium
# and a small grey line; ours The Butterfly Effect, the small line above the name
e = comp("c_e", 246, 306, INK)
L = e.lf
for i, (k0, k1) in enumerate(((0, 7), (7, 15), (15, 25), (25, 37), (37, 45), (45, 53))):
    e.video(f"assets/clips/e{i}.mp4", k0, k1, 1, look="teal")
e.words(0, 60, [("his", 0, "margin-right:0.24em;"), ("name", L(252), "margin-right:0.24em;"), ("is", L(264))],
        "font-size:68px;font-weight:400;color:#D9D9D9;letter-spacing:-0.04em;", "top:419px;", 60, blend=True)
e.words(L(272), 60, [("Ashton", L(272), "font-weight:700;margin-right:0.2em;"), ("Kutcher", L(281), "font-weight:500;")],
        "font-size:128px;color:#FFFFFF;letter-spacing:-0.065em;", "top:479px;", 61, blend=True)

# ================================================================ F+G: 306-358 "You might know him as / Michael Kelso"
# reel 7.64-9.61 s: "No warning!" typed big on the red page (ours black) with a box over the typing, then a tiny word
# at the left over a glowing disc ("THEN" on the sun), the huge word with some letters filled with pictures
# ("something"), and pictures flickering every frame or two (the irises); ours the '70s badge and Kelso in four tones
g = comp("c_fg", 306, 358, INK, """
.kel{font-family:"ID";font-weight:400;font-size:420px;letter-spacing:-0.07em;line-height:1;color:#FFFFFF;}
.kel span{display:inline-block;}
.fill{background-size:1920px 1080px;background-position:center;-webkit-background-clip:text;background-clip:text;color:transparent;}
""")
g.wig = [(0, 52)]
L = g.lf


def chars(word, k):
    return [(ch, k + i) for i, ch in enumerate(word)]


TY = "font-size:210px;font-weight:400;letter-spacing:-0.06em;color:#FFFFFF;"
g.typed(0, 22, chars("you", L(306)) + [(" ", L(310))] + chars("might", L(310)), TY, "top:330px;", 60)
t2 = g.typed(0, 22, chars("know", L(315)) + [(" ", L(320))] + chars("him", L(320)) + [(" ", L(323))] + chars("as", L(323)),
             TY, "top:510px;", 60)
g.typed_flash(t2, 15, 2, MINT, INK, "#FFFFFF", blend=False)
g.img("assets/img/g_badge.png", 22, 30, 1, "left:560px;top:100px;width:880px;height:880px;object-fit:contain;filter:drop-shadow(0 0 60px rgba(255,140,40,0.5));", cls="")
g.words(22, 52, [("MICHAEL", 22)], "font-size:39px;font-weight:500;letter-spacing:0.01em;color:#BDBDBD;",
        "top:584px;justify-content:flex-start;padding-left:95px;", 70)
for n, k0, k1 in (("g_mint", 30, 37), ("g_orange", 37, 43), ("g_blue", 43, 44), ("g_yellow", 44, 46), ("g_blue", 46, 47),
                  ("g_yellow", 47, 48), ("g_mint", 48, 50), ("g_blue", 50, 52)):
    g.img(f"assets/img/{n}.jpg", k0, k1, 1)
letters = "".join(
    f'<span class="{"fill" if j in (1, 3) else ""}" style="{"background-image:url(assets/img/g_kelso.jpg);" if j == 1 else ("background-image:url(assets/img/g_kelso.jpg);background-position:30% 40%;" if j == 3 else "")}">{ch}</span>'
    for j, ch in enumerate("Kelso"))
g.body.append(f'<div id="c_fg-kelso" class="clip row" data-start="{sec(L(339))}" data-duration="{sec(52 - L(339))}" data-track-index="3" '
              f'style="top:255px;z-index:60;"><div class="kel">{letters}</div></div>')

# ================================================================ H: 358-432 "the dim-witted guy from That '70s Show"
# reel 9.64-11.68 s: a moving shot (backlit crowd) under spaced small caps, all at once, with negative flashes; an
# inverted frame into a second moving shot (blurred crowd) under bold caps and a small word with a pale box flash;
# ours That '70s Show moving: Kelso made up by Jackie, then the gang in the basement
h = comp("c_h", 358, 432, INK)
L = h.lf
h.video("assets/clips/h1_kelso.mp4", 0, 33, 1, look="fade")
h.words(0, 33, [("THE", 0), ("DIM-WITTED", 0), ("GUY", 0), ("FROM", 0)],
        "font-size:68px;font-weight:600;letter-spacing:-0.02em;color:#FFFFFF;width:1160px;display:flex;justify-content:space-between;",
        "top:484px;", 60, fade=False)
h.neg(12, 14, 0, 0, 1920, 1080, 85)
h.neg(32, 33, 0, 0, 1920, 1080, 85)
h.video("assets/clips/h2_gang.mp4", 33, 74, 1)
h.neg(33, 34, 0, 0, 1920, 1080, 85)
th = h.words(33, 74, [("THAT", 33, "margin-right:0.18em;"), ("’70S", L(397))],
             "font-size:159px;font-weight:700;letter-spacing:-0.06em;color:#FFFFFF;",
             "top:412px;justify-content:flex-start;padding-left:237px;", 60, blend=True)
h.words(L(409), 74, [("show", L(409))], "font-size:88px;font-weight:400;letter-spacing:-0.05em;color:#EDEDED;",
        "top:544px;justify-content:flex-start;padding-left:445px;", 61, blend=True)
h.flash(th, ("THAT", "’70S"), 46, 2, "rgba(201,249,184,0.85)", INK)

# ================================================================ I: 432-460 "But in real life"
# reel 11.71-13.28 s: the red page (ours black): small caps centred with a box as the first lands, then words set
# wide across the frame, each fading in
i_ = comp("c_i", 432, 460, INK)
i_.wig = [(0, 28)]
L = i_.lf
CAPS = "font-size:70px;font-weight:600;letter-spacing:-0.02em;color:#FFFFFF;"
bi = i_.words(0, 7, [("BUT", 0, "margin-right:0.3em;"), ("IN", L(436))], CAPS, "top:481px;", 60)
i_.flash(bi, ("BUT",), 0, 2, MINT, INK)
for text, w, x in (("REAL", "real", 698), ("LIFE", "life", 1115)):
    i_.words(L(on(w)), 28, [(text, L(on(w)))], CAPS, f"top:481px;justify-content:flex-start;padding-left:{x}px;", 60)

# ================================================================ J: 460-533 "he's one of the smartest investors in tech"
# reel 13.31-15.82 s: a talk-show clip under a bold word top left and a small line under it, a still that turns into
# LED dots, a white flash, the dots on white, the dots on black under a big two-line phrase word by word, a white box
# flash, a star burst, then the phrase alone on black. Ours: Ashton on CONAN, the Startup Battlefield stage
j = comp("c_j", 460, 533, INK, """
.burst{position:absolute;left:-480px;top:-960px;width:2880px;height:3000px;
 background:repeating-conic-gradient(from 0deg at 50% 50%, rgba(201,249,184,0.0) 0deg 9deg, rgba(201,249,184,0.85) 10deg 12deg, rgba(255,255,255,0.0) 13deg 22deg, rgba(150,180,255,0.7) 23deg 24.5deg, rgba(255,255,255,0) 25.5deg 30deg);
 -webkit-mask:radial-gradient(circle at 50% 50%, #000 0%, rgba(0,0,0,0.8) 18%, rgba(0,0,0,0) 46%);mask:radial-gradient(circle at 50% 50%, #000 0%, rgba(0,0,0,0.8) 18%, rgba(0,0,0,0) 46%);
 mix-blend-mode:screen;}
""")
j.wig = [(10, 73)]
L = j.lf
j.video("assets/clips/j_conan.mp4", 0, 10, 1)
j.words(0, 17, [("he’s", 0, "margin-right:0.2em;"), ("one", L(466))],
        "font-size:138px;font-weight:700;letter-spacing:-0.06em;color:#FFFFFF;",
        "top:171px;justify-content:flex-start;padding-left:125px;text-shadow:0 2px 18px rgba(0,0,0,0.35);", 60)
j.words(L(469), 17, [("of", L(469), "margin-right:0.22em;"), ("the", L(471))],
        "font-size:74px;font-weight:400;letter-spacing:-0.05em;color:#D0D0D0;",
        "top:302px;justify-content:flex-start;padding-left:254px;text-shadow:0 2px 14px rgba(0,0,0,0.35);", 61)
j.img("assets/img/j_stage.jpg", 10, 15, 1, cls="full pop")
j.video("assets/clips/j_dots.mp4", 14, 15, 2, "opacity:0.6;", 0.0)
j.video("assets/clips/j_dots.mp4", 15, 73, 2, "", 1 / 30)
j.box(17, 18, "left:0;top:0;width:1920px;height:1080px;background:rgba(255,255,255,0.85);", 84, 5)
j.neg(18, 20, 0, 0, 1920, 1080, 85)
j.video("assets/clips/ov_hud.mp4", 20, 54, 20, "mix-blend-mode:screen;opacity:0.22;")
burst = j.box(57, 70, "", 40, 4, "burst")
j.tween(f'tl.fromTo("#{burst}",{{scale:0.35,rotation:0,opacity:0.2}},{{scale:1.25,rotation:9,opacity:1,ease:"power2.out",duration:{sec(13)}}},{sec(57)});')
j.box(70, 73, f"left:0;top:0;width:1920px;height:1080px;background:{INK};", 45, 4)
LINE = "font-size:160px;font-weight:400;letter-spacing:-0.06em;color:#FFFFFF;"
w1 = j.words(L(477), 73, [("smartest", L(477), "margin-right:0.22em;"), ("investors", L(491))], LINE, "top:382px;", 60, blend=True)
w2 = j.words(L(506), 73, [("in", L(506), "margin-right:0.22em;"), ("tech", L(509))], LINE, "top:522px;", 60, blend=True)
j.flash(w1, ("smartest", "investors"), 54, 3, "#FFFFFF", "#111111")
j.flash(w2, ("in", "tech"), 54, 3, "#FFFFFF", "#111111")
