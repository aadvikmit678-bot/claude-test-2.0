# ================================================================ 25.8-42.0 s: "By 2016 ... the ideas everyone else called stupid"
# v5, the user's notes on v4: under every line several pictures or several videos, cutting (never one picture with
# type beside it); the type centred and big enough (no small words at the side); no frozen frames (every clip is
# longer than its use); plain white type over footage; no wiggle; no italic serif. "backed the ideas everyone else
# called stupid" is a Remotion motion graphic (MG2) played as a clip.

W2 = dict(by=777, y2016=784, hed=809, turned=814, d30=827, million1=848, into2=866, over=875, d250=887, million2=913,
          so=950, how=958, does=961, a2=970, hollywood2=972, guy=993, end=1001, up=1009, here=1011,
          in3=1028, y2010=1039, he3=1056, started=1062, agrade=1073, investments=1088, with_=1107, madonnas=1115,
          manager=1131, guy2=1148, oseary=1153, and_=1168, backed=1172, the3=1177, ideas=1180, everyone=1197,
          else_=1211, called=1217, stupid=1228)


def montage(c, k0, k1, items, every):
    """photos (img/*.jpg) or clips (clips/*.mp4), a new one every `every` frames from k0 to k1"""
    k, i = k0, 0
    while k < k1:
        n = items[i % len(items)]
        k_end = min(k + every, k1)
        if n.endswith(".mp4"):
            c.video(f"assets/clips/{n}", k, k_end, 1)
        else:
            c.img(f"assets/img/{n}", k, k_end, 1)
        k, i = k_end, i + 1


# ================================================================ N1: 774-950 "By 2016, he'd turned $30 million into over $250 million"
n1 = comp("c_n1", 774, 950, INK, """
.num{font-variant-numeric:tabular-nums;}
""")
L = n1.lf
# "By 2016": the year typed big and centred over him on stage and on TV, a new picture every nine frames (dimmed)
montage(n1, 0, 35, ["y_f1.mp4", "y1.jpg", "y_sv1.mp4", "y3.jpg"], 9)
shade(n1, 0, 35, 0.55)
n1.words(L(W2["by"]), 35, [("By", L(W2["by"]))], "font-size:110px;font-weight:500;letter-spacing:-0.01em;color:#FFFFFF;" + SH,
         "top:250px;", 60)
yr = n1.typed(L(W2["y2016"]), 35, [(ch, L(W2["y2016"]) + 2 * i) for i, ch in enumerate("2016")],
              "font-size:330px;font-weight:500;letter-spacing:-0.03em;color:#FFFFFF;" + SH, "top:360px;", 60)
n1.typed_flash(yr, 20, 2, MINT, INK, "#FFFFFF", blend=False)
# "he'd turned $30 million": five interviews, eleven frames each, the line centred over them
montage(n1, 35, 92, ["n1_sv.mp4", "n1_pq2.mp4", "n1_cnbc.mp4", "n1_f.mp4", "n1_conan.mp4"], 11)
for k in (46, 68):
    n1.neg(k, k + 1, 0, 0, 1920, 1080, 85)
shade(n1, 35, 92, 0.3)
n1.words(35, 92, [("he’d", L(W2["hed"]), "margin-right:0.24em;"), ("turned", L(W2["turned"]))],
         "font-size:104px;font-weight:400;color:#F2F2F2;letter-spacing:-0.015em;" + SH, "top:318px;", 60)
t30 = n1.words(L(W2["d30"]), 92, [("$30", L(W2["d30"]), "font-weight:700;margin-right:0.2em;"), ("million", L(W2["million1"]), "font-weight:400;")],
               "font-size:200px;letter-spacing:-0.025em;color:#FFFFFF;" + SH, "top:450px;", 60)
n1.flash(t30, ("$30",), L(W2["million1"]) + 6, 2, "rgba(201,249,184,0.9)", INK)
# "into over $250 million": the count climbs centred, a mint line rising behind it, over a dimmed run of his stages
montage(n1, 92, 176, ["c1.jpg", "y_w1.mp4", "c2.jpg", "c4.jpg", "y_f2.mp4", "c6.jpg", "c7.jpg", "c8.jpg", "c5.jpg"], 10)
shade(n1, 92, 176, 0.62)
n1.body.append(f'<svg id="c_n1-chart" class="clip" data-start="{sec(92)}" data-duration="{sec(84)}" data-track-index="5" '
               'style="position:absolute;left:0;top:0;width:1920px;height:1080px;z-index:45;overflow:visible;" viewBox="0 0 1920 1080">'
               '<path id="c_n1-line" d="M 120 960 C 620 930, 900 860, 1150 700 S 1620 330, 1800 210" fill="none" stroke="#C9F9B8" '
               'stroke-width="7" stroke-linecap="round" style="filter:drop-shadow(0 0 14px rgba(201,249,184,0.55));"/>'
               '<circle id="c_n1-dot" r="13" fill="#FFFFFF" style="filter:drop-shadow(0 0 18px rgba(201,249,184,0.9));"/></svg>')
