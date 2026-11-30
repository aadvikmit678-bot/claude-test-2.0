# ================================================================ 25.8-38.93 s (v6): "By 2016 ... Guy Oseary,"
# The user's notes: no photo montages under "By 2016" and the $250 million; videos, cut unevenly, the Attention
# Compound reel's texture; a new "end up here?" (v5's white "here?" disappeared on the bright stage); "In 2010" as the
# Sam Altman reel does its "THEN something": a big word in difference blend, pictures changing behind it.

# ================================================================ N1: 774-948 "By 2016, he'd turned $30 million into over $250 million"
n1 = comp("c_n1", 774, 948, INK, """
.num{font-variant-numeric:tabular-nums;}
""")
# "By 2016": one take of him at Disrupt, the year huge in difference blend over it (the reel's "THEN something")
n1.video("assets/clips/y_sv1.mp4", 0, 35, 1)
shade(n1, 0, 35, 0.22)
n1.words(n1.L("by"), 35, [("By", n1.L("by"), "font-size:140px;font-weight:400;margin-right:0.3em;"), ("2016", n1.L("y2016"))],
         "font-size:330px;font-weight:700;letter-spacing:-0.035em;color:#FFFFFF;", "top:330px;", 60, blend=True)
n1.flashbox(33, 35, "#FFFFFF", 0.85)
# "he'd turned $30 million": three interviews, uneven (17, 9, 23 frames)
cuts(n1, 35, [("n1_sv", 17), ("n1_pq2", 9), ("n1_cnbc", 23)])
n1.neg(52, 53, 0, 0, 1920, 1080, 85)
shade(n1, 35, 84, 0.3)
lines2(n1, 35, 84, [("he’d", n1.L("hed")), ("turned", n1.L("turned2"))], [], 124, 0, 300)
t30 = n1.words(n1.L("d30"), 84, [("$30", n1.L("d30"), "font-weight:700;margin-right:0.2em;"), ("million", n1.L("million1"), "font-weight:400;")],
               f"font-size:230px;letter-spacing:-0.03em;{WT}", "top:440px;", 60)
n1.flash(t30, ("$30",), n1.L("million1") + 6, 2, "rgba(201,249,184,0.92)", INK)
# "into over $250 million": CONAN, then a burst of money as the count climbs (4-6 frames a shot), landing on
# "million" over a held take of him (WIRED)
cuts(n1, 84, [("n1_conan", 17), ("m2", 6), ("m4", 4), ("m6", 5), ("m1", 6), ("d7_money", 13), ("n1_w", 39)])
n1.neg(101, 102, 0, 0, 1920, 1080, 85)
n1.neg(116, 118, 0, 440, 1920, 300, 85)
shade(n1, 84, 135, 0.4)
shade(n1, 135, 174, 0.3)
lines2(n1, 84, 174, [("into", n1.L("into2")), ("over", n1.L("over"))], [], 124, 0, 250)
K_COUNT, K_LAND = n1.L("d250"), n1.L("million2")
n1.body.append(f'<div id="c_n1-count" class="clip row" data-start="{sec(84)}" data-duration="{sec(90)}" data-track-index="3" '
               f'style="top:380px;z-index:60;"><div class="t num" id="c_n1-countw" style="position:relative;font-size:300px;font-weight:700;letter-spacing:-0.03em;{WT}">'
               '<span id="c_n1-countb" style="position:absolute;left:-0.04em;right:-0.06em;top:0.12em;bottom:-0.03em;opacity:0;"></span>'
               '<span id="c_n1-countt" style="position:relative;">$30</span></div></div>')
# the count, in the reel's 12 fps steps: $30 -> $250 between "two hundred" and "million"
for k in steps12(K_COUNT, K_LAND) + [K_LAND]:
    p = (k - K_COUNT) / (K_LAND - K_COUNT)
    v = 30 + 220 * (1 - (1 - p) ** 2.2)
    n1.set("#c_n1-countt", f"{{textContent:'${int(round(v))}'}}", k)
n1.words(K_LAND, 174, [("million", K_LAND)], f"font-size:150px;font-weight:400;{WT}", "top:720px;", 61)
n1.set("#c_n1-countb", f"{{opacity:1,backgroundColor:'{MINT}'}}", K_LAND + 1)
n1.set("#c_n1-countt", f"{{color:'{INK}',textShadow:'none'}}", K_LAND + 1)
n1.set("#c_n1-countb", "{opacity:0}", K_LAND + 3)
n1.set("#c_n1-countt", "{color:'#FFFFFF'}", K_LAND + 3)
n1.neg(K_LAND, K_LAND + 1, 0, 0, 1920, 1080, 85)

