# ================================================================ 25.8-42.0 s: "By 2016 ... the ideas everyone else called stupid"
# The same language as the opening (reel DfMw6OWiKAF: typed years, difference type over footage, a big line and a
# small line, the logo on a white page), then the motion graphic the user asked for after reel DQu2ju9AXoN: pitch
# decks, logos and cars flickering every two frames, stacked "are you sure?" dialogs, and "stupid." to land on.

W2 = dict(by=777, y2016=784, hed=809, turned=814, d30=827, million1=848, into2=866, over=875, d250=887, million2=913,
          so=950, how=958, does=961, a2=970, hollywood2=972, guy=993, end=1001, up=1009, here=1011,
          in3=1028, y2010=1039, he3=1056, started=1062, agrade=1073, investments=1088, with_=1107, madonnas=1115,
          manager=1131, guy2=1148, oseary=1153, and_=1168, backed=1172, the3=1177, ideas=1180, everyone=1197,
          else_=1211, called=1217, stupid=1228)

SERIF = '@font-face{font-family:"ISI";src:url("assets/fonts/InstrumentSerif-Italic.woff2") format("woff2");font-style:italic;}'

# ================================================================ N1: 774-950 "By 2016, he'd turned $30 million into over $250 million"
n1 = comp("c_n1", 774, 950, INK, SERIF + """
.grid{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,0.06) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,0.06) 1px,transparent 1px);background-size:160px 120px;}
.num{font-variant-numeric:tabular-nums;}
""")
n1.wig = [(0, 35), (92, 176)]
L = n1.lf
# the year, typed big on the black page (the reel's "No warning!")
n1.words(L(W2["by"]), 35, [("BY", L(W2["by"]))], "font-size:70px;font-weight:600;letter-spacing:-0.01em;color:#BDBDBD;",
         "top:520px;justify-content:flex-start;padding-left:430px;", 60)
yr = n1.typed(L(W2["y2016"]), 35, [(ch, L(W2["y2016"]) + 2 * i) for i, ch in enumerate("2016")],
              "font-size:330px;font-weight:400;letter-spacing:-0.06em;color:#FFFFFF;", "top:300px;justify-content:flex-start;padding-left:600px;", 60)
n1.typed_flash(yr, 20, 2, MINT, INK, "#FFFFFF", blend=False)
n1.video("assets/clips/ov_leak.mp4", 0, 35, 30, "mix-blend-mode:screen;opacity:0.2;")
# "he'd turned $30 million" over Ashton at Disrupt (the reel's bold line and small line)
n1.video("assets/clips/n_cap.mp4", 35, 92, 1, "", 0.0)
n1.words(35, 92, [("he’d", L(W2["hed"]), "margin-right:0.24em;"), ("turned", L(W2["turned"]))],
         "font-size:68px;font-weight:400;color:#D9D9D9;letter-spacing:-0.04em;", "top:330px;justify-content:flex-start;padding-left:150px;", 60, blend=True)
t30 = n1.words(L(W2["d30"]), 92, [("$30", L(W2["d30"]))], "font-size:159px;font-weight:700;letter-spacing:-0.06em;color:#FFFFFF;",
               "top:400px;justify-content:flex-start;padding-left:140px;", 60, blend=True)
n1.words(L(W2["million1"]), 92, [("million", L(W2["million1"]))], "font-size:88px;font-weight:400;letter-spacing:-0.05em;color:#EDEDED;",
         "top:532px;justify-content:flex-start;padding-left:200px;", 61, blend=True)
n1.flash(t30, ("$30",), L(W2["million1"]) + 6, 2, "rgba(201,249,184,0.85)", INK)
# "into over $250 million": the line climbs, the figure counts, it lands on "million"
n1.box(92, 176, "left:0;top:0;width:1920px;height:1080px;", 2, 4, "grid")
n1.body.append(f'<svg id="c_n1-chart" class="clip" data-start="{sec(92)}" data-duration="{sec(84)}" data-track-index="5" '
               'style="position:absolute;left:0;top:0;width:1920px;height:1080px;z-index:20;overflow:visible;" viewBox="0 0 1920 1080">'
               '<path id="c_n1-line" d="M 150 930 C 620 900, 900 820, 1150 650 S 1620 300, 1770 200" fill="none" stroke="#C9F9B8" '
               'stroke-width="7" stroke-linecap="round" style="filter:drop-shadow(0 0 14px rgba(201,249,184,0.55));"/>'
               '<circle id="c_n1-dot" r="13" fill="#FFFFFF" style="filter:drop-shadow(0 0 18px rgba(201,249,184,0.9));"/></svg>')
