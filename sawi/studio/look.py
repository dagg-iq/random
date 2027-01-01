"""معاينة: SAWI_W=.72 python look.py صورة.png "سطر" "سطر" ...  ومع PX=.. لحجم ارتفاع الألف"""
import sys, os, cairosvg; from compose import *
def sheet(out, lines, width=1800, px=None):
    b = ''; y = 0; R = [layout(l) for l in lines]; mw = max(r[1] for r in R)+80; k = px/700 if px else width/mw; mw = width/k
    for o, w in R:
        y += 1400; b += f'<g transform="translate({mw-40} {y-480})">'+''.join(f'<path d="{svg_d(c, x)}"/>' for c, x, *_ in o)+'</g>'
    cairosvg.svg2png(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {mw} {y}"><rect width="100%" height="100%" fill="#fff"/>{b}</svg>'.encode(), write_to=out, output_width=width)
if __name__ == '__main__': sheet(sys.argv[1], sys.argv[2:], px=float(os.environ['PX']) if 'PX' in os.environ else None)
