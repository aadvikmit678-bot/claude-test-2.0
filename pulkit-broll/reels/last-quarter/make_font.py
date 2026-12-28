"""Build assets/fonts/LastQuarterCaps.ttf: the caps of the reference reel.
Base: TeX Gyre Heros Bold (GUST Font License: modified versions allowed under a new name). Each letter is stretched to the
ink width measured in the reel (cap height 52.6 px there = 700 units here), Q and R are redrawn from a 9x zoom of the reel,
and the side bearings come from the measured gaps between letters. usage: python3 make_font.py"""
from fontTools.ttLib import TTFont
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

SRC = "/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyreheros-bold.otf"   # apt: fonts-texgyre
U = 700 / 52.6                                    # units per reel pixel
base = TTFont(SRC); gs = base.getGlyphSet(); cmap = base.getBestCmap()
bp = BoundsPen(gs); gs["H"].draw(bp); SY = 700 / bp.bounds[3]
# measured ink widths in reel pixels (threshold edges included), and the default stretch for letters the reel doesn't use
INK = dict(A=52.8, D=47.2, E=41.6, F=39.6, H=45.6, I=11.8, L=37.6, M=56.8, N=45.6, O=53.2, Q=53.2, S=45.8, T=43.8, U=45.2, V=51.0, W=71.5, Y=51.8, R=45.8)
STRETCH = 1.059
# side bearings in reel pixels (left, right): straight stems, rounds, diagonals
S, C, X = 3.4, 1.9, 0.6
SB = dict(A=(X, X), D=(S, C), E=(S, 1.7), F=(S, 1.6), H=(S, S), I=(S, S), L=(S, 1.6), M=(S, S), N=(S, S), O=(C, C), Q=(C, C), S=(1.5, 1.4),
          T=(1.4, 1.4), U=(2.9, 2.9), V=(X, X), W=(X, X), Y=(X, X), R=(S, 1.5), B=(S, 1.7), C=(C, 1.4), G=(C, 3.0), J=(1.2, 3.0), K=(S, 0.6), P=(S, 1.5), X=(X, X), Z=(1.4, 1.4))
glyphs, metrics, cm = {}, {}, {}

def pt(x, y, x0, base_y=730.7): return ((x - x0) * U, (base_y - y) * U)

def add(name, char, draw, ink_w, sb):
    tp = TTGlyphPen(None); q = Cu2QuPen(tp, max_err=0.6, reverse_direction=True)
    draw(TransformPen(q, (1, 0, 0, 1, sb[0] * U, 0))); glyphs[name] = tp.glyph(); metrics[name] = (round((ink_w + sb[0] + sb[1]) * U), round(sb[0] * U)); cm[ord(char)] = name

def from_heros(ch, ink=None):
    g = cmap[ord(ch)]; b = BoundsPen(gs); gs[g].draw(b); x0, y0, x1, y1 = b.bounds or (0, 0, 0, 0)
    kx = (ink * U / (x1 - x0)) if ink else STRETCH * SY
    return (lambda pen: gs[g].draw(TransformPen(pen, (kx, 0, 0, SY, -x0 * kx, 0)))), (x1 - x0) * kx / U

def draw_Q(pen):
    x0 = 469.7; P = lambda x, y: pt(x, y, x0)
    fo, _ = from_heros("O", INK["O"]); fo(pen)                       # the bowl is the reel's O
    a, b, c, d = P(504.6, 729.2), P(511.4, 743.3), P(520.8, 737.8), P(513.0, 724.6)      # the bar that leaves the bowl, below the line
    pen.moveTo(a); pen.lineTo(d); pen.lineTo(c); pen.lineTo(b); pen.closePath()

