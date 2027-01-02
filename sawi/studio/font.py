import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pen; from pen import *; import letters, masters, hand_waw, hand_beh, hand_sad, hand_hah, hand_kaf, hand_meem
def make(w):
    P = Params(w); G = {}
    for n, (f, adv, anc) in letters.F.items():
        x = Glyph(P, adv*P.sx); x.adv0 = adv; x.nm = n; x.a = {k: (a*P.sx, b) for k, (a, b) in anc.items()}; f(x, P); G[n] = x
    return G, P
if __name__ == '__main__':
    import cairosvg; w = float(sys.argv[2]); G, P = make(w); b = ''; y = 0; W = 0
    for ln in sys.argv[3:]:
        x = 0; r = ''; y += 1180
        for n in ln.split(','):
            if n == '': x -= 180; continue
            if n not in G: print('?', n); continue
            x -= G[n].adv; r += f'<path d="{svg_d(G[n].out(), x)}"/>'
        b += f'<g transform="translate(-40 {y-420})">{r}</g>'; W = max(W, -x+80)
    cairosvg.svg2png(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-W} 0 {W} {y}"><rect x="{-W}" width="{W}" height="{y}" fill="#fff"/>{b}</svg>'.encode(), write_to=sys.argv[1], output_width=1800)