# ================================================================ N2: 948-1028 "So how does a Hollywood guy end up here?"
n2 = comp("c_n2", 948, 1028, INK)
cuts(n2, 0, [("n2_jobs", 9), ("n2_tribeca", 15), ("n2_tux", 6), ("n2_mila", 14)])
n2.neg(24, 25, 0, 0, 1920, 1080, 85)
shade(n2, 0, 44, 0.28)
lines2(n2, 0, 44, [("so", 0), ("how", n2.L("how")), ("does", n2.L("does")), ("a", n2.L("a2"))],
       [("Hollywood", n2.L("hollywood2")), ("guy", n2.L("guy2"))], 120, 186, 340, 470, 400, 600)
# "end up here?": him on the bright Disrupt stage, the line in black on its light wall (v5's white "here?" vanished
# there); a negative flash turns it white on dark for two frames, the reel's difference moment
n2.video("assets/clips/n_disrupt.mp4", 44, 80, 1)
n2.neg(44, 45, 0, 0, 1920, 1080, 85)
n2.words(n2.L("end"), 80, [("end", n2.L("end"), "margin-right:0.24em;"), ("up", n2.L("up"))],
         f"font-size:140px;font-weight:400;{INKT}", "top:250px;justify-content:flex-end;padding-right:120px;", 60)
n2.words(n2.L("here"), 80, [("here?", n2.L("here"))], f"font-size:300px;font-weight:700;letter-spacing:-0.035em;{INKT}",
         "top:420px;justify-content:flex-end;padding-right:110px;", 60)   # on the light wall to his left, clear of his face
n2.neg(66, 68, 1000, 380, 920, 400, 86)

# ================================================================ N3: 1028-1168 "In 2010, he started A-Grade Investments with Madonna's manager, Guy Oseary,"
n3 = comp("c_n3", 1028, 1168, INK)
# "In 2010": the reel's "THEN something BREAKS" (frames 250-288): the big word stays in difference blend while the
# pictures behind it change every 2-4 frames; a white flash opens it, so the cut from the stage is not a jump
cuts(n3, 0, [("z_cap", 3), ("n2_tux", 3), ("n_disrupt", 2), ("z_cap2", 4), ("n2_jobs", 2), ("n_cap", 3), ("y_w1", 3), ("n_tux", 4), ("z_disrupt", 3)])
n3.flashbox(0, 2, "#FFFFFF", 0.9)
shade(n3, 0, 27, 0.2)
n3.words(0, 27, [("In", 0, "font-size:150px;font-weight:400;margin-right:0.3em;"), ("2010", n3.L("y2010"))],
         "font-size:340px;font-weight:700;letter-spacing:-0.035em;color:#FFFFFF;", "top:330px;", 60, blend=True)
n3.neg(14, 15, 0, 0, 1920, 1080, 85)
# "he started": Ashton and Guy Oseary on the A-Grade stage, animated as the reel animates a photo: pushed in smoothly,
# cut to black-and-white blobs, then to LED dots
ag = n3.img("assets/img/ag1.jpg", 27, 37, 1)
push(n3, ag, 27, 37, 1.0, 1.05)
pics(n3, 37, [("ag1_th.jpg", 2)], 1)
ledrun(n3, 39, 45, "ag1_led.jpg", None, 1, "", (1.05, 1.08))
shade(n3, 27, 45, 0.42)
lines2(n3, 27, 45, [("he", n3.L("he3")), ("started", n3.L("started"))], [], 160, 0, 460)
# A-Grade Investments: the logo on the off-white page, drifting left smoothly (the logo is the word)
n3.box(45, 75, "left:0;top:0;width:1920px;height:1080px;background:#F6F6F4;", 2, 4)
agl = n3.img("assets/img/n_agrade.png", 45, 75, 5, "left:560px;top:380px;width:800px;height:auto;", cls="")
n3.smooth(f"#{agl}", 45, 75, "x", 130, -20)
# with Madonna's manager (Truth or Dare), uneven
cuts(n3, 75, [("n_mad1", 14), ("n_mad2", 20)])
n3.neg(89, 90, 0, 0, 1920, 1080, 85)
shade(n3, 75, 109, 0.24)
md = lines2(n3, 75, 109, [("with", n3.L("with_"))], [("Madonna’s", n3.L("madonnas")), ("manager", n3.L("manager"))], 120, 170, 350, 480, 400, 700)
n3.flash(md[1], ("Madonna’s", "manager"), n3.L("manager") + 7, 2, "rgba(201,249,184,0.92)", INK)
# Guy Oseary himself
n3.video("assets/clips/n_guy.mp4", 109, 140, 1)
n3.flashbox(109, 110, "#FFFFFF", 0.7)
shade(n3, 109, 140, 0.2)
n3.words(n3.L("guy3"), 140, [("Guy", n3.L("guy3"), "font-weight:700;margin-right:0.22em;"), ("Oseary", n3.L("oseary"), "font-weight:500;")],
         f"font-size:176px;{WT}", "top:740px;", 61)
