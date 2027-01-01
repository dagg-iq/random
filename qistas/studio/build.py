"""يبني كل الأوزان إلى src/qistas.js. الاستعمال: python build.py"""
import json, os
from concurrent.futures import ProcessPoolExecutor
from letters import *
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEIGHTS = dict(نحيل=0, خفيف=.18, عادي=.36, متوسط=.54, عريض=.72, ثقيل=.86, أسود=1)
def build(w):
    p = Params(w); o = {}
    for n, f in G.items():
        g = f(p); o[n] = [svg_d(g.out()), round(float(g.adv), 1), {k: ([round(float(c), 1) for c in v] if isinstance(v, tuple) else round(float(v), 2)) for k, v in g.anchor.items()}, round(float(g.err), 2)]
    return dict(w=w, H=p.H, V=p.V, T=p.T, R=p.R, D=p.D, DD=p.DD, dot=p.dot, g=o)
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: B = dict(zip(WEIGHTS, ex.map(build, WEIGHTS.values())))
    print({(k, n): g[3] for k, b in B.items() for n, g in b['g'].items() if g[3] > 2})
    p = Params(.72); S = {}                  # محاور وزن «عريض» لعرضها في صفحة الاستوديو
    for n, f in G.items():
        if n.startswith('m_'): continue
        S[n] = ''.join('M%d %d' % (q[0][0], -q[0][1]) + 'C' + ' '.join('%d %d' % (a, -b) for a, b in q[1:]) for sk in f(p).skel for q in sk)
    open(R + '/src/skeleton.js', 'w').write('/* مولّد: محاور الحروف */\nconst SKELETON=' + json.dumps(S, separators=(',', ':')) + ';\n')
    for b in B.values(): b['g'] = {n: g[:3] for n, g in b['g'].items()}
    js = '/* ملف مولّد من studio/build.py — مسارات خط قسطاس بكل أوزانه */\n(typeof globalThis!=="undefined"?globalThis:window).QISTAS=' + json.dumps(B, ensure_ascii=False, separators=(',', ':')) + ';\n'
    open(R + '/src/qistas.js', 'w').write(js); print(len(js)//1024, 'KB', len(G), 'شكلاً ×', len(B))
