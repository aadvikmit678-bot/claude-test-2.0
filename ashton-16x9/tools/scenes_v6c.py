# ================================================================ 53.2-78.8 s (v6, new): "Then comes 2023 ... long before the money showed up."
# Built the same way: every word on its frame in the reel's stepped entrance; pictures change under a line that
# stays; the reel's devices (a big word in difference blend over changing pictures, a photo turned to LED dots with a
# starburst, the typed line with its box, the logo on the white page drifting left, white box flashes, negatives).

# ================================================================ S1: 1596-1658 "Then comes 2023."
# the reel's "THEN something BREAKS": small caps above, the year huge in difference blend. The user: not a fast
# montage, two or three videos: the 2023 CNBC interview on his AI fund, wide, then Ashton
s1 = comp("c_s1", 1596, 1658, INK)
cuts(s1, 0, [("c23_wide", 30), ("c23_ash", 32)])
shade(s1, 0, 62, 0.24)
s1.words(s1.L("then"), 62, [("THEN", s1.L("then"), "margin-right:0.4em;"), ("COMES", s1.L("comes"))],
         "font-size:104px;font-weight:600;letter-spacing:0.04em;color:#FFFFFF;", "top:250px;", 61, blend=True)
s1.words(s1.L("y2023"), 62, [("2023", s1.L("y2023"))], "font-size:400px;font-weight:700;letter-spacing:-0.04em;color:#FFFFFF;",
         "top:360px;", 60, blend=True)
s1.neg(30, 31, 0, 0, 1920, 1080, 85)
s1.flashbox(60, 62, "#FFFFFF", 0.85)

# ================================================================ S2: 1658-1791 "Ashton sits down with Dario Amodei in Beverly Hills to invest in Anthropic."
s2 = comp("c_s2", 1658, 1791, INK)
# "Ashton sits down with": the Disrupt stage, everyone seated, then him
cuts(s2, 0, [("s_wide", 18), ("s_ash", 12)])
shade(s2, 0, 30, 0.3)
lines2(s2, 0, 30, [("Ashton", 0), ("sits", s2.L("sits")), ("down", s2.L("down")), ("with", s2.L("with2"))], [], 140, 0, 440)
# "Dario Amodei": v6.2, the user's own Dario video (his conversation with Nikhil Kamath), him talking, not a photo
s2.video("assets/clips/dario_v.mp4", 30, 54, 1)
s2.neg(30, 31, 0, 0, 1920, 1080, 85)
lowband(s2, 30, 54)
s2.words(s2.L("dario"), 54, [("Dario", s2.L("dario"), "margin-right:0.22em;"), ("Amodei", s2.L("amodei"))],
         f"font-size:200px;font-weight:700;letter-spacing:-0.03em;{WT}", "top:760px;", 60)
# "in Beverly Hills": the park sign and the hedge letters, drifting smoothly
b1 = s2.img("assets/img/bh1.jpg", 54, 67, 1)
s2.smooth(f"#{b1}", 54, 67, "x", 0, -50)
b2_ = s2.img("assets/img/bh2.jpg", 67, 79, 1)
s2.smooth(f"#{b2_}", 67, 79, "scale", 1.0, 1.05)
s2.neg(67, 68, 0, 0, 1920, 1080, 85)
lowband(s2, 54, 79)
s2.words(54, 79, [("in", s2.L("in4"), "margin-right:0.24em;"), ("Beverly", s2.L("beverly"), "margin-right:0.24em;"), ("Hills", s2.L("hills"))],
         f"font-size:170px;font-weight:400;{WT}", "top:800px;", 60)
