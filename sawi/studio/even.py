"""توحيد السماكة: يقيس عرض الخط عند كل عقدة في الأصلين ويحرّك حدّيها حتى يساوي المطلوب، دون تغيير الاتجاهات.
python even.py  ← يكتب even.json الذي يقرؤه masters.two. يُشغّل بعد أي تعديل في الرسم."""
import json, sys, cmath, math, numpy as np, multiprocessing as mp
import masters, letters, font; from masters import *; from pen import Params, Glyph; from ink import contours, K, segs
from PIL import Image, ImageDraw
SKIP = {'hamza','hamza_iso','madda','wasla','fatha','kasra','fathatan','kasratan','damma','dammatan','sukun','shadda','dagger','dot1','dot2','dot3','dot3b','period','colon','comma','semicolon'}
Q = 2; X0, Y0, NX, NY = -160, -460, 1900, 1480
def ratio(w): return 1.0-.03*w                   # القائم إلى الأفقي
def raster(g):
    im = Image.new('1', (NX*Q, NY*Q)); d = ImageDraw.Draw(im)
    for c in sorted(contours(g.ink), key=lambda c: -abs(area(c))):
        p = [z for s in c for z in samp(s)]; d.polygon([((z.real-X0)*Q, (z.imag-Y0)*Q) for z in p], fill=1 if area(c)*area(big(g)) > 0 else 0)
    return np.array(im)
def samp(s, n=14):
    if len(s) == 2: return [s[0]]
    t = np.arange(n)/n; return list((1-t)**3*s[0]+3*(1-t)**2*t*s[1]+3*(1-t)*t*t*s[2]+t**3*s[3])
def area(c): p = [z for s in c for z in samp(s)]; return sum((a.conjugate()*b).imag for a, b in zip(p, p[1:]+p[:1]))/2
def big(g): return max(contours(g.ink), key=lambda c: abs(area(c)))
def at(A, z): x, y = int((z.real-X0)*Q), int((z.imag-Y0)*Q); return 0 <= x < NX*Q and 0 <= y < NY*Q and bool(A[y, x])
def thick(A, z, n, T):
    """أقصر عبور للحبر من الحافة z بمحاذاة n"""
    b = 1e9
    for a in range(-36, 37, 9):
        u = n*cmath.exp(1j*math.radians(a)); t = 2.5
        while t < 2.2*T and at(A, z+u*t): t += .5
        b = min(b, t)
    return b
def holes(A):
    """فراغات العيون المغلقة: ما لا يصل إليه الخارج"""
    import scipy.ndimage as nd; l, n = nd.label(~A[::2, ::2]); return l != l[0, 0], l
def run(nm, P):
    f, adv, anc = letters.F[nm]; x = Glyph(P, adv*P.sx); x.adv0 = adv; x.nm = nm; x.log = []; f(x, P); return x
