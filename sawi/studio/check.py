"""فحص الرسم: python check.py [أسماء بفاصلة] — لكل الأوزان: انكسار خفي في منحنى (2..22 درجة)، وقطع متناهية الصغر، ووصلة لا تملأ الشريط 0..B عند حدّها"""
import sys, cmath, math; from font import *; import numpy as np
N = sys.argv[1].split(',') if len(sys.argv) > 1 else None; bad = 0
def dirs(s): i = s[1]-s[0] if abs(s[1]-s[0]) > .01 else s[-1]-s[0]; o = s[-1]-s[-2] if abs(s[-1]-s[-2]) > .01 else s[-1]-s[0]; return i, o
for w in (.12, .33, .5, .74, 1):
    G, P = make(w)
    for n, q in G.items():
        if N and n not in N or n[:3] == 'dot': continue
        for c in contours(q.ink):
            for s, t in zip(c, c[1:]+c[:1]):
                if abs(s[-1]-s[0]) < 1.5: continue
                a, b = dirs(s)[1], dirs(t)[0]
                if abs(a) < .01 or abs(b) < .01: continue
                d = abs(math.degrees(cmath.phase(b/a)))
                if 2 < d < 22: print(f'w={w} {n}: انكسار {d:.0f}° عند ({s[-1].real:.0f},{s[-1].imag:.0f})'); bad += 1
                if abs(t[-1]-t[0]) < 5: print(f'w={w} {n}: قطعة صغيرة {abs(t[-1]-t[0]):.1f} عند ({t[0].real:.0f},{t[0].imag:.0f})'); bad += 1
        for x, on in ((2, n[-2:] in ('_i', '_m')), (q.adv-2, n[-2:] in ('_m', '_f'))):
            if not on: continue
            ys = [z.imag for c in contours(pathops.op(q.ink, Glyph(P, 0).bar(x-1, x+1, -900, 1200).ink, OP.INTERSECTION, fix_winding=True)) for s in c for z in s]
            if not ys or abs(min(ys)) > 1.5 or abs(max(ys)-P.B) > 1.5: print(f'w={w} {n}: الوصلة عند x={x:.0f} من {min(ys or [0]):.0f} إلى {max(ys or [0]):.0f} والمطلوب 0..{P.B:.0f}'); bad += 1
print('المجموع', bad)