# "to invest in Anthropic": the reel's LED starburst (463-471), here Claude's own starburst in dots, growing smoothly
# and bursting on "Anthropic"
s2.box(79, 133, "left:0;top:0;width:1920px;height:1080px;background:#000;", 1, 4)
st = s2.img("assets/img/star_led.png", 79, 133, 2)
st2 = s2.img("assets/img/star_led2.png", 79, 133, 3, "opacity:0;")
KA = s2.L("anthropic2")
for sid in (st, st2):                       # v6.2, the user: a bit faster
    s2.smooth(f"#{sid}", 79, 90, "scale", 0.38, 0.92, "power3.out")
    s2.smooth(f"#{sid}", 90, KA, "scale", 0.92, 0.98, "none")
    s2.smooth(f"#{sid}", KA, KA + 12, "scale", 1.05, 1.45, "power3.out")
    s2.smooth(f"#{sid}", KA + 12, 133, "scale", 1.45, 1.52, "none")
s2.twinkle(f"#{st2}", 79, KA + 7, 6, 0.0, 0.9)   # ends before the set that hides it
grainrun(s2, 79, 133, 91)
s2.flashbox(s2.L("anthropic2"), s2.L("anthropic2") + 2, "#FFFFFF", 0.9)
s2.set(f"#{st}", "{opacity:0.62}", s2.L("anthropic2") + 7)
s2.set(f"#{st2}", "{opacity:0}", s2.L("anthropic2") + 7)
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
# the user: Ashton's interview, then his fund's logo animated. Ashton on CNBC (2023, the AI fund) under "His fund";
# Sound Ventures' "(((SOUND)))" opening out from its centre like a sound wave under "is already"
s4.video("assets/clips/f_ash.mp4", 0, 20, 1)
s4.neg(0, 1, 0, 0, 1920, 1080, 85)
shade(s4, 0, 20, 0.28)
s4.words(0, 20, [("His", 0, "margin-right:0.24em;"), ("fund", s4.L("fund"))], f"font-size:150px;font-weight:700;{WT}", "top:440px;", 60)
paper(s4, 20, 41)
svw = s4.img("assets/img/sv_word.png", 20, 41, 5, "left:250px;top:330px;width:1420px;height:auto;", cls="")
s4.tweens.append(f'tl.fromTo("#{svw}",{{clipPath:"inset(0% 50% 0% 50%)"}},{{clipPath:"inset(0% 0% 0% 0%)",duration:{12 / FPS:.4f},ease:"power3.out",immediateRender:false}},{sec(20)});')
s4.smooth(f"#{svw}", 20, 41, "scale", 1.07, 1.0, "power2.out")
s4.words(s4.L("is2"), 41, [("is", s4.L("is2"), "margin-right:0.24em;"), ("already", s4.L("already"))], f"font-size:136px;font-weight:400;{INKT}",
         "top:660px;", 60)
# "in OpenAI": the reel's logo on the white page, drifting left smoothly (79-106, the ChatGPT mark)
paper(s4, 41, 79)
lk = s4.uid("k")
s4.body.append(f'<div id="{lk}" class="clip layer" data-start="{sec(41)}" data-duration="{sec(38)}" data-track-index="2" '
               'style="z-index:5;display:flex;align-items:center;justify-content:center;gap:56px;">'
               f'<span id="{lk}n" class="t" style="font-size:120px;font-weight:400;color:#6E6E6E;">in</span>'
               f'<img id="{lk}m" src="assets/img/n_openai.png" style="width:200px;height:200px;">'
               f'<img id="{lk}w" src="assets/img/oai_word.png" style="height:150px;width:auto;"></div>')
# v6.2, the user: the slow slide left looked bad. The mark spins in, the name opens out, the lockup breathes in a touch
s4.tweens.append(f'tl.fromTo("#{lk}n",{{opacity:0,x:40}},{{opacity:1,x:0,duration:{6 / FPS:.4f},ease:"power3.out",immediateRender:false}},{sec(41)});')
s4.tweens.append(f'tl.fromTo("#{lk}m",{{scale:0.4,rotation:-140,opacity:0}},{{scale:1,rotation:0,opacity:1,duration:{12 / FPS:.4f},ease:"power3.out",immediateRender:false}},{sec(42)});')
reveal(s4, f"#{lk}w", 46, 11, "left")
s4.smooth(f"#{lk}", 41, 79, "scale", 1.0, 1.04, "none")

