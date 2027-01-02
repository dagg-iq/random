"""التركيب: من نص عربي إلى أشكال، لوزن واحد (SAWI_W). يُستعمل في أداة الرؤية والفحص والبناء."""
import os, sys, functools, math, unicodedata, numpy as np, pathops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ink import tidy, contours, svg_d; from pen import Glyph, OP; from font import make
W = float(os.environ.get('SAWI_W', .72)); lerp = lambda a, b: round(a+(b-a)*W, 3)
G, P = make(W); B, A, X, TT, D = P.B, 700, 400, 346, -232; SPACE = round(lerp(240, 225))
def rect(x0, x1):
    p = pathops.Path(); p.moveTo(x0, 0); p.lineTo(x1, 0); p.lineTo(x1, B); p.lineTo(x0, B); p.close(); return p
def _put(n, ink, adv): q = Glyph(P, adv); q.ink = ink; G[n] = q; return q
def _tune():
    """مراسي النقاط تُحسب من الحبر نفسه: مسافة واحدة بين الحرف ونقطته في كل الحروف"""
    gap = lerp(52, 34); box = lambda n: [z.imag for c in G[n].out() for s in c for z in s]
    for n, q in G.items():
        if not q.a: continue
        v = box(n); q.a = {k: (x, (max(v)+gap if y == 0 else y) if k == 'top' else (min(0, min(v))-gap if y == 0 else y)) for k, (x, y) in q.a.items()}
        if n in ('noon', 'noon_f'): q.a['top'] = (q.a['top'][0], 300-P.dot)
        if n in ('hah', 'hah_f'): q.a['bot'] = (q.a['bot'][0]+12, -100+P.dot); q.a['bot3'] = q.a['bot']
def _small():
    move = lambda p, a=1, d=1, x=0, y=0: pathops.op(p.transform(a, 0, 0, d, x, y), pathops.Path(), OP.UNION, fix_winding=True); U = lambda a, b: pathops.op(a, b, OP.UNION, fix_winding=True)
    _put('dot3s', G['dot3b'].ink.transform(lerp(.8, .58), 0, 0, lerp(.8, .58), 0, 0), G['dot3b'].adv*lerp(.8, .58))
    w = G['question'].adv; _put('qmark', move(G['question'].ink, -1, 1, w), w); q = G['comma']; w = q.adv; top = max(z.imag for c in q.out() for s in c for z in s)
    low = move(q.ink, -1, -1, w, P.dot*2); _put('commaL', low, w); _put('semicolonL', U(low, move(G['period'].ink, 1, 1, 5, P.dot*2+80)), w)
    a = move(q.ink, .86, .86, 0, 712-top*.86); z = move(low, .86, .86, 0, 712-P.dot*2*.86); w *= .86; d = P.dot*1.72+22; _put('quoL', a, w); _put('quoR', z, w); _put('dquoL', U(a, move(a, 1, 1, d)), w+d); _put('dquoR', U(z, move(z, 1, 1, d)), w+d)
    _put('middot', move(G['period'].ink, 1, 1, 0, 190), G['period'].adv); _put('bullet', move(G['period'].ink, 1.4, 1.4, 0, 140), G['period'].adv*1.4)
    _put('quote1', pathops.op(G['quote'].ink, Glyph(P, 0).bar(0, 165*P.sx, 300, 900).ink, OP.INTERSECTION, fix_winding=True), 200)
