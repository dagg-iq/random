"""محرك الحبر: منحنيات هوبي، أشكال بحدّين مستقلين، وريشة عريضة تدور ويتغير عرضها.
الإحداثيات: y=0 هو السطر، x يزيد يميناً، وصلة اليسار عند x=0 ووصلة اليمين عند x=adv."""
import math, cmath, numpy as np, pathops
TAUT = 1.06                                   # شدّ المنحنيات: 1 دائرة، أكبر = أمتن
class K:
    """عقدة. C زاوية، S ناعمة. d اتجاه الخروج بالدرجات، i اتجاه الدخول إن اختلف"""
    def __init__(s, x, y, d=None, i=None, smooth=False): s.z = complex(x, y); s.o = d; s.i = d if i is None else i; s.sm = smooth or (d is not None and i is None)
def C(x, y, i=None, o=None): k = K(x, y, o, i); k.i = i; k.o = o; k.sm = False; return k
def S(x, y, d=None): return K(x, y, d, None, True)
L = 'L'                                       # خط مستقيم بين عقدتين
class T:                                      # شدّ موضعي للمنحنى التالي: T(1.2) أو T(1.3, .8)
    def __init__(s, a, b=None): s.a = a; s.b = a if b is None else b
def _vel(t, f):
    st, ct, sf, cf = math.sin(t), math.cos(t), math.sin(f), math.cos(f)
    return (2 + math.sqrt(2)*(st - sf/16)*(sf - st/16)*(ct - cf)) / (3*(1 + .5*(math.sqrt(5)-1)*ct + .5*(3-math.sqrt(5))*cf))
_u = lambda d: cmath.exp(1j*math.radians(d))
def _solve(z, d0, d1):
    """اتجاهات هوبي للعقد الناعمة الحرة بين طرفين. d0/d1: اتجاه معلوم (rad) أو None=curl"""
    n = len(z)-1; dl = [z[i+1]-z[i] for i in range(n)]; D = [abs(x) for x in dl]
    psi = [0]+[cmath.phase(dl[i]/dl[i-1]) for i in range(1, n)]+[0]
    A = np.zeros((n+1, n+1)); b = np.zeros(n+1)
    if d0 is None: A[0, 0] = 1; A[0, 1] = 1; b[0] = -psi[1]
    else: A[0, 0] = 1; b[0] = cmath.phase(cmath.exp(1j*d0)/dl[0])
    for i in range(1, n):
        a, c = 1/D[i-1], 1/D[i]; A[i, i-1] = a; A[i, i] = 2*a+2*c; A[i, i+1] = c; b[i] = -2*psi[i]*a - (psi[i+1]*c)
    if d1 is None: A[n, n-1] = 1; A[n, n] = 1
    else: A[n, n] = 1; b[n] = cmath.phase(cmath.exp(1j*d1)/dl[-1])
    th = np.linalg.solve(A, b); return [cmath.phase(dl[i]) + th[i] for i in range(n)] + [cmath.phase(dl[-1]) + th[n]]