# ================================================================ S5: 1911-2025 "So he asks Sam Altman for permission to back his biggest rival."
s5 = comp("c_s5", 1911, 2025, INK)
s5.video("assets/clips/e_cnbc3.mp4", 0, 19, 1)
shade(s5, 0, 19, 0.28)
lines2(s5, 0, 19, [("So", 0), ("he", s5.L("he4")), ("asks", s5.L("asks"))], [], 150, 0, 440)
# "Sam Altman": v6.2, the user's Sam Altman video (close on him, listening); the name in the upper right, over the
# window behind him, clear of his face
s5.video("assets/clips/sam_a.mp4", 19, 38, 1)
s5.neg(19, 20, 0, 0, 1920, 1080, 85)
topband(s5, 19, 38)
s5.words(19, 38, [("Sam", s5.L("sam"), "margin-right:0.22em;"), ("Altman", s5.L("altman"))],
         f"font-size:176px;font-weight:700;letter-spacing:-0.03em;{WT}", "top:96px;justify-content:flex-end;padding-right:120px;", 60)
# "for permission": Prime Quadrant, the reel's white box behind the word
s5.video("assets/clips/q_pq.mp4", 38, 59, 1)
shade(s5, 38, 59, 0.28)
pm = s5.words(38, 59, [("for", s5.L("for_"), "margin-right:0.24em;"), ("permission", s5.L("permission"))],
              f"font-size:176px;font-weight:400;{WT}", "top:440px;", 60)
s5.flash(pm, ("permission",), 52, 2, "#FFFFFF", "#0B0B0B", "")
# "to back his biggest rival": the two companies face each other on a grainy black page. v6.2, the user: the slide
# looked stuck. Now nothing slides and nothing stops: Anthropic's tile pops in on "to", OpenAI's on "back" (scale and
# a turn, overshooting a little), the pair keeps pushing in slowly to the end, and both tiles punch on "rival"
s5.box(59, 114, "left:0;top:0;width:1920px;height:1080px;background:#000;", 1, 4)
grainrun(s5, 59, 114, 57, 2)
pair = s5.uid("g")
s5.body.append(f'<div id="{pair}" class="clip layer" data-layout-allow-overflow data-start="{sec(59)}" data-duration="{sec(55)}" data-track-index="2" style="z-index:3;">'
               f'<img id="{pair}a" src="assets/img/c_icon.png" style="position:absolute;left:330px;top:330px;width:420px;height:420px;opacity:0;">'
               f'<div id="{pair}b" style="position:absolute;left:1170px;top:330px;width:420px;height:420px;border-radius:86px;background:#FFFFFF;'
               'display:flex;align-items:center;justify-content:center;opacity:0;"><img src="assets/img/n_openai.png" style="width:250px;height:250px;"></div></div>')
K_RIVAL = s5.L("rival")
for sfx_, k_, rot in (("a", 59, -16), ("b", s5.L("back"), 16)):
    s5.tween(f'tl.fromTo("#{pair}{sfx_}",{{scale:0.42,rotation:{rot},opacity:0}},{{scale:1,rotation:0,opacity:1,duration:{10 / FPS:.4f},'
             f'ease:"back.out(1.5)",immediateRender:false}},{sec(k_)});')
    # the punch: up in two frames, settling in nine (two tweens whose values meet, so any seek order is exact)
    s5.smooth(f"#{pair}{sfx_}", K_RIVAL, K_RIVAL + 2, "scale", 1, 1.13, "power2.out")
    s5.smooth(f"#{pair}{sfx_}", K_RIVAL + 2, K_RIVAL + 11, "scale", 1.13, 1, "power2.out")
s5.smooth(f"#{pair}", 59, 114, "scale", 1.0, 1.07, "none")
s5.words(59, 114, [("to", s5.L("to3"), "margin-right:0.24em;"), ("back", s5.L("back"), "margin-right:0.24em;"), ("his", s5.L("his3"))],
         f"font-size:120px;font-weight:400;{WT}", "top:120px;", 60)
s5.words(s5.L("biggest"), 114, [("biggest", s5.L("biggest"), "margin-right:0.22em;"), ("rival", s5.L("rival"))],
         f"font-size:170px;font-weight:700;letter-spacing:-0.03em;{WT}", "top:800px;", 60)