# الحرف: (الهيكل للمنفصل والآخر، الهيكل للأول والوسط، العلامات)
t = lambda m: [(m, 'top')]; b = lambda m: [(m, 'bot')]
CH = {'ا':('alef',None,[]),'أ':('alef',None,t('hamza')),'إ':('alef',None,b('hamza')),'آ':('alef',None,t('madda')),'ٱ':('alef',None,t('wasla')),
 'ب':('beh','beh',b('dot1')),'ت':('beh','beh',t('dot2')),'ث':('beh','beh',t('dot3')),'پ':('beh','beh',b('dot3b')),
 'ن':('noon','beh',t('dot1')),'ي':('yeh','beh',b('dot2')),'ى':('yeh','beh',[]),'ئ':('yeh','beh',t('hamza')),'ی':('yeh','beh',[]),
 'ج':('hah','hah',b('dot1')),'ح':('hah','hah',[]),'خ':('hah','hah',t('dot1')),'چ':('hah','hah',[('dot3b','bot'),('dot3s','bot3')]),
 'د':('dal',None,[]),'ذ':('dal',None,t('dot1')),'ر':('reh',None,[]),'ز':('reh',None,t('dot1')),'ژ':('reh',None,t('dot3')),
 'س':('seen','seen',[]),'ش':('seen','seen',t('dot3')),'ص':('sad','sad',[]),'ض':('sad','sad',t('dot1')),'ط':('tah','tah',[]),'ظ':('tah','tah',t('dot1')),
 'ع':('ain','ain',[]),'غ':('ain','ain',t('dot1')),'ف':('feh','feh',t('dot1')),'ق':('qaf','feh',t('dot2')),'ڤ':('feh','feh',t('dot3')),
 'ك':('kaf','kaf',[]),'ک':('keh','kaf',[]),'گ':('gaf','gaf',[]),'ل':('lam','lam',[]),'م':('meem','meem',[]),'ه':('heh','heh',[]),'ة':('heh',None,t('dot2')),
 'و':('waw',None,[]),'ؤ':('waw',None,t('hamza')),'ء':('hamza_iso',0,[]),'ـ':('tatweel','tatweel',[]),
 'لا':('lamalef',None,[]),'لأ':('lamalef',None,t('hamza')),'لإ':('lamalef',None,b('hamza')),'لآ':('lamalef',None,t('madda'))}
PUN = {' ':'space','.':'period','،':'comma','؛':'semicolon',':':'colon','؟':'question','!':'exclam','«':'guill','»':'guilr','(':'parenr',')':'parenl','-':'hyphen','–':'endash','—':'emdash','…':'ellipsis','/':'slash','٪':'percent','%':'percent','"':'quote','*':'asterisk','+':'plus','=':'equal','٫':'decimal','٬':'thousands','·':'middot','•':'bullet','×':'times',',':'commaL',';':'semicolonL','?':'qmark',"'":'quote1','‘':'quoL','’':'quoR','“':'dquoL','”':'dquoR','−':'endash','\xa0':'space',
 **{c:f'n{i}' for i, c in enumerate('٠١٢٣٤٥٦٧٨٩')}, **{c:f'n{i}' for i, c in enumerate('۰۱۲۳۴۵۶۷۸۹')}}
PUNV = set(PUN.values())
HAR = {'َ':'fatha','ُ':'damma','ِ':'kasra','ْ':'sukun','ّ':'shadda','ً':'fathatan','ٌ':'dammatan','ٍ':'kasratan','ٰ':'dagger'}
LOW = 'ٍِ'; MORD = '\u0651\u064b\u064c\u064d\u064e\u064f\u0650\u0652\u0670'     # ترتيب العلامات: الشدة أقرب إلى الحرف ثم الحركة
ZW = '\u200c\u200d\u200e\u200f\u2066\u2067\u2068\u2069'             # لا تُرى. الأولى تقطع الوصل والثانية تفرضه
def units(s):
    """نص -> [حرف, [(علامة, جزء اللام ألف)], في عدد؟] بترتيب بصري من اليمين. يطابق خوارزمية الاتجاه في المتصفحات"""
    s = unicodedata.normalize('NFC', s); u = []; lig = False
    for c in s:
        if c in HAR: u and u[-1][0] not in ZW and u[-1][1].append((c, len(u[-1][0])-1)); continue
        if u and u[-1][0] == 'ل' and 'ل'+c in CH: u[-1][0] = 'ل'+c; continue
        u.append([c, [], False])
    for x in u: x[1].sort(key=lambda m: (m[1], MORD.index(m[0])))
    al = False; t = []
    for c, *_ in u:
        al |= c in CH or c in '؛؟'; e = c.isascii() and c.isdigit() or c in '۰۱۲۳۴۵۶۷۸۹'
        t.append('R' if c in CH else 'A' if c in '٠١٢٣٤٥٦٧٨٩٫٬' or (e and al) else 'E' if e else 'S' if c in '+-−' else 'C' if c in '.,:/،\xa0' else 'T' if c in '%٪' else 'N')
    for i in range(1, len(t)-1):
        if t[i-1] == t[i+1] and (t[i] == 'C' and t[i-1] in 'AE' or t[i] == 'S' and t[i-1] == 'E'): t[i] = t[i-1]
    for r in (range(len(t)), range(len(t)-1, -1, -1)):
        p = ''
        for i in r:
            if t[i] == 'T' and p == 'E': t[i] = 'E'
            p = t[i]
    k = 0
    while k < len(u):                                   # العدد كله يُقرأ من اليسار
        e = k
        while e < len(u) and t[e] in 'AE': u[e][2] = True; e += 1
        u[k:e] = u[k:e][::-1]; k = max(e, k+1)
    return u
