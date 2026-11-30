# ================================================================ 53.2-78.8 s (v6, new): "Then comes 2023 ... long before the money showed up."
# Built the same way: every word on its frame in the reel's stepped entrance; pictures change under a line that
# stays; the reel's devices (a big word in difference blend over changing pictures, a photo turned to LED dots with a
# starburst, the typed line with its box, the logo on the white page drifting left, white box flashes, negatives).

# ================================================================ S1: 1596-1658 "Then comes 2023."
# the reel's "THEN something BREAKS": small caps above, the year huge in difference blend, the pictures behind it
# changing every 2-4 frames: 2023, the year of the AI fund (CNBC), Disrupt, the fund's holdings, the IPO stage
s1 = comp("c_s1", 1596, 1658, INK)
SRC1 = ["n1_cnbc", "b_fund", "s_ash", "ipo_word", "e_cnbc3", "y_sv1", "ipo_med", "j_sv2", "b_fund", "s_wide", "n1_cnbc", "ipo_wide",
        "e_cnbc1", "ipo_word", "j_sv1", "b_fund", "n1_sv", "ipo_med2", "e_cnbc3", "y_sv1", "b_fund", "s_ash"]
LEN1 = [3, 2, 4, 3, 2, 3, 4, 2, 3, 4, 3, 2, 4, 3, 3, 4, 3, 4, 3, 2, 3, 2]
run1, k = [], 0
for f, n in zip(SRC1, LEN1):
    if k >= 62:
        break
    run1.append((f, min(62, k + n) - k))
    k += n
cuts(s1, 0, run1)
shade(s1, 0, 62, 0.24)
s1.words(s1.L("then"), 62, [("THEN", s1.L("then"), "margin-right:0.4em;"), ("COMES", s1.L("comes"))],
         "font-size:104px;font-weight:600;letter-spacing:0.04em;color:#FFFFFF;", "top:250px;", 61, blend=True)
s1.words(s1.L("y2023"), 62, [("2023", s1.L("y2023"))], "font-size:400px;font-weight:700;letter-spacing:-0.04em;color:#FFFFFF;",
         "top:360px;", 60, blend=True)
s1.neg(40, 41, 0, 0, 1920, 1080, 85)
s1.flashbox(60, 62, "#FFFFFF", 0.85)

# ================================================================ S2: 1658-1791 "Ashton sits down with Dario Amodei in Beverly Hills to invest in Anthropic."
s2 = comp("c_s2", 1658, 1791, INK)
# "Ashton sits down with": the Disrupt stage, everyone seated, then him
cuts(s2, 0, [("s_wide", 18), ("s_ash", 12)])
shade(s2, 0, 30, 0.3)
lines2(s2, 0, 30, [("Ashton", 0), ("sits", s2.L("sits")), ("down", s2.L("down")), ("with", s2.L("with2"))], [], 140, 0, 440)
# "Dario Amodei": his photo animated as the reel animates the Creation of Adam (411-473): pushed in steps, cut to
# black-and-white blobs, then to LED dots that twinkle (two dot patterns alternating)
dp = s2.img("assets/img/dario.jpg", 30, 42, 1)
push(s2, dp, 30, 42, 1.0, 1.06)
pics(s2, 42, [("dario_th.jpg", 2), ("dario_led1.jpg", 3), ("dario_led2.jpg", 2), ("dario_led1.jpg", 3), ("dario_led2.jpg", 2)], 1)
lowband(s2, 30, 54)
s2.words(s2.L("dario"), 54, [("Dario", s2.L("dario"), "margin-right:0.22em;"), ("Amodei", s2.L("amodei"))],
         f"font-size:200px;font-weight:700;letter-spacing:-0.03em;{WT}", "top:760px;", 60)