def fit(nm):
    out = {}
    for m, w in ((0, 0.), (1, 1.)):
        P = Params(w); B = P.B; S_ = B*ratio(w); T = lambda d: math.hypot(S_*d.imag, B*d.real)/abs(d); E = {}; B0 = {}; LK = {}
        for it in range(14):
            masters.EVEN = {k: ((v, {}) if m == 0 else ({}, v)) for k, v in E.items()}; x = run(nm, P); A = raster(x); H, lab = holes(A); H = H & (lab > 0)
            if not it:                                         # عقد تلتقي في أكثر من شكل تتحرك معاً
                for i, q, cut in x.log:
                    for j, k in enumerate(k for k in q if isinstance(k, K)): B0[i, j] = k.z
                LK = {p: [r for r in B0 if r[0] != p[0] and abs(B0[r]-B0[p]) < 4] for p in B0}
            for i, q, cut in x.log:
                ks = [k for k in q if isinstance(k, K)]; sg = segs(q, True); n = len(ks); D = E.setdefault(f'{nm}/{i}', {})
                def add(j, v, lim):
                    for a, b in [(i, j), *LK[i, j]]:
                        D = E.setdefault(f'{nm}/{a}', {}); o = D.get(str(b), [0, 0]); z = complex(o[0]*P.sx, o[1])+v; z = z/abs(z)*min(abs(z), lim) if z else z; D[str(b)] = [z.real/P.sx, z.imag]
                din = [None]*n; dout = [None]*n
                for j in range(n): s = sg[j]; dout[j] = s[1]-s[0]; din[(j+1) % n] = s[-1]-s[-2]
                for j in range(n):                                              # شدّ المنحنى بين العقدتين
                    s = sg[j]
                    if len(s) == 2 or it < 3 or abs(s[-1]-s[0]) < 1.1*B: continue
                    M_ = []; R_ = []
                    for t in (1/3, 2/3):
                        u = 1-t; z = u**3*s[0]+3*u*u*t*s[1]+3*u*t*t*s[2]+t**3*s[3]; d = 3*u*u*(s[1]-s[0])+6*u*t*(s[2]-s[1])+3*t*t*(s[3]-s[2]); d /= abs(d); a, b = at(A, z+1j*d*3), at(A, z-1j*d*3)
                        if a == b: break
                        v = 1j*d if a else -1j*d; k = thick(A, z, v, T(d))
                        if k > 1.5*T(d): break
                        ex = z+v*(k+4); hx, hy = int((ex.real-X0)*Q)//2, int((ex.imag-Y0)*Q)//2; eye = cut or (0 <= hy < H.shape[0] and 0 <= hx < H.shape[1] and H[hy, hx])
                        M_.append([(3*u*u*t*(s[1]-s[0])*(-v).conjugate()).real, (3*u*t*t*(s[2]-s[3])*(-v).conjugate()).real]); R_.append((T(d)*(1-.1*w if eye else 1)-k)*.45)
                    if len(R_) < 2: continue
                    tr = ((s[3]-s[2])*(s[1]-s[0]).conjugate()).imag              # الظل الخارجي لا يُمس: التصحيح للحد الداخلي من الانحناء وحده
                    if tr*(1 if (v*(1j*d).conjugate()).real > 0 else -1) > 0: continue
                    M_ = np.array(M_); g = np.linalg.solve(M_.T@M_+np.eye(2)*(.12*B)**2, M_.T@np.array(R_)); o = D.get(f't{j}', [0, 0]); D[f't{j}'] = [float(np.clip(o[r]+g[r], -.16, .16)) for r in (0, 1)]
                for j in range(n):
                    z = ks[j].z
                    if ks[j].sm:
                        d = dout[j] if abs(dout[j]) > .1 else din[j]; d /= abs(d); band = abs(d.imag) < .1 and (-16 < z.imag < 3 or abs(z.imag-B) < 2.5)
                        if band: continue
                        pv, nx = ks[j-1], ks[(j+1) % n]
                        if min(abs(z-pv.z), abs(z-nx.z)) < .8*B and not any(not k.sm and abs(k.z.imag-z.imag) < 4 for k in (pv, nx)): continue      # كوع مضموم يبقى كما رُسم
                        u = 1j*d; a, b = at(A, z+u*3), at(A, z-u*3)
                        if a == b: continue
                        v = u if a else -u; t = thick(A, z, v, T(d)); ex = z+v*(t+4); hx, hy = int((ex.real-X0)*Q)//2, int((ex.imag-Y0)*Q)//2; eye = cut or (0 <= hy < H.shape[0] and 0 <= hx < H.shape[1] and H[hy, hx]); e = T(d)*(1-.1*w if eye else 1)-t
                        if t > 1.55*T(d): continue
                        off = min(abs(d.imag), abs(d.real)) > .22; mv = -v*e*.42; lm = (.03 if off else .42)*B; add(j, mv, lm)
                        if abs(d.imag) < .1:
                            for r in (j-1, (j+1) % n):                      # الركن على الأرض نفسها يتحرك معها
                                if not ks[r].sm and abs(ks[r].z.imag-z.imag) < 4: add(r % n, mv, lm)
                    elif len(sg[j]) == 2 and not ks[(j+1) % n].sm:            # طرف مقطوع
                        r = (j+1) % n; c = ks[r].z-z; l = abs(c); a, b = din[j], -dout[r]
                        if min(abs(a), abs(b)) < 1 or not .3*B < l < 1.6*B or (abs(z.imag) < 3 and abs(ks[r].z.imag-B) < 3) or (abs(z.imag-B) < 3 and abs(ks[r].z.imag) < 3): continue
                        a /= abs(a); b /= abs(b)
                        if (a*b.conjugate()).real < .8: continue               # الحدّان متوازيان: طرف خط لا ركن
                        s_ = a+b; s_ /= abs(s_); sn = abs((c/l*s_.conjugate()).imag)
                        if sn < .5: continue
                        e = T(s_)*(1 if nm[:4] in ('alef', 'lam_', 'lam', 'lama') else .95)/sn-l; add(j, -c/l*e*.35, .4*B); add(r, c/l*e*.35, .4*B)
        for k, v in E.items():
            v = {j: [round(t, 3 if j[0] == 't' else 1) for t in z] for j, z in v.items() if abs(complex(*z)) > (.01 if j[0] == 't' else .4)}; out.setdefault(k, [{}, {}])[m] = v
    masters.EVEN = {}; return {k: v for k, v in out.items() if v[0] or v[1]}
if __name__ == '__main__':
    masters.EVEN = {}; o = {}; N = [n for n in letters.F if n not in SKIP and (not sys.argv[1:] or n in sys.argv[1:])]
    with mp.Pool() as p:
        for r in p.imap_unordered(fit, N): o.update(r)
    if sys.argv[1:]:
        q = json.load(open(masters._E)); q = {k: v for k, v in q.items() if k.split('/')[0] not in N}; q.update(o); o = q
    json.dump(dict(sorted(o.items())), open(masters._E, 'w'), separators=(',', ':')); print(len(o), 'شكلاً مصححاً')
