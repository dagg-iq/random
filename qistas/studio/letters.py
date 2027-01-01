"""قسطاس — الحروف. كل الأبعاد خارجية (حدّ الحبر)، والمحور يُشتق منها بطرح نصف السماكة.
الدخول من اليمين x=adv والخروج من اليسار x=0، والوصل دائماً شريط مستقيم سماكته H فوق خط الأساس."""
from pen import *
import pathops
class Params:
    def __init__(p, w):                      # w: 0 نحيل … 1 أسود
        L = lambda a, b: a + (b - a) * w
        p.w = w; p.H = L(46, 172); p.V = L(42, 152)
        p.A = 720; p.T = L(424, 446); p.R = L(456, 478)        # الألف، السن، الرأس الحلقي
        p.D = L(-226, -246); p.DD = L(-340, -372)             # نزول أول (ر و ن)، ونزول ثانٍ (ج ع)
        p.hb = p.H / 2; p.vb = p.V / 2; p.y = p.hb            # محور السطر
        p.sb = L(52, 40); p.rb = L(40, 28)                    # جانب مستقيم، جانب مدوّر
        p.g = L(.94, 1.06)                                    # توسيع مع الوزن
        p.pitch = L(238, 312); p.dot = L(78, 150)
        p.rx = L(118, 138); p.ry = L(126, 142)                # ربع الانعطاف نحو السطر (محور)
G = {}
def aim(dx, dy, n, axis='v'):
    """الزاوية (موجبة) التي تجعل مماس المنحنى يلتقي المماس الآخر على بعد n من نهايته — تُحسب فلا ينكسر المنحنى في أي وزن"""
    return math.degrees(math.atan2(dy - n, dx) if axis == 'v' else math.atan2(dy, dx - n))
def glyph(name):
    def reg(fn):
        def run(p, *a, **k):
            g = Glyph(p); fn(g, p, *a, **k); g.name = name; return g
        G[name] = run; return run
    return reg
def tooth(g, p, xo, h, to=0, conn=0):        # xo = الحافة اليمنى. conn: الزاوية اليمنى قائمة حتى السطر
    x = xo - p.vb; g.stroke(Path(x, h, -90).l(x, p.y + p.ry).c(x - p.rx, p.y, 180).l(min(to, x - p.rx - 1), p.y), 'h', None)
    if conn: g.stroke(Path(x, h, -90).l(x, 0)); g.bar(x - p.rx - 2, x)
    return x
# ——— الألف ———
@glyph('alef')
def _(g, p): g.adv = p.V + 2*p.sb; x = g.adv/2; g.stroke(Path(x, p.A, -90).l(x, 0)); g.anchor = dict(t=(x, p.A), b=(x, 0))
@glyph('alef_f')
def _(g, p):
    x = p.sb*.7 + p.vb; g.adv = max(x + p.vb + 108*p.g, x + p.rx + 12)
    g.stroke(Path(g.adv, p.y, 180).l(x + p.rx, p.y).c(x, p.y + p.ry, 90).l(x, p.A), None, 'h'); g.anchor = dict(t=(x, p.A), b=(x, 0))
# ——— الباء ———
def plate(g, p, x0, x1, h):                  # صحن ينتهي يساراً بطرف صاعد مائل
    x = x0 + p.vb; g.stroke(Path(x1, p.y, 180).l(x + 196*p.g, p.y).c(x + 8, p.y + 176, 97).toy(h), None, 'h')
@glyph('beh')
def _(g, p):
    W = 770*p.g; g.adv = W + p.rb + p.sb; xr = g.adv - p.sb; plate(g, p, p.rb + 20, g.adv/2, p.T - 24); tooth(g, p, xr, p.T - 24, g.adv/2 - 1)
    g.anchor = dict(t=(g.adv/2, p.H + 90), b=(g.adv/2, 0))
@glyph('beh_i')
def _(g, p, h=None): h = h or p.T; g.adv = p.pitch + 8; x = tooth(g, p, g.adv - p.sb, h); g.anchor = dict(t=(x, h), b=(x, 0))
@glyph('beh_m')
def _(g, p, h=None): h = h or p.T; g.adv = p.pitch; x = tooth(g, p, g.adv - (p.pitch - p.V)*.3, h, 0, 1); g.bar(0, g.adv); g.anchor = dict(t=(x, h), b=(x, 0))
@glyph('beh_f')
def _(g, p): g.adv = 700*p.g; plate(g, p, p.rb + 20, g.adv, p.T - 24); g.anchor = dict(t=(g.adv*.48, p.H + 90), b=(g.adv*.48, 0))
@glyph('beh_mh')
def _(g, p): h = p.T*1.15; g.adv = p.pitch; x = tooth(g, p, g.adv - (p.pitch - p.V)*.3, h, 0, 1); g.bar(0, g.adv); g.anchor = dict(t=(x, h), b=(x, 0))
# ——— النون وكأسها ———
def bowl(g, p, xo, h, W=None, tip=232, y1=None, start=True):
    W = W or 590*p.g; x = xo - p.vb; xl = xo - W + p.vb; yd = p.D + p.hb; xm = (x + xl)/2 + 4
    q = Path(x, h, -90).l(x, y1 if y1 is not None else 96).c(xm, yd, 180, .64).c(xl, 84, 95, .64).toy(tip); g.stroke(q, 'h' if start else None, 'h'); return xm