# "in Beverly Hills": the park sign and the hedge letters, drifting in steps
b1 = s2.img("assets/img/bh1.jpg", 54, 67, 1)
s2.stepped(f"#{b1}", 54, 67, "x", 0, -50, "none")
b2_ = s2.img("assets/img/bh2.jpg", 67, 79, 1)
s2.stepped(f"#{b2_}", 67, 79, "scale", 1.0, 1.05, "none")
s2.neg(67, 68, 0, 0, 1920, 1080, 85)
lowband(s2, 54, 79)
s2.words(54, 79, [("in", s2.L("in4"), "margin-right:0.24em;"), ("Beverly", s2.L("beverly"), "margin-right:0.24em;"), ("Hills", s2.L("hills"))],
         f"font-size:170px;font-weight:400;{WT}", "top:800px;", 60)
# "to invest in Anthropic": the reel's LED starburst (463-471), here Claude's own starburst in dots, growing in steps
# and bursting on "Anthropic"
s2.box(79, 133, "left:0;top:0;width:1920px;height:1080px;background:#000;", 1, 4)
st = s2.img("assets/img/star_led.png", 79, 133, 2)
s2.stepped(f"#{st}", 79, s2.L("anthropic2"), "scale", 0.38, 0.9, "out")
s2.stepped(f"#{st}", s2.L("anthropic2"), 133, "scale", 1.05, 1.55, "out")
s2.flashbox(s2.L("anthropic2"), s2.L("anthropic2") + 2, "#FFFFFF", 0.9)
s2.set(f"#{st}", "{opacity:0.62}", s2.L("anthropic2") + 7)
s2.words(79, 133, [("to", s2.L("to2"), "margin-right:0.24em;"), ("invest", s2.L("invest"), "margin-right:0.24em;"), ("in", s2.L("in5"))],
         f"font-size:130px;font-weight:400;{WT}", "top:190px;", 60)
aw = s2.img("assets/img/anth_word_w.png", s2.L("anthropic2"), 133, 61, "left:466px;top:770px;width:988px;height:auto;", cls="")
for off, o, dx in ENTER:
    s2.set(f"#{aw}", f"{{opacity:{o},x:{dx * 180:.0f}}}", s2.L("anthropic2") + off)
s2.neg(120, 122, 0, 700, 1920, 300, 85)

# ================================================================ S3: 1791-1832 "But there's one problem."
# the reel's "No warning!" (229-248): the line typed on the page with a box over the typing
s3 = comp("c_s3", 1791, 1832, INK)
s3.typed(0, 41, chars("But", 0) + [(" ", s3.L("theres"))] + chars("there’s", s3.L("theres")),
         f"font-size:180px;font-weight:400;letter-spacing:-0.025em;{WT}", "top:300px;", 60)
p2 = s3.typed(s3.L("one2"), 41, chars("one", s3.L("one2")) + [(" ", s3.L("problem"))] + [(ch, s3.L("problem") + i) for i, ch in enumerate("problem.")],
              f"font-size:230px;font-weight:700;letter-spacing:-0.03em;{WT}", "top:500px;", 60)
s3.typed_flash(p2, 20, 2, MINT, INK, "#FFFFFF", blend=False)
s3.neg(34, 36, 0, 470, 1920, 300, 85)

# ================================================================ S4: 1832-1911 "His fund is already in OpenAI."
s4 = comp("c_s4", 1832, 1911, INK)
# CNBC's graphic of Sound Ventures' AI fund (OpenAI, Anthropic, Stability), the line in black on its light side
s4.video("assets/clips/b_fund.mp4", 0, 41, 1)
s4.neg(0, 1, 0, 0, 1920, 1080, 85)
s4.words(0, 41, [("His", 0, "margin-right:0.24em;"), ("fund", s4.L("fund"))], f"font-size:136px;font-weight:700;{INKT}",
         "top:262px;justify-content:flex-end;padding-right:110px;", 60)
