"""ص ض ط ظ: لهب راقد تدفعه الريح يساراً. كتفه ثقيل يميناً، وظهره ينحدر مقعّراً إلى حزّ حاد."""
from dna import *
H=X-16                                         # قمة الكتف
def eye(x,d=0):                                # عين اللهب الراقد: أكبر عيون الخط. d إزاحتها
    x.cut(C(d+250,B,222,-4),S(d+506,B+64,91),S(d+436,H-120,180))
def head(x,d,left,end=None,notch=(182,B+20,-150)):   # رأس الصاد. left: أين يبدأ الأسفل. end: عرض الشكل إن اتصل يميناً
    nx,ny,na=notch; r=[C(left,0),L,S(d+420,0),S(d+626,204,91),T(1.1,1)] if end is None else [C(left,0),L,C(end,0),L,C(end,B),L,C(d+606,B,None,70),T(1.12,1.04)]
    x.shape(*r,S(d+496,H,180),C(d+nx,ny,na,None),L,C(d+nx,B),L,C(left,B),L); eye(x,d)
@g('sad_i',640,top=(470,X+84))
def _(x): tooth(x,188); head(x,0,0)
@g('sad_m',656,top=(470,X+84))
def _(x): tooth(x,188); head(x,0,0,656)
def cup(xl, xr, hx, hy, w=118): m = (xl+xr)/2; return [S(m-2, -185, 180), S(xl, 46, 90), *horn(hx, hy), S(m+4, -34, 0), S(xr-w, 78, 90)]   # كاسة العائلة نفسها (ن س ل)
def bowl(x): x.shape(*lick(290,TT-62,420,TT),L,C(408,B),L,C(560,B),L,C(560,0),L,C(402,0,None,262),*cup(20,404,118,268))
@g('sad',862,top=(692,X+84))
def _(x): bowl(x); head(x,222,372)
@g('sad_f',878,top=(692,X+84))
def _(x): bowl(x); head(x,222,372,878)
def tah(x,xl,left,end=None,toe=False):         # شفرة تخترق اللهب، وطرفه الحاد يخرج من يسارها
    foot=[S(xl+2,214,-88),C(10,B+26,156,-78),S(xl+34,0,0),L,C(xl+114,0)] if toe else [C(xl+6,40),L,C(xl+114,40)]
    x.shape(*kcil(xl+132,A,xl-12,A-112),L,*foot,L); head(x,xl-172,left,end,(282,B+142,-142))
@g('tah_i',540,top=(392,X+100))
def _(x): tah(x,72,0)
@g('tah_m',556,top=(392,X+100))
def _(x): tah(x,72,0,556)
@g('tah',580,top=(420,X+100))
def _(x): tah(x,100,150,toe=True)
@g('tah_f',596,top=(420,X+100))
def _(x): tah(x,100,150,596,True)
