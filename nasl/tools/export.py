"""يصدّر كل حرف كملف SVG نظيف بمحيط موحّد. التشغيل: python tools/export.py   (يتطلب: pip install skia-pathops)"""
import json,os,re,subprocess,pathops
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def union(d):
    p=pathops.Path()
    for cmd,a in re.findall(r'([MLCZ])([^MLCZ]*)',d):
        v=[float(x) for x in a.split()]
        if cmd=='M':p.moveTo(*v)
        elif cmd=='L':p.lineTo(*v)
        elif cmd=='C':p.cubicTo(*v)
        else:p.close()
    p.simplify(fix_winding=True,keep_starting_points=False)
    n=lambda v:f'{v:.1f}'.rstrip('0').rstrip('.')
    K={pathops.PathVerb.MOVE:'M',pathops.PathVerb.LINE:'L',pathops.PathVerb.CUBIC:'C',pathops.PathVerb.QUAD:'Q',pathops.PathVerb.CLOSE:'Z'}
    return ''.join(K[v]+' '.join(n(c) for q in pts for c in q) for v,pts in p),p.bounds
if __name__=='__main__':
    data=json.loads(subprocess.check_output(['node',R+'/tools/export.js']));k=0
    for name,g in data.items():
        d,b=union(g['d']);f=f'{R}/svg/{name}.svg';os.makedirs(os.path.dirname(f),exist_ok=True)
        x0,y0,x1,y1=min(b[0],0)-20,b[1]-20,max(b[2],g['adv'])+20,b[3]+20
        open(f,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.0f} {y0:.0f} {x1-x0:.0f} {y1-y0:.0f}"><path d="{d}"/></svg>\n');k+=1
    print(k,'svg')