s4.words(s4.L("is2"), 41, [("is", s4.L("is2"), "margin-right:0.24em;"), ("already", s4.L("already"))], f"font-size:136px;font-weight:400;{INKT}",
         "top:408px;justify-content:flex-end;padding-right:110px;", 60)   # clear of the graphic's ANTHROPIC (y 593-721)
# "in OpenAI": the reel's logo on the white page, drifting left in steps (79-106, the ChatGPT mark)
s4.box(41, 79, "left:0;top:0;width:1920px;height:1080px;background:#F6F6F4;", 2, 4)
lk = s4.uid("k")
s4.body.append(f'<div id="{lk}" class="clip layer" data-start="{sec(41)}" data-duration="{sec(38)}" data-track-index="2" '
               'style="z-index:5;display:flex;align-items:center;justify-content:center;gap:56px;">'
               f'<span class="t" style="font-size:120px;font-weight:400;color:#6E6E6E;">in</span>'
               '<img src="assets/img/n_openai.png" style="width:200px;height:200px;">'
               '<img src="assets/img/oai_word.png" style="height:150px;width:auto;"></div>')
s4.stepped(f"#{lk}", 41, 79, "x", 140, -30, "none")

# ================================================================ S5: 1911-2025 "So he asks Sam Altman for permission to back his biggest rival."
s5 = comp("c_s5", 1911, 2025, INK)
s5.video("assets/clips/e_cnbc3.mp4", 0, 19, 1)
shade(s5, 0, 19, 0.28)
lines2(s5, 0, 19, [("So", 0), ("he", s5.L("he4")), ("asks", s5.L("asks"))], [], 150, 0, 440)
# "Sam Altman": OpenAI's mark in LED dots (twinkling), the name beside it
s5.box(19, 38, "left:0;top:0;width:1920px;height:1080px;background:#000;", 1, 4)
pics(s5, 19, [("oai_led1.jpg", 3), ("oai_led2.jpg", 2), ("oai_led1.jpg", 3), ("oai_led2.jpg", 2), ("oai_led1.jpg", 3), ("oai_led2.jpg", 2), ("oai_led1.jpg", 4)], 2,
     "left:-470px;")                                       # the mark on the left, the name on the right
s5.words(19, 38, [("Sam", s5.L("sam"), "margin-right:0.22em;"), ("Altman", s5.L("altman"))],
         f"font-size:190px;font-weight:700;letter-spacing:-0.03em;{WT}", "top:440px;justify-content:flex-start;padding-left:900px;", 60)
# "for permission": Prime Quadrant, the reel's white box behind the word
s5.video("assets/clips/q_pq.mp4", 38, 59, 1)
shade(s5, 38, 59, 0.28)
pm = s5.words(38, 59, [("for", s5.L("for_"), "margin-right:0.24em;"), ("permission", s5.L("permission"))],
              f"font-size:176px;font-weight:400;{WT}", "top:440px;", 60)
s5.flash(pm, ("permission",), 52, 2, "#FFFFFF", "#0B0B0B", "")
# "to back his biggest rival": the two companies face each other on black, sliding in from the edges in steps
s5.box(59, 114, "left:0;top:0;width:1920px;height:1080px;background:#000;", 1, 4)
ta = s5.img("assets/img/c_icon.png", 59, 114, 3, "left:330px;top:330px;width:420px;height:420px;", cls="")
s5.body[-1] = s5.body[-1].replace("<img ", "<img data-layout-allow-overflow ", 1)
tb = s5.uid("o")
s5.body.append(f'<div id="{tb}" class="clip" data-layout-allow-overflow data-start="{sec(59)}" data-duration="{sec(55)}" data-track-index="2" '
               'style="position:absolute;left:1170px;top:330px;width:420px;height:420px;border-radius:86px;background:#FFFFFF;z-index:3;'
               'display:flex;align-items:center;justify-content:center;"><img src="assets/img/n_openai.png" style="width:250px;height:250px;"></div>')