@glyph('noon')
def _(g, p): W = 590*p.g; g.adv = W + p.rb + p.sb; xm = bowl(g, p, g.adv - p.sb, p.T, W); g.anchor = dict(t=(xm, 300), b=(xm, p.D))
@glyph('noon_f')
def _(g, p): W = 580*p.g; g.adv = W + p.rb + (p.pitch-p.V)*.3; xo = p.rb + W; xm = bowl(g, p, xo, p.T, W); g.bar(xo - p.V, g.adv); g.anchor = dict(t=(xm, 300), b=(xm, p.D))
# ——— الياء ———
@glyph('yeh')
def _(g, p):
    W = 680*p.g; x0 = p.rb; xr = x0 + W - p.vb; xl = x0 + p.vb; g.adv = W + 2*p.rb; yd = p.D - 10 + p.hb; top = p.R + 34 - p.hb; n = x0 + W*.37 + p.vb; cx = x0 + W*.64
    ym = (top + yd)/2 + 16
    g.stroke(Path(x0 + W*.94, top - 34, 158).c(cx, top, 180).c(n, (top + ym)/2, -90).c(cx, ym, 0).c(xr, (ym + yd)/2, -90).c(cx - 30, yd, 180).l(x0 + W*.5, yd).c(xl, 76, 95, .64).toy(214), 'v', 'h')
    g.anchor = dict(t=(cx, p.R + 34), b=(g.adv/2, p.D - 10), q=(x0 + W*.2, 260))
@glyph('yeh_f')
def _(g, p):
    W = 590*p.g; x0 = p.rb; xr = x0 + W - p.vb; g.adv = W + p.rb + 70; yd = p.D - 30 + p.hb; xl = x0 + p.vb; x1 = x0 + W*.46
    g.bar(x1, g.adv); g.stroke(Path(xr, p.y, -90).c(x0 + W*.52, yd, 180, .66).c(xl, 72, 95, .64).toy(222), None, 'h')
    g.anchor = dict(t=(x0 + W*.5, 250), b=(x0 + W*.5, p.D - 14))
# ——— الجيم ———
def jhead(g, p, x0, xr, y, a):               # رأس الجيم: خطّاف فقوس ينساب يميناً. يعيد محوراً ينتهي عند الرأس
    x = x0 + p.vb; yt = y - p.hb; return Path(x, y - p.H - 44, 90).l(x, y - p.H - 30).c(x + 128*p.g, yt, 0).c(xr, yt - a, -13, S=.42)
def cup(g, p, q, x0, x1, k=.60, a=None):     # تجويف الجيم والعين: يكمل المحور q وينتهي بقطع عمودي
    yd = p.DD + p.hb; xl = x0 + p.vb; xm = x0 + (x1 - x0)*.58; xs, ys = q.p; top = ys + math.tan(math.radians(q.d))*(xl - xs)
    q.c(xl, (min(top, ys) + yd)/2, -90, k).c(xm, yd, 0).c(x1, yd + 36, 22); g.stroke(q, a, 'v')
@glyph('jeem')
def _(g, p):
    W = 590*p.g; x0 = p.rb; g.adv = W + 2*p.rb - 8; y = p.T + 58; xr = x0 + W - 10
    q = jhead(g, p, x0 + 34, xr - 44, y, p.H*.5 + 20); cup(g, p, q.turn(200), x0, x0 + W, .58, 'h'); g.cut([(xr, 60), (2000, 60), (2000, 900), (xr, 900)]); g.anchor = dict(t=(x0 + W*.5, y), b=(x0 + W*.64, -6), s=.86)
@glyph('jeem_f')
def _(g, p):
    W = 590*p.g; x0 = p.rb; y = p.T + 52; xr = x0 + W - 26; g.adv = xr + 62
    q = jhead(g, p, x0 + 34, xr - 44, y, p.H*.5 + 20); cup(g, p, q.turn(200), x0, x0 + W - 6, .58, 'h'); g.cut([(xr, p.H), (2000, p.H), (2000, 900), (xr, 900)])
    g.stroke(Path(xr - p.vb, y - p.H, -90).l(xr - p.vb, 0)); g.bar(xr - p.V, g.adv); g.anchor = dict(t=(x0 + W*.5, y), b=(x0 + W*.62, -6), s=.86)
def jeemA(g, p, conn):
    W = 570*p.g; x0 = 30; xr = x0 + W; y = p.T + 32; g.adv = xr + (62 if conn else p.sb*.8); g.anchor = dict(t=(x0 + W*.46, y), b=(x0 + W*.5, 0))
    if conn:                                 # الوسطية: سقف منساب فوق السطر، بلا ذراع سفلى كي يبقى الفراغ نقياً
        g.stroke(jhead(g, p, x0, xr, y, p.H*.34 + 46).f(min(60, 62)), 'h', None); g.cut([(xr, p.H), (2000, p.H), (2000, 900), (xr, 900)]); g.stroke(Path(xr - p.vb, y - p.H - 40, -90).l(xr - p.vb, 0)); g.bar(0, g.adv)
    else:                                    # الأولى: ذراعان تلتقيان في رأس مقطوع عمودياً
        q = jhead(g, p, x0, xr - 30, y, p.H*.5 + 34).turn(204).c(x0 + 120*p.g, p.y, 180, S=.44).l(0, p.y); g.stroke(q, 'h', None); g.cut([(xr, -50), (2000, -50), (2000, 900), (xr, 900)])
