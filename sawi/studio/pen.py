"""القلم: يمشي على محور الحرف بسماكة أفقية B ورأسية S، مع تخفيف موضعي، وأطراف مقطوعة بزاوية مطلقة."""
import math, cmath, numpy as np, pathops
from ink import C, S, L, T, K, segs, _path, _simplify, OP, tidy, contours, svg_d, Glyph as _G
class M:                                       # تخفيف أو تثقيل عند العقدة السابقة
    def __init__(s, k): s.k = k
def lerp(a, b, t): return a+(b-a)*t
class Params:
    """w: 0 خفيف … 1 أسود. المقاسات بوحدة ارتفاع الألف = 700"""
    def __init__(p, w):
        p.w = w; p.S = lerp(46, 138, w); p.B = lerp(50, 152, w); p.H = p.B/2; p.sx = lerp(.95, 1.045, w); p.A = 700; p.T1 = 400; p.T = 346; p.dot = lerp(41, 81, w)
    def t(p, y): return y-p.B/2               # محور خط أعلاه الخارجي y
    def b(p, y): return y+p.B/2               # محور خط أسفله الخارجي y
    def r(p, k=.16): return 1-k*p.w           # تخفيف داخل العيون في الأوزان الثقيلة
def _ev(s, t): 
    if len(s) == 2: return s[0]+(s[1]-s[0])*t, s[1]-s[0]
    a, b, c, d = s; u = 1-t; return u**3*a+3*u*u*t*b+3*u*t*t*c+t**3*d, 3*u*u*(b-a)+6*u*t*(c-b)+3*t*t*(d-c)
def _fit(pts, d0, d1, lo, hi, out, err=.7, depth=0):
    """ملاءمة بيزيه واحد بمماسين معلومين، مع التقسيم عند الحاجة"""
    q = pts[lo:hi+1]; l = np.abs(np.diff(q)); u = np.concatenate([[0], np.cumsum(l)]); ln = u[-1]
    if ln < .5: return
    u /= ln; a, d = q[0], q[-1]
    for _ in range(4):
        b1 = 3*(1-u)**2*u; b2 = 3*(1-u)*u*u; b0 = (1-u)**3+b1; b3 = u**3+b2; r = q-(a*b0+d*b3); A1 = d0*b1; A2 = -d1*b2
        m = np.array([[np.sum(np.abs(A1)**2), np.sum((A1.conj()*A2).real)], [np.sum((A1.conj()*A2).real), np.sum(np.abs(A2)**2)]]); v = np.array([np.sum((A1.conj()*r).real), np.sum((A2.conj()*r).real)])
        try: h = np.linalg.solve(m, v)
        except Exception: h = [ln/3, ln/3]
        if min(h) < ln*.05 or max(h) > ln*1.5: h = [ln/3, ln/3]
        p1, p2 = a+d0*h[0], d-d1*h[1]; f = (1-u)**3*a+b1*p1+b2*p2+u**3*d; df = 3*(1-u)**2*(p1-a)+6*(1-u)*u*(p2-p1)+3*u*u*(d-p2); e = np.abs(f-q)
        u = np.clip(u-((f-q)*df.conj()).real/np.maximum(np.abs(df)**2, 1e-6), 0, 1)
    if e.max() > err and depth < 4 and hi-lo > 7:
        k = (lo+hi)//2; t = pts[k+1]-pts[k-1]; t /= abs(t); _fit(pts, d0, t, lo, k, out, err, depth+1); _fit(pts, t, d1, k, hi, out, err, depth+1)
    else: out.append([a, p1, p2, d])