def segs(items, closed):
    """قائمة عقد -> قطع بيزيه [p0,p1,p2,p3]"""
    ks = []; mode = []
    for it in items:
        if isinstance(it, K): ks.append(it); mode.append([None, 1, 1])
        elif it == 'L': mode[-1][0] = 'L'
        elif isinstance(it, T): mode[-1][1:] = [it.a, it.b]; mode[-1][0] = 'C'
    n = len(ks); m = n if closed else n-1; nx = lambda i: ks[(i+1) % n]; out = [None]*m; oo = [k.o for k in ks]; ii = [k.i for k in ks]
    for i in range(m):
        a, b = ks[i], nx(i)
        if mode[i][0] is None: mode[i][0] = 'L' if not a.sm and not b.sm and a.o is None and b.i is None else 'C'
    for i in range(m):
        if mode[i][0] == 'L':
            j = (i+1) % n; a = math.degrees(cmath.phase(ks[j].z-ks[i].z)); out[i] = [ks[i].z, ks[j].z]
            if ks[i].sm and ii[i] is None: ii[i] = oo[i] = a
            if ks[j].sm and oo[j] is None: ii[j] = oo[j] = a
    free = lambda i: ks[i].sm and oo[i] is None
    start = next((i for i in range(n) if not free(i)), None) if closed else 0
    if start is None: raise ValueError('ضع اتجاهاً واحداً على الأقل أو زاوية')
    i = 0
    while i < m:
        a = (start+i) % n
        if mode[a][0] == 'L': i += 1; continue
        run = [a]; j = i
        while True:
            j += 1; q = (start+j) % n; run.append(q)
            if not free(q) or j >= m: break
        z = [ks[q].z for q in run]; d0 = oo[run[0]]; d1 = ii[run[-1]]; r = math.radians
        dirs = _solve(z, None if d0 is None else r(d0), None if d1 is None else r(d1)) if len(z) > 2 or d0 is None or d1 is None else [r(d0), r(d1)]
        for q in range(len(run)-1):
            p, e = z[q], z[q+1]; c = e-p; t = cmath.phase(cmath.exp(1j*dirs[q])/c); f = cmath.phase(c/cmath.exp(1j*dirs[q+1]))
            ta, tb = mode[run[q]][1:]; lim = lambda v: min(v, 1.6)
            out[run[q]] = [p, p+cmath.exp(1j*dirs[q])*abs(c)*lim(_vel(t, f))*ta*TAUT, e-cmath.exp(1j*dirs[q+1])*abs(c)*lim(_vel(f, t))*tb*TAUT, e]
        i = j
    return out
def _path(sg):
    p = pathops.Path(); p.moveTo(sg[0][0].real, sg[0][0].imag)
    for s in sg:
        q = [(z.real, z.imag) for z in s[1:]]; p.lineTo(*q[0]) if len(q) == 1 else p.cubicTo(*q[0], *q[1], *q[2])
    p.close(); return p
OP = pathops.PathOp
def _union(ps):
    r = pathops.Path()
    for p in ps: r = pathops.op(r, p, OP.UNION, fix_winding=True)
    return r
class Glyph:
    def __init__(g, P, adv): g.P = P; g.adv = adv; g.ink = pathops.Path(); g.a = {}; g.dots = []
    def _add(g, p, cut): g.ink = pathops.op(g.ink, p, OP.DIFFERENCE if cut else OP.UNION, fix_winding=True); return g
    def shape(g, *k, cut=False): return g._add(_simplify(_path(segs(k, True))), cut)          # شكل مغلق يُضاف
    def cut(g, *k): return g.shape(*k, cut=True)                                              # شكل مغلق يُقطع من كل ما سبق
    def bar(g, x0, x1, y0=0, y1=None): y1 = g.P.B if y1 is None else y1; return g.shape(C(x0, y0), C(x1, y0), C(x1, y1), C(x0, y1))
    def nib(g, *k, cut=False, cap=(0, 0)):
        """ريشة عريضة: كل عنصر (عقدة S/C, زاوية الريشة, عرضها). cap: تقعير القطع في البداية والنهاية"""
        ks = [x for x in k]; cen = segs([y for x in ks for y in (x[0], *x[3:])], False); n = [x[2]/2*_u(x[1]) for x in ks]; A = []; Bk = []
        for i, s in enumerate(cen):
            if len(s) == 2: s = [s[0], s[0]+(s[1]-s[0])/3, s[0]+(s[1]-s[0])*2/3, s[1]]
            w0, w1 = ks[i][2], ks[i+1][2]; a0, a1 = ks[i][1], ks[i+1][1]                      # تدوير الريشة بسلاسة
            f = lambda t: (w0+(w1-w0)*t)/2*_u(a0+(a1-a0)*t); m1, m2 = f(1/3), f(2/3); N = [n[i], (-5*n[i]+18*m1-9*m2+2*n[i+1])/6, (2*n[i]-9*m1+18*m2-5*n[i+1])/6, n[i+1]]
            A.append([p+q for p, q in zip(s, N)]); Bk.append([p-q for p, q in zip(s, N)][::-1])
        def capseg(p, q, d):
            if not d: return [p, q]
            o = (q-p)*-1j/abs(q-p)*d*4/3; return [p, p+(q-p)*.3+o, p+(q-p)*.7+o, q]
        end = capseg(A[-1][-1], Bk[-1][0], -cap[1]); sta = capseg(Bk[0][-1], A[0][0], -cap[0])
        return g._add(_simplify(_path(A+[end]+Bk[::-1]+[sta])), cut)
    def use(g, other, dx=0, dy=0): return g._add(other.ink.transform(1, 0, 0, 1, dx, dy), False)
    def anchor(g, **k): g.a.update(k); return g
    def out(g): return tidy(g.ink)
