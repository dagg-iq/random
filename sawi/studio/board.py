"""لوحة التدقيق: نص مكبّر بعدة أوزان مع خط الكتابة وسماكة الوصلة، وبجانبه خطوط مفتوحة للمقارنة إن طُلب.
python board.py صورة.png "يكون وقف" [--w=.12,.33,.74,1] [--plain] [--ref]     الأحمر: السطر (0) وأعلى الوصلة (B)"""
import sys, os, subprocess
if __name__ == '__main__' and '--one' not in sys.argv:
    o = {a[2:].split('=')[0]: a.split('=')[-1] for a in sys.argv[1:] if a[:2] == '--'}; a = [x for x in sys.argv[1:] if x[:2] != '--']; here = os.path.abspath(__file__)
    ps = [subprocess.Popen([sys.executable, here, '--one', *a[1:]], env={**os.environ, 'SAWI_W': w, 'PLAIN': '1' if 'plain' in o else ''}, stdout=subprocess.PIPE, text=True) for w in o.get('w', '.33,1').split(',')]
    R = [tuple(l.split('\t')) for p in ps for l in p.communicate()[0].splitlines()]
    if 'ref' in o:
        import uharfbuzz as hb, glob
        from fontTools.pens.svgPathPen import SVGPathPen
        D = '/tmp/claude-0/s/901568324464/scratchpad/ref/'
        for n, w in (('Vazirmatn', 700), ('NotoSansArabic', 700), ('MarkaziText', 700), ('NotoNaskhArabic', 700)):
            f = hb.Font(hb.Face(hb.Blob.from_file_path(D+n+'.ttf'))); f.set_variations({'wght': w}); k = 700/f.get_glyph_extents(f.get_nominal_glyph(0x627)).y_bearing
            for t in a[1:]:
                q = hb.Buffer(); q.add_str(t); q.guess_segment_properties(); hb.shape(f, q); x = 0; s = ''
                for i, p in zip(q.glyph_infos, q.glyph_positions):
                    e = SVGPathPen(None); f.draw_glyph_with_pen(i.codepoint, e); s += f'<path transform="translate({(x+p.x_offset)*k:.1f} {-p.y_offset*k:.1f}) scale({k:.4f} {-k:.4f})" d="{e.getCommands()}"/>'; x += p.x_advance
                R.append((n, str(x*k), s))
    import cairosvg; mw = max(max(float(r[1]) for r in R)+160, 2600); y = 0; b = ''
    for n, w, s in R: y += 1560; b += f'<g transform="translate({mw-60-float(w):.0f} {y-520})">{s}</g><text x="20" y="{y-1180}" font-size="90" fill="#c00">{n}</text>'
    cairosvg.svg2png(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {mw:.0f} {y}"><rect width="100%" height="100%" fill="#fff"/>{b}</svg>'.encode(), write_to=a[0], output_width=1800); sys.exit()
if __name__ == '__main__':
    from compose import *
    for t in [x for x in sys.argv[1:] if x[:2] != '--']:
        o, w = layout(t); g = '' if os.environ.get('PLAIN') else f'<path d="M{-w*0} 0H{w}M0 {-B}H{w}" stroke="#e22" stroke-width="3" fill="none"/>'
        print(f'w={W}', w, ''.join(f'<path d="{svg_d(c, w+x)}"/>' for c, x, *_ in o)+g, sep='\t')
