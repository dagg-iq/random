"""أداة الرؤية.
  look.py OUT.png text "كلمة" ["سطر ثان" ...]      نص بالحجم الكبير
  look.py OUT.png glyph meem_f meem_i ...          أشكال مكبّرة مع العقد والمقابض وخطوط القياس
  look.py OUT.png small "نص"                       نفس النص بأحجام متناقصة"""
import sys, cairosvg; from compose import *
def save(body, x0, y0, w, h, out, px): cairosvg.svg2png(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {w} {h}"><rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="#fff"/>{body}</svg>'.encode(), write_to=out, output_width=px)
def run(o, sx=0, sy=0, k=1): return f'<g transform="translate({sx} {sy}) scale({k})">'+''.join(f'<path d="{svg_d(c, x)}"/>' for c, x, *_ in o)+'</g>'
def main(out, mode, *a):
    if mode == 'text':
        L = [layout(t) for t in a]; W = max(w for _, w in L)+120; b = ''.join(run(o, -60, 900+i*1250) for i, (o, _) in enumerate(L)); save(b, -W, 0, W, 1250*len(L)+100, out, min(1800, int(W*.6)))
    elif mode == 'small':
        o, w = layout(a[0]); b = ''; y = 0
        for k in (.5, .3, .18, .11): y += 1150*k; b += run(o, -20, y, k); y += 60*k
        W = w*.5+40; save(b, -W, 0, W, y+220*.2, out, 1500)
    else:
        b = ''; x = 0
        for n in a:
            q = G[n]; cs = q.out(); b += f'<path d="{svg_d(cs, x)}" fill="#bbb"/><path d="M{x} -900V400M{x+q.adv} -900V400" stroke="#08f" stroke-width="2"/><text x="{x+10}" y="380" font-size="34">{n} adv={q.adv}</text>'
            for nm, (ax, ay) in q.a.items(): b += f'<path d="M{x+ax-14} {-ay}h28M{x+ax} {-ay-14}v28" stroke="#0a0" stroke-width="5"/>'
            for c in cs:
                for s in c:
                    f = lambda z: (z.real+x, -z.imag); p = f(s[0])
                    if len(s) == 4:
                        for u, v in ((s[0], s[1]), (s[3], s[2])): u, v = f(u), f(v); b += f'<path d="M{u[0]:.1f} {u[1]:.1f}L{v[0]:.1f} {v[1]:.1f}" stroke="#e50" stroke-width="2"/><circle cx="{v[0]:.1f}" cy="{v[1]:.1f}" r="4" fill="#e50"/>'
                    b += f'<rect x="{p[0]-6:.1f}" y="{p[1]-6:.1f}" width="12" height="12" fill="#00c"/><text x="{p[0]+9:.0f}" y="{p[1]-9:.0f}" font-size="19" fill="#006">{s[0].real:.0f},{s[0].imag:.0f}</text>'
            x += q.adv+180
        for y, c in ((0, '#d00'), (B, '#d88'), (TT, '#8a8'), (X, '#88d'), (A, '#a8a'), (D, '#aaa')): b = f'<path d="M-100 {-y}H{x}" stroke="{c}" stroke-width="1.5"/>'+b
        save(b, -100, -920, x+20, 1340, out, min(1900, max(700, int(x*.9))))
if __name__ == '__main__': main(*sys.argv[1:])