@glyph('jeem_i')
def _(g, p): jeemA(g, p, 0)
@glyph('jeem_m')
def _(g, p): jeemA(g, p, 1)
# ——— الدال ———
@glyph('dal')
def _(g, p):
    W = 440*p.g; x0 = p.rb; xr = x0 + W - p.vb; g.adv = W + p.rb*2; xs = x0 + 176*p.g
    g.stroke(Path(xs, p.T + 78, -aim(xr - xs, p.T + 78 - 196, 92)).c(xr, 196, -90, (.8, .72)).c(xr - 150*p.g, p.y, 180).l(x0, p.y), 'h', None); g.anchor = dict(t=(xs + 20, p.T + 78), b=(x0 + W/2, 0))
@glyph('dal_f')
def _(g, p):
    W = 400*p.g; x0 = p.rb; g.adv = x0 + W + 70; xb = x0 + W - p.vb - 6
    g.stroke(Path(xb - 128, p.T + 78, -72).toy(p.y), 'h', None); g.bar(x0, g.adv); g.anchor = dict(t=(xb - 128, p.T + 78), b=(x0 + W/2, 0))
# ——— الراء والواو ———
def tail(g, p, x, ys, x0): g.stroke(Path(x, ys, -90).l(x, 118).c(x0, p.D + p.hb, 180, .64), 'h', 'v')
@glyph('reh')
def _(g, p): W = 372*p.g; x0 = -22; g.adv = x0 + W + p.sb; tail(g, p, x0 + W - p.vb, p.T, x0); g.anchor = dict(t=(x0 + W - p.vb - 6, p.T), b=(x0 + W*.6, p.D))
@glyph('reh_f')
def _(g, p): W = 372*p.g; x0 = -22; xo = x0 + W; g.adv = xo + (p.pitch-p.V)*.3; tail(g, p, xo - p.vb, p.T, x0); g.bar(xo - p.V, g.adv); g.anchor = dict(t=(xo - p.vb - 6, p.T), b=(x0 + W*.6, p.D))
def ring(g, p, x0, y0, W, h, H=None, V=None):
    H = H or p.H; V = V or p.V; xl, xr, yb, yt = x0 + V/2, x0 + W - V/2, y0 + H/2, y0 + h - H/2; xm, ym = (xl + xr)/2, (yb + yt)/2
    g.stroke(Path(xm, yt, 0).c(xr, ym, -90).c(xm, yb, 180).c(xl, ym, 90).c(xm, yt, 0), H=H, V=V, closed=True); return xm
@glyph('waw')
def _(g, p): W = 426*p.g; x0 = 14; g.adv = x0 + W + p.rb; xm = ring(g, p, x0, 0, W, p.R); tail(g, p, x0 + W - p.vb, p.R/2, x0 - 18); g.anchor = dict(t=(xm, p.R), b=(x0 + W/2, p.D))
@glyph('waw_f')
def _(g, p): W = 426*p.g; x0 = 14; g.adv = x0 + W + 54; xm = ring(g, p, x0, 0, W, p.R); tail(g, p, x0 + W - p.vb, p.R/2, x0 - 18); g.bar(x0 + W - p.V, g.adv); g.anchor = dict(t=(xm, p.R), b=(x0 + W/2, p.D))
# ——— السين ———
TS = lambda p: p.T - 26
def teeth(g, p, xo, n=3, conn=0): s = p.pitch*.95; [tooth(g, p, xo - i*s, TS(p), xo - (i+1)*s, conn or i) for i in range(n)]; return s
@glyph('seen_i')
def _(g, p): s = p.pitch*.95; g.adv = s*2 + p.pitch + 8; xo = g.adv - p.sb; teeth(g, p, xo); g.bar(0, xo - p.V - p.rx); g.anchor = dict(t=(xo - s - p.vb, TS(p)), b=(xo - s - p.vb, 0))
@glyph('seen_m')
def _(g, p): s = p.pitch*.95; g.adv = s*2 + p.pitch; xo = g.adv - (p.pitch-p.V)*.3; teeth(g, p, xo, 3, 1); g.bar(0, g.adv); g.anchor = dict(t=(xo - s - p.vb, TS(p)), b=(xo - s - p.vb, 0))
def seenT(g, p, conn):
    s = p.pitch*.95; W = 560*p.g; xb = p.rb + W; xo = xb + 2*s; g.adv = xo + ((p.pitch-p.V)*.3 if conn else p.sb)
    teeth(g, p, xo, 2, conn); bowl(g, p, xb, TS(p), W); g.bar(xb - p.vb, xo - (0 if conn else p.V + p.rx)); conn and g.bar(xo - p.V, g.adv); g.anchor = dict(t=(xo - s - p.vb, TS(p)), b=(xb - W/2, p.D))