def _simplify(p): q = pathops.Path(p); q.simplify(fix_winding=True, keep_starting_points=False); return q
def contours(p):
    V = pathops.PathVerb; o = []; cur = None
    for v, pts in p:
        if v == V.MOVE: o.append([]); cur = complex(*pts[0])
        elif v == V.CLOSE:
            z = o[-1][0][0]
            if abs(z-cur) > .05: o[-1].append([cur, z])
            cur = z
        else:
            s = [cur]+[complex(*q) for q in pts]
            if len(s) == 3: s = [s[0], s[0]+2/3*(s[1]-s[0]), s[2]+2/3*(s[1]-s[2]), s[2]]
            if abs(s[-1]-s[0]) > .05 or len(s) == 4: o[-1].append(s)
            cur = s[-1]
    return [c for c in o if c]
def _spl(s, t):
    a, b, c, d = s; e = a+(b-a)*t; f = b+(c-b)*t; g = c+(d-c)*t; h = e+(f-e)*t; i = f+(g-f)*t; j = h+(i-h)*t; return [a, e, h, j], [j, i, g, d]
def _at(s, t): return s[0]+(s[1]-s[0])*t if len(s) == 2 else (1-t)**3*s[0]+3*(1-t)**2*t*s[1]+3*(1-t)*t*t*s[2]+t**3*s[3]
def tidy(p):
    """تنظيف: إزالة الشظايا والعقد الزائدة، وعقد عند أقصى النقاط"""
    r = []
    for c in contours(p):
        q = [_at(s, t) for s in c for t in (0, .25, .5, .75)]; ar = sum((a.conjugate()*b).imag for a, b in zip(q, q[1:]+q[:1]))/2
        if abs(ar) < 60: continue
        o = []
        for s in c:
            if len(s) == 2: o.append(s); continue
            ts = []
            for f in (lambda z: z.real, lambda z: z.imag):
                a, b, cc, d = map(f, s); A = -a+3*b-3*cc+d; Bq = 2*(a-2*b+cc); Cq = b-a; rt = np.roots([3*A, 3*Bq, 3*Cq]) if abs(A) > 1e-9 else (np.array([-Cq/Bq]) if abs(Bq) > 1e-9 else [])
                ts += [float(t.real) for t in rt if abs(t.imag) < 1e-9 and .13 < t.real < .87]
            prev = 0
            for t in sorted(ts):
                if t-prev < .05: continue
                x, s = _spl(s, (t-prev)/(1-prev)); o.append(x); prev = t
            o.append(s)
        m = []                                   # دمج الخطوط المتتالية على استقامة واحدة
        for s in o:
            if abs(s[-1]-s[0]) < .6: 
                if m: m[-1][-1] = s[-1]
                continue
            if m and len(s) == 2 == len(m[-1]) and abs(cmath.phase((s[1]-s[0])/(m[-1][1]-m[-1][0]))) < .004: m[-1] = [m[-1][0], s[1]]
            else: m.append(list(s))
        if len(m) > 1: m[0][0] = m[-1][-1]; r.append(m)
    return r
def svg_d(cs, dx=0, dy=0, flip=True):
    f = lambda z: f'{round(z.real+dx, 1):g} {round(-(z.imag+dy) if flip else z.imag+dy, 1):g}'
    return ''.join('M'+f(c[0][0])+''.join(('L' if len(s) == 2 else 'C')+' '.join(map(f, s[1:])) for s in c)+'Z' for c in cs)