n1.words(92, 176, [("into", 92, "margin-right:0.26em;"), ("over", L(W2["over"]))],
         "font-size:56px;font-weight:400;color:#BDBDBD;letter-spacing:-0.03em;", "top:250px;justify-content:flex-start;padding-left:150px;", 60)
n1.body.append(f'<div id="c_n1-count" class="clip row" data-start="{sec(92)}" data-duration="{sec(84)}" data-track-index="3" '
               'style="top:300px;justify-content:flex-start;padding-left:140px;z-index:60;"><div class="t num" style="position:relative;font-size:300px;font-weight:400;letter-spacing:-0.06em;color:#FFFFFF;">'
               '<span id="c_n1-countb" style="position:absolute;left:-0.04em;right:-0.06em;top:0.12em;bottom:-0.03em;opacity:0;"></span>'
               '<span id="c_n1-countt" style="position:relative;">$30</span></div></div>')
n1.words(L(W2["million2"]), 176, [("million", L(W2["million2"]))], "font-size:105px;font-weight:400;color:#A6A6A6;letter-spacing:-0.05em;",
         "top:600px;justify-content:flex-start;padding-left:150px;", 61)
n1.words(L(W2["million2"]) + 8, 176, [("▲ 8.3×", L(W2["million2"]) + 8)], f"font-size:62px;font-weight:500;color:{MINT};letter-spacing:-0.02em;",
         "top:612px;justify-content:flex-start;padding-left:640px;", 61)
n1.set("#c_n1-countb", f"{{opacity:1,backgroundColor:'{MINT}'}}", L(W2["million2"]) + 1)
n1.set("#c_n1-countt", f"{{color:'{INK}'}}", L(W2["million2"]) + 1)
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
n2 = comp("c_n2", 950, 1028, INK)
L = n2.lf
n2.video("assets/clips/n_tux.mp4", 0, 51, 1, "", 0.0)
n2.words(0, 51, [("so", 0, "margin-right:0.24em;"), ("how", L(W2["how"]), "margin-right:0.24em;"), ("does", L(W2["does"]), "margin-right:0.24em;"), ("a", L(W2["a2"]))],
         "font-size:68px;font-weight:400;color:#D9D9D9;letter-spacing:-0.04em;", "top:419px;", 60, blend=True)
n2.words(L(W2["hollywood2"]), 51, [("Hollywood", L(W2["hollywood2"]), "font-weight:500;margin-right:0.2em;"), ("guy", L(W2["guy"]), "font-weight:700;")],
         "font-size:128px;color:#FFFFFF;letter-spacing:-0.065em;", "top:479px;", 61, blend=True)
n2.video("assets/clips/n_disrupt.mp4", 51, 78, 1, "", 0.0)
n2.neg(51, 52, 0, 0, 1920, 1080, 85)
n2.words(51, 78, [("END UP", L(W2["end"]))], "font-size:39px;font-weight:500;letter-spacing:0.01em;color:#D0D0D0;",
         "top:584px;justify-content:flex-start;padding-left:95px;", 70, blend=True)
n2.words(L(W2["here"]), 78, [("here?", L(W2["here"]))], "font-size:350px;font-weight:400;letter-spacing:-0.07em;color:#FFFFFF;",
         "top:315px;", 60, blend=True)

