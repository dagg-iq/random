"""الأرقام والترقيم: كل رقم شفرة أو لهب، وكل نقطة جمرة."""
import cmath, math
from dna import *
def flame(x,cx,cy,w=116,h=106):                                              # عين اللهب الموحّدة (كالدال والميم والكاف)
    x.cut(C(cx-w*.7,cy-h*.5,188+math.degrees(math.atan2(h,w*.79)),-7),S(cx+w*.5,cy+h*.06,91),S(cx+w*.09,cy+h*.5,180))
H=590; MID=262                                                               # ارتفاع الأرقام، ومنتصف الشرطات
def coal(x,cx,cy,r=61,h=67): return x.shape(C(cx+r,cy+h,82,180),T(1.3),C(cx-r,cy-h,-98,0),T(1.3))      # جمرة السطر: أخت نقطة الحروف
# ── الأرقام ──
@g('n0',216)
def _(x): coal(x,108,256,78,86)
@g('n1',212)
def _(x): x.shape(*lick(34,H-108,182,H),C(158,-10,-91,None),L,C(68,38),C(34,H-108,95,None))
@g('n2',392)
def _(x): x.shape(C(68,38,None,None),L,C(158,-10),S(160,160,90),S(244,270,0),S(354,410,86),L,*kcil(366,H,238,H-84),S(232,452,-91),C(166,392,182,86),L,*kcil(178,H,34,H-108),C(68,38,-85,None))
@g('n3',540)
def _(x): x.shape(C(68,38,None,None),L,C(158,-10),S(160,160,90),S(250,270,0),L,S(392,270,0),S(502,410,86),L,*kcil(514,H,390,H-84),S(384,452,-91),C(326,392,182,86),L,*kcil(340,H,222,H-84),S(216,452,-91),C(166,392,182,86),L,*kcil(178,H,34,H-108),C(68,38,-85,None))
@g('n4',392)
def _(x): x.shape(S(190,0,0),C(366,176,60,214),S(230,142,180),S(166,206,90),C(330,330,24,166),S(176,404,90),S(232,444,0),C(336,426,-20,None),L,C(368,H+6,None,242),S(208,H-42,180),S(44,412,-90),C(112,308,-46,206),S(22,160,-90))
@g('n5',410)
def _(x): x.shape(S(204,-8,0),S(384,206,91),C(176,H+10,128,-106),S(26,206,-90)); flame(x,212,206,160,146)
@g('n6',380)
def _(x): x.shape(C(226,38,None,None),L,C(316,-10),C(352,H+6,86,222),S(190,H-60,180),C(28,H-2,138,-84),S(156,392,0),S(214,300,-88))
V7=lambda f:[C(*f(228,-14),None,f.d(75)),C(*f(424,H),f.d(66),f.d(238)),C(*f(308,H-78),f.d(194),f.d(-98)),C(*f(244,196),f.d(-106),f.d(100)),C(*f(174,H),f.d(106),f.d(246)),C(*f(22,H-108),f.d(194),f.d(-72))]
def same(a,b): return a,b
same.d=lambda a:a
def turn(a,b): return 440-a,H-14-b
turn.d=lambda a:a+180
@g('n7',440)
def _(x): x.shape(*V7(same))
@g('n8',440)
def _(x): x.shape(*V7(turn))
@g('n9',380)
def _(x): x.shape(C(222,38,None,None),L,C(314,-10),C(352,H+6,88,246),S(200,H-46,180),S(24,384,-90),S(150,216,0),C(214,226,14,-86)); flame(x,176,386,118,112)
# ── النقاط ──
@g('period',176)
def _(x): coal(x,88,67)
@g('colon',176)
def _(x): coal(x,88,67); coal(x,88,330)
@g('ellipsis',536)
def _(x): [coal(x,88+i*180,67) for i in range(3)]
def fall(x,dx=0,dy=0): x.shape(C(20+dx,dy,None,0),S(160+dx,82+dy,91),C(108+dx,158+dy,172,76),C(206+dx,312+dy,36,202),S(28+dx,132+dy,-91),C(20+dx,dy,-97,None))   # جمرة هاوية بذيلها
@g('comma',216)
def _(x): fall(x)
@g('semicolon',216)
def _(x): fall(x,0,194); coal(x,90,67)
@g('question',400)
def _(x): x.shape(C(136,222,None,None),L,C(214,178),S(224,316,104),S(152,516,90),S(226,594,0),C(336,540,-44,None),L,C(376,A,None,242),S(206,A-50,180),S(22,548,-90),S(114,338,-62),C(136,222,-88,None)); coal(x,188,67)
@g('exclam',200)
def _(x): x.shape(*lick(28,A-112,172,A),C(138,178,-96,None),L,C(74,214),C(28,A-112,99,None)); coal(x,102,67)
# ── الأقواس والمزدوجات ──
def chev(x,dx,s=1,c=0):
    f=lambda a,b,i,o: C(c+s*(a+dx),b,*[q if s>0 else 180-q for q in (i,o)])
    k=[f(214,232,44,138),f(26,446,122,-82),f(96,238,-58,236),f(40,46,262,58)]; x.shape(*(k if s>0 else [C(q.z.real,q.z.imag,q.o+180,q.i+180) for q in k[::-1]]))
