"""قسطاس — القلم.
الحرف يُوصف بمحور (خط الوسط) من مستقيمات وأرباع منحنيات، ثم يُزاح بقلم بيضاوي
سماكته H للأفقي و V للعمودي. الإزاحة تُلاءم بمنحنى مكعب واحد لكل ربع، فتقع العقد عند الأقصى فقط."""
import math, numpy as np, pathops
K = .615                     # شد المنحنى: .5523 دائرة، .615 مربع فائق هادئ
unit = lambda d: np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])

def bez(p, t):
    t = np.asarray(t)[:, None]; m = 1 - t
    return m**3*p[0] + 3*m*m*t*p[1] + 3*m*t*t*p[2] + t**3*p[3]
def dbez(p, t):
    t = np.asarray(t)[:, None]; m = 1 - t
    return 3*(m*m*(p[1]-p[0]) + 2*m*t*(p[2]-p[1]) + t*t*(p[3]-p[2]))

class Path:
    """محور: l = مستقيم، c = منحنى ينتهي باتجاه محدد"""
    def __init__(s, x, y, d, w=1): s.p = np.array([x, y], float); s.d = d; s.seg = []; s.w = w; s.start = s.p
    def l(s, x, y, w=None):
        q = np.array([x, y], float); w = s.w if w is None else w
        if np.hypot(*(q - s.p)) > .01: s.seg.append((np.array([s.p, s.p + (q-s.p)/3, s.p + (q-s.p)*2/3, q]), 'l', s.w, w))
        s.d = math.degrees(math.atan2(*(q - s.p)[::-1])); s.p = q; s.w = w; return s
    def f(s, n, w=None): q = s.p + unit(s.d) * n; return s.l(*q, w)       # إلى الأمام n
    def toy(s, y, w=None): n = (y - s.p[1]) / math.sin(math.radians(s.d)); return s.f(n, w)
    def tox(s, x, w=None): n = (x - s.p[0]) / math.cos(math.radians(s.d)); return s.f(n, w)
    def turn(s, d): s.d = d; return s
    def c(s, x, y, d, k=None, w=None, S=0):  # S: منحنى معكوف بمقبضين نسبتهما S من المسافة
        q = np.array([x, y], float); a, b = unit(s.d), unit(d); k = k or K; w = s.w if w is None else w
        den = a[0]*b[1] - a[1]*b[0]; v = q - s.p; L = np.hypot(*v)
        i = j = L * (S or .42)
        if abs(den) > .05 and not S:
            m = (v[0]*b[1] - v[1]*b[0]) / den; n = (a[0]*v[1] - a[1]*v[0]) / den      # بُعدا نقطة تقاطع المماسين
            if m > 0 and n > 0: i, j = (m*k[0], n*k[1]) if isinstance(k, tuple) else (m*k, n*k)   # k زوج: شد البداية وشد النهاية
        s.seg.append((np.array([s.p, s.p + a*i, q - b*j, q]), 'c', s.w, w)); s.p = q; s.d = d; s.w = w; return s

def split(p, n):
    out = []
    for i in range(n - 1):
        t = 1 / (n - i); a = p
        ab, bc, cd = [a[j] + (a[j+1]-a[j])*t for j in range(3)]; abc, bcd = ab + (bc-ab)*t, bc + (cd-bc)*t; m = abc + (bcd-abc)*t
        out.append(np.array([a[0], ab, abc, m])); p = np.array([m, bcd, cd, a[3]])
    return out + [p]

def offset(p, r0, r1, kind):
    """إزاحة مقطع بنصف قطر يتدرج r0→r1 (موجب = يسار الاتجاه)، مع ملاءمة مقبضين فقط"""
    t = np.linspace(0, 1, 41); q = bez(p, t); v = dbez(p, t); v /= np.hypot(*v.T)[:, None]
    nrm = np.stack([-v[:, 1], v[:, 0]], 1); r = r0 + (r1 - r0) * t; o = q + nrm * r[:, None]
    if kind == 'l': return np.array([o[0], o[0] + (o[-1]-o[0])/3, o[0] + (o[-1]-o[0])*2/3, o[-1]])
    T0, T1 = v[0], v[-1]; u = np.r_[0, np.cumsum(np.hypot(*np.diff(o, axis=0).T))]; u = u / u[-1]
    for _ in range(8):
        m = 1 - u; A = np.stack([(3*m*m*u)[:, None]*T0, -(3*m*u*u)[:, None]*T1], 2).reshape(-1, 2)
        b = (o - (m**3 + 3*m*m*u)[:, None]*o[0] - (3*m*u*u + u**3)[:, None]*o[-1]).reshape(-1)
        (al, be), *_ = np.linalg.lstsq(A, b, rcond=None)
        c = np.array([o[0], o[0] + T0*al, o[-1] - T1*be, o[-1]])
        d, e = bez(c, u) - o, dbez(c, u); u = np.clip(u - (d*e).sum(1) / np.maximum((e*e).sum(1), 1e-9), 0, 1)
    err = np.abs(np.hypot(*(bez(c, u) - o).T)).max()
    return c, err

