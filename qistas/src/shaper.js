/* قسطاس — التشكيل: نص عربي → مسار SVG واحد. لا يعتمد على أي خط مثبت. */
(function (root) {
  const D = root.QISTAS, NUM = /[0-9٠-٩٫]/, AR = '٠١٢٣٤٥٦٧٨٩';
  // [الأساس، العلامة، فوق؟، الاتصال: D من الجهتين، R من اليمين، U لا يتصل]
  const C = {
    'ا': ['alef', , , 'R'], 'أ': ['alef', 'hamza', 1, 'R'], 'إ': ['alef', 'hamza', 0, 'R'], 'آ': ['alef', 'madda', 1, 'R'],
    'ب': ['beh', 'dot1', 0, 'D'], 'ت': ['beh', 'dot2', 1, 'D'], 'ث': ['beh', 'dot3', 1, 'D'], 'پ': ['beh', 'dot3b', 0, 'D'],
    'ن': ['noon', 'dot1', 1, 'D'], 'ي': ['yeh', 'dot2', 0, 'D'], 'ى': ['yeh', , , 'D'], 'ئ': ['yeh', 'hamza', 1, 'D'],
    'ج': ['jeem', 'dot1', 0, 'D'], 'ح': ['jeem', , , 'D'], 'خ': ['jeem', 'dot1', 1, 'D'], 'چ': ['jeem', 'dot3b', 0, 'D'],
    'د': ['dal', , , 'R'], 'ذ': ['dal', 'dot1', 1, 'R'], 'ر': ['reh', , , 'R'], 'ز': ['reh', 'dot1', 1, 'R'], 'و': ['waw', , , 'R'], 'ؤ': ['waw', 'hamza', 1, 'R'],
    'س': ['seen', , , 'D'], 'ش': ['seen', 'dot3', 1, 'D'], 'ص': ['sad', , , 'D'], 'ض': ['sad', 'dot1', 1, 'D'], 'ط': ['tah', , , 'D'], 'ظ': ['tah', 'dot1', 1, 'D'],
    'ع': ['ain', , , 'D'], 'غ': ['ain', 'dot1', 1, 'D'], 'ف': ['feh', 'dot1', 1, 'D'], 'ق': ['qaf', 'dot2', 1, 'D'], 'ڤ': ['feh', 'dot3', 1, 'D'],
    'ك': ['kaf', , , 'D'], 'ل': ['lam', , , 'D'], 'م': ['meem', , , 'D'], 'ه': ['heh', , , 'D'], 'ة': ['heh', 'dot2', 1, 'R'], 'ء': ['hamza', , , 'U'], 'ـ': ['tatweel', , , 'D']
  };
  const MK = { 'َ': 'fatha', 'ً': 'fathatan', 'ُ': 'damma', 'ٌ': 'dammatan', 'ِ': 'fatha', 'ٍ': 'fathatan', 'ْ': 'sukun', 'ّ': 'shadda', 'ٰ': 'alefk' }, LOW = 'ٍِ';
  const P = { ' ': 'space', '.': 'period', '،': 'comma', '؛': 'semi', ':': 'colon', '!': 'bang', '؟': 'quest', '٫': 'comma', '-': 'dash', '–': 'dash', '—': 'dash', '/': 'slash', '«': 'gr', '»': 'gl', '(': 'pr', ')': 'pl' };
  const TOOTH = { beh: 1, noon: 1, yeh: 1 };
  // ينقل المسار ويقيسه: كل الأوامر M L C أزواج x,y
  const move = (d, dx, dy, s) => { let k = 0; return d.replace(/-?\d*\.?\d+/g, n => { const v = ((+n + (k++ % 2 ? dy : dx)) * s); return Math.round(v * 100) / 100; }).replace(/(\d)(?=-)/g, '$1 ').replace(/  +/g, ' '); };
  const rect = (x0, x1, h) => `M${x0} 0L${x1} 0L${x1} ${-h}L${x0} ${-h}Z`;

  function shape(text, F) {
    const g = F.g, L = []; text = text.replace(/[ٱ]/g, 'ا').replace(/الله(?![ا-ي])/g, 'اللّٰه');
    for (const ch of text) { const e = L[L.length - 1]; if (MK[ch] && e) e.m.push(ch); else if (ch === 'ـ' && e && e.ch === 'ـ') e.n++; else L.push({ ch, m: [], n: 1 }); }
    for (let i = 0; i < L.length - 1; i++) if (L[i].ch === 'ل' && 'اأإآ'.includes(L[i + 1].ch)) { L[i] = { ch: 'لا', a: L[i + 1].ch, m: [...L[i].m, ...L[i + 1].m], n: 1 }; L.splice(i + 1, 1); }
    const I = L.map(l => l.ch === 'لا' ? ['lamalef', C[l.a][1], C[l.a][2], 'R'] : C[l.ch]), out = []; let x = 0, edge = [null, null];
    L.forEach((l, i) => {
      const c = I[i];
      if (!c) {
        edge = [null, null];
        if (NUM.test(l.ch)) { // سلسلة الأرقام من اليسار إلى اليمين
          if (i && NUM.test(L[i - 1].ch)) return; const run = []; let w = 0;
          for (let j = i; j < L.length && NUM.test(L[j].ch); j++) { const ch = L[j].ch, q = g[ch === '٫' ? 'comma' : 'd' + (AR.includes(ch) ? AR.indexOf(ch) : ch)]; run.push([ch, q]); w += q[1]; }
          x -= w; let y = x; for (const [ch, q] of run) { out.push({ ch, form: 'num', x: y, adv: q[1], parts: [[q[0], 0, 0]] }); y += q[1]; } return;
        }
        const q = g[P[l.ch] || 'space']; x -= q[1]; out.push({ ch: l.ch, form: P[l.ch] || 'space', x, adv: q[1], parts: q[0] ? [[q[0], 0, 0]] : [] }); return;
      }
      const pv = I[i - 1], nx = I[i + 1], prev = pv && pv[3] === 'D' && c[3] !== 'U', next = c[3] === 'D' && nx && nx[3] !== 'U', f = prev ? (next ? '_m' : '_f') : next ? '_i' : '';
      let b = c[0]; if (next) { if (TOOTH[b]) b = 'beh'; if (b === 'qaf') b = 'feh'; }
      let form = b === 'tatweel' || b === 'hamza' ? b : b + f; if (form === 'beh_m' && nx[0] === 'seen') form = 'beh_mh'; // السن قبل السين يعلو ليُميَّز
      const q = g[form], a = q[2], parts = [[q[0], 0, 0]]; let adv = q[1];
      if (b === 'tatweel' && l.n > 1) { adv *= l.n; parts[0] = [rect(0, adv, F.H), 0, 0]; }
      if (!prev && pv) { // تقارب بصري
        const pb = pv[0], deep = /^(jeem|ain)$/.test(c[0]) && !next, low = deep || (/^(reh|waw|yeh|noon|qaf|lam)$/.test(c[0]) && !next) || (c[1] && !c[2]);
        if (pb === 'reh') x += low ? (deep ? -24 : c[0] === 'yeh' ? -16 : 0) : 54; else if (pb === 'waw') x += deep ? -22 : low ? -2 : /^(alef|lam|kaf|tah|beh|seen|noon)$/.test(c[0]) ? 20 : c[0] === 'hamza' ? -24 : 4; else if (pb === 'dal') x += 8;
        if (deep && pv[1] && !pv[2]) x -= 46;
        if (/^alef|lamalef/.test(pb) && /^(alef|lam)/.test(c[0])) x -= 6;
      }
      // موضع العلامة وكاشف التصادم
      let T = a.t ? [...a.t] : [adv / 2, F.T], B = a.b ? [...a.b] : [adv / 2, 0];
      if (c[1]) {
        const up = c[2], M = g['m_' + c[1]], s = !up && a.s || 1, w = M[2].w * s, h = M[2].h * s, gap = 50 + 6 * F.w, cx = up ? T[0] : B[0];
        const y0 = up ? (T[1] > F.T * .85 && T[1] < F.R + 12 ? F.R + 6 : T[1]) + gap : B[1] - gap - h, e = edge[+!!up];
        if (e && y0 < e[2] + 20 && y0 + h > e[1] - 20) { const need = x - adv + cx + w + 34 - e[0]; if (need > 0) { if (prev) parts.push([rect(adv - 1, adv + need, F.H), 0, 0]); x -= need; } }
        parts.push([M[0], cx, y0, s, 1]); edge[+!!up] = [x - adv + cx - w, y0, y0 + h]; if (up) T[1] = y0 + h; else B[1] = y0;
      }
      let nm = 0; for (const m of l.m.sort((p, r) => (r === 'ّ') - (p === 'ّ'))) {
        const lo = LOW.includes(m), M = g['m_' + MK[m]], h = M[2].h, y = lo ? B[1] - 42 - h : Math.max(T[1], F.T + 10) + 44; parts.push([M[0], lo ? B[0] : T[0], y, 1, 1]); if (lo) B[1] = y; else T[1] = y + h;
      }
      x -= adv; if (/^(reh|waw)/.test(form)) edge[0] = [x - 20, F.D, F.D + F.H]; if (form === 'heh_m') edge[0] = [x + 42, F.D - 24, 0]; if (/^alef/.test(form)) edge[1] = c[1] && c[2] ? [Math.min(x + 42, edge[1][0]), 0, 1000] : [x + 42, 0, 720]; out.push({ ch: l.ch, form, x, adv, parts });
    });
    return { items: out, width: -x };
  }
  /* text(str, {weight, size}) → {d, width, items:[{ch, form, x, adv, d, body, mark}]} والحافة اليمنى x=width */
  function text(str, o = {}) {
    const F = D[o.weight || 'عريض'], s = (o.size || 1000) / 1000, r = shape(str, F); let d = '';
    for (const it of r.items) { it.x += r.width; const at = ([q, dx, dy, k = 1]) => k === 1 ? move(q, it.x + dx, -dy, s) : move(move(q, 0, 0, k), it.x + dx, -dy, s);
      it.body = it.parts.filter(p => !p[4]).map(at).join(''); it.mark = it.parts.filter(p => p[4]).map(at).join(''); it.d = it.body + it.mark; d += it.d; }
    return { d, width: r.width * s, items: r.items, F };
  }
  root.Qistas = { text, letters: C, marks: MK, punct: P, weights: Object.keys(D), missing: s => [...new Set([...s].filter(c => !(C[c] || MK[c] || P[c] || NUM.test(c))))] };
  if (typeof module !== 'undefined') module.exports = root.Qistas;
})(typeof globalThis !== 'undefined' ? globalThis : window);