def shape_text(s):
    """نص -> [(الحرف, اسم الشكل, العلامات, الحركات, في عدد؟)] بترتيب القراءة"""
    u = units(s); o = []; jl = lambda c: c == '\u200d' or c in CH and CH[c][1]; jr = lambda c: c == '\u200d' or c in CH and CH[c][1] != 0
    for i, (c, h, num) in enumerate(u):
        if c in ZW: continue
        if c not in CH: o.append((c, PUN.get(c, '?'), [], h, num)); continue
        p = i and jl(u[i-1][0]) and jr(c); n = i+1 < len(u) and jl(c) and jr(u[i+1][0]); f = 'm' if p and n else 'f' if p else 'i' if n else ''
        iso, ini, mk = CH[c]; base = ini if f in ('i', 'm') and ini and f else iso; nm = 'tatweel' if c == 'ـ' else base+('_'+f if f else '')
        if nm in ('beh_m', 'beh_i') and i+1 < len(u) and (u[i+1][0] in 'سش') and nm+'h' in G: nm += 'h'      # سن أعلى قبل السين
        o.append((c, nm, mk, h, num))
    return o
# ── الأشكال النهائية: الحبر ونقاطه وهامشاه. الرسم في G لا يتغير ──
LJ = lambda n: n[-2:] in ('_i', '_m', 'ih', 'mh') or n == 'tatweel'       # يتصل يساراً بما بعده
RJ = lambda n: n[-2:] in ('_m', '_f', 'mh') or n == 'tatweel'             # يتصل يميناً بما قبله
LAP = 8                                                                   # تداخل الوصلة مع الجار كي لا يظهر خط شعري بين الحرفين
MOVE = {('beh_i', 'dot2', 'bot'): (-lerp(36, 14), 0), **{(n, 'hamza', 'top'): (0, -lerp(48, 20)) for n in ('alef', 'alef_f', 'lamalef', 'lamalef_f')}}      # إزاحة علامة في شكل بعينه: (الهيكل, العلامة, المرساة): (x, y)
def _solid(p): return pathops.op(p, pathops.Path(), OP.UNION, fix_winding=True)
@functools.lru_cache(None)
def nest(nm, m, a):
    """أوسع موضع لنقاط داخل كاسة: أبعد ما يكون أقرب حبر، مع ميل إلى المرساة"""
    q = G[nm]; w = G[m].adv/2; x, y = q.a[a]; A_ = pts(contours(q.ink)); C_ = pts(contours(G[m].ink))+complex(x-w, y); best = (-1e9, 0, 0)
    for dx in range(-60, 61, 6):
        for dy in range(-60, 61, 6): v = np.abs(A_[:, None]-C_[None]-complex(dx, dy)).min()-abs(complex(dx, dy))*.08; best = max(best, (v, dx, dy))
    return best[1:]
@functools.lru_cache(None)
def parts(nm, mk=()):
    """[(الهيكل أو اسم العلامة, مساره)] قبل الهامش"""
    q = G[nm]; o = [(nm, _solid(pathops.op(q.ink, rect(-LAP, 3), OP.UNION, fix_winding=True)) if LJ(nm) else q.ink)]
    for m, a in mk:
        if m == 'dot3b' and 'bot3' in q.a: continue                       # چ داخل الكاسة: نقاط أصغر
        if m in G and a in q.a: x, y = q.a[a]; y -= 0 if a[:3] != 'bot' or a == 'bot3' or nm in ('hah', 'hah_f') else HT[m]; dx, dy = MOVE.get((nm, m, a)) or (nest(nm, m, a) if m == 'dot3s' or nm in ('hah', 'hah_f') and a == 'bot' else (0, 0)); o.append((m, G[m].ink.transform(1, 0, 0, 1, x+dx-G[m].adv/2, y+dy)))
    return o
