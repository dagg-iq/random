"""فاحص التصادم: pairs.py [--dots]  يركّب كل زوج مرتّب في كل سياق، وكل ثلاثية أسنان، ويقيس أقرب مسافة بين حبر حرفين مختلفين.
يطبع كل مسافة أقل من MIN بين حبرين لا يتصلان شرعاً، ويعيد 1 إن وُجدت. كل علامة جزء مستقل: نقطة بنقطة، ونقطة بذيل، وذراع بنقطة."""
import sys, functools, itertools, collections, shapely.geometry as sg, shapely.affinity as sa, shapely.ops as so
from compose import *
MIN = float(next((a[6:] for a in sys.argv if a[:6] == '--min='), 14)); TEETH = 'بتثنيپئ'; TAILS = 'رزژوؤ'
LET = [c for c in CH if c != 'ـ']
def poly(cs):
    r = None
    for c in cs:
        z = pts([c], 10); p = sg.Polygon([(w.real, w.imag) for w in z]).buffer(0); r = p if r is None else r.symmetric_difference(p)
    return r
@functools.lru_cache(None)
def bits(nm, mk):
    """[(اسم الجزء, مضلّعه)] في إحداثيات العرض النهائي"""
    return [(n if i else 'base', sa.translate(poly(tidy(p)), sb(nm)[0], 0)) for i, (n, p) in enumerate(parts(nm, mk))]
OUTJ = so.unary_union([sg.box(-6000, B+34, 6000, 2000), sg.box(-6000, -2000, 6000, -16)])        # خارج شريط الوصلة
@functools.lru_cache(None)
def free(nm): return bits(nm, ())[0][1].intersection(OUTJ)
def near(a, b): return b[0]-a[2] < MIN and a[0]-b[2] < MIN and b[1]-a[3] < MIN and a[1]-b[3] < MIN      # صندوقان متقاربان؟
@functools.lru_cache(None)
def gap(A, Cc, dx, joined):
    """أقرب مسافات بين جزأي حرفين: C مزاح dx عن A"""
    r = []
    for na, pa in bits(*A):
        for nc, pc in bits(*Cc):
            qa = pa
            if joined and na == nc == 'base': qa, pc = free(A[0]), free(Cc[0])
            if qa.is_empty or pc.is_empty: continue
            b = pc.bounds; b = (b[0]+dx, b[1], b[2]+dx, b[3])
            if near(qa.bounds, b) and (d := qa.distance(sa.translate(pc, dx, 0))) < MIN: r.append((na, nc, round(d, 1)))
    return tuple(r)
def place(s):
    """نص -> [(الهيكل, العلامات, x)]"""
    o = []; x = 0; pv = None
    for c, nm, mk, h, num in shape_text(s):
        if nm == 'space': x -= adv('space'); pv = None; continue
        mk = tuple(mk)
        if pv and not (LJ(pv[0]) and RJ(nm)) and pv[2] == num: x -= kern(*pv[:2], nm, mk)
        x -= adv(nm); o.append((nm, mk, x)); pv = (nm, mk, num)
    return o
def scan(words, bad):
    n = 0
    for w in words:
        n += 1; o = place(w)
        for i, a in enumerate(o):
            for k in range(i+1, min(i+4, len(o))):
                c = o[k]
                for na, nc, d in gap(a[:2], c[:2], c[2]-a[2], k == i+1 and LJ(a[0]) and RJ(c[0])): bad[(a[0], na, c[0], nc, k-i)].append((d, w))
    return n
def own():
    """علامة على حرفها نفسه"""
    r = []
    for c in CH:
        for f in ('', '_i', '_m', '_f'):
            iso, ini, mk = CH[c]; b = ini if f in ('_i', '_m') else iso; nm = b and b+f
            if not nm or nm not in G: continue
            q = bits(nm, tuple(mk))
            for (na, pa), (nc, pc) in itertools.combinations(q, 2):
                if (d := pa.distance(pc)) < MIN+4: r.append((nm, na, nc, round(d, 1)))
    return sorted(set(r))