@g('guill',386)
def _(x): chev(x,0); chev(x,152)
@g('guilr',386)
def _(x): chev(x,0,-1,386); chev(x,152,-1,386)
@g('parenr',236)
def _(x): x.shape(C(30,-172,None,42),S(214,276,90),C(30,A+14,134,-62),S(106,284,-90),C(30,-172,242,None))
@g('parenl',236)
def _(x): x.shape(C(206,-172,None,118),S(130,284,90),C(206,A+14,62,226),S(22,276,-90),C(206,-172,-42,None))
# ── الشرطات: جمرة طائرة ──
def dash(x,a,b,y=MID,t=104):
    h=t/2+4; k=t*.56; return x.shape(C(a,y-h,None,None),L,C(b-k,y-h,None,44),C(b,y+h,74,None),L,C(a+k,y+h,None,224),C(a,y-h,254,None))
@g('hyphen',276)
def _(x): dash(x,24,252)
@g('endash',460)
def _(x): dash(x,24,436)
@g('emdash',760)
def _(x): dash(x,24,736)
@g('equal',440)
def _(x): dash(x,30,410,MID+84,88); dash(x,30,410,MID-84,88)
@g('plus',440)
def _(x): dash(x,24,416,MID,98); x.shape(*lick(166,MID+156,274,MID+214),L,C(262,MID-160,None,196),C(154,MID-214,244,None),L)
# ── الخطوط المائلة ──
def slant(x,dx=0): return x.shape(C(214+dx,A-74,None,14),C(350+dx,A,54,None),C(104+dx,-76,-104,None),L,C(24+dx,-40),C(214+dx,A-74,68,None))
@g('slash',374)
def _(x): slant(x)
@g('percent',500)
def _(x): slant(x,62); coal(x,100,530,70,77); coal(x,400,128,70,77)
@g('quote',330)
def _(x): [x.shape(*lick(26+d,A-76,140+d,A),C(64+d,452,-112,90),C(26+d,A-76,106,None)) for d in (0,156)]
@g('asterisk',420)
def _(x):
    for i in range(5):
        r=72*i; u=cmath.exp(1j*math.radians(r)); p=lambda a,b,*d: C(((a+1j*b)*u+205+535j).real,((a+1j*b)*u+205+535j).imag,*[q and q+r for q in d])
        x.shape(p(-22,-6),p(22,-6,None,84),p(44,206,92,246),p(-46,138,194,-76))
# ── فواصل الأعداد: شفرة صغيرة ──
def sliver(x,y): x.shape(C(52,y+106,None,14),C(186,y+184,62,-98),C(22,y-66,214,54),C(52,y+106,101,None))
@g('decimal',210)
def _(x): sliver(x,-60)
@g('thousands',210)
def _(x): sliver(x,H-190)
