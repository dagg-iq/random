"""الجينات: المقاسات والأجزاء المشتركة بين كل الحروف."""
from ink import *
class P: B=150; T=322; A=735; X=462; D=-235   # سماكة السطر، السن، الألف، رأس العروة، النزول
B, TT, A, X, D = P.B, P.T, P.A, P.X, P.D
STEM=116                                      # سماكة القائم
G = {}; GAP = 26                              # الهامش الجانبي للطرف غير المتصل
def g(name, adv, **anchors):
    """سجّل شكلاً. anchors: top=(x,y) مركز النقاط فوق، bot=(x,y) مركزها تحت"""
    def w(f): x = Glyph(P, adv); x.anchor(**anchors); f(x); G[name] = x; return f
    return w
# ── الشفرة: القطع المقعّر الذي ينهي كل قائم. الطرف الحاد يميناً وأعلى ──
def lick(xl, yl, xr, yr): return [C(xl, yl, None, 14), C(xr, yr, 66, None)]        # والقلم يسير من اليسار لليمين
def kcil(xr, yr, xl, yl): return [C(xr, yr, None, 246), C(xl, yl, 194, None)]      # والقلم يسير من اليمين لليسار
def horn(x, y): return [C(x, y, 46, 268)]                                          # قرن الكاسة: طرف حاد منحنٍ للداخل
# ── الجمرة ──
def ember(x, cx, cy, r=57): return x.shape(C(cx+r, cy+r, 92, 178), C(cx-r, cy-r, -88, -2))
# ── اللهب: عين الحرف. طرف مدبب أسفل اليسار وبطن مستدير يميناً ──
def flame(x, cx, cy, w=116, h=106): return x.cut(C(cx-w*.62, cy-h*.42, 218, -7), S(cx+w*.5, cy+h*.04, 91), S(cx+w*.07, cy+h*.5, 180))
# ── السن: يمينه قائم حاد، ويساره ينساب إلى السطر ──
def tooth(x, xr, top=TT, w=STEM, lean=18):
    return x.shape(C(xr-w-64, B, None, 0), S(xr-w, B+62, 87), *lick(xr-w+lean*.45, top-62, xr+lean, top), L, C(xr, B-20), L, C(xr-w-64, B-20), L)