s5.stepped(f"#{ta}", 59, 72, "x", -700, 0, "out")
s5.stepped(f"#{tb}", s5.L("back"), s5.L("back") + 13, "x", 700, 0, "out")
s5.words(59, 114, [("to", s5.L("to3"), "margin-right:0.24em;"), ("back", s5.L("back"), "margin-right:0.24em;"), ("his", s5.L("his3"))],
         f"font-size:120px;font-weight:400;{WT}", "top:120px;", 60)
s5.words(s5.L("biggest"), 114, [("biggest", s5.L("biggest"), "margin-right:0.22em;"), ("rival", s5.L("rival"))],
         f"font-size:170px;font-weight:700;letter-spacing:-0.03em;{WT}", "top:800px;", 60)
s5.neg(s5.L("rival"), s5.L("rival") + 2, 1120, 280, 520, 520, 85)
s5.neg(104, 105, 0, 0, 1920, 1080, 85)

# ================================================================ S6: 2025-2070 "And Sam says yes."
s6 = comp("c_s6", 2025, 2070, INK)
s6.video("assets/clips/q_pq4.mp4", 0, 19, 1)
shade(s6, 0, 19, 0.28)
lines2(s6, 0, 19, [("And", 0), ("Sam", s6.L("sam2")), ("says", s6.L("says"))], [], 150, 0, 440)
ys_ = s6.words(19, 45, [("yes.", 19)], "font-size:440px;font-weight:700;letter-spacing:-0.045em;color:#FFFFFF;", "top:250px;", 60)
s6.row_flash(ys_, 19, 2, "#FFFFFF", "#0B0B0B", "#FFFFFF")
s6.neg(33, 34, 0, 480, 1920, 240, 85)

# ================================================================ S7: 2070-2195 "Today, that stake is worth $7.5 billion."
s7 = comp("c_s7", 2070, 2195, INK)
s7.video("assets/clips/ipo_wide2.mp4", 0, 18, 1)
s7.words(0, 18, [("Today,", 0)], f"font-size:190px;font-weight:500;{INKT}", "top:430px;justify-content:flex-start;padding-left:150px;", 60)
cuts(s7, 18, [("ipo_med2", 15), ("ipo_wide", 15)])   # the wide stage: the words sit on the sky, under the wordmark
s7.neg(18, 19, 0, 0, 1920, 1080, 85)
s7.words(18, 48, [("that", s7.L("that2"), "margin-right:0.24em;"), ("stake", s7.L("stake"))], f"font-size:140px;font-weight:500;{INKT}",
         "top:300px;justify-content:flex-start;padding-left:110px;", 60)
s7.words(s7.L("is3"), 48, [("is", s7.L("is3"), "margin-right:0.24em;"), ("worth", s7.L("worth"))], f"font-size:140px;font-weight:500;{INKT}",
         "top:450px;justify-content:flex-start;padding-left:110px;", 60)
# the money again, flipping (uneven), the figure typed as at the start: "$7.5" then "billion"
cuts(s7, 48, [("m3", 9), ("d4_money", 14), ("m5", 6), ("m6", 11), ("d6_money", 4), ("m2", 10), ("m1", 7), ("d7_money", 16)], look="bwd")
for kk, w_ in ((57, 1), (71, 0), (98, 0), (112, 1)):
    if w_:
        s7.neg(kk, kk + 1, 0, 0, 1920, 1080, 85)
    else:
        s7.neg(kk, kk + 2, 0, 420, 1920, 260, 85)
shade(s7, 48, 125, 0.38)
s7.typed(48, 125, [("$", 48), ("7", 48), (".", s7.L("point")), ("5", s7.L("five"))], f"font-size:280px;font-weight:400;letter-spacing:-0.035em;{WT}", "top:280px;", 60)
bl = s7.words(s7.L("billion2"), 125, [("billion", s7.L("billion2"))], f"font-size:200px;font-weight:700;{WT}", "top:620px;", 60)
s7.flash(bl, ("billion",), s7.L("billion2") + 3, 2, MINT, INK, "")

