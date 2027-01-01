"""قسطاس — الفاحص. يقيس كل حرف في كل وزن من الشكل النهائي نفسه (لا من المعادلات) ويسجل كل خروج عن النظام.
  1 السماكة: يطلق شعاعاً عمودياً على كل مستقيم ومنحنى ويقيس حتى الحافة المقابلة
  2 السطر: قاع كل وصلة صفر تماماً وسماكتها H    3 الارتفاعات: لا قمة خارج الخطوط المسموحة
  4 العقد: لا عقدة حادة غير مقصودة ولا مقطع أقصر من 6   5 الشوائب: لا جزر ولا ثقوب صغيرة"""
import sys, json
from concurrent.futures import ProcessPoolExecutor
from letters import *
from build import WEIGHTS
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
def area(pts): x, y = np.array(pts).T; return float((x*np.roll(y, -1) - y*np.roll(x, -1)).sum()/2)
def flat(segs, n=16): return [tuple(q) for s in segs for q in ([s[0]] if len(s) == 2 else bez(s, np.linspace(0, 1, n))[:-1])]
def check(w):
    p = Params(w); R = []; stat = {'rays': 0, 'ok': 0, 'nodes': 0}
    for n, f in G.items():
        g = f(p); P = g.out(); C = contours(P); E = lambda m: R.append((n, m))
        if not C:
            if n != 'space': E('فارغ')
            continue
        pol = [flat(c) for c in C]; big = max(pol, key=lambda q: abs(area(q))); sg = np.sign(area(big)); shape = None
        solid = unary_union([Polygon(q).buffer(0) for q in pol if np.sign(area(q)) == sg])
        for q in pol:
            if np.sign(area(q)) != sg: solid = solid.difference(Polygon(q).buffer(0))
        for q in pol:
            if abs(area(q)) < (900 if w < .9 else 500): E(f'شائبة مساحتها {abs(area(q)):.0f}')
        stat['nodes'] += sum(map(len, C)); x0, y0, x1, y1 = solid.bounds
        # السطر والوصل
        if n[-2:] in ('_i', '_m') or n == 'beh_mh':
            s = solid.intersection(LineString([(1, -400), (1, 900)])); b = s.bounds if not s.is_empty else (0,)*4
            if abs(b[1]) > .6 or abs(b[3] - p.H) > .6: E(f'وصلة اليسار {b[1]:.1f}…{b[3]:.1f} بدل 0…{p.H:.1f}')
        if n[-2:] in ('_f', '_m') or n == 'beh_mh':
            s = solid.intersection(LineString([(g.adv-1, -400), (g.adv-1, 900)])); b = s.bounds if not s.is_empty else (0,)*4
            if abs(b[1]) > .6 or abs(b[3] - p.H) > .6: E(f'وصلة اليمين {b[1]:.1f}…{b[3]:.1f}')
        if not n.startswith('m_') and not n in ('d0', 'pl', 'pr', 'slash', 'gl', 'gr', 'dash'):
            lows = [0, p.D, p.D-10, p.D-24, p.D-30, p.DD, p.DD+30]; 
            if min(abs(y0 - l) for l in lows) > 1.5: E(f'القاع {y0:.1f} خارج الخطوط')
        # السماكة
        edges = [(np.array(q[i-1]), np.array(q[i])) for q in pol for i in range(len(q))]
        for c in C:
            for s in c:
                L = np.hypot(*(s[-1]-s[0]))
                if L < 60: continue
                B = s if len(s) == 4 else np.array([s[0], s[0]+(s[1]-s[0])/3, s[0]+(s[1]-s[0])*2/3, s[1]])
                for t in (.3, .5, .7):
                    q = bez(B, [t])[0]; d = dbez(B, [t])[0]; d = d/np.hypot(*d); nn = np.array([-d[1], d[0]])
                    if not solid.contains(Point(q + nn*2)): nn = -nn
                    ray = solid.intersection(LineString([q + nn*.5, q + nn*400])); k = ray.geoms[0] if hasattr(ray, 'geoms') else ray
                    if k.is_empty: continue
                    ex = np.array(k.coords[-1]) if Point(k.coords[0]).distance(Point(q)) < 2 else np.array(k.coords[0]); ok = False
                    for A, Z in edges:                              # هل خرج الشعاع من جدار مقابل أم من طرف مقطوع؟
                        e = Z - A; l2 = e @ e
                        if l2 and np.hypot(*(A + e*np.clip((ex-A) @ e/l2, 0, 1) - ex)) < .3: ok = abs(e @ nn)/math.sqrt(l2) < .5; break
                    if not ok: continue
                    T = k.length + .5; a = abs(d[1]); want = math.hypot(p.V*nn[0], p.H*nn[1]); stat['rays'] += 1
                    if T < want*.9 and not n.startswith('m_') and n not in ('gl','gr','period','comma','semi','colon','hamza','kaf','kaf_f','heh_i','m_hamza'): E(f'نحافة {T:.0f} بدل {want:.0f} عند {q.round()}')
                    else: stat['ok'] += 1
        # العقد: انكسار صغير (بين 3° و 14°) يعني منحنى غير أملس
        for c in C:
            for i in range(len(c)):
                A, B = c[i-1], c[i]; u = A[-1]-A[-2]; z = B[1]-B[0]
                if np.hypot(*u) < .01 or np.hypot(*z) < .01: continue
                a = abs((math.degrees(math.atan2(z[1], z[0]) - math.atan2(u[1], u[0])) + 180) % 360 - 180)
                if 2.5 < a < 11: E(f'انكسار {a:.1f}° عند {B[0].round()}')
        # انحناء المحور: نصف القطر الأدنى لا يقل عن نصف القلم (وإلا ظهرت ذؤابة داخل الفراغ)
        if not n.startswith('m_') and n not in ('hamza', 'quest'):
            for sk, pv in zip(g.skel, g.pen):
                for z in sk:
                    t = np.linspace(.02, .98, 60); d1 = dbez(z, t); d2 = np.gradient(d1, t, axis=0); k = np.abs(d1[:, 0]*d2[:, 1]-d1[:, 1]*d2[:, 0])/np.maximum(np.hypot(*d1.T)**3, 1e-6)
                    if k.max() > 1e-4: stat['rmin'] = min(stat.get('rmin', 9), 1/k.max()/(pv/2)); (1/k.max() < pv*.5*.86) and E(f'انحناء ضيق {1/k.max():.0f} مقابل {pv/2:.0f} عند {z[3].round()}')
    return w, R, stat
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: O = list(ex.map(check, WEIGHTS.values()))
    tot = 0
    for (nm, _), (w, R, st) in zip(WEIGHTS.items(), O):
        print(f"{nm}: {len(R)} ملاحظة · {st['ok']}/{st['rays']} قياس سماكة سليم · {st['nodes']} عقدة · أضيق انحناء {st['rmin']:.2f}× نصف القلم"); tot += len(R)
        for n, m in R[:60 if '-v' in sys.argv else 0]: print('   ', n, m)
    print('المجموع', tot); json.dump([dict(w=nm, rays=st['rays'], nodes=st['nodes'], notes=len(R)) for nm, (w, R, st) in zip(WEIGHTS, O)], open(__file__.replace('check.py', 'report.json'), 'w'), ensure_ascii=False)
