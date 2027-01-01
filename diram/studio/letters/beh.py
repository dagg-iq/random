from dna import *
def coal(x, cx, cy, r=57, h=63):
    """جمرة ممتلئة: زاويتان حادتان وبطن مشدود، أطول من عرضها كي تبقى الأزواج ضيقة وسوداء"""
    return x.shape(C(cx+r,cy+h,82,180),T(1.3),C(cx-r,cy-h,-98,0),T(1.3))
def coals(x, *ps, r=47, h=53): [coal(x,cx,cy,r,h) for cx,cy in ps]
# ── علامات النقاط: الجمرة. الثلاث ترتفع فوق المرساة (والمقلوبة تنزل تحتها) كي يبقى الفراغ عن الحرف كفراغ النقطة الواحدة ──
@g('dot1',120)
def _(x): coal(x,60,0)
@g('dot2',196)
def _(x): coals(x,(47,0),(149,0))
@g('dot3',196)
def _(x): coals(x,(47,-10),(149,-10),(98,110))
@g('dot3b',196)
def _(x): coals(x,(47,10),(149,10),(98,-110))
# ── الباء: السن شعلة، والطبق مركب ──
@g('beh_m',228,top=(141,TT+104),bot=(122,-108))
def _(x): tooth(x,196); x.bar(0,228)
@g('beh_mh',228,top=(148,404+104),bot=(122,-108))
def _(x): tooth(x,196,404,lean=22); x.bar(0,228)
def first(x, top, lean=0):
    x.shape(C(0,0),L,S(88,0),S(190,106,88),L,*kcil(204+lean,top,76+lean*.4,top-68),S(72,B+62,-91),C(0,B,180,None),L)
@g('beh_i',224,top=(140,TT+114),bot=(114,-108))
def _(x): first(x,TT+14)
@g('beh_ih',224,top=(146,412+104),bot=(114,-108))
def _(x): first(x,412,4)
# قرن المركب: مخلب يرتد إلى الداخل
prow = lambda: [S(248,B),S(124,B+88,90),C(174,TT+38,60,221),S(18,138,-90),S(200,0,0)]
@g('beh_f',600,top=(338,B+110),bot=(322,-108))
def _(x): x.shape(C(600,B),L,*prow(),L,C(600,0),L)
@g('beh',660,top=(338,B+110),bot=(330,-108))
def _(x): x.shape(S(516,0,0),S(624,108,86.5),L,*kcil(640,TT+44,504,TT-34),S(498,B+66,-91),S(416,B,180),L,*prow(),L)
@g('tatweel',200)
def _(x): x.bar(0,200)
# ── الحركات: نصف ثقل القائم، وكلها شرر ──
def spark(x, dx=0, dy=0): x.shape(C(dx,dy,None,-4),C(dx+166,dy+40,22,76),C(dx+188,dy+112,60,200),C(dx,dy,214,None))
@g('fatha',186)
def _(x): spark(x)
@g('kasra',186)
def _(x): spark(x)
@g('fathatan',186)
def _(x): spark(x); spark(x,0,94)
@g('kasratan',186)
def _(x): spark(x); spark(x,0,94)
def curl(x, dx=0, dy=0):
    x.shape(S(dx+164,dy+118,91),S(dx+104,dy+186,180),S(dx+44,dy+126,-90),S(dx+84,dy+78,0),C(dx+100,dy+80,8,-120),C(dx,dy+22,176,None),S(dx+60,dy,0))
    flame(x,dx+104,dy+124,52,50)
@g('damma',166)
def _(x): curl(x)
@g('dammatan',308)
def _(x): curl(x); curl(x,142,0)
@g('sukun',134)
def _(x): x.shape(C(126,136,80,180),T(1.3),C(8,0,-100,0),T(1.3)); x.cut(C(92,98,80,180),T(1.2),C(42,38,-100,0),T(1.2))
@g('shadda',240)
def _(x): x.shape(S(168,0,0),S(222,56,86),C(236,174,80,234),C(182,132,198,None),S(176,84,-92),C(150,54,212,84),C(160,152,80,234),C(112,110,198,None),S(106,80,-92),S(82,56,180),S(56,90,90),C(84,160,58,221),S(4,62,-90),S(68,0,0),L)
@g('dagger',84)
def _(x): x.shape(C(24,0,None,12),C(54,10,12,None),L,C(78,204,None,240),C(6,156,196,None),L)