# ================================================================ N3: 1028-1168 "In 2010, he started A-Grade Investments with Madonna's manager, Guy Oseary,"
n3 = comp("c_n3", 1028, 1168, "#F6F6F4", """
.ghost::before{content:"2010";}
.sq{position:absolute;overflow:hidden;border-radius:2px;}
.sq video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;}
""")
n3.wig = [(0, 27), (47, 79)]
L = n3.lf
# the reel's "Days later": a huge pale year behind, the line typed in black, two small moving squares
# the pale year behind is decoration: drawn by CSS so it is not read as a line of text
n3.body.append(f'<div id="c_n3-ghost" class="clip row" data-start="0" data-duration="{sec(27)}" data-track-index="3" aria-hidden="true" '
               'style="top:-30px;z-index:10;"><div class="t ghost" style="font-size:860px;font-weight:400;letter-spacing:-0.07em;color:#E6E6E3;"></div></div>')
n3.typed(0, 27, [("I", 0), ("n", 1), (" ", 3)] + [(ch, L(W2["y2010"]) + 2 * i) for i, ch in enumerate("2010")],
         "font-size:200px;font-weight:400;letter-spacing:-0.06em;color:#111111;", "top:380px;", 60)
n3.video("assets/clips/n_tux.mp4", 4, 27, 30, "left:330px;top:250px;width:190px;height:190px;object-fit:cover;", 0.4)
n3.video("assets/clips/n_cap.mp4", 8, 27, 30, "left:1380px;top:610px;width:130px;height:130px;object-fit:cover;", 0.8)
# "he started" over Ashton and Guy Oseary on the A-Grade stage
n3.img("assets/img/n_agstage.jpg", 27, 47, 1, cls="full pop")
n3.words(27, 47, [("he", L(W2["he3"]), "margin-right:0.24em;"), ("started", L(W2["started"]))],
         "font-size:72px;font-weight:400;color:#FFFFFF;letter-spacing:-0.05em;", "top:150px;justify-content:flex-start;padding-left:150px;", 60, blend=True)
# A-Grade Investments: the logo on the off-white page, drifting left (the reel's ChatGPT beat)
n3.box(47, 79, "left:0;top:0;width:1920px;height:1080px;background:#F6F6F4;", 2, 4)
ag = n3.img("assets/img/n_agrade.png", 47, 79, 5, "left:560px;top:380px;width:800px;height:auto;", cls="")
n3.tween(f'tl.fromTo("#{ag}",{{x:130}},{{x:-20,ease:"none",duration:{sec(32)}}},{sec(47)});')
# with Madonna's manager (Truth or Dare, black and white), the big line and the small one
n3.video("assets/clips/n_mad1.mp4", 79, 99, 1, "", 0.0)
n3.video("assets/clips/n_mad2.mp4", 99, 120, 1, "", 0.0)
n3.neg(99, 100, 0, 0, 1920, 1080, 85)
n3.words(79, 120, [("with", L(W2["with_"]))], "font-size:68px;font-weight:400;color:#F2F2F2;letter-spacing:-0.04em;text-shadow:0 2px 16px rgba(0,0,0,0.45);", "top:419px;", 60)
md = n3.words(L(W2["madonnas"]), 120, [("Madonna’s", L(W2["madonnas"]), "font-weight:700;margin-right:0.2em;"), ("manager", L(W2["manager"]), "font-weight:500;")],
              "font-size:128px;color:#FFFFFF;letter-spacing:-0.065em;", "top:479px;", 61, blend=True)
n3.flash(md, ("Madonna’s", "manager"), L(W2["manager"]) + 7, 2, "rgba(201,249,184,0.85)", INK)
# Guy Oseary himself
n3.video("assets/clips/n_guy.mp4", 120, 140, 1, "", 0.0)
n3.words(L(W2["guy2"]), 140, [("Guy", L(W2["guy2"]), "font-weight:700;margin-right:0.2em;"), ("Oseary", L(W2["oseary"]), "font-weight:500;")],
         "font-size:128px;color:#FFFFFF;letter-spacing:-0.065em;", "top:760px;", 61, blend=True)