def cross(p, a, q, b):
    den = a[0]*b[1] - a[1]*b[0]
    if abs(den) < 1e-6: return None
    v = q - p; return p + a * ((v[0]*b[1] - v[1]*b[0]) / den)

class Glyph:
    def __init__(s, P): s.P = P; s.parts = []; s.skel = []; s.pen = []; s.cuts = []; s.err = 0; s.adv = 0; s.anchor = {}
    def poly(s, pts):
        p = pathops.Path(); p.moveTo(*map(float, pts[0])); [p.lineTo(*map(float, q)) for q in pts[1:]]; p.close(); return p
    def stroke(s, path, a=None, b=None, H=None, V=None, closed=False):
        """a,b: قطع البداية والنهاية: 'h' أفقي، 'v' عمودي، رقم = زاوية، None = متعامد على المحور"""
        H = H or s.P.H; V = V or s.P.V; sx = H / V; S = np.array([sx, 1]); r = H / 2; U = lambda p: (float(p[0] / sx), float(p[1]))
        s.skel.append([x[0] for x in path.seg]); s.pen.append(V); runs = [[]]; un = lambda v: v / np.hypot(*v)
        for p, kind, w0, w1 in path.seg:
            q = p * S
            if runs[-1] and un(q[1]-q[0]) @ un(runs[-1][-1][0][3]-runs[-1][-1][0][2]) < .9995: runs.append([])
            runs[-1].append((q, kind, w0, w1))
        smooth = closed and un(runs[0][0][0][1]-runs[0][0][0][0]) @ un(runs[-1][-1][0][3]-runs[-1][-1][0][2]) > .9995
        if smooth and len(runs) > 1: runs = [runs[-1] + runs[0]] + runs[1:-1]; 
        loop = smooth and len(runs) == 1
        def edges(run, sg):
            out = []
            for q, kind, w0, w1 in run:
                if kind == 'l': out.append((offset(q, sg*r*w0, sg*r*w1, 'l'), 'l')); continue
                for n in (1, 2, 3, 4):
                    o = [offset(x, sg*r*(w0+(w1-w0)*i/n), sg*r*(w0+(w1-w0)*(i+1)/n), 'c') for i, x in enumerate(split(q, n))]
                    if max(e for _, e in o) < 1.1: break
                s.err = max(s.err, max(e for _, e in o)); out += [(x, 'c') for x, _ in o]
            return out
        def draw(c, es):
            for o, k in es: c.lineTo(*U(o[3])) if k == 'l' else c.cubicTo(*U(o[1]), *U(o[2]), *U(o[3]))
        rev = lambda es: [(o[::-1], k) for o, k in es[::-1]]
        if loop:
            c = []
            for sg in (1, -1):
                e = edges(runs[0], sg); k = pathops.Path(); k.moveTo(*U(e[0][0][0])); draw(k, e); k.close(); c.append(k)
            c.sort(key=lambda x: -abs(x.area)); s.parts.append(pathops.op(c[0], c[1], pathops.PathOp.DIFFERENCE, fix_winding=True)); return s
        n = len(runs)
        for i, run in enumerate(runs):
            L, R = edges(run, 1), edges(run, -1); t0 = un(run[0][0][1]-run[0][0][0]); t1 = un(run[-1][0][3]-run[-1][0][2]); c = pathops.Path()
            def term(cut, q, t, e0, e1):                # طرف مقطوع: نمد الحافتين خلف خط القطع ثم نزيل الزائد
                if not cut: return e0, e1, None
                d = un(unit({'h': 0, 'v': 90}.get(cut, cut)) * S); x = [(cross(e, t, q, d) - e) @ t for e in (e0, e1)]; m = max(0, -min(x))
                if m < .01: return e0 + t*x[0], e1 + t*x[1], None
                y = [e + t*(z + m) for e, z in zip((e0, e1), x)]; n = np.array([-d[1], d[0]]); n = n if n @ t > 0 else -n; w = r*2.4
                return y[0], y[1], s.poly([U(z) for z in (q - d*w, q + d*w, q + d*w + n*(m+40), q - d*w + n*(m+40))])
            first, last = i == 0 and not closed, i == n-1 and not closed
            l0, r0, k0 = term(a, run[0][0][0], -t0, L[0][0][0], R[0][0][0]) if first else (L[0][0][0], R[0][0][0], None)
            l1, r1, k1 = term(b, run[-1][0][3], t1, L[-1][0][3], R[-1][0][3]) if last else (L[-1][0][3], R[-1][0][3], None)
            c.moveTo(*U(l0)); c.lineTo(*U(L[0][0][0])); draw(c, L); c.lineTo(*U(l1)); c.lineTo(*U(r1)); c.lineTo(*U(R[-1][0][3])); draw(c, rev(R)); c.lineTo(*U(r0)); c.close()
            for k in (k0, k1):
                if k: c = pathops.op(c, k, pathops.PathOp.DIFFERENCE, fix_winding=True)
            s.parts.append(c)
            if i < n-1 or closed:                       # سد الزاوية
                nx = runs[(i+1) % n]; q = run[-1][0][3]; u = un(nx[0][0][1]-nx[0][0][0]); sg = -1 if t1[0]*u[1]-t1[1]*u[0] > 0 else 1
                na, nb = sg*r*np.array([-t1[1], t1[0]]), sg*r*np.array([-u[1], u[0]]); x = cross(q+na, t1, q+nb, u); x = (q+na+q+nb)/2 if x is None else x
                pts = [q - t1*3 + u*3, q + na - t1*2, x, q + nb + u*2]; s.parts.append(s.poly([U(z) for z in pts]))
        return s
    def bar(s, x0, x1, y=0, H=None): H = H or s.P.H; s.parts.append(s.poly([(x0, y), (x1, y), (x1, y+H), (x0, y+H)])); s.pen.append(s.P.V); s.skel.append([np.array([(x0, y+H/2), (x0, y+H/2), (x1, y+H/2), (x1, y+H/2)], float)]); return s
    def add(s, p): s.parts.append(p); return s
    def cut(s, pts): s.cuts.append(s.poly(pts)); return s
    def out(s):
        r = pathops.Path()
        for p in s.parts: r = pathops.op(r, p, pathops.PathOp.UNION, fix_winding=True)
        for p in s.cuts: r = pathops.op(r, p, pathops.PathOp.DIFFERENCE, fix_winding=True)
        return tidy(r)