# ================================================================ S8: 2195-2251 "So call him lucky if you want."
s8 = comp("c_s8", 2195, 2251, INK)
cuts(s8, 0, [("k7_kelso", 11), ("k8_kelso", 12)])            # Kelso again: the guy the world thinks he is
shade(s8, 0, 23, 0.3)
lines2(s8, 0, 23, [("So", 0), ("call", s8.L("call")), ("him", s8.L("him2"))], [], 150, 0, 440)
s8.video("assets/clips/l_conan.mp4", 23, 56, 1)
s8.neg(23, 24, 0, 0, 1920, 1080, 85)
shade(s8, 23, 56, 0.26)
s8.words(23, 56, [("lucky", 23)], f"font-size:320px;font-weight:700;letter-spacing:-0.04em;{WT}", "top:300px;", 60)
s8.words(s8.L("if_"), 56, [("if", s8.L("if_"), "margin-right:0.24em;"), ("you", s8.L("you2"), "margin-right:0.24em;"), ("want.", s8.L("want"))],
         f"font-size:140px;font-weight:400;{WT}", "top:700px;", 60)
s8.neg(44, 46, 420, 290, 1080, 330, 86)

# ================================================================ S9: 2251-2364 "But he was betting on the impossible long before the money showed up."
s9 = comp("c_s9", 2251, 2386, INK)
# Disrupt 2011, the red cap: the early bets
cuts(s9, 0, [("z_cap", 12), ("z_cap2", 15)])
shade(s9, 0, 27, 0.3)
s9.words(0, 27, [("But", 0, "margin-right:0.24em;"), ("he", s9.L("he5"), "margin-right:0.24em;"), ("was", s9.L("was3"), "margin-right:0.24em;"),
                 ("betting", s9.L("betting"), "margin-right:0.24em;"), ("on", s9.L("on3"), "margin-right:0.24em;"), ("the", s9.L("the4"))],
         f"font-size:130px;font-weight:400;{WT}", "top:450px;", 60)
# "impossible": young Ashton (2011) turned to LED dots, the reel's animated photo
ap = s9.img("assets/img/ash11.jpg", 27, 36, 1)
push(s9, ap, 27, 36, 1.0, 1.05)
pics(s9, 36, [("ash11_th.jpg", 2), ("ash11_led1.jpg", 3), ("ash11_led2.jpg", 2), ("ash11_led1.jpg", 3), ("ash11_led2.jpg", 2), ("ash11_led1.jpg", 3), ("ash11_led2.jpg", 2)], 1)
s9.words(27, 53, [("impossible", 27)], "font-size:280px;font-weight:700;letter-spacing:-0.04em;color:#FFFFFF;", "top:400px;", 60, blend=True)
# "long before the money showed up.": one line that stays while Disrupt, WIRED and the money go by, then the black page
cuts(s9, 53, [("z_disrupt", 15), ("y_w1", 7), ("m4", 6), ("m2", 5), ("d8_money", 4)])
s9.neg(53, 54, 0, 0, 1920, 1080, 85)
s9.neg(75, 76, 0, 0, 1920, 1080, 85)
shade(s9, 53, 90, 0.34)
s9.words(53, 135, [("long", s9.L("long"), "margin-right:0.24em;"), ("before", s9.L("before"))], f"font-size:150px;font-weight:400;{WT}", "top:330px;", 60)
s9.words(s9.L("the5"), 135, [("the", s9.L("the5"), "margin-right:0.22em;"), ("money", s9.L("money"), "margin-right:0.22em;"),
                             ("showed", s9.L("showed"), "margin-right:0.22em;"), ("up.", s9.L("up2"))],
         f"font-size:170px;font-weight:700;letter-spacing:-0.03em;{WT}", "top:500px;", 60)
s9.neg(96, 98, 0, 470, 1920, 250, 85)