# ================================================================ N4: 1168-1260 "and backed the ideas everyone else called stupid."
# reel DQu2ju9AXoN's devices at its pace: investor-pitch pages on grey, logos and cars on white every two frames,
# a stack of are-you-sure dialogs, then "stupid." in an italic serif
n4 = comp("c_n4", 1168, 1260, "#EDEDEB", SERIF + """
.page{position:absolute;left:470px;top:230px;width:980px;height:1200px;background:#FBFBF8;box-shadow:0 30px 80px rgba(0,0,0,0.35);
 transform-origin:50% 30%;padding:90px 90px;font-family:"ID";color:#2A2A2A;}
.page h1{font-size:74px;font-weight:600;letter-spacing:-0.04em;line-height:1.02;margin:0 0 26px;}
.page h2{font-size:40px;font-weight:400;color:#6A6A6A;letter-spacing:-0.02em;margin:0 0 50px;}
.page .ln{height:16px;background:#DCDCD8;margin:22px 0;border-radius:3px;}
.logo{position:absolute;left:50%;top:44%;transform:translate(-50%,-50%);max-width:560px;max-height:430px;}
.dlg{position:absolute;width:640px;padding:40px 36px 30px;background:#FFFFFF;border-radius:26px;box-shadow:0 24px 60px rgba(0,0,0,0.22);
 font-family:"ID";text-align:center;}
.dlg .dots{position:absolute;left:22px;top:18px;display:flex;gap:9px;}
.dlg .dots i{width:14px;height:14px;border-radius:50%;display:block;}
.dlg img{width:92px;height:92px;object-fit:contain;display:block;margin:0 auto 18px;}
.dlg b{display:block;font-size:40px;font-weight:600;letter-spacing:-0.03em;color:#111;}
.dlg span{display:block;font-size:24px;color:#777;margin:8px 0 24px;}
.dlg em{display:block;font-style:normal;background:#1F7AF2;color:#fff;border-radius:12px;font-size:26px;padding:12px 0;}
.ser{font-family:"ISI";font-style:italic;font-weight:400;letter-spacing:-0.02em;}
.ring{position:absolute;width:118px;height:118px;object-fit:contain;}
""")
n4.wig = [(0, 92)]
L = n4.lf


def page(k0, k1, title, sub, rot, z=5):
    i = n4.uid("pg")
    lines = "".join('<div class="ln" style="width:%d%%"></div>' % w for w in (96, 88, 92, 70, 94, 84, 90, 62, 86, 93))
    n4.body.append(f'<div id="{i}" class="clip page" data-start="{sec(k0)}" data-duration="{sec(k1 - k0)}" data-track-index="2" '
                   f'style="z-index:{z};"><h1>{title}</h1><h2>{sub}</h2>{lines}</div>')
    n4.tween(f'tl.fromTo("#{i}",{{rotation:{rot},scale:1.0,y:30}},{{rotation:{rot * 0.8},scale:1.06,y:0,ease:"none",duration:{sec(k1 - k0)}}},{sec(k0)});')


# grey pages: the pitch decks everyone laughed at
n4.box(0, 19, "left:0;top:0;width:1920px;height:1080px;background:radial-gradient(circle at 50% 40%,#B9B9B6,#7E7E7B);", 1, 1)
page(0, 10, "AirBed &amp; Breakfast —<br>Investor Pitch (2008)", "Book rooms with locals, rather than hotels", -9)
page(10, 19, "UberCab —<br>Investor Pitch (2009)", "Tap a button, get a ride", 8)
TOP = "font-size:110px;font-weight:700;letter-spacing:-0.06em;color:#FFFFFF;text-shadow:0 4px 30px rgba(0,0,0,0.25);"
n4.words(0, 19, [("backed", L(W2["backed"]), "margin-right:0.26em;"), ("the", L(W2["the3"]), "font-weight:400;margin-right:0.22em;"),
                 ("ideas", L(W2["ideas"]), "font-weight:400;")], TOP, "top:40px;", 60)
# white: logos and cars, a new one every two frames
n4.box(19, 60, "left:0;top:0;width:1920px;height:1080px;background:#FAFAF8;", 1, 1)
seq = ["n_uber.png", "n_airbnb_wm.png", "n_spotify.png", "c_icon.png", "n_skype.png", "n_openai.png", "@jobs", "n_airbnb_wm.png",
       "n_uber.png", "n_spotify.png", "n_openai.png", "n_skype.png"]