def draw_R(pen):
    x0 = 772.2; P = lambda x, y: pt(x, y, x0); top, bot = 678.1, 730.7
    pen.moveTo(P(772.2, bot)); pen.lineTo(P(772.2, top)); pen.lineTo(P(800.6, top))
    pen.curveTo(P(811.0, top), P(817.7, 683.4), P(817.7, 692.4)); pen.curveTo(P(817.7, 698.2), P(814.8, 702.6), P(809.6, 704.7))
    pen.curveTo(P(813.6, 706.0), P(815.7, 709.6), P(816.2, 716.4)); pen.lineTo(P(818.0, bot)); pen.lineTo(P(806.2, bot))
    pen.lineTo(P(804.7, 716.0)); pen.curveTo(P(804.3, 712.6), P(803.0, 711.1), P(799.6, 711.1)); pen.lineTo(P(784.0, 711.1)); pen.lineTo(P(784.0, bot)); pen.closePath()
    pen.moveTo(P(784.0, 701.4)); pen.lineTo(P(798.6, 701.4)); pen.curveTo(P(803.0, 701.4), P(805.4, 699.0), P(805.4, 694.9))
    pen.curveTo(P(805.4, 690.6), P(803.0, 688.1), P(798.6, 688.1)); pen.lineTo(P(784.0, 688.1)); pen.closePath()

nd = TTGlyphPen(None); nd.moveTo((60, 0)); nd.lineTo((60, 700)); nd.lineTo((440, 700)); nd.lineTo((440, 0)); nd.closePath()
glyphs[".notdef"] = nd.glyph(); metrics[".notdef"] = (500, 60)
glyphs["space"] = TTGlyphPen(None).glyph(); metrics["space"] = (round(18.2 * U), 0); cm[32] = "space"
for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    if ch == "Q": add("Q", ch, draw_Q, INK["Q"], SB["Q"])
    elif ch == "R": add("R", ch, draw_R, INK["R"], SB["R"])
    else: d, w = from_heros(ch, INK.get(ch)); add(ch, ch, d, w, SB[ch])
for ch in "0123456789.,'’!?&-%$:/+":
    if ord(ch) in cmap: d, w = from_heros(ch); add("u%04X" % ord(ch), ch, d, w, (2.4, 2.4))
order = [".notdef", "space"] + [g for g in glyphs if g not in (".notdef", "space")]
fb = FontBuilder(1000, isTTF=True); fb.setupGlyphOrder(order); fb.setupCharacterMap(cm); fb.setupGlyf(glyphs); fb.setupHorizontalMetrics(metrics)
fb.setupHorizontalHeader(ascent=900, descent=-200); fb.setupNameTable(dict(familyName="Last Quarter Caps", styleName="Bold"))
fb.setupOS2(sTypoAscender=900, sTypoDescender=-200, usWinAscent=950, usWinDescent=250, sCapHeight=700, usWeightClass=700); fb.setupPost()
# pair spacing in font units: the first group is solved from the reel (each letter's position at 1/4 px); the rest follow suit
K = {"LA":-3,"ST":-33,"QU":-17,"UA":-33,"AR":-2,"RT":-13,"TE":-7,"ER":-10,"DO":-12,"IT":-11,"AL":7,"LO":-37,"ON":-13,"NE":-13,"IR":-10,"RE":3,"ED":-11,
     "UN":-13,"NM":-13,"MO":3,"OT":-47,"IV":-3,"VA":-123,"AT":-106,"FI":-10,"IN":7,"NI":-10,"IS":13,"SH":-7,"TH":-7,"YE":-7,"EA":-3,"WA":-100,"AY":-156,"YO":-67,
     "OU":-3,"AN":7,"NT":-13,
     "AV":-123,"AW":-100,"YA":-156,"TA":-106,"TO":-47,"OY":-67,"OV":-30,"VO":-30,"OW":-20,"WO":-20,"LT":-110,"LV":-110,"LY":-140,"PA":-90,"FA":-80,"AO":-20,"OA":-20,"AC":-25,"AG":-25,"AU":-33,"RY":-40,"RV":-30}
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
addOpenTypeFeaturesFromString(fb.font, "languagesystem DFLT dflt; languagesystem latn dflt; feature kern {\n" + "\n".join(f"  pos {k[0]} {k[1]} {v};" for k, v in K.items()) + "\n} kern;")
fb.save("assets/fonts/LastQuarterCaps.ttf"); print("ok", len(order), "glyphs")