@glyph('seen')
def _(g, p): seenT(g, p, 0)
@glyph('seen_f')
def _(g, p): seenT(g, p, 1)
# ——— الصاد والطاء ———
def loop(g, p, x0, W, h, n=112, q=.42):              # لوزة: تصعد من السطر ثم تدور بربعين
    yt = h - p.hb; xr = x0 + W - p.vb; rx = min(190*p.g, W*q); g.stroke(Path(x0, p.y, aim(xr - rx - x0, yt - p.y, n*p.g, 'h')).c(xr - rx, yt, 0, (.76, .7)).c(xr, (yt + p.y)/2, -90).c(xr - rx, p.y, 180).l(x0, p.y)); return xr - rx
def sadI(g, p, conn):
    W = 560*p.g; xt = p.pitch - (p.pitch-p.V)*.3; x0 = xt - p.vb; tooth(g, p, xt, TS(p) - 20, 0, 1); g.bar(0, xt); xm = loop(g, p, x0, W, p.R); g.adv = x0 + W + (54 if conn else p.rb)
    if conn: g.bar(xm - 4, g.adv)
    g.anchor = dict(t=(xm - 10, p.R), b=(xm, 0))
@glyph('sad_i')
def _(g, p): sadI(g, p, 0)
@glyph('sad_m')
def _(g, p): sadI(g, p, 1)
def sadT(g, p, conn):
    W = 560*p.g; B = 560*p.g; xb = p.rb + B; x0 = xb - p.vb; bowl(g, p, xb, TS(p) - 20, B); xm = loop(g, p, x0, W, p.R); g.adv = x0 + W + (54 if conn else p.rb)
    if conn: g.bar(xm - 4, g.adv)
    g.anchor = dict(t=(xm - 10, p.R), b=(xb - B/2, p.D))
@glyph('sad')
def _(g, p): sadT(g, p, 0)
@glyph('sad_f')
def _(g, p): sadT(g, p, 1)
def tahA(g, p, conn, ex):
    W = 560*p.g; xs = (96 if ex else p.sb) + p.vb; g.stroke(Path(xs, p.A, -90).l(xs, 0)); xm = loop(g, p, xs, W, p.R); g.adv = xs + W + (54 if conn else p.rb)
    if ex: g.bar(0, xs)
    if conn: g.bar(xm - 4, g.adv)
    g.anchor = dict(t=(xm + 20, p.R), b=(xm, 0))
for n, c, e in (('tah', 0, 0), ('tah_f', 1, 0), ('tah_i', 0, 1), ('tah_m', 1, 1)): G[n] = (lambda c, e, n: lambda p: (lambda g: (tahA(g, p, c, e), setattr(g, 'name', n), g)[-1])(Glyph(p)))(c, e, n)
# ——— العين ———
def ainC(g, p, x0, yb, h, W):                # قوس العين، طرفه مقطوع عمودياً
    xl = x0 + p.vb; yt = yb + h; xm = x0 + W*.56; g.stroke(Path(x0 + W, yt - 34, 156).c(xm, yt, 180).c(xl, (yt + yb)/2, -90).c(xm, yb, 0), 'v'); return xm
@glyph('ain_i')
def _(g, p): W = 380*p.g; x0 = 56; xm = ainC(g, p, x0, p.y, p.R + 10 - p.H, W); xr = x0 + W + 34; g.bar(0, xr); g.adv = xr + p.rb; g.anchor = dict(t=(xm, p.R), b=(xm, 0))
def shield(g, p, x0, W, h):                  # عقدة العين: سقف عريض وساقان تلتقيان عند السطر
    yt = h - p.hb; xl, xr, xm = x0 + p.vb, x0 + W - p.vb, x0 + W/2; ys = yt - 92; q = min(156*p.g, W/2 - p.vb - 8)
    g.stroke(Path(xm, p.y, 180 - aim(xm - xl, ys - p.y, 92)).c(xl, ys, 90, (.78, .68)).c(xl + q, yt, 0).l(xr - q, yt).c(xr, ys, -90).c(xm, p.y, 180 + aim(xm - xl, ys - p.y, 92), (.68, .78)), closed=True); box = g.poly([(x0, -300), (x0 + W, -300), (x0 + W, 0), (x0, 0)])
    g.parts = [pathops.op(x, box, pathops.PathOp.DIFFERENCE, fix_winding=True) for x in g.parts]; return xm
@glyph('ain_m')
def _(g, p): W = 450*p.g; g.adv = W + 50; xm = shield(g, p, 25, W, p.R); g.bar(0, g.adv); g.anchor = dict(t=(xm, p.R), b=(xm, 0))
@glyph('ain_f')
def _(g, p): W = 450*p.g; x0 = p.rb + 66; xm = shield(g, p, x0, W, p.R); g.adv = x0 + W + 40; g.bar(xm, g.adv); cup(g, p, Path(xm + 40, p.y, 180), p.rb, x0 + W + 20); g.anchor = dict(t=(xm, p.R), b=(x0 + W/2, p.DD))
@glyph('ain')
def _(g, p):
    W = 380*p.g; x0 = p.rb + 52; yb = 150; xm = ainC(g, p, x0, yb, p.R + 50 - p.hb - yb, W); xr = x0 + W + 52; g.adv = xr + p.rb
    g.stroke(Path(xm, yb, 0).l(xr, yb)); cup(g, p, Path(xr - 90, yb, 180), p.rb, xr + 6); g.anchor = dict(t=(xm, p.R + 50), b=(x0 + W/2, p.DD))
