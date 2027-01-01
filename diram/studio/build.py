"""البناء: ../fonts/Diram-Black.otf  و ../src/diram.js   كل القياسات من compose.py، فلا يُحسب شيء مرتين"""
import json, os, sys, collections; from compose import *
from fontTools.fontBuilder import FontBuilder; from fontTools.pens.t2CharStringPen import T2CharStringPen; from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
FORMS = ('', '_i', '_m', '_f'); SUF = {'': '', '_i': '.init', '_m': '.medi', '_f': '.fina'}; glyphs = {}; order = ['.notdef', 'space']; cmap = {32: 'space', 0xA0: 'space'}
MIR = {'(': ')', ')': '(', '«': '»', '»': '«'}                             # محرك النص يعكسها في الاتجاه العربي، فالخريطة تحمل الصورة اللاتينية
def key(c, f):
    iso, ini, mk = CH[c]; b = ini if f in ('_i', '_m') else iso
    return None if (ini in (None, 0) and f in ('_i', '_m')) or (ini == 0 and f) else ('tatweel' if c == 'ـ' else b+f, tuple(mk))
name = lambda c, f='': 'uni'+''.join(f'{ord(x):04X}' for x in c)+SUF[f]
def put(n, cs, w): glyphs[n] = (cs, w); order.append(n)
idx = {}                                                                  # اسم الشكل في الملف -> (الهيكل, العلامات)
for c in CH:
    for f in FORMS:
        k = key(c, f)
        if not k or (c == 'ـ' and f): continue
        if k[0] not in G: print('ناقص', k[0]); continue
        n = name(c, f); put(n, full(*k), adv(k[0])); idx[n] = k
        if not f and len(c) == 1: cmap[ord(c)] = n
        if f in ('_i', '_m') and k[0]+'h' in G: put(n+'.high', full(k[0]+'h', k[1]), adv(k[0]+'h')); idx[n+'.high'] = (k[0]+'h', k[1])
for c in PUN:
    g_ = PUN[MIR.get(c, c)]
    if g_ == 'space' or g_ not in G: continue
    if g_ not in glyphs: put(g_, full(g_), adv(g_)); idx[g_] = (g_, ())
    cmap[ord(c)] = g_
for c, g_ in HAR.items():
    if g_ in G: put(g_, mark(c)[0], 0); cmap[ord(c)] = g_
for u in range(0xFE80, 0xFEFD):                                           # صيغ العرض القديمة لبرامج لا تشكّل العربية
    d = unicodedata.decomposition(chr(u)).split()
    if d and (n := name(''.join(chr(int(x, 16)) for x in d[1:]), {'<isolated>': '', '<initial>': '_i', '<medial>': '_m', '<final>': '_f'}[d[0]])) in glyphs: cmap[u] = n
LETTER = [n for n in idx if n.startswith('uni')]; DIGIT = {f'n{i}' for i in range(10)}; NUMX = {'period', 'commaL', 'comma', 'colon', 'slash', 'decimal', 'thousands', 'percent', 'plus', 'hyphen', 'endash'}; ONLYNUM = DIGIT | {'decimal', 'thousands'}
LEFT = [n for n in idx if not LJ(idx[n][0]) and n not in ONLYNUM]; RIGHT = [n for n in idx if not RJ(idx[n][0]) and n not in ONLYNUM]      # من يُقنَّن يساره، ومن يُقنَّن يمينه
NUMS = [(a, b_) for a in idx for b_ in idx if {a, b_} & DIGIT and {a, b_} <= DIGIT | NUMX]                                            # a يمين b
LEADS = [(k,) for k in HAR]+[('\u0651', k) for k in HAR if k != '\u0651']
def mtable():
    """(a, c) -> {الحركات: زيادة}"""
    o = collections.defaultdict(dict)
    for a in LEFT:
        if a not in PUNV:
            for c in RIGHT:
                if c not in PUNV and (r := {ks: v for ks in LEADS if (v := mkern(*idx[a], *idx[c], ks))}): o[a][c] = r
    return o