n1.words(92, 176, [("into", 92, "margin-right:0.26em;"), ("over", L(W2["over"]))],
         "font-size:100px;font-weight:400;color:#EDEDED;letter-spacing:-0.015em;" + SH, "top:212px;", 60)
n1.body.append(f'<div id="c_n1-count" class="clip row" data-start="{sec(92)}" data-duration="{sec(84)}" data-track-index="3" '
               f'style="top:330px;z-index:60;"><div class="t num" style="position:relative;font-size:300px;font-weight:600;letter-spacing:-0.025em;color:#FFFFFF;{SH}">'
               '<span id="c_n1-countb" style="position:absolute;left:-0.04em;right:-0.06em;top:0.12em;bottom:-0.03em;opacity:0;"></span>'
               '<span id="c_n1-countt" style="position:relative;">$30</span></div></div>')
n1.words(L(W2["million2"]), 176, [("million", L(W2["million2"]))], "font-size:130px;font-weight:400;color:#F2F2F2;letter-spacing:-0.015em;" + SH,
         "top:660px;", 61)
n1.set("#c_n1-countb", f"{{opacity:1,backgroundColor:'{MINT}'}}", L(W2["million2"]) + 1)
n1.set("#c_n1-countt", f"{{color:'{INK}',textShadow:'none'}}", L(W2["million2"]) + 1)
n1.set("#c_n1-countb", "{opacity:0}", L(W2["million2"]) + 3)
n1.set("#c_n1-countt", "{color:'#FFFFFF'}", L(W2["million2"]) + 3)
k_into, k_lands = 92, L(W2["million2"])
n1.tween(f"""
(function(){{
  const path = document.getElementById("c_n1-line"), dot = document.getElementById("c_n1-dot"), out = document.getElementById("c_n1-countt");
  const len = path.getTotalLength();
  const st = {{p: 0}};
  const draw = () => {{
    path.style.strokeDasharray = len + " " + len;
    path.style.strokeDashoffset = String(len * (1 - st.p));
    const pt = path.getPointAtLength(len * st.p);
    dot.setAttribute("cx", pt.x); dot.setAttribute("cy", pt.y);
    out.textContent = "$" + Math.round(30 + 220 * st.p);
  }};
  tl.set(st, {{p: 0, onUpdate: draw}}, {sec(k_into)});
  tl.to(st, {{p: 1, duration: {sec(k_lands - k_into)}, ease: "power2.inOut", onUpdate: draw}}, {sec(k_into)});
}})();""")

# ================================================================ N2: 950-1028 "So how does a Hollywood guy end up here?"
# four red carpets (twelve frames each) under the question, then two tech stages under "end up here?", all centred
n2 = comp("c_n2", 950, 1028, INK)
L = n2.lf
montage(n2, 0, 51, ["n2_jobs.mp4", "n2_tribeca.mp4", "n2_tux.mp4", "n2_mila.mp4"], 13)
shade(n2, 0, 51, 0.28)
n2.words(0, 51, [("so", 0, "margin-right:0.24em;"), ("how", L(W2["how"]), "margin-right:0.24em;"), ("does", L(W2["does"]), "margin-right:0.24em;"), ("a", L(W2["a2"]))],
         "font-size:100px;font-weight:400;color:#F2F2F2;letter-spacing:-0.015em;" + SH, "top:352px;", 60)
n2.words(L(W2["hollywood2"]), 51, [("Hollywood", L(W2["hollywood2"]), "font-weight:500;margin-right:0.22em;"), ("guy", L(W2["guy"]), "font-weight:700;")],
         "font-size:176px;color:#FFFFFF;letter-spacing:-0.02em;" + SH, "top:468px;", 61)
n2.video("assets/clips/n_disrupt.mp4", 51, 64, 1)
n2.video("assets/clips/n2_sv.mp4", 64, 78, 1)
n2.neg(51, 52, 0, 0, 1920, 1080, 85)
shade(n2, 51, 78, 0.3)
n2.words(51, 78, [("end", L(W2["end"]), "font-size:120px;font-weight:400;margin-right:0.22em;"), ("up", L(W2["up"]), "font-size:120px;font-weight:400;margin-right:0.26em;"),
                  ("here?", L(W2["here"]), "font-size:280px;font-weight:700;")],
         "color:#FFFFFF;letter-spacing:-0.02em;" + SH, "top:360px;", 60)