def contours(path):
    V = pathops.PathVerb; out = []
    for v, pts in path:
        if v == V.MOVE: cur = [np.array(pts[0])]; segs = []; out.append(segs)
        elif v == V.LINE: segs.append([cur[-1], np.array(pts[0])]); cur.append(np.array(pts[0]))
        elif v in (V.CUBIC,): segs.append([cur[-1]] + [np.array(q) for q in pts]); cur.append(np.array(pts[-1]))
        elif v == V.QUAD: a, (q, e) = cur[-1], [np.array(z) for z in pts]; segs.append([a, a+(q-a)*2/3, e+(q-e)*2/3, e]); cur.append(e)
        elif v == V.CLOSE and np.hypot(*(cur[-1]-cur[0])) > .05: segs.append([cur[-1], cur[0]])
    return out

def tidy(path):
    """يحذف القطع الأقصر من وحدة، ويدمج المستقيمات المتتابعة على استقامة واحدة"""
    r = pathops.Path()
    for segs in contours(path):
        segs = [x for x in segs if np.hypot(*(x[-1]-x[0])) > .9 or len(x) == 4 and np.hypot(*(x[1]-x[0])) > 3]
        if len(segs) < 2: continue
        for i in range(len(segs)): segs[i][0] = segs[i-1][-1]
        ch = True
        while ch and len(segs) > 2:
            ch = False
            for i in range(len(segs)):
                A, B = segs[i-1], segs[i]
                if len(A) == len(B) == 2:
                    u, v = A[1]-A[0], B[1]-B[0]
                    if abs(u[0]*v[1]-u[1]*v[0]) < .004*np.hypot(*u)*np.hypot(*v) and u @ v > 0: A[1] = B[1]; segs.pop(i); ch = True; break
        area = sum(x[0][0]*x[-1][1]-x[-1][0]*x[0][1] for x in segs)/2
        if abs(area) < 60 and len(segs) < 5: continue
        r.moveTo(*map(float, segs[0][0]))
        for x in segs: r.lineTo(*map(float, x[1])) if len(x) == 2 else r.cubicTo(*[float(c) for q in x[1:] for c in q])
        r.close()
    return r

def svg_d(p, dx=0, dy=0):
    V = pathops.PathVerb; K_ = {V.MOVE: 'M', V.LINE: 'L', V.CUBIC: 'C', V.QUAD: 'Q', V.CLOSE: 'Z'}; n = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.').replace('-0', '0') if abs(v) < .05 else f'{v:.1f}'.rstrip('0').rstrip('.')
    return ''.join(K_[v] + ' '.join(n(c) for x, y in pts for c in (x + dx, -(y + dy))) for v, pts in p)
