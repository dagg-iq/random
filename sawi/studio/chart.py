"""جدول كل الأشكال مكبراً: SAWI_W=.72 python chart.py صورة.png [أسماء]"""
import sys, cairosvg; from compose import *
N = sys.argv[2].split(',') if len(sys.argv) > 2 else list(G); c = int(sys.argv[3]) if len(sys.argv) > 3 else 9; b = ''; CW, CH_ = 1380, 1500
for i, n in enumerate(N):
    q = G[n]; x = (i % c)*CW+(CW-q.adv)/2; y = (i//c)*CH_+960
    b += f'<g transform="translate({x:.0f} {y})"><path d="M0 0H{q.adv:.0f}M0 -400H{q.adv:.0f}M0 300V-800M{q.adv:.0f} 300V-800" stroke="#9cf" stroke-width="5" fill="none"/><path d="{svg_d(q.out())}"/><text y="470" font-size="100" fill="#c00">{n}</text></g>'
r = (len(N)+c-1)//c; cairosvg.svg2png(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {c*CW} {r*CH_}"><rect width="100%" height="100%" fill="#fff"/>{b}</svg>'.encode(), write_to=sys.argv[1], output_width=1900)
