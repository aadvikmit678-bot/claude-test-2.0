"""The player card's interface as two transparent PNGs (Jay-Z nominated, Kanye winner). usage: python3 card.py WORK LUCIDE_ICONS"""
import subprocess, sys
W, L = sys.argv[1:3]
ic = lambda n, s: open("%s/%s.svg" % (L, n)).read().split("-->")[-1].replace('width="24"', 'width="%d"' % s).replace('height="24"', 'height="%d"' % s)
F = "file:///home/user/claude-test-2.0/kanye-west/edit/assets/fonts/"
YT = open(W + "/logo/x_youtube.svg").read().split("?>")[-1].replace("#282828", "#ffffff").replace("#212121", "#ffffff").replace('width="512px" height="116px"', 'width="232" height="53"')
def page(av, name, sub, pill, cls): return f"""<!doctype html><meta charset=utf-8><style>
@font-face{{font-family:D;src:url({F}InterDisplay-Bold.otf);font-weight:700}}@font-face{{font-family:D;src:url({F}InterDisplay-Medium.otf);font-weight:500}}
*{{box-sizing:border-box;margin:0}}body{{width:1040px;height:780px;background:transparent;font-family:D;color:#f1f1f1;position:relative;-webkit-font-smoothing:antialiased}}
.a{{position:absolute;display:flex;align-items:center}}img{{display:block}}
.p{{border-radius:40px;justify-content:center;font-weight:500}}.c{{border-radius:50%;background:#272727;justify-content:center}}</style>
<div style="position:absolute;left:55px;top:33px;width:232px;height:53px">{YT}</div>
<div class="a p" style="left:697px;top:31px;width:149px;height:58px;background:#272727;font-size:21px;gap:9px">{ic("plus",32)}Create</div>
<div class=a style="left:869px;top:43px">{ic("bell",36)}</div><img src="file://{W}/av_kanye.jpg" style="position:absolute;left:926px;top:33px;width:56px;height:56px;border-radius:50%">
<img src="file://{W}/{av}" style="position:absolute;left:54px;top:687px;width:58px;height:58px;border-radius:50%">
<div class=a style="left:130px;top:689px;font-weight:500;font-size:24px;letter-spacing:-.01em;gap:7px">{name}<svg width=17 height=17 viewBox="0 0 24 24"><circle cx=12 cy=12 r=11 fill="#aaa"/><path d="M7 12.5l3.2 3.2L17 9" stroke="#0f0f0f" stroke-width=2.6 fill=none stroke-linecap=round stroke-linejoin=round /></svg></div>
<div class=a style="left:130px;top:721px;font-weight:500;font-size:19px;color:#9a9a9a">{sub}</div>
<div class="a p" style="left:352px;top:688px;width:142px;height:57px;font-size:22px;{cls}">{pill}</div>
<div class="a c" style="left:857px;top:694px;width:57px;height:57px">{ic("bookmark",33)}</div><div class="a c" style="left:927px;top:694px;width:57px;height:57px">{ic("ellipsis",33)}</div>"""
open(W + "/card_a.html", "w").write(page("av_jay.jpg", "JAY-Z", "The Black Album", "Nominated", "background:#272727;color:#f1f1f1"))
open(W + "/card_b.html", "w").write(page("av_kanye.jpg", "Kanye West", "The College Dropout", "Winner", "background:#f4eef2;color:#0f0f0f;font-weight:500"))
js = """const{chromium}=require('playwright');(async()=>{const b=await chromium.launch();for(const n of['a','b']){const p=await b.newPage({viewport:{width:1040,height:780},deviceScaleFactor:1.5});await p.goto('file://%s/card_'+n+'.html');await p.waitForTimeout(150);await p.screenshot({path:'%s/card_'+n+'.png',omitBackground:true});}await b.close()})()""" % (W, W)
subprocess.run(["node", "-e", js], check=True)