def pts(cs, n=14, d=0):
    """عينات المحيط. d: أقصى بعد بين عينتين (0 = بلا حد)"""
    r = []
    for c in cs:
        for s in c:
            m = max(n if len(s) == 4 else 1 if d else 24, int(sum(abs(q-p) for p, q in zip(s, s[1:]))/d)+1 if d else 0); t = np.arange(m)/m
            r.append(s[0]+(s[1]-s[0])*t if len(s) == 2 else (1-t)**3*s[0]+3*(1-t)**2*t*s[1]+3*(1-t)*t*t*s[2]+t**3*s[3])
    return np.concatenate(r) if r else np.array([])
STEP = 12; Y0 = -420; NB = 125
def _far(p, side, adv):
    """أبعد حبر في كل شريحة أفقية: المسافة من حافة العرض"""
    v = np.full(NB, np.inf); xs = p.real if side == 'l' else adv-p.real; np.minimum.at(v, np.clip(((p.imag-Y0)/STEP).astype(int), 0, NB-1), xs); return v
# ── الهامش: كل طرف حر يأخذ هامشاً بصرياً، فتتساوى المسافات بين الكلمات وعند حدود الأعداد، ولا يخرج ذيل من عرضه كثيراً ──
CAP = 130; BAND = slice((-210-Y0)//STEP, (A-Y0)//STEP)                    # أقصى فراغ يُحسب، ومجال القياس
MID_ = slice((0-Y0)//STEP, (X-Y0)//STEP)                                  # مجال عين القارئ
EDGE, EDGEK, OVER = lerp(56, 46), .5, 44                                           # هامش الحافة المستقيمة، وأثر الانفتاح، وأقصى بروز للحبر خارج العرض
@functools.lru_cache(None)
def sb(nm):
    """(هامش يسار, هامش يمين) يضافان إلى الرسم"""
    q = G[nm]; p = pts(tidy(q.ink), d=5); r = []
    if nm in ('space', 'tatweel') or nm in HAR.values() or nm[:3] == 'dot' or not len(p): return 0, 0
    for side, j in (('l', LJ(nm)), ('r', RJ(nm))):
        if j: r.append(0); continue
        v = _far(p, side, q.adv); m = v.min(); op = np.minimum(v[MID_]-m, 170).mean()-10; r.append(round((max(56, EDGE+20-.2*op) if nm in DIG else (EDGE+34 if nm == 'colon' else EDGE+16) if nm in ('colon', 'period', 'comma', 'semicolon', 'exclam', 'question') else max(30, EDGE-.15*op) if nm in PUNV else max(-OVER, EDGE-EDGEK*op))-m))
    return tuple(r)
@functools.lru_cache(None)
def adv(nm): return SPACE if nm == 'space' else round(G[nm].adv)+sum(sb(nm))
@functools.lru_cache(None)
def full(nm, mk=()):
    """الشكل النهائي مع نقاطه وهامشه"""
    o = None
    for _, p in parts(nm, mk): o = p if o is None else pathops.op(o, p, OP.UNION, fix_winding=True)
    return tidy(o.transform(1, 0, 0, 1, sb(nm)[0], 0))
@functools.lru_cache(None)
def profile(nm, mk, side, wide=True):
    """أبعد نقطة في كل شريحة أفقية، موسّعة عمودياً إن طُلب"""
    v = _far(pts(full(nm, mk), d=5), side, adv(nm)); w = v.copy()
    if wide:
        for k in range(1, 5): w[k:] = np.minimum(w[k:], v[:-k]+k*3); w[:-k] = np.minimum(w[:-k], v[k:]+k*3)
    return w
# ── التقنين: أقرب مسافة AIR بين حافتين متوازيتين، وتصغر كلما انفتح الفراغ بينهما، ولا تقل عن NEAR ──
AIR, AIRK, NEAR, UNDER = lerp(138, 124), .36, lerp(84, 64), 82
DIG = {f'n{i}' for i in range(10)}; NOKERN = {'space', 'tatweel', '?'}
@functools.lru_cache(None)
def kern(a, am, c, cm):
    """a يمين، c يسار، غير متصلين"""
    if a in NOKERN or c in NOKERN or a in DIG or c in DIG: return 0
    la, rc = profile(a, am, 'l'), profile(c, cm, 'r'); m = (la+rc).min(); box = la.min()+rc.min()
    lo = -(44 if a in PUNV or c in PUNV else UNDER)-box                   # لا يدخل حرف تحت جاره أكثر من UNDER
    if not np.isfinite(m): return int(round(lo/2)*2)
    g = (profile(a, am, 'l', False)+profile(c, cm, 'r', False))[BAND]; op = np.minimum(g-m, CAP).clip(0).mean()
    k = int(round(max(lo, max(NEAR, AIR-AIRK*op)-m)/2)*2); return k if abs(k) > 2 else 0
@functools.lru_cache(None)
def anchors(nm, mk=()):
    """مراسي الحركات: (فوق [(x,y)], تحت [(x,y)]) لكل جزء. اللام ألف جزءان: اللام يميناً والألف يساراً"""
    q = G[nm]; d = sb(nm)[0]; z = [w for cc in full(nm, mk) for s in cc for w in (s[0], s[-1])]; hi = round(max([w.imag for w in z]+[TT])+70); lo = round(min([w.imag for w in z]+[0])-66)
    at = lambda k: round(q.a[k][0]+d) if k in q.a else round(d+(adv(nm)-sum(sb(nm)))/2)
    if nm[:7] == 'lamalef': return [(round(d+452*P.sx), A+76), (at('top'), hi)], [(round(d+((545 if nm[-2:] == '_f' else 478)*P.sx if mk and mk[0][1] == 'bot' else 452*P.sx)), -66), (at('bot'), lo)]
    return [(at('top'), hi)], [(at('bot'), lo)]
@functools.lru_cache(None)
def mark(k):
    """(المحيط حول x=0, أعلاه)"""
    n = HAR[k]; w = G[n].adv; cs = [[[z-w/2 for z in s] for s in cc] for cc in full(n)]; return cs, round(max(z.imag for cc in cs for s in cc for z in s))
MGAP = round(lerp(44, 30))
@functools.lru_cache(None)
def mprof(nm, mk, ks):
    """حافة الحركات ks (واحدة، أو شدة وما معها) اليمنى"""
    up, dn = anchors(nm, mk); v = np.full(NB, np.inf); y = up[0][1]
    for k in ks:
        cs, top = mark(k); ax = (dn if k in LOW else up)[0][0]; v = np.minimum(v, _far(pts(cs, d=5)+complex(ax, dn[0][1]-top if k in LOW else y), 'r', adv(nm))); y += 0 if k in LOW else top+MGAP
    w = v.copy()
    for i in range(1, 4): w[i:] = np.minimum(w[i:], v[:-i]+i*3); w[:-i] = np.minimum(w[:-i], v[i:]+i*3)
    return w
@functools.lru_cache(None)
def mkern(a, am, c, cm, ks):
    """زيادة على التقنين حين تحمل c حركة يصيبها ذيل a أو همزته. ks: الحركة الأولى، أو الشدة وما بعدها"""
    if not ks or a in PUNV or c in PUNV or c[:7] == 'lamalef' or a in NOKERN or c in NOKERN: return 0
    m = (profile(a, am, 'l')+mprof(c, cm, ks)).min()+kern(a, am, c, cm); return 0 if not np.isfinite(m) or m >= 18 else int(math.ceil((22-m)/20)*20)
lead = lambda ks: tuple(ks[:2] if ks[:1] == ['\u0651'] else ks[:1])         # الحركات التي يراها التقنين
def layout(s):
    """يعيد [(contours, x, name, adv)] حيث x موضع يسار الشكل؛ الأصل يمين الكلمة"""
    o = []; x = 0; pv = None; j = False
    for c, nm, mk, h, num in shape_text(s):
        if nm == 'space': x -= SPACE; pv = None; continue
        if nm not in G: print('ناقص:', nm, file=sys.stderr); x -= 220; pv = None; continue
        mk = tuple(mk); joined = pv and LJ(pv[0]) and RJ(nm)
        if pv and not joined and pv[2] == num: x -= kern(*pv[:2], nm, mk)+mkern(*pv[:2], nm, mk, lead([k for k, _ in h]))
        w = adv(nm); x -= w; o.append((full(nm, mk), x, nm, w)); pv = (nm, mk, num); up, dn = anchors(nm, mk); ys = {}
        for k, part in h:
            cs, top = mark(k); part = min(part, len(up)-1)
            if k in LOW: ax, y = dn[part]; y -= top
            else: ax, y = up[part]; y = ys.get(part, y); ys[part] = y+top+MGAP
            o.append(([[[z+y*1j for z in s] for s in cc] for cc in cs], x+ax, HAR[k], 0))
    return o, -x
_tune(); _small(); HT = {n: max([z.imag for c in q.out() for s in c for z in s]+[0]) for n, q in G.items() if n[:3] == 'dot' or n in ('hamza', 'madda', 'wasla')}
