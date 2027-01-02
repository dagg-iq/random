"""البناء: python build.py يبني الأوزان الخمسة معاً في ../fonts  (OTF وWOFF2). كل القياسات من compose.py"""
import json, os, sys, collections, subprocess
WEIGHTS = {"Light": (300, .12), "Regular": (400, .33), "Medium": (500, .5), "Bold": (700, .74), "Black": (900, 1)}
if __name__ == "__main__" and len(sys.argv) < 2:
    ps = [subprocess.Popen([sys.executable, __file__, n], env={**os.environ, "SAWI_W": str(w)}) for n, (_, w) in WEIGHTS.items()]; sys.exit(max(p.wait() for p in ps))
from compose import *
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
    if c == '%': continue                                                 # من اللاتينية
    g_ = PUN[MIR.get(c, c)]
    if g_ == 'space' or g_ not in G: continue
    if g_ not in glyphs: put(g_, full(g_), adv(g_)); idx[g_] = (g_, ())
    cmap[ord(c)] = g_
for c, g_ in HAR.items():
    if g_ in G: put(g_, mark(c)[0], 0); cmap[ord(c)] = g_
for u in range(0xFE80, 0xFEFD):                                           # صيغ العرض القديمة لبرامج لا تشكّل العربية
    d = unicodedata.decomposition(chr(u)).split()
    if d and (n := name(''.join(chr(int(x, 16)) for x in d[1:]), {'<isolated>': '', '<initial>': '_i', '<medial>': '_m', '<final>': '_f'}[d[0]])) in glyphs: cmap[u] = n
# ── اللاتينية والأرقام الغربية: Inter (رخصة OFL) مصغّراً ليساوي ارتفاع الحرف الكبير ارتفاع الألف ──
import uharfbuzz as hb; from fontTools.ttLib import TTFont; from fontTools.varLib.instancer import instantiateVariableFont; from fontTools.pens.recordingPen import DecomposingRecordingPen; from fontTools.pens.qu2cuPen import Qu2CuPen
STYLE = sys.argv[1]; WGHT = WEIGHTS[STYLE][0]; LK = []
def latin():
    f = instantiateVariableFont(TTFont(os.path.join(ROOT, 'studio', 'Inter.ttf')), {'wght': {700: 630, 900: 750}.get(WGHT, WGHT), 'opsz': 20 if WGHT < 600 else 32}); tmp = f'/tmp/sawi-inter-{STYLE}.ttf'; f.save(tmp); cm = f.getBestCmap(); gs = f.getGlyphSet(); k = A/f['OS/2'].sCapHeight; nm = {}
    for u in [*range(0x21, 0x7f), *range(0xA1, 0x180), 0x192, 0x218, 0x219, 0x21A, 0x21B, 0x20AC, 0x2122, 0x2190, 0x2191, 0x2192, 0x2193, 0x2260, 0x2264, 0x2265]:
        if u in cmap or u not in cm: continue
        r = DecomposingRecordingPen(gs); gs[cm[u]].draw(r); o = []; cur = 0
        for v, p in r.value:
            z = [complex(*q)*k for q in p if q]
            if v == 'moveTo': o.append([]); cur = z[0]
            elif v == 'lineTo': o[-1].append([cur, z[0]]); cur = z[0]
            elif v == 'qCurveTo':
                if p[-1] is None: st = (z[0]+z[-1])/2; cur = st; z = z+[st]; o.append([]) if not o or o[-1] else 0
                for i, c in enumerate(z[:-1]): e = z[-1] if i == len(z)-2 else (c+z[i+1])/2; o[-1].append([cur, cur+2/3*(c-cur), e+2/3*(c-e), e]); cur = e
            elif v == 'closePath' and o[-1] and abs(cur-o[-1][0][0]) > .01: o[-1].append([cur, o[-1][0][0]])
        p_ = pathops.Path()
        for c in o:
            if not c: continue
            p_.moveTo(c[0][0].real, c[0][0].imag)
            for s in c: p_.lineTo(s[1].real, s[1].imag) if len(s) == 2 else p_.cubicTo(*[t for z in s[1:] for t in (z.real, z.imag)])
            p_.close()
        n = f'la{u:04X}'; put(n, contours(pathops.op(p_, pathops.Path(), OP.UNION, fix_winding=True)), round(gs[cm[u]].width*k)); cmap[u] = n; nm[u] = n
    ft = hb.Font(hb.Face(hb.Blob.from_file_path(tmp))); os.remove(tmp); base = [u for u in nm if u < 0x7f and chr(u).isalnum()]; upm = f['head'].unitsPerEm
    def w(s): b_ = hb.Buffer(); b_.add_str(s); b_.guess_segment_properties(); hb.shape(ft, b_, {'calt': False, 'liga': False}); return sum(p.x_advance for p in b_.glyph_positions)
    sw = {u: w(chr(u)) for u in base}
    for a in base:
        for c in base:
            d = round((w(chr(a)+chr(c))-sw[a]-sw[c])*k)
            if abs(d) > 2: LK.append(f'pos {nm[a]} {nm[c]} {d};')
