"""التركيب: من نص عربي إلى أشكال. يُستعمل في أداة الرؤية والفحص والبناء."""
import importlib, glob, os, sys, traceback, functools, math, unicodedata, numpy as np, pathops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dna; from dna import *; from ink import tidy, contours, svg_d
AIRJ = 16; DOTK = 1.13
def _tune():
    """ضبط بصري عام: نَفَس إضافي في كل وصلة يسرى، ونقاط أكبر"""
    for n, q in G.items():
        if n in ('dot1', 'dot2', 'dot3', 'dot3b'): q.ink = q.ink.transform(DOTK, 0, 0, DOTK, 0, 0); q.adv *= DOTK
        elif n[-2:] in ('_i', '_m', 'ih', 'mh'):
            q.ink = pathops.op(q.ink.transform(1, 0, 0, 1, AIRJ, 0), rect(0, AIRJ+2), OP.UNION, fix_winding=True); q.adv += AIRJ; q.a = {k: (x+AIRJ*.6, y) for k, (x, y) in q.a.items()}
def rect(x0, x1):
    p = pathops.Path(); p.moveTo(x0, 0); p.lineTo(x1, 0); p.lineTo(x1, B); p.lineTo(x0, B); p.close(); return p
def _put(n, ink, adv): q = Glyph(P, adv); q.ink = ink; G[n] = q; return q
def _small():
    """أشكال مشتقة من حبر موجود: نقاط چ الصغيرة، والترقيم اللاتيني، وعلامات الاقتباس"""
    if 'dot3b' in G: _put('dot3s', G['dot3b'].ink.transform(.72, 0, 0, .72, 0, 0), G['dot3b'].adv*.72)
    box = lambda x0, y0, x1, y1: Glyph(P, 0).bar(x0, x1, y0, y1).ink
    move = lambda p, a=1, d=1, x=0, y=0: pathops.op(p.transform(a, 0, 0, d, x, y), pathops.Path(), OP.UNION, fix_winding=True)
    if 'question' in G:                                                   # ؟ معكوسة، ونقطتها كما هي
        q = G['question']; w = q.adv; top = move(pathops.op(q.ink, box(-50, 150, w+50, 900), OP.INTERSECTION, fix_winding=True), -1, 1, w); dot = pathops.op(q.ink, box(-50, -50, w+50, 150), OP.INTERSECTION, fix_winding=True)
        _put('qmark', pathops.op(top, move(dot, 1, 1, w-2*188), OP.UNION, fix_winding=True), w)
    if 'comma' in G:                                                      # الفاصلة اللاتينية والمزدوجة المغلقة: الفاصلة العربية مدارة نصف دورة
        q = G['comma']; w = q.adv; low = move(q.ink, -1, -1, w, 134); up = lambda p, y: move(p, 1, 1, 0, y)
        _put('commaL', low, w); _put('semicolonL', pathops.op(low, move(G['period'].ink, 1, 1, w-178, 263), OP.UNION, fix_winding=True), w)
        a = up(q.ink, A-312); z = up(low, A-134)
        _put('quoL', a, w); _put('quoR', z, w); _put('dquoL', pathops.op(a, move(a, 1, 1, 168), OP.UNION, fix_winding=True), w+168); _put('dquoR', pathops.op(z, move(z, 1, 1, 168), OP.UNION, fix_winding=True), w+168)
    if 'period' in G: _put('middot', move(G['period'].ink, 1, 1, 0, 195), G['period'].adv); _put('bullet', move(G['period'].ink, 1.45, 1.45, 0, 165), G['period'].adv*1.45)
    if 'shadda' in G: _put('shadda', move(G['shadda'].ink, .84, .9), G['shadda'].adv*.84)   # كي لا تخرج الشدة عن عرض السن
    if 'quote' in G: _put('quote1', pathops.op(G['quote'].ink, box(-20, 300, 160, 900), OP.INTERSECTION, fix_winding=True), G['quote'].adv-156)
