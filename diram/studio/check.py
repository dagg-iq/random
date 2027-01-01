"""الفاحص الهندسي: check.py [اسم...]  يطبع كل ملاحظة ويعيد 1 إن وُجدت"""
import sys, cmath, math, shapely.geometry as sg, shapely.ops as so; from compose import *
def poly(cs):
    r = None
    for c in cs:
        p = sg.Polygon([(z.real, z.imag) for z in pts([c])]).buffer(0); r = p if r is None else r.symmetric_difference(p)
    return r
def check(n):
    q = G[n]; cs = q.out(); e = []; J = {'_i': 'l', '_m': 'lr', '_f': 'r', 'ih': 'l', 'mh': 'lr'}.get(n[-2:], 'lr' if n == 'tatweel' else '')
    P_ = poly(cs)
    for side in J:
        x = 0 if side == 'l' else q.adv
        for dx in (1, 8):
            t = x+dx if side == 'l' else x-dx; I = P_.intersection(sg.LineString([(t, -500), (t, 1000)])); y = I.bounds
            if not y or abs(y[1]) > .6 or abs(y[3]-B) > 2.5 or I.geom_type != 'LineString': e.append(f'الوصلة {side}: المقطع عند x={t} هو {y and (round(y[1],1), round(y[3],1))} والمطلوب (0,{B})')
        lim = P_.bounds
        if side == 'l' and lim[0] < -.5: e.append(f'الوصلة l: الحبر يتجاوز x=0 إلى {lim[0]:.0f} (مسموح فقط إن كان مقصوداً فوق أو تحت السطر)')
    for c in cs:
        for s, nx in zip(c, c[1:]+c[:1]):
            if abs(s[-1]-s[0]) < 7: e.append(f'قطعة قصيرة {abs(s[-1]-s[0]):.1f} عند {s[0]:.0f}')
            d0 = s[-1]-(s[-2] if abs(s[-1]-s[-2]) > .3 else s[0]); d1 = (nx[1] if abs(nx[1]-nx[0]) > .3 else nx[-1])-nx[0]; an = abs(math.degrees(cmath.phase(d1/d0)))
            if 1.5 < an < 14: e.append(f'كسرة خفية {an:.1f}° عند {s[-1]:.0f}')
            if an > 172: e.append(f'شوكة مرتدة عند {s[-1]:.0f}')
    th = P_.buffer(-9); lost = P_.difference(th.buffer(9.5)); 
    for p in getattr(lost, 'geoms', [lost]):
        if p.area > 260: e.append(f'موضع أرق من 18 بمساحة {p.area:.0f} عند {p.centroid.x:.0f},{p.centroid.y:.0f}')
    holes = [i for p in getattr(P_, 'geoms', [P_]) for i in p.interiors]
    for h in holes:
        a = sg.Polygon(h).area
        if a < 1500: e.append(f'عين ضيقة جداً، مساحتها {a:.0f}')
    if sum(len(c) for c in cs) > 46: e.append(f'عقد كثيرة: {sum(len(c) for c in cs)}')
    return e
if __name__ == '__main__':
    bad = 0
    for n in sys.argv[1:] or G:
        for m in check(n): print(f'{n}: {m}'); bad += 1
    print(f'{len(sys.argv[1:] or G)} شكلاً، {bad} ملاحظة'); sys.exit(bool(bad))