latin()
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
    o = ['languagesystem DFLT dflt; languagesystem arab dflt; languagesystem latn dflt;']; cls = lambda g: '['+' '.join(g)+']'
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
    o.append(f'@MARK = {cls(up+dn)};\nlookup KR {{ lookupflag IgnoreMarks; {chr(10).join(kr)} }} KR;\nlookup KL {{ {chr(10).join(kl)} }} KL;\nlookup KM {{ {chr(10).join(r for _, r in sorted(rules, key=lambda r: -r[0]))} }} KM;\nlookup KA {{ {chr(10).join(LK)} }} KA;\nfeature kern {{ lookup KR; lookup KL; lookup KM; lookup KA; }} kern;')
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
    hi, lo, mhi, mlo = extent(); asc, dsc = 1020, -480
    ps = f'Sawi-{STYLE}'; rib = STYLE in ('Regular', 'Bold'); fam = 'Sawi' if rib else f'Sawi {STYLE}'; sub = STYLE if rib else 'Regular'
    fb.setupCFF(ps, {'FullName': f'Sawi {STYLE}', 'FamilyName': 'Sawi', 'Weight': STYLE, 'version': '1.000'}, cs, {'BlueValues': [-12, 0, A, A+12], 'StdHW': round(B), 'StdVW': round(P.S)}); fb.setupHorizontalMetrics(mt); fb.setupHorizontalHeader(ascent=asc, descent=dsc, lineGap=0)
    fb.setupNameTable({'copyright': 'Arabic: Copyright 2027 The Sawi Project Authors. Latin: Copyright 2020 The Inter Project Authors (https://github.com/rsms/inter)', 'familyName': fam, 'styleName': sub, 'uniqueFontIdentifier': f'1.000;{ps}', 'fullName': f'Sawi {STYLE}', 'version': 'Version 1.000', 'psName': ps, 'typographicFamily': 'Sawi', 'typographicSubfamily': STYLE,
        'licenseDescription': 'This Font Software is licensed under the SIL Open Font License, Version 1.1.', 'licenseInfoURL': 'https://openfontlicense.org', 'sampleText': 'خط سويّ: واضح في السطر، قوي في العنوان'}, mac=False)
    fb.setupOS2(version=4, sTypoAscender=asc, sTypoDescender=dsc, sTypoLineGap=0, usWinAscent=max(asc, math.ceil(mhi)), usWinDescent=max(-dsc, math.ceil(-mlo)), usWeightClass=WGHT, usWidthClass=5, fsType=0, fsSelection=(1 << 5 if STYLE == 'Bold' else 1 << 6) | (1 << 7), achVendID='SAWI',
        ulUnicodeRange1=0b111 | (1 << 13) | (1 << 31), ulUnicodeRange3=1 << (67-64), ulCodePageRange1=1 | 1 << 6, sxHeight=round(.75*A), sCapHeight=A, usBreakChar=32, usDefaultChar=0, usMaxContext=5,
        ySubscriptXSize=650, ySubscriptYSize=600, ySubscriptYOffset=75, ySuperscriptXSize=650, ySuperscriptYSize=600, ySuperscriptYOffset=350, yStrikeoutSize=round(B*.6), yStrikeoutPosition=240)
    fb.setupPost(underlinePosition=-280, underlineThickness=round(B*.6)); o2 = fb.font['OS/2']; o2.panose.bFamilyType = 2; o2.panose.bWeight = {300: 3, 400: 5, 500: 6, 700: 8, 900: 10}[WGHT]; fb.font['head'].macStyle = 1 if STYLE == 'Bold' else 0
    fb.updateHead(fontRevision=1.0)
    addOpenTypeFeaturesFromString(fb.font, fea()); o2.recalcAvgCharWidth(fb.font); os.makedirs(ROOT+'/fonts', exist_ok=True); fb.save(f'{ROOT}/fonts/{ps}.otf'); fb.font.flavor = 'woff2'; fb.font.save(f'{ROOT}/fonts/{ps}.woff2')
    print(f'الحبر {lo:.0f}..{hi:.0f}، مع الحركات {mlo:.0f}..{mhi:.0f}، السطر {dsc}..{asc}')
if __name__ == '__main__': otf(); print(STYLE, len(order), 'شكلاً')