MT = mtable()
def fea():
    o = ['languagesystem DFLT dflt; languagesystem arab dflt;']; cls = lambda g: '['+' '.join(g)+']'
    up = [v for k, v in HAR.items() if k not in LOW and v in glyphs]; dn = [v for k, v in HAR.items() if k in LOW and v in glyphs]; top = {v: mark(k)[1] for k, v in HAR.items() if v in glyphs}; lig = [n for n in idx if idx[n][0][:7] == 'lamalef']
    o += [f'markClass {v} <anchor 0 0> @UP;' for v in up]+[f'markClass {v} <anchor 0 {top[v]}> @DN;' for v in dn]
    o.append(f'table GDEF {{ GlyphClassDef {cls(n for n in order if n not in up+dn+lig)},{cls(lig)},{cls(up+dn)},; }} GDEF;')
    for tag, f in (('init', '_i'), ('medi', '_m'), ('fina', '_f')):
        o.append(f'feature {tag} {{'+' '.join(f'sub {name(c)} by {name(c, f)};' for c in CH if len(c) == 1 and name(c, f) in glyphs)+f'}} {tag};')
    o.append('feature rlig { lookupflag IgnoreMarks; '+' '.join(f'sub {name("ل", x)} {name(c[1], "_f")} by {name(c, y)};' for c in CH if len(c) == 2 for x, y in (('_i', ''), ('_m', '_f')))+' } rlig;')
    hi = [n[:-5] for n in glyphs if n.endswith('.high')]; sn = [name(c, f) for c in 'سش' for f in ('_m', '_f')]
    if hi: o.append(f'lookup HI {{ {" ".join(f"sub {n} by {n}.high;" for n in hi)} }} HI;\nfeature calt {{ lookupflag IgnoreMarks; sub {cls(hi)}\' lookup HI {cls(sn)}; }} calt;')
    # التقنين: الحروف من اليمين، والأعداد من اليسار، ثم زيادة الحركات
    kr = [f'pos {a} {c} <{k} 0 {k} 0>;' for a in LEFT for c in RIGHT if (k := kern(*idx[a], *idx[c]))]; kl = [f'pos {c} {a} {k};' for a, c in NUMS if (k := kern(*idx[a], *idx[c]))]
    grp = collections.defaultdict(list); rules = []
    for a, t in MT.items(): grp[json.dumps(sorted((c, sorted((''.join(k), v) for k, v in r.items())) for c, r in t.items()))].append(a)
    for a in grp.values():
        q = collections.defaultdict(list); w = collections.defaultdict(list)
        for c, r in MT[a[0]].items():
            for ks, v in r.items():
                if len(ks) == 1 or v != r.get(ks[:1]): q[ks, v].append(c)        # ما زاد على حكم الشدة وحدها فقط
        for (ks, v), g_ in q.items(): w[v, ks[:-1], tuple(g_)].append(HAR[ks[-1]])
        for (v, pre, g_), ms in w.items():
            for i in range(3): rules.append((len(pre), f'pos {cls(a)}\' <{v} 0 {v} 0> {"@MARK "*i}{cls(g_)} {"shadda " if pre else ""}{cls(ms)};'))
    o.append(f'@MARK = {cls(up+dn)};\nlookup KR {{ lookupflag IgnoreMarks; {chr(10).join(kr)} }} KR;\nlookup KL {{ {chr(10).join(kl)} }} KL;\nlookup KM {{ {chr(10).join(r for _, r in sorted(rules, key=lambda r: -r[0]))} }} KM;\nfeature kern {{ lookup KR; lookup KL; lookup KM; }} kern;')
    print('تقنين الحروف', len(kr), 'الأعداد', len(kl), 'الحركات', len(rules))
    def anc(i):
        r = ''
        for n in LETTER:
            p = anchors(*idx[n])[i]; m = '@DN' if i else '@UP'; r += f'pos {"ligature" if n in lig else "base"} {n} '+' ligComponent '.join(f'<anchor {x} {y}> mark {m}' for x, y in p)+';\n'
        return r
    for i, t in ((0, 'U'), (1, 'DD')):
        r = anc(i).splitlines(); o.append(f'lookup {t}B {{ {" ".join(x for x in r if x.startswith("pos base"))} }} {t}B; lookup {t}L {{ {" ".join(x for x in r if x.startswith("pos lig"))} }} {t}L;')
    o.append('feature mark { lookup UB; lookup UL; lookup DDB; lookup DDL; } mark;')
    o.append('feature mkmk {'+''.join(f'pos mark {v} <anchor 0 {top[v]+MGAP}> mark @UP;' for v in up)+'} mkmk;')
    return '\n'.join(o)
def extent():
    """أعلى حبر وأدناه: بلا حركات، ثم مع أطول تكديس (شدة وحركة)"""
    z = [w.imag for n in idx for cc in glyphs[n][0] for s in cc for w in (s[0], s[-1])]; U = [y for n in LETTER for _, y in anchors(*idx[n])[0]]; D_ = [y for n in LETTER for _, y in anchors(*idx[n])[1]]
    return max(z), min(z), max(U)+mark('\u0651')[1]+MGAP+max(mark(k)[1] for k in '\u064e\u064f'), min(D_)-max(mark(k)[1] for k in LOW)