class Glyph(_G):
    def pen(g, *nodes, a=None, b=None, k=1, closed=False, cut=False):
        """a, b: زاوية قطع البداية والنهاية (0 أفقي، 90 رأسي). None = عمودي على المسار. k: معامل السماكة"""
        P = g.P; it = []; mu = []
        for n in nodes:
            if isinstance(n, M): mu[-1] = n.k; continue
            if isinstance(n, K): n.z = complex(n.z.real*P.sx, n.z.imag); mu.append(1/k if abs(n.z.imag-P.H) < .01 else 1)
            it.append(n)
        sg = segs(it, closed); mu = mu+[mu[0]] if closed else mu; N = 48; Lp, Rp, E = [], [], []
        for i, s in enumerate(sg):
            m0, m1 = mu[i], mu[i+1]; l, r, el = [], [], []
            for j in range(N+1):
                t = j/N; z, d = _ev(s, t if 0 < t < 1 else (1e-4 if t == 0 else 1-1e-4)); z = _ev(s, t)[0]; d /= abs(d); q = (1-math.cos(math.pi*t))/2; th = k*lerp(m0, m1, q)*math.hypot(P.S*d.imag, P.B*d.real)/2; l.append(z+1j*d*th); r.append(z-1j*d*th)
            for pts, O in ((np.array(l), Lp), (np.array(r), Rp)):
                o = []; d0 = _ev(s, 1e-4)[1]; d1 = _ev(s, 1-1e-4)[1]
                if len(s) == 2 and m0 == m1: o = [[pts[0], pts[-1]]]
                else:
                    f0 = pts[1]-pts[0]; f1 = pts[-1]-pts[-2]; f0 = 2*f0/abs(f0)-(pts[2]-pts[1])/abs(pts[2]-pts[1]); f1 = 2*f1/abs(f1)-(pts[-2]-pts[-3])/abs(pts[-2]-pts[-3])
                    _fit(pts, d0/abs(d0), d1/abs(d1), 0, N, o)
                O += o
        rev = lambda O: [x[::-1] for x in O[::-1]]
        if closed:
            A_, B_ = _simplify(_path(Lp)), _simplify(_path(Rp)); big, sm = (A_, B_) if abs(A_.area) > abs(B_.area) else (B_, A_); return g._add(pathops.op(big, sm, OP.DIFFERENCE, fix_winding=True), cut)
        cuts = []
        for end, ang in ((0, a), (1, b)):
            if ang is None: continue
            s = sg[0] if end == 0 else sg[-1]; z = s[0] if end == 0 else s[-1]; d = _ev(s, 1e-4)[1] if end == 0 else _ev(s, 1-1e-4)[1]; d = d/abs(d)*(-1 if end == 0 else 1); th = k*mu[0 if end == 0 else len(sg)]*math.hypot(P.S*d.imag, P.B*d.real)/2
            u = cmath.exp(1j*math.radians(ang)); dl = abs(cmath.phase((u/(1j*d))**2))/2; e = th*math.tan(min(dl, 1.2)); ext = d*(e+3); u = u if (u.conjugate()*d).imag > 0 else -u; w = th/math.cos(min(dl, 1.2))+5; D = d*(2*e+12)
            for O in (Lp, Rp): (O.insert(0, [O[0][0]+ext, O[0][0]]) if end == 0 else O.append([O[-1][-1], O[-1][-1]+ext]))
            cuts.append([z-u*w, z+u*w, z+u*w+D, z-u*w+D])
        c = _path(Lp+[[Lp[-1][-1], Rp[-1][-1]]]+rev(Rp)+[[Rp[0][0], Lp[0][0]]]); c = _simplify(c)
        for q in cuts: c = pathops.op(c, _path([[q[i], q[(i+1) % 4]] for i in range(4)]), OP.DIFFERENCE, fix_winding=True)
        return g._add(c, cut)
    def joint(g, xs, x1, h=30, w=96):
        """وصلة من اليمين إلى ساق محورها xs، يرتفع أسفلها قبل الساق فيظهر إيقاع الأسنان"""
        P = g.P; e = xs*P.sx+P.S/2; x1 *= P.sx; w = min(w, x1-e); h = min(h, w*.3); p = [complex(*q) for q in ((x1, 0), (x1, P.B), (e-P.S*.6, P.B), (e-P.S*.6, h+24), (e-14, h))]
        p = p[:4]; return g._add(_path([[a, b] for a, b in zip(p, p[1:])]+[[p[-1], complex(e-P.S*.12, h*.95), complex(e+w*.42, 0), complex(e+w, 0)]]), False)
    def line(g, x0, x1): return g.bar(x0*g.P.sx, x1*g.P.sx, 0, g.P.B)
def _sm(p): return _simplify(p)
