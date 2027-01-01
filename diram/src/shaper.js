/* ضِرام: من نص عربي إلى مسار SVG واحد. كل القياسات من compose.py عبر diram.js، والمنطق هو منطق compose.py نفسه */
const Diram = (() => {
  const F = DIRAM, LOW = '\u064d\u0650', SH = '\u0651', ZW = '\u200c\u200d\u200e\u200f\u2066\u2067\u2068\u2069', ZJ = '\u200d';
  const jl = c => c === ZJ || (F.f[c] && F.f[c][1] != null), jr = c => c === ZJ || (F.f[c] && F.f[c][3] != null);
  const shift = (d, x, y) => { let i = 0; return d.replace(/-?\d*\.?\d+/g, n => { const v = Math.round((+n + (i++ % 2 ? y : x)) * 10) / 10; return ' ' + v; }); };
  /* الحروف وحركاتها بترتيب بصري من اليمين. الأعداد تُقرأ من اليسار كما في المتصفح */
  function units(s) {
    const u = []; let al = false;
    for (const c of s.normalize('NFC')) {
      const l = u[u.length - 1];
      if (F.h[c] != null) { if (l && !ZW.includes(l.c)) l.h.push([c, l.c.length - 1]); continue; }
      if (l && l.c === 'ل' && F.f['ل' + c]) { l.c = 'ل' + c; continue; }
      u.push({ c, h: [], num: false });
    }
    u.forEach(x => x.h.sort((a, b) => a[1] - b[1] || F.mo.indexOf(a[0]) - F.mo.indexOf(b[0])));
    const t = u.map(({ c }) => {
      if (F.f[c] || c === '؛' || c === '؟') al = true;
      const e = /[0-9۰-۹]/.test(c);
      return F.f[c] ? 'R' : /[٠-٩٫٬]/.test(c) || (e && al) ? 'A' : e ? 'E' : '+-−'.includes(c) ? 'S' : '.,:/،\xa0'.includes(c) ? 'C' : '%٪'.includes(c) ? 'T' : 'N';
    });
    for (let i = 1; i < t.length - 1; i++) if (t[i - 1] === t[i + 1] && ((t[i] === 'C' && 'AE'.includes(t[i - 1])) || (t[i] === 'S' && t[i - 1] === 'E'))) t[i] = t[i - 1];
    for (let i = 1; i < t.length; i++) if (t[i] === 'T' && t[i - 1] === 'E') t[i] = 'E';
    for (let i = t.length - 2; i >= 0; i--) if (t[i] === 'T' && t[i + 1] === 'E') t[i] = 'E';
    for (let i = 0; i < u.length;) { let e = i; while (e < u.length && 'AE'.includes(t[e])) u[e++].num = true; u.splice(i, e - i, ...u.slice(i, e).reverse()); i = Math.max(e, i + 1); }
    return u;
  }
  function text(s) {
    const u = units(s), it = []; let x = 0, pv = null, miss = 0;
    u.forEach(({ c, h, num }, i) => {
      if (/\s/.test(c)) { x -= F.sp; pv = null; return; }
      if (ZW.includes(c)) return;
      let id, join = false;
      if (F.f[c]) {
        const p = i > 0 && jl(u[i - 1].c) && jr(c), n = i + 1 < u.length && jl(c) && jr(u[i + 1].c);
        id = F.f[c][p && n ? 2 : p ? 3 : n ? 1 : 0]; join = p;
        if (n && F.hi[id] != null && 'سش'.includes(u[i + 1].c)) id = F.hi[id];
      } else id = F.p[c];
      if (id == null) { miss++; x -= 220; pv = null; return; }
      const g = F.g[id];
      if (pv && !join && pv.num === num) {
        const k = h.length ? (h[0][0] === SH ? h.slice(0, 2) : h.slice(0, 1)).map(m => m[0]).join('') : '';
        x -= ((F.k[pv.id] || {})[id] || 0) + (k ? ((F.m[pv.id] || {})[id] || {})[k] || 0 : 0);
      }
      x -= g[1]; it.push({ c, id, x, adv: g[1], d: g[0], name: g[4] }); pv = { id, num };
      const up = g[5], dn = g[6], ys = {};
      if (up) h.forEach(([k, part]) => {
        const m = F.g[F.h[k]], q = Math.min(part, up.length - 1); let ax, y;
        if (LOW.includes(k)) { [ax, y] = dn[q]; y -= m[2]; } else { [ax, y] = up[q]; if (ys[q] != null) y = ys[q]; ys[q] = y + m[2] + F.mg; }
        it.push({ c: k, mark: 1, x: x + ax, y, d: m[0], adv: 0 });
      });
    });
    const w = -x; it.forEach(t => t.x += w);
    return { w, it, miss, d: it.map(t => shift(t.d, t.x, -(t.y || 0))).join('') };
  }
  return { text, F, shift };
})();