s5.neg(s5.L("rival"), s5.L("rival") + 2, 1120, 280, 520, 520, 85)
s5.neg(104, 105, 0, 0, 1920, 1080, 85)

# ================================================================ S6: 2025-2070 "And Sam says yes."
s6 = comp("c_s6", 2025, 2070, INK)
# v6.2, the user: Sam Altman's own B-roll. Sam laughing on the right half of the frame; the words on the left, clear
# of his face; "yes." huge with the reel's white box flash
s6.video("assets/clips/sam_b.mp4", 0, 45, 1)
s6.neg(0, 1, 0, 0, 1920, 1080, 85)
shade(s6, 0, 45, 0.3)
s6.words(0, 19, [("And", 0, "margin-right:0.24em;"), ("Sam", s6.L("sam2"), "margin-right:0.24em;"), ("says", s6.L("says"))],
         f"font-size:128px;font-weight:400;{WT}", "top:450px;justify-content:flex-start;padding-left:110px;", 60)
ys_ = s6.words(19, 45, [("yes.", 19)], f"font-size:420px;font-weight:700;letter-spacing:-0.045em;{WT}",
               "top:270px;justify-content:flex-start;padding-left:90px;", 60)
s6.set(f"#{ys_['@row']}lb", "{right:'-0.42em'}", 19)        # the box takes in the full stop (the word enters 0.3 em right of its place)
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
# a money counter flicking through bills, the WALL ST sign, the tickers; the figure typed as at the start
cuts(s7, 48, [("b75_count", 45), ("b75_wall", 16), ("b75_tick", 16)])   # the user: new B-roll here, not the opening's bills
for kk, w_ in ((57, 1), (71, 0), (98, 0), (112, 1)):
    if w_:
        s7.neg(kk, kk + 1, 0, 0, 1920, 1080, 85)
    else:
        s7.neg(kk, kk + 2, 0, 420, 1920, 260, 85)
shade(s7, 48, 125, 0.38)
# v6.2, the user: "$7.5 billion" on one line. "$7.5" typed in as before, "billion" on its frame beside it
bl = s7.words(48, 125, [([("$", 48), ("7", 48), (".", s7.L("point")), ("5", s7.L("five"))], 48, "font-weight:400;margin-right:0.2em;"),
                        ("billion", s7.L("billion2"), "font-weight:700;")],
              f"font-size:250px;letter-spacing:-0.035em;{WT}", "top:400px;", 60)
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
pics(s9, 36, [("ash11_th.jpg", 2)], 1)
ledrun(s9, 38, 53, "ash11_led1.jpg", "ash11_led2.jpg", 1, "", (1.05, 1.09))
s9.words(27, 53, [("impossible", 27)], "font-size:280px;font-weight:700;letter-spacing:-0.04em;color:#FFFFFF;", "top:400px;", 60, blend=True)
# "long before the money showed up.": one line that stays while Disrupt, WIRED and the money go by, then the black page
cuts(s9, 53, [("z_disrupt", 15), ("y_w1", 7), ("gm_c1", 8), ("nm_a", 7)])   # v6.2: 30 fps money
s9.neg(53, 54, 0, 0, 1920, 1080, 85)
s9.neg(75, 76, 0, 0, 1920, 1080, 85)
shade(s9, 53, 90, 0.34)
s9.words(53, 135, [("long", s9.L("long"), "margin-right:0.24em;"), ("before", s9.L("before"))], f"font-size:150px;font-weight:400;{WT}", "top:330px;", 60)
s9.words(s9.L("the5"), 135, [("the", s9.L("the5"), "margin-right:0.22em;"), ("money", s9.L("money"), "margin-right:0.22em;"),
                             ("showed", s9.L("showed"), "margin-right:0.22em;"), ("up.", s9.L("up2"))],
         f"font-size:170px;font-weight:700;letter-spacing:-0.03em;{WT}", "top:500px;", 60)
s9.neg(96, 98, 0, 470, 1920, 250, 85)