# ——— الفاء والقاف ———
RW = lambda p: 426*p.g
@glyph('feh_i')
def _(g, p): x0 = 54; xm = ring(g, p, x0, 0, RW(p), p.R); g.bar(0, xm); g.adv = x0 + RW(p) + p.rb; g.anchor = dict(t=(xm, p.R), b=(xm, 0))
@glyph('feh_m')
def _(g, p): x0 = 40; xm = ring(g, p, x0, 0, RW(p), p.R); g.adv = x0*2 + RW(p); g.bar(0, g.adv); g.anchor = dict(t=(xm, p.R), b=(xm, 0))
@glyph('feh_f')
def _(g, p): g.adv = 800*p.g; x0 = g.adv - 40 - RW(p); xm = ring(g, p, x0, 0, RW(p), p.R); plate(g, p, p.rb + 20, g.adv, p.T - 40); g.anchor = dict(t=(xm, p.R), b=(g.adv/2, 0))
@glyph('feh')
def _(g, p):
    W = 850*p.g; g.adv = W + 2*p.rb; x0 = g.adv - p.rb - RW(p); xm = ring(g, p, x0, 0, RW(p), p.R); plate(g, p, p.rb + 20, xm, p.T - 40); g.anchor = dict(t=(xm, p.R), b=(g.adv/2, 0))
def qafA(g, p, conn):
    W = 640*p.g; xo = p.rb + W; up = 30*(1-conn); xm = ring(g, p, xo - RW(p), up, RW(p), p.R); bowl(g, p, xo, up + p.R/2, W, start=False); g.adv = xo + (54 if conn else p.rb); conn and g.bar(xo - p.V, g.adv); g.anchor = dict(t=(xm, p.R + up), b=(p.rb + W/2, p.D))
@glyph('qaf')
def _(g, p): qafA(g, p, 0)
@glyph('qaf_f')
def _(g, p): qafA(g, p, 1)
# ——— الكاف واللام ———
def kafA(g, p, conn):                        # ذراع صاعدة، رأس مقطوع عمودياً، وظهر ينساب إلى السطر
    W = 480*p.g; x0 = 40; xr = x0 + W; a = 27; xk = x0 + p.V*.62; yk = p.A - p.hb - 8 - (xr - xk)*math.tan(math.radians(a))
    q = Path(xr + 8, yk + (xr + 8 - xk)*math.tan(math.radians(a)), 180 + a).l(xk, yk)
    if conn: g.adv = xr + 84; q.turn(-44).toy(p.y); g.bar(0, g.adv)
    else: g.adv = xr + p.rb; r = xr - p.vb; q.turn(-aim(r - xk, yk - 198, 92)).c(r, 198, -90, (.84, .74)).c(r - 150*p.g, p.y, 180).l(0, p.y)
    g.stroke(q, 'v', None); g.cut([(-400, 200), (x0, 200), (x0, 1200), (-400, 1200)]); conn and g.cut([(-400, -400), (1400, -400), (1400, 0), (-400, 0)])
    g.anchor = dict(t=(x0 + W/2, p.A), b=(x0 + W/2, 0))
@glyph('kaf_i')
def _(g, p): kafA(g, p, 0)
@glyph('kaf_m')
def _(g, p): kafA(g, p, 1)
def zig(g, p, x, y, s, H=None, V=None):      # الهمزة وعلامة الكاف: عين مصغّرة
    H = H or p.H*.72; V = V or p.V*.72; u = s/2; yb = y + H/2; yt = y + s*.98 - H/2; xm = x + u*.1
    g.stroke(Path(x + u*.92, yt - s*.07, 156).c(xm, yt, 180).c(x - u*.74 + V/2, (yt + yb)/2, -90).c(xm, yb, 0), 'v', H=H, V=V); g.stroke(Path(x - u, yb, 0).l(x + u, yb), H=H, V=V)
def kafE(g, p, conn):
    W = 740*p.g; xo = p.rb + 20 + W; g.adv = xo + ((p.pitch-p.V)*.3 if conn else p.sb); plate(g, p, p.rb + 20, xo/2, p.T - 24); tooth(g, p, xo, p.A, xo/2 - 1, conn); conn and g.bar(xo - p.V, g.adv)
    s = 246 - 6*p.w; cx = (p.rb + 20 + p.V + xo - p.V)/2 + 6; zig(g, p, cx, p.H + 58, s, min(p.H*.66, 82), min(p.V*.66, 78)); g.anchor = dict(t=(g.adv/2, p.A), b=(g.adv/2, 0))
