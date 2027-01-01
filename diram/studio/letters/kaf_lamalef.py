"""الكاف صاعقة، ولام ألف لهبان يتقاطعان."""
import math
from dna import *
def flame(x,cx,cy,w=116,h=106):                # عين اللهب الموحّدة، أخت شعلة الفاء: ظهر مشدود بلا انعكاس، وطرف كالموس (منسوخة في الدال والميم والكاف)
    x.cut(C(cx-w*.7,cy-h*.5,188+math.degrees(math.atan2(h,w*.79)),-7),S(cx+w*.5,cy+h*.06,91),S(cx+w*.09,cy+h*.5,180))
AC = 126                                      # عمق تاج النصل، كاللام
# ── الصاعقة: ذراع كرمح مرمي طرفه قطع مقعّر، مرفق حاد، وقُطر يسقط في السطر ──
def bolt(x, dx=0, adv=None, d=0, left=0):
    """adv: موضع وصلة اليمين (None = حرف أول). d: خفض الذراع، ليتسع المكان لخط الگاف. left: بداية السطر"""
    p = lambda a, b, i=None, o=None: C(a+dx, b, i, o)
    foot = [S(258+dx,0), S(396+dx,134,91)] if adv is None else [C(adv,0), L, C(adv,B), L, p(392,B,None,112+d*.06)]
    x.shape(C(left,0), L, *foot, p(212,452-d,(137 if adv is None else 130)+d*.09,None), L, p(412,596-d,None,74), p(470,752-d,52,217), p(44,520-d,203,-80+d*.07), p(238,B,-51+d*.07,None), L, C(left,B), L)
def slash(x, dx=0, d=0):                       # شرطة الگاف: رمح ثانٍ يوازي الأول
    p = lambda a, b, i=None, o=None: C(a+dx, b-d, i, o)
    x.shape(p(150,612,None,25), p(428,766,34,74), p(482,900,50,216), p(116,672,207,-62))
# قرن المركب، كقرن الباء
prow = lambda: [S(248,B), S(124,B+88,90), C(174,TT+38,60,221), S(18,138,-90), S(200,0,0)]
def plate(x, r): x.shape(C(r,0), L, C(r,B), L, *prow(), L)
@g('kaf_i',462)
def _(x): bolt(x)
@g('kaf_m',480)
def _(x): bolt(x,0,480)
# ── الكاف القائمة: صارٍ على مركب، وبينهما شرارة ──
def spark(x, cx, cy, k=1):
    """أخت الهمزة بلا عين: رأس معقوف فوق نصل مائل"""
    c = lambda a, b, i=None, o=None: C(cx+a*k, cy+b*k, i, o)
    x.shape(c(-98,-98,None,-3), c(106,32,62,226), c(20,6,176,58), c(80,110,62,198), S(cx-76*k,cy+18*k,-90), c(-36,-40,-46,214))
def mast(x0): return [C(x0+150,A,None,246), C(x0,A-AC,194,-88), S(x0+14,B+74,-90), S(x0-58,B,180)]
@g('kaf_f',644)
def _(x): x.shape(C(644,0), L, C(644,B), L, C(606,B,None,89), *mast(470), L, *prow(), L); spark(x,312,328,.93)
@g('kaf',640)
def _(x): x.shape(S(486,0,0), S(604,116,90), *mast(464), L, *prow(), L); spark(x,308,328,.93)
# ── الكاف الفارسية والگاف ──
@g('keh',702)
def _(x): plate(x,330); bolt(x,240,left=300)
@g('keh_f',720)
def _(x): plate(x,330); bolt(x,240,720,left=300)
DG = 56
@g('gaf',702)
def _(x): plate(x,330); bolt(x,240,None,DG,300); slash(x,240,DG)
@g('gaf_f',732)
def _(x): plate(x,330); bolt(x,240,732,DG,300); slash(x,240,DG)
@g('gaf_i',462)
def _(x): bolt(x,0,None,DG); slash(x,0,DG)
@g('gaf_m',492)
def _(x): bolt(x,0,492,DG); slash(x,0,DG)
# ── لام ألف: اللام تنحني بطناً، والألف رمح يعبرها وينفذ قدماً حادة، وهي نفسها الوصلة في الحرف الأخير ──
def cross(x, *foot):
    x.shape(S(160,0), L, *foot, C(352,284,118,70), C(450,A+8,83,244), C(312,A-112,194,-98), C(254,394,-110,122), C(150,A-30,106,235), C(12,A-138,195,-66), C(136,284,-57,-131), S(36,116,-90))
    flame(x,224,178,150,114)
@g('lamalef',508,top=(80,A+68),bot=(240,-134))
def _(x): cross(x, C(484,0,None,140))
@g('lamalef_f',484,top=(80,A+68),bot=(240,-134))
def _(x): cross(x, C(484,0), L, C(484,B), L, C(408,B,None,110))