def marks():
    """الحركات: كل تأليف معقول من حركتين على كل زوج (المدة لا تُحرّك، والمقصورة والتاء المربوطة تأخذان حركات الآخر)"""
    r = {}; n = 0; H = ['', 'َ', 'ِ', 'ُ', 'ْ', 'َّ', 'ِّ', 'ُّ']
    ok = lambda c, h: not h or not (c[-1] in 'آاىٱ' or (c[-1] == 'إ' and h != 'ِ') or (c[-1] == 'أ' and h not in 'َُْ') or (c in 'ءئؤ' and 'ّ' in h))
    for a, c in itertools.product(LET, LET):
        if a == 'ة': continue
        for h, k in itertools.product(H, H):
            if not (h or k) or not ok(a, h) or not ok(c, k): continue
            w = 'ـ'*(CH[a][1] != 0)+a+h+c+k+'ـ'*bool(CH[c][1]); o, _ = layout(w); n += 1; it = []; q = -1
            for cs, x, nm, ad in o:
                if nm not in HAR.values(): q += 1
                it.append((q, nm in HAR.values(), nm, x, hk(cs)))
            for p, s in itertools.combinations(it, 2):
                if not (p[1] or s[1]): continue
                b, e = _h[p[4]].bounds, _h[s[4]].bounds
                if near((b[0]+p[3], b[1], b[2]+p[3], b[3]), (e[0]+s[3], e[1], e[2]+s[3], e[3])) and (d := apart(p[4], s[4], round(s[3]-p[3], 3))) < 6: r.setdefault((p[2], s[2], 'نفسه' if p[0] == s[0] else 'جاره'), []).append((round(d, 1), w))
    return n, r
_h = {}
def hk(cs):
    """مفتاح الحبر، ويُحسب مضلعه مرة واحدة"""
    k = repr(cs)
    if k not in _h: _h[k] = poly(cs)
    return k
@functools.lru_cache(None)
def apart(a, c, dx): return _h[a].distance(sa.translate(_h[c], dx, 0))
def words():
    for a, c in itertools.product(LET, LET):
        for p, n in itertools.product(('', 'ـ'), ('', 'ـ')): yield p*(CH[a][1] != 0)+a+c+n*bool(CH[c][1])
def triples():
    dotted = [c for c in CH if len(c) == 1 and CH[c][1] and c != 'ـ']
    for a, m, c in itertools.product(dotted, TEETH, dotted): yield a+m+c; yield 'ـ'+a+m+c+'ـ'
    for a, m, c in itertools.product(TAILS+'اأإآدذةى', TEETH, LET): yield a+m+c; yield a+m+c+'ـ'*bool(CH[c][1]); yield 'ـ'+a+m+c
    for a, m, c in itertools.product(TAILS, 'اأإآدذرزژوؤء', LET): yield a+m+c; yield 'ـ'+a+m+c+'ـ'*bool(CH[c][1])
def puncts():
    P_ = [c for c in PUN if c not in ' \xa0−۰۱۲۳۴۵۶۷۸۹']
    for a in LET:
        for c in P_:
            if not c.isdigit(): yield a+c; yield 'ـ'*(CH[a][1] != 0)+a+c; yield c+a; yield c+a+'ـ'*bool(CH[a][1])
    for a, c in itertools.product(P_, P_): yield a+c
def report(t, n, bad, show=40):
    print(f'{t}: {n} تركيباً، {sum(map(len, bad.values()))} تصادماً في {len(bad)} حالة')
    for k, v in sorted(bad.items(), key=lambda kv: min(kv[1]))[:show]: print('   ', *k, 'أدنى', min(v)[0], 'عدد', len(v), min(v)[1])
if __name__ == '__main__':
    tot = 0; show = 400 if '--all' in sys.argv else 40
    for t, f in (('أزواج', words), ('ثلاثيات', triples), ('ترقيم', puncts)):
        bad = collections.defaultdict(list); n = scan(f(), bad); report(t, n, bad, show); tot += len(bad)
    r = own(); print('علامة على حرفها:', len(r), *[f'\n    {x}' for x in r]); tot += len(r)
    if '--marks' in sys.argv:
        n, r = marks(); report('حركات', n, r, show); tot += len(r)
    sys.exit(bool(tot))