@glyph('kaf')
def _(g, p): kafE(g, p, 0)
@glyph('kaf_f')
def _(g, p): kafE(g, p, 1)
@glyph('lam_i')
def _(g, p): g.adv = p.pitch + 8; x = tooth(g, p, g.adv - p.sb, p.A); g.anchor = dict(t=(x, p.A), b=(x, 0))
@glyph('lam_m')
def _(g, p): g.adv = p.pitch; x = tooth(g, p, g.adv - (p.pitch-p.V)*.3, p.A, 0, 1); g.bar(0, g.adv); g.anchor = dict(t=(x, p.A), b=(x, 0))
@glyph('lam')
def _(g, p): W = 580*p.g; g.adv = W + p.rb + p.sb; xm = bowl(g, p, g.adv - p.sb, p.A, W); g.anchor = dict(t=(xm, p.A), b=(xm, p.D))
@glyph('lam_f')
def _(g, p): W = 570*p.g; g.adv = W + p.rb + (p.pitch-p.V)*.3; xo = p.rb + W; xm = bowl(g, p, xo, p.A, W); g.bar(xo - p.V, g.adv); g.anchor = dict(t=(xm, p.A), b=(xm, p.D))
def la(g, p, conn):
    W = 510*p.g; x0 = p.rb; xo = x0 + W; g.adv = xo + ((p.pitch-p.V)*.3 if conn else p.sb); xa = x0 + 74
    tooth(g, p, xo, p.A, x0 + W*.5, conn); g.stroke(Path(xa, p.A, -74).toy(p.y).l(xo - p.vb - p.rx, p.y), 'h', None)
    conn and g.bar(xo - p.V, g.adv); g.anchor = dict(t=(xa, p.A), b=(x0 + W/2, 0), t2=(xa, p.A))
@glyph('lamalef')
def _(g, p): la(g, p, 0)
@glyph('lamalef_f')
def _(g, p): la(g, p, 1)
# ——— الميم ———
MW = lambda p: 440*p.g
@glyph('meem_i')
def _(g, p): x0 = 64; xm = loop(g, p, x0, MW(p), p.R - 14, 116, .35); g.bar(0, x0 + 40); g.cut([(-300, -50), (0, -50), (0, 700), (-300, 700)]); g.adv = x0 + MW(p) + p.rb; g.anchor = dict(t=(xm, p.R - 20), b=(xm, 0))
@glyph('meem_m')
def _(g, p): x0 = 56; xm = loop(g, p, x0, MW(p), p.R - 14, 116, .35); g.adv = x0 + MW(p) + 50; g.bar(0, x0 + 40); g.cut([(-300, -50), (0, -50), (0, 700), (-300, 700)]); g.bar(xm, g.adv); g.anchor = dict(t=(xm, p.R - 20), b=(xm, 0))
def meemT(g, p, conn):
    x0 = p.sb*.8; xl = x0 + p.vb; W = RW(p)*.98; xs = x0 + p.V*.9; xm = ring(g, p, xs, 0, W, p.R - 10); g.stroke(Path(xm, p.y, 180).l(xl + 120, p.y).c(xl, p.y - 130, -90).l(xl, p.DD + 30), None, 'h'); g.adv = xs + W + (50 if conn else p.rb); conn and g.bar(xm, g.adv); g.anchor = dict(t=(xm, p.R - 10), b=(xl, p.DD + 30))
@glyph('meem')
def _(g, p): meemT(g, p, 0)
@glyph('meem_f')
def _(g, p): meemT(g, p, 1)
# ——— الهاء ———
@glyph('heh')
def _(g, p):
    W = 450*p.g; x0 = p.rb; xl, xr = x0 + p.vb, x0 + W - p.vb; xm = x0 + W/2; yt = p.R + 52 - p.hb; ym = 196; xp = xm - 40
    g.stroke(Path(xp, yt - 20, -aim(xr - xp, yt - 20 - ym, 108)).c(xr, ym, -90, (.74, .68)).c(xm, p.y, 180).c(xl, ym, 90).c(xp, yt - 20, aim(xp - xl, yt - 20 - ym, 108), (.68, .7)), closed=True); g.cut([(0, yt + p.hb*.66), (900, yt + p.hb*.66), (900, 1200), (0, 1200)]); g.adv = W + 2*p.rb; g.anchor = dict(t=(xm - 10, yt + p.hb + 20), b=(xm, 0))
@glyph('heh_f')
def _(g, p):
    W = 440*p.g; x0 = p.rb; xl, xr = x0 + p.vb, x0 + W - p.vb; h = p.R + 8; g.stroke(Path(xr, h, -90).l(xr, 0)); ym = 196
    g.stroke(Path(xr, p.R - p.hb - 34, 180 + aim(xr - xl, p.R - p.hb - 34 - ym, 100)).c(xl, ym, -90, (.82, .68)).c(xl + 150*p.g, p.y, 0).l(xr, p.y)); g.adv = x0 + W + 76; g.bar(xr, g.adv); g.anchor = dict(t=(x0 + W*.52, h), b=(x0 + W/2, 0))
@glyph('heh_i')
def _(g, p):
    W = (606 + 56*p.w)*p.g; x0 = 46; xr = x0 + W - p.vb; h = p.R + 78; yt = h - p.hb; q = .9 - .26*p.w
    g.stroke(Path(x0 + 44, yt, 0).l(x0 + 200*p.g, yt).c(xr, h*.47, -90).c(xr - 210*p.g, p.y, 180).l(0, p.y)); w = W - p.V - 156*p.g
    ring(g, p, x0, p.H*(1-q), w, h - p.H - 62 - p.H*(1-q), p.H*q, p.V*q); g.adv = x0 + W + p.rb; g.anchor = dict(t=(x0 + W/2, h), b=(x0 + W/2, 0))