def load():
    import letters.key
    for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'letters', '*.py'))):
        n = os.path.basename(f)[:-3]
        if n in ('key', '__init__'): continue
        try: importlib.import_module('letters.'+n)
        except Exception: print(f'!! letters/{n}.py لم يُحمّل:', traceback.format_exc().splitlines()[-1], file=sys.stderr)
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
PUN = {' ':'space','.':'period','،':'comma','؛':'semicolon',':':'colon','؟':'question','!':'exclam','«':'guill','»':'guilr','(':'parenr',')':'parenl','-':'hyphen','–':'endash','—':'emdash','…':'ellipsis','/':'slash','٪':'percent','%':'percent','"':'quote','*':'asterisk','+':'plus','=':'equal','٫':'decimal','٬':'thousands','·':'middot','•':'bullet',',':'commaL',';':'semicolonL','?':'qmark',"'":'quote1','‘':'quoL','’':'quoR','“':'dquoL','”':'dquoR','−':'endash','\xa0':'space',
 **{c:f'n{i}' for i, c in enumerate('٠١٢٣٤٥٦٧٨٩')}, **{str(i):f'n{i}' for i in range(10)}, **{c:f'n{i}' for i, c in enumerate('۰۱۲۳۴۵۶۷۸۹')}}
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
MOVE = {}                                                                 # إزاحة علامة في شكل بعينه: (الهيكل, العلامة): (x, y)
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
        if m in G and a in q.a: x, y = q.a[a]; dx, dy = MOVE.get((nm, m)) or (nest(nm, m, a) if m == 'dot3s' else (0, 0)); o.append((m, G[m].ink.transform(1, 0, 0, 1, x+dx-G[m].adv/2, y+dy)))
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
EDGE, EDGEK, OVER = 42, .58, 52                                           # هامش الحافة المستقيمة، وأثر الانفتاح، وأقصى بروز للحبر خارج العرض
@functools.lru_cache(None)
def sb(nm):
    """(هامش يسار, هامش يمين) يضافان إلى الرسم"""
    q = G[nm]; p = pts(tidy(q.ink), d=5); r = []
    if nm in ('space', 'tatweel') or nm in HAR.values() or nm[:3] == 'dot' or not len(p): return 0, 0
    for side, j in (('l', LJ(nm)), ('r', RJ(nm))):
        if j: r.append(0); continue
        v = _far(p, side, q.adv); m = v.min(); op = np.minimum(v[MID_]-m, 170).mean()-10; r.append(round((max(30, EDGE-.15*op) if nm in PUNV else max(-OVER, EDGE-EDGEK*op))-m))
    return tuple(r)
@functools.lru_cache(None)
def adv(nm): return 190 if nm == 'space' else round(G[nm].adv)+sum(sb(nm))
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
AIR, AIRK, NEAR, UNDER = 76, .26, 46, 136
NOKERN = {'space', 'tatweel', '?'}
@functools.lru_cache(None)
def kern(a, am, c, cm):
    """a يمين، c يسار، غير متصلين"""
    if a in NOKERN or c in NOKERN: return 0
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
    if nm[:7] == 'lamalef': return [(round(d+396), A+76), (at('top'), hi)], [(round(d+(424 if mk and mk[0][1] == 'bot' else 396)), -66), (at('bot'), lo)]
    return [(at('top'), hi)], [(at('bot'), lo)]
@functools.lru_cache(None)
def mark(k):
    """(المحيط حول x=0, أعلاه)"""
    n = HAR[k]; w = G[n].adv; cs = [[[z-w/2 for z in s] for s in cc] for cc in full(n)]; return cs, round(max(z.imag for cc in cs for s in cc for z in s))
MGAP = 32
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
        if nm == 'space': x -= 190; pv = None; continue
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
load(); _tune(); _small()