# ================================================================ N3: 1028-1168 "In 2010, he started A-Grade Investments with Madonna's manager, Guy Oseary,"
n3 = comp("c_n3", 1028, 1168, "#F6F6F4", """
.ghost::before{content:"2010";}
""")
L = n3.lf
# the reel's "Days later": a huge pale year behind, the line typed in black, two small moving squares (kept: the user
# likes "In 2010")
n3.body.append(f'<div id="c_n3-ghost" class="clip row" data-start="0" data-duration="{sec(27)}" data-track-index="3" aria-hidden="true" '
               'style="top:-30px;z-index:10;"><div class="t ghost" style="font-size:860px;font-weight:400;letter-spacing:-0.04em;color:#E6E6E3;"></div></div>')
n3.typed(0, 27, [("I", 0), ("n", 1), (" ", 3)] + [(ch, L(W2["y2010"]) + 2 * i) for i, ch in enumerate("2010")],
         "font-size:200px;font-weight:400;letter-spacing:-0.025em;color:#111111;", "top:380px;", 60)
n3.video("assets/clips/n_tux.mp4", 4, 27, 30, "left:330px;top:250px;width:190px;height:190px;object-fit:cover;", 0.0)
n3.video("assets/clips/n_cap.mp4", 8, 27, 30, "left:1380px;top:610px;width:130px;height:130px;object-fit:cover;", 0.0)
# "he started": Ashton and Guy Oseary on the A-Grade stage, three photos
montage(n3, 27, 47, ["ag1.jpg", "ag2.jpg", "ag3.jpg"], 7)
shade(n3, 27, 47, 0.22)
n3.words(27, 47, [("he", L(W2["he3"]), "margin-right:0.24em;"), ("started", L(W2["started"]))],
         "font-size:130px;font-weight:500;color:#FFFFFF;letter-spacing:-0.02em;" + SH, "top:460px;", 60)
# A-Grade Investments: the logo on the off-white page, drifting left (no wiggle)
n3.box(47, 79, "left:0;top:0;width:1920px;height:1080px;background:#F6F6F4;", 2, 4)
ag = n3.img("assets/img/n_agrade.png", 47, 79, 5, "left:560px;top:380px;width:800px;height:auto;", cls="")
n3.tween(f'tl.fromTo("#{ag}",{{x:130}},{{x:-20,ease:"none",duration:{sec(32)}}},{sec(47)});')
# with Madonna's manager (Truth or Dare), then Guy Oseary himself
n3.video("assets/clips/n_mad1.mp4", 79, 99, 1, "", 0.0)
n3.video("assets/clips/n_mad2.mp4", 99, 120, 1, "", 0.0)
n3.neg(99, 100, 0, 0, 1920, 1080, 85)
shade(n3, 79, 120, 0.22)
n3.words(79, 120, [("with", L(W2["with_"]))], "font-size:100px;font-weight:400;color:#F2F2F2;letter-spacing:-0.015em;" + SH, "top:368px;", 60)
md = n3.words(L(W2["madonnas"]), 120, [("Madonna’s", L(W2["madonnas"]), "font-weight:700;margin-right:0.22em;"), ("manager", L(W2["manager"]), "font-weight:500;")],
              "font-size:150px;color:#FFFFFF;letter-spacing:-0.025em;" + SH, "top:480px;", 61)
n3.flash(md, ("Madonna’s", "manager"), L(W2["manager"]) + 7, 2, "rgba(201,249,184,0.9)", INK)
n3.video("assets/clips/n_guy.mp4", 120, 140, 1, "", 0.0)
shade(n3, 120, 140, 0.2)
n3.words(L(W2["guy2"]), 140, [("Guy", L(W2["guy2"]), "font-weight:700;margin-right:0.22em;"), ("Oseary", L(W2["oseary"]), "font-weight:500;")],
         "font-size:150px;color:#FFFFFF;letter-spacing:-0.025em;" + SH, "top:740px;", 61)

# ================================================================ MG2: 1168-1260 "and backed the ideas everyone else called stupid"
# the Remotion motion graphic (ashton-insider/remotion/src/mg16/MG2.tsx), rendered with real motion blur
mg2 = comp("c_mg2", 1168, 1260, "#F1F0EB")
mg2.video("assets/clips/mg2.mp4", 0, 92, 1)