@glyph('heh_m')
def _(g, p):
    W = 420*p.g; x0 = 40; g.adv = W + 80; xm = ring(g, p, x0, 0, W, p.R); ring(g, p, x0, p.D - 24, W, p.H - p.D + 24); g.bar(0, g.adv); g.anchor = dict(t=(xm, p.R), b=(xm, p.D))
@glyph('hamza')
def _(g, p): s = 350; g.adv = s + 2*p.rb; zig(g, p, g.adv/2, 0, s, p.H*.86, p.V*.86); g.anchor = dict(t=(g.adv/2, 330), b=(g.adv/2, 0))
@glyph('tatweel')
def _(g, p, n=1): g.adv = 200*n; g.bar(0, g.adv)

# ——— العلامات: الأصل في الوسط، القاع y=0 لما فوق الحرف ———
def box(g, x, y, d): g.add(g.poly([(x - d/2, y), (x + d/2, y), (x + d/2, y + d), (x - d/2, y + d)]))
dgap = lambda p: 38 + 6*(1-p.w)
@glyph('m_dot1')
def _(g, p): box(g, 0, 0, p.dot); g.anchor = dict(w=p.dot/2, h=p.dot)
@glyph('m_dot2')
def _(g, p): k = (p.dot + dgap(p))/2; box(g, -k, 0, p.dot); box(g, k, 0, p.dot); g.anchor = dict(w=k + p.dot/2, h=p.dot)
@glyph('m_dot3')
def _(g, p): d = p.dot*.94; k = (d + dgap(p))/2; box(g, -k, 0, d); box(g, k, 0, d); box(g, 0, d + dgap(p)*.9, d); g.anchor = dict(w=k + d/2, h=2*d + dgap(p))
@glyph('m_dot3b')
def _(g, p): d = p.dot*.94; k = (d + dgap(p))/2; box(g, -k, d + dgap(p)*.9, d); box(g, k, d + dgap(p)*.9, d); box(g, 0, 0, d); g.anchor = dict(w=k + d/2, h=2*d + dgap(p))
@glyph('m_hamza')
def _(g, p): s = 214 + 30*p.w; zig(g, p, 0, 0, s, min(p.H*.58, 82), min(p.V*.58, 78)); g.anchor = dict(w=s/2, h=s)
def small(p): return p.H*.34 + 16, p.V*.34 + 15
@glyph('m_madda')
def _(g, p): H, V = small(p); g.stroke(Path(-134, 22 + H/2, 40).c(-62, 58 + H/2, 0).c(62, 34 + H/2, 0, S=.44).c(134, 70 + H/2, 40), 'v', 'v', H=H, V=V); g.anchor = dict(w=134, h=H + 74)
@glyph('m_fatha')
def _(g, p): H, V = small(p); g.stroke(Path(-100, H/2, 18).l(100, H/2 + 64), 'v', 'v', H=H, V=V); g.anchor = dict(w=100, h=H + 64)
@glyph('m_fathatan')
def _(g, p):
    H, V = small(p); [g.stroke(Path(-100, H/2 + y, 18).l(100, H/2 + 64 + y), 'v', 'v', H=H, V=V) for y in (0, H + 44)]; g.anchor = dict(w=100, h=2*H + 108)
def dm(g, p, x): H, V = small(p); ring(g, p, x - 88, 76, 174, 166, H, V); g.stroke(Path(x + 86 - V/2, 159, -90).c(x - 100, H/2 - 6, 180, .64), None, 'v', H=H, V=V)
@glyph('m_damma')
def _(g, p): dm(g, p, 0); g.anchor = dict(w=100, h=242)
@glyph('m_dammatan')
def _(g, p): dm(g, p, 114); dm(g, p, -112); g.anchor = dict(w=214, h=242)
@glyph('m_sukun')
def _(g, p): H, V = small(p); ring(g, p, -96, 0, 192, 184, H, V); g.anchor = dict(w=96, h=184)
@glyph('m_shadda')
def _(g, p):
    H, V = small(p); h = 150
    for x in (118 - V/2, 0): g.stroke(Path(x, h, -90).l(x, H/2 + 54).c(x - 54, H/2, 180).l(x - 118 + V/2, H/2), 'h', H=H, V=V)
    g.stroke(Path(-118 + V/2, h, -90).l(-118 + V/2, 0), H=H, V=V); g.anchor = dict(w=118, h=h)
@glyph('m_alefk')
def _(g, p): H, V = small(p); g.stroke(Path(0, 190, -90).l(0, 0), H=H, V=V); g.anchor = dict(w=V/2, h=190)
# ——— الأرقام ———
DH = 620
def num(g, p, W): g.adv = W + 2*p.sb*.9; return p.sb*.9
@glyph('d0')
def _(g, p): d = p.dot*1.22; x = num(g, p, d + 40); box(g, g.adv/2, 236 - d/2 + 40, d)
@glyph('d1')
def _(g, p): x = num(g, p, p.V) + p.vb; g.stroke(Path(x, DH, -90).l(x, 0))
def comb(g, p, n):
    s = p.pitch*.86; x0 = num(g, p, s*n + p.V); yb = DH - 300; g.stroke(Path(x0 + p.vb, DH, -90).l(x0 + p.vb, 0))
    for i in range(n): x = x0 + p.vb + s*(i+1); r = min(p.rx, s - 8); g.stroke(Path(x, DH, -90).l(x, yb + p.hb + p.ry*.9).c(x - r*.9, yb + p.hb, 180).l(x0 + p.vb, yb + p.hb), 'h', None)
    for i in range(1, n): x = x0 + p.vb + s*i; g.stroke(Path(x, DH, -90).l(x, yb))
