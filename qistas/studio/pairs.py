"""قسطاس — فاحص الأزواج: يشكّل كل زوج من الحروف ويبحث عن نقطة تلامس جاراً أو حرف منفصل يلامس حرفاً."""
import json, subprocess, os, re, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JS = """require('%s/src/qistas.js');const Q=require('%s/src/shaper.js');const L=Object.keys(Q.letters).filter(c=>!'ـپچڤ'.includes(c)),W=process.argv[1],seen={},o=[];
const go=t=>{const r=Q.text(t,{weight:W});const k=r.items.map(i=>i.ch+i.form).join('|');if(seen[k])return;seen[k]=1;o.push([t,r.items.map(i=>[i.ch,i.form,i.parts.filter(p=>p[0]).map(p=>{const q=QISTAS[W];return [p[0],i.x+p[1],p[2],p[3]||1]})])])};
for(const a of L)for(const b of L){go(a+b);go('ـ'+a+b);go(a+b+'ـ');go('ـ'+a+b+'ـ')}
console.log(JSON.stringify(o))""" % (R, R)
memo = {}
def poly(d):
    if d in memo: return memo[d]
    A = []; B = []
    for sub in d.split('M')[1:]:
        pts = []; cur = None
        for c, a in re.findall(r'([LCZ]?)([^LCZ]*)', 'L' + sub):
            n = [float(x) for x in re.findall(r'-?\d*\.?\d+', a)]
            if c == 'L' and n: cur = np.array(n[:2]); pts.append(cur)
            elif c == 'C':
                p = [cur] + [np.array(n[i:i+2]) for i in (0, 2, 4)]
                for t in np.linspace(.1, 1, 10): pts.append((1-t)**3*p[0]+3*t*(1-t)**2*p[1]+3*t*t*(1-t)*p[2]+t**3*p[3])
                cur = p[3]
        q = Polygon(pts); (A if q.exterior.is_ccw == (not A and q.exterior.is_ccw or bool(A) and A[0].exterior.is_ccw) else B).append(q.buffer(0) if not q.is_valid else q)
    s = unary_union([Polygon(q.exterior) if hasattr(q, 'exterior') else q for q in A]); memo[d] = s; return s   # حدود خارجية تكفي للمسافة
from shapely.affinity import translate, scale
def run(w):
    T = json.loads(subprocess.check_output(['node', '-e', JS, w])); bad = []
    for t, items in T:
        P = [[translate(scale(poly(d), k, k, origin=(0, 0)), x, -y) for d, x, y, k in it[2]] for it in items]
        for i in range(len(P) - 1):
            a, b = items[i], items[i+1]; joined = a[1][-2:] in ('_i', '_m', 'eh', 'mh') and b[1][-2:] in ('_f', '_m', 'mh') or 'tatweel' in (a[1], b[1])
            for ia, pa in enumerate(P[i]):
                for ib, pb in enumerate(P[i+1]):
                    if joined and ia == 0 and ib == 0: continue
                    if joined and len(P[i+1]) > 2 and ib == 1 and ia == 0: continue
                    d = pa.distance(pb)
                    if d < 14: bad.append((t, a[1], b[1], round(d)))
    return w, len(T), bad
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex:
        for w, n, bad in ex.map(run, sys.argv[1:] or ['نحيل', 'عادي', 'عريض', 'أسود']):
            u = {}
            for t, a, b, d in bad: u.setdefault((a, b), []).append((t, d))
            print(w, n, 'تركيباً ·', len(bad), 'تلامس'); print('   ', [(k, x[:2], len(x)) for k, x in list(u.items())[:16]])