for i, src in enumerate(seq):
    k = 19 + 2 * i
    if k >= 43:
        break
    if src == "@jobs":
        n4.video("assets/clips/n_jobs.mp4", k, k + 2, 3, "", 0.0)
    else:
        n4.img(f"assets/img/{src}", k, k + 2, 3, "", cls="logo")
n4.words(19, 43, [("ideas", 19, "margin-right:0.22em;"), ("everyone", L(W2["everyone"]))],
         "font-size:84px;font-weight:400;letter-spacing:-0.05em;color:#111111;", "top:800px;", 60)
# the are-you-sure dialogs stacking up (the reel's "Sounds risky" / "A little wild")
n4.box(43, 60, "left:0;top:0;width:1920px;height:1080px;background:#F3F3F1;", 2, 1)
DLG = [("n_airbnb.png", "Sleep on a stranger’s airbed?", "Sounds stupid."), ("n_uber.png", "Get in a stranger’s car?", "That’s stupid."),
       ("n_spotify.png", "Music for free?", "Nobody pays for that."), ("n_skype.png", "Free calls online?", "Stupid idea."),
       ("c_icon.png", "Bet against OpenAI?", "Are you sure?")]
for i, (icon, title, sub) in enumerate(DLG):
    k = 43 + 3 * i
    left, top = 620 + 34 * i, 210 + 30 * i
    n4.body.append(f'<div id="c_n4-dlg{i}" class="clip dlg" data-start="{sec(k)}" data-duration="{sec(60 - k)}" data-track-index="3" '
                   f'style="left:{left}px;top:{top}px;z-index:{20 + i};"><div class="dots"><i style="background:#FF5F57"></i><i style="background:#FEBC2E"></i>'
                   f'<i style="background:#28C840"></i></div><img src="assets/img/{icon}"><b>{title}</b><span>{sub}</span><em>OK</em></div>')
    n4.tween(f'tl.fromTo("#c_n4-dlg{i}",{{scale:0.86,opacity:0.6}},{{scale:1,opacity:1,ease:"back.out(1.6)",duration:{sec(3)}}},{sec(k)});')
n4.words(43, 60, [("else", L(W2["else_"]), "margin-right:0.22em;"), ("called", L(W2["called"]))],
         "font-size:84px;font-weight:400;letter-spacing:-0.05em;color:#111111;", "top:880px;", 60)
# the payoff on black: "stupid." in the serif, the companies around it
n4.box(60, 92, f"left:0;top:0;width:1920px;height:1080px;background:{INK};", 2, 1)
n4.words(60, 92, [("the ideas everyone else called", 60)], "font-size:58px;font-weight:400;letter-spacing:-0.03em;color:#CFCFCF;",
         "top:300px;", 60, fade=False)
st = n4.words(L(W2["stupid"]), 92, [("stupid.", L(W2["stupid"]))], "font-size:330px;color:#FFFFFF;line-height:1;",
              "top:350px;font-family:'ISI';", 61)
n4.body[-1] = n4.body[-1].replace('class="t"', 'class="t ser"')
n4.flash(st, ("stupid.",), L(W2["stupid"]) + 6, 2, MINT, INK)
RING = ["n_uber_w.png", "n_airbnb.png", "n_spotify.png", "n_skype.png", "c_icon.png", "n_openai_w.png"]
pos = [(260, 170), (1560, 160), (180, 640), (1650, 600), (520, 860), (1300, 860)]
for i, (src, (x, y)) in enumerate(zip(RING, pos)):
    k = 60 + 2 * i
    rid = n4.img(f"assets/img/{src}", k, 92, 30, f"left:{x}px;top:{y}px;", cls="ring")
    n4.tween(f'tl.fromTo("#{rid}",{{scale:0.4,opacity:0}},{{scale:1,opacity:1,ease:"back.out(2)",duration:{sec(4)}}},{sec(k)});')
    n4.tween(f'tl.to("#{rid}",{{y:{-14 if i % 2 else 14},ease:"sine.inOut",duration:{sec(92 - k - 4)}}},{sec(k + 4)});')