def otf():
    fb = FontBuilder(1000, isTTF=False); fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); cs = {}; mt = {}
    box = lambda x0, y0, x1, y1: [[complex(*p), complex(*q)] for p, q in zip(*(lambda v: (v, v[1:]+v[:1]))([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]))]
    glyphs['.notdef'] = ([box(40, 0, 360, A), [s[::-1] for s in box(100, 60, 300, A-60)][::-1]], 400); glyphs['space'] = ([], adv('space')); f = lambda z: (round(z.real), round(z.imag))
    for n in order:
        c, w = glyphs[n]; p = T2CharStringPen(w, None); xs = []
        for cc in c:
            p0 = f(cc[0][0]); p.moveTo(p0)
            for i, s in enumerate(cc):
                if len(s) == 2: i == len(cc)-1 or p.lineTo(f(s[1]))           # خط الإغلاق ضمني
                else: p.curveTo(*map(f, s[1:]))
            p.closePath(); xs += [f(z)[0] for s in cc for z in (s[0], s[-1])]
        cs[n] = p.getCharString(); mt[n] = (w, min(xs) if xs else 0)
    hi, lo, mhi, mlo = extent(); asc = max(980, round((hi+40)/10)*10); dsc = min(-420, round((lo-40)/10)*10)
    fb.setupCFF('Diram-Black', {'FullName': 'Diram Black', 'FamilyName': 'Diram', 'Weight': 'Black', 'version': '1.000'}, cs, {'BlueValues': [-10, 0, B, B+10], 'StdHW': B, 'StdVW': STEM}); fb.setupHorizontalMetrics(mt); fb.setupHorizontalHeader(ascent=asc, descent=dsc, lineGap=0)
    fb.setupNameTable({'familyName': 'Diram Black', 'styleName': 'Regular', 'uniqueFontIdentifier': '1.000;Diram-Black', 'fullName': 'Diram Black', 'version': 'Version 1.000', 'psName': 'Diram-Black', 'typographicFamily': 'Diram', 'typographicSubfamily': 'Black', 'sampleText': 'ضِرام: كل حرف قطعة من نار'}, mac=False)
    fb.setupOS2(version=4, sTypoAscender=asc, sTypoDescender=dsc, sTypoLineGap=0, usWinAscent=max(asc, math.ceil(mhi)), usWinDescent=max(-dsc, math.ceil(-mlo)), usWeightClass=900, usWidthClass=5, fsType=0, fsSelection=(1 << 6) | (1 << 7), achVendID='DRAM',
        ulUnicodeRange1=(1 << 0) | (1 << 1) | (1 << 13) | (1 << 31), ulUnicodeRange3=1 << (67-64), ulCodePageRange1=1 << 6, sxHeight=X, sCapHeight=A, usBreakChar=32, usDefaultChar=0, usMaxContext=5,
        ySubscriptXSize=650, ySubscriptYSize=600, ySubscriptYOffset=75, ySuperscriptXSize=650, ySuperscriptYSize=600, ySuperscriptYOffset=350, yStrikeoutSize=80, yStrikeoutPosition=260)
    fb.setupPost(underlinePosition=-300, underlineThickness=80); o2 = fb.font['OS/2']; o2.panose.bFamilyType = 2; o2.panose.bWeight = 10
    fb.updateHead(fontRevision=1.0)
    addOpenTypeFeaturesFromString(fb.font, fea()); o2.recalcAvgCharWidth(fb.font); os.makedirs(ROOT+'/fonts', exist_ok=True); fb.save(ROOT+'/fonts/Diram-Black.otf')
    print(f'الحبر {lo:.0f}..{hi:.0f}، مع الحركات {mlo:.0f}..{mhi:.0f}، السطر {dsc}..{asc}')
def js():
    """g: [مسار, عرض, أعلى, أدنى, اسم, مراسي فوق, مراسي تحت]  f: حرف -> [منفصل, أول, وسط, آخر]  k: تقنين  m: زيادة الحركات  h: حركة -> شكل (مرسوم حول 0)"""
    ids = {}; g = []; f = {}; K = {}; M = {}; r1 = lambda p: [list(x) for x in p]
    def add(k, cs=None):
        if k not in ids:
            cs = cs or full(*k); ys = [z.imag for cc in cs for s in cc for z in (s[0], s[-1])] or [0]; ids[k] = len(ids); L_ = k[0] not in PUNV and k[0] not in HAR.values(); g.append([svg_d(cs), adv(k[0]), round(max(ys)), round(min(ys)), k[0]]+([r1(a) for a in anchors(*k)] if L_ else []))
        return ids[k]
    for c in CH: f[c] = [add(k) if (k := key(c, x)) and k[0] in G else None for x in FORMS]
    hi = {ids[k]: add((k[0]+'h', k[1])) for k in list(ids) if k[0] in ('beh_i', 'beh_m') and k[0]+'h' in G}
    p = {c: add((n, ())) for c, n in PUN.items() if n in G}; h = {}
    for c, n in HAR.items():
        if n in G: h[c] = add((n, ()), mark(c)[0]); g[h[c]][1] = 0; g[h[c]][2] = mark(c)[1]
    for a, c in [(a, c) for a in LEFT for c in RIGHT]+NUMS:
        if k := kern(*idx[a], *idx[c]): K.setdefault(ids[idx[a]], {})[ids[idx[c]]] = k
    for a, t in MT.items():
        for c, r in t.items(): M.setdefault(ids[idx[a]], {})[ids[idx[c]]] = {''.join(k): v for k, v in r.items()}
    os.makedirs(ROOT+'/src', exist_ok=True); open(ROOT+'/src/diram.js', 'w').write('const DIRAM='+json.dumps({'g': g, 'f': f, 'hi': hi, 'p': p, 'h': h, 'k': K, 'm': M, 'sp': adv('space'), 'mg': MGAP, 'mo': MORD, 'B': B, 'T': TT, 'X': X, 'A': A, 'D': D}, ensure_ascii=False, separators=(',', ':'))+';')
if __name__ == '__main__': js(); otf(); print(len(order), 'شكلاً في الملف')