@glyph('d2')
def _(g, p): comb(g, p, 1)
@glyph('d3')
def _(g, p): comb(g, p, 2)
@glyph('d4')
def _(g, p):
    W = 400*p.g; x0 = num(g, p, W); xl = x0 + p.vb; yt, yb = DH - p.hb, p.hb; ym = (yt + yb)/2 + 14; xm = x0 + W*.6
    g.stroke(Path(x0 + W - 18, yt - 26, 158).c(xm, yt, 180).c(xl + 26, (yt + ym)/2, -90).c(xm, ym, 0).l(x0 + W - 54, ym), 'v', None); g.stroke(Path(xm + 20, ym, 180).c(xl, (ym + yb)/2, -90).c(xm, yb, 0).l(x0 + W, yb))
@glyph('d5')
def _(g, p): W = 470*p.g; x0 = num(g, p, W); ring(g, p, x0, 0, W, DH - 60)
@glyph('d6')
def _(g, p): W = 380*p.g; x0 = num(g, p, W); x = x0 + W - p.vb; g.stroke(Path(x0, DH - p.hb, 0).l(x - p.rx, DH - p.hb).c(x, DH - p.hb - p.ry, -90).l(x, 0), None, 'h')
def vee(g, p, up):
    W = 480*p.g; x0 = num(g, p, W); xm = x0 + W/2; a, b = (DH, 0) if up else (0, DH); t = p.hb*1.3; c = 1 if up else -1
    g.stroke(Path(x0 + p.V*.53, a, 0).l(xm, b + t*.35*c).l(x0 + W - p.V*.53, a), 'h', 'h'); g.cut([(0, b), (900, b), (900, b - 400*c), (0, b - 400*c)])
@glyph('d7')
def _(g, p): vee(g, p, 1)
@glyph('d8')
def _(g, p): vee(g, p, 0)
@glyph('d9')
def _(g, p): W = 410*p.g; x0 = num(g, p, W); ring(g, p, x0, DH - 430, W, 430); x = x0 + W - p.vb; g.stroke(Path(x, DH - 215, -90).l(x, 0))
# ——— الترقيم ———
@glyph('space')
def _(g, p): g.adv = 236 - 24*p.w
def pt(g, p): d = p.dot*1.06; g.adv = d + 2*p.sb; return d, g.adv/2
def com(g, x, y, d): g.add(g.poly([(x - d/2, y), (x + d/2, y), (x + d/2, y + d), (x + d/2, y + d*1.8), (x + d*.02, y + d*1.8), (x - d/2, y + d)]))
@glyph('period')
def _(g, p): d, x = pt(g, p); box(g, x, 0, d)
@glyph('comma')
def _(g, p): d, x = pt(g, p); com(g, x, 0, d)
@glyph('semi')
def _(g, p): d, x = pt(g, p); box(g, x, 0, d); com(g, x, d + 90, d)
@glyph('colon')
def _(g, p): d, x = pt(g, p); box(g, x, 0, d); box(g, x, 330, d)
@glyph('bang')
def _(g, p): d, x = pt(g, p); box(g, x, 0, d); g.stroke(Path(x, p.A, -90).l(x, d + 70))
@glyph('quest')
def _(g, p):
    d = p.dot*1.06; W = 430*p.g; x0 = num(g, p, W); yt = p.A - p.hb; xl = x0 + p.vb; xm = x0 + W*.5
    box(g, xm + 10, 0, d); g.stroke(Path(x0 + W, yt - 44, 150).c(xm + 6, yt, 180).c(xl, yt - 128, -90).c(xm + 10, d + 190, -90, .6).l(xm + 10, d + 70), 'v', 'h')
@glyph('dash')
def _(g, p): g.adv = 420; g.bar(50, 370, 190)
@glyph('slash')
def _(g, p): g.adv = 420; g.stroke(Path(80, -60, 0).l(340, p.A), 'h', 'h')
def chev(g, p, s):
    H, V = p.H*.72, p.V*.78; k = p.V + 66; g.adv = 300 + k
    for x in (0, k): a, b = (150, 20) if s > 0 else (20, 150); g.stroke(Path(60 + x + a, 400, 0).l(60 + x + b, 230).l(60 + x + a, 60), 'h', 'h', H=H, V=V)
@glyph('gl')
def _(g, p): chev(g, p, 1)
@glyph('gr')
def _(g, p): chev(g, p, -1)
def par(g, p, s): g.adv = 300; x = 150; g.stroke(Path(x + 60*s, 780, -90 - 30*s).c(x - 50*s, 330, -90, .7).c(x + 60*s, -120, -90 + 30*s, .7), 'h', 'h')
@glyph('pl')
def _(g, p): par(g, p, 1)
@glyph('pr')
def _(g, p): par(g, p, -1)
