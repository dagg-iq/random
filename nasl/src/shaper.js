/* نَصْل — التشكيل: يحوّل النص إلى أشكال موضعية متصلة ثم إلى مسار SVG واحد */
(function (root) {
  const { G, M, params } = root.NaslGlyphs, Pen = root.Pen;
  // الحرف: [الشكل الأساس، علامة، أعلى/أسفل، نوع الاتصال D=مزدوج R=يمين فقط U=لا يتصل]
  const C = {
    'ا': ['alef', , , 'R'], 'أ': ['alef', 'hamza', 1, 'R'], 'إ': ['alef', 'hamza', 0, 'R'], 'آ': ['alef', 'madda', 1, 'R'], 'ٱ': ['alef', , , 'R'],
    'ب': ['beh', 'dot1', 0, 'D'], 'ت': ['beh', 'dot2', 1, 'D'], 'ث': ['beh', 'dot3', 1, 'D'], 'پ': ['beh', 'dot3', 0, 'D'],
    'ن': ['noon', 'dot1', 1, 'D'], 'ي': ['yeh', 'dot2', 0, 'D'], 'ى': ['yeh', , , 'D'], 'ئ': ['yeh', 'hamza', 1, 'D'],
    'ج': ['jeem', 'dot1', 0, 'D'], 'ح': ['jeem', , , 'D'], 'خ': ['jeem', 'dot1', 1, 'D'], 'چ': ['jeem', 'dot3', 0, 'D'],
    'د': ['dal', , , 'R'], 'ذ': ['dal', 'dot1', 1, 'R'], 'ر': ['reh', , , 'R'], 'ز': ['reh', 'dot1', 1, 'R'], 'و': ['waw', , , 'R'], 'ؤ': ['waw', 'hamza', 1, 'R'],
    'س': ['seen', , , 'D'], 'ش': ['seen', 'dot3', 1, 'D'], 'ص': ['sad', , , 'D'], 'ض': ['sad', 'dot1', 1, 'D'], 'ط': ['tah', , , 'D'], 'ظ': ['tah', 'dot1', 1, 'D'],
    'ع': ['ain', , , 'D'], 'غ': ['ain', 'dot1', 1, 'D'], 'ف': ['feh', 'dot1', 1, 'D'], 'ق': ['qaf', 'dot2', 1, 'D'], 'ڤ': ['feh', 'dot3', 1, 'D'],
    'ك': ['kaf', , , 'D'], 'ل': ['lam', , , 'D'], 'م': ['meem', , , 'D'], 'ه': ['heh', , , 'D'], 'ة': ['heh', 'dot2', 1, 'R'], 'ء': ['hamza', , , 'U'], 'ـ': ['tatweel', , , 'D']
  };
  const H = { 'َ': 'fatha', 'ً': 'fathatan', 'ُ': 'damma', 'ٌ': 'dammatan', 'ِ': 'fatha', 'ٍ': 'fathatan', 'ْ': 'sukun', 'ّ': 'shadda', 'ٰ': 'alefk' }, LOW = 'ٍِ';
  const P = { ' ': 'space', '.': 'period', '،': 'comma', '؛': 'semi', ':': 'colon', '!': 'bang', '؟': 'quest', '٫': 'comma', '-': 'dash', '–': 'dash', '—': 'dash', '/': 'slash', '«': 'gr', '»': 'gl', '(': 'pr', ')': 'pl' };
  const AR = '٠١٢٣٤٥٦٧٨٩';
  const toothy = { beh: 1, noon: 1, yeh: 1 };

  function shape(text, p, o = {}) { // → عناصر مرتبة مع مواقعها (x يتناقص)
    text = text.replace(/الله(?![ا-ي])/g, 'اللّٰه').replace(/ل{2}(?=ه(?![ا-ي]))(?!ّ)/g, 'لل');
    const L = []; // تجميع الحركات مع حروفها
    for (const ch of text) { if (H[ch] && L.length) L[L.length - 1].m.push(ch); else if (ch === 'ـ' && L.length && L[L.length - 1].ch === 'ـ') L[L.length - 1].n++; else L.push({ ch, m: [], n: 1 }); }
    for (let i = 0; i < L.length - 1; i++) if (L[i].ch === 'ل' && 'اأإآ'.includes(L[i + 1].ch)) { L[i] = { ch: 'لا', a: L[i + 1].ch, m: [...L[i].m, ...L[i + 1].m] }; L.splice(i + 1, 1); }
    const info = L.map(l => l.ch === 'لا' ? ['lamalef', C[l.a][1], C[l.a][2], 'R'] : C[l.ch]);
    const out = []; let x = 0, run = 0; let edge = [null, null]; // آخر حافة يسرى لنقاط الأسفل/الأعلى [x, y0, y1]
    const W2 = { dot1: p.dot / 2, dot2: p.dot * 1.02 + 5, dot3: p.dot * .97 + 4, hamza: 100 };
    L.forEach((l, i) => {
      const c = info[i];
      if (!c) {
        // الأرقام تُكتب من اليسار: نجمع السلسلة
        if (/[0-9٠-٩٫]/.test(l.ch)) {
          if (i && /[0-9٠-٩٫]/.test(L[i - 1].ch)) return;
          let j = i, w = 0; const run = [];
          while (j < L.length && /[0-9٠-٩٫]/.test(L[j].ch)) { const n = AR.includes(L[j].ch) ? AR.indexOf(L[j].ch) : +L[j].ch; const g = (L[j].ch === '٫' ? G.comma : G['d' + n])(p); run.push({ g, n: L[j].ch }); w += g.adv; j++; }
          x -= w; let y = x; for (const r of run) { out.push({ ch: r.n, form: 'num', g: r.g, c: r.g.c, x: y, adv: r.g.adv }); y += r.g.adv; }
          return;
        }
        const g = G[P[l.ch] || 'space'](p); x -= g.adv; out.push({ ch: l.ch, form: 'p', g, c: g.c, x, adv: g.adv }); return;
      }
      const prev = i && info[i - 1] && info[i - 1][3] === 'D' && c[3] !== 'U', next = i < L.length - 1 && c[3] === 'D' && info[i + 1] && info[i + 1][3] !== 'U';
      const f = prev ? (next ? '_m' : '_f') : next ? '_i' : '';
      let base = c[0]; if (f === '_m' || f === '_i') { if (toothy[base]) base = 'beh'; if (base === 'qaf') base = 'feh'; }
      // الأسنان الحية: في تتابع الأسنان يعلو سنّ وينخفض جاره كما يفعل الخطاط
      let h; if (base === 'beh' && f === '_m' && o.alive !== false) {
        const near = k => info[k] && toothy[info[k][0]], nx = info[i + 1][0];
        run = near(i - 1) ? run + 1 : 0;
        h = nx === 'seen' || (near(i - 1) && run % 2 === 1) ? p.x * 1.17 : near(i + 1) ? p.x * .95 : p.x;
      } else if (base === 'beh' && f === '_i') run = 0;
      const g = base === 'tatweel' ? G.tatweel(p, l.n, o.wave) : (G[base + f] || G[base])(p, h);
      const cs = [...g.c]; let body = cs.length; // ما بعدها نقاط وحركات
      let T = [...(g.t || [g.adv / 2, p.x])], B = [...(g.b || [g.adv / 2, 0])];
      if (c[1]) {
        let [ax, ay] = c[2] ? (l.ch === 'لا' ? (g.ta || T) : T) : B; if (l.ch === 'لا' && !c[2]) ax = g.adv * .36;
        const gap = 34 + p.w * 10; ay += c[2] ? gap : -gap;
        const ms = M[c[1]](!c[2] && g.bs ? { ...p, dot: p.dot * g.bs } : p, ax, ay + (!c[2] && g.bs ? gap : 0), c[2]); cs.push(...ms);
        const ext = c[1] === 'dot3' ? p.dot * 1.95 : c[1] === 'hamza' ? 190 + p.w * 50 : p.dot; if (c[2]) T = [T[0], ay + ext]; else B = [B[0], ay - ext];
      }
      const dn = info[i - 1] && info[i - 1][2] ? info[i - 1][1] : info[i + 1] && info[i + 1][2] ? info[i + 1][1] : 0;
      if (l.m.length && dn) T[1] = Math.max(T[1], p.x + 50 + p.dot * (dn === 'dot3' ? 2 : 1));
      for (const h of l.m.sort((a, b) => (b === 'ّ') - (a === 'ّ'))) {
        const low = LOW.includes(h); const q = low ? [B[0], B[1] - 20] : [T[0], T[1] + 20];
        cs.push(...M[H[h]](p, q[0], q[1], !low)); if (!low) T[1] += h === 'ّ' ? 160 : 90;
      }
      // كاشف التصادم: يوسّع الوصلة بقدر الحاجة فقط كي لا تندمج نقاط الجارين
      let extra = 0; const side = c[2] ? 1 : 0, half = W2[c[1]];
      let cx, band; if (half) {
        cx = (side ? (l.ch === 'لا' ? g.ta : g.t)[0] : g.b[0]); const yy = side ? T[1] : B[1]; band = side ? [yy - p.dot * (c[1] === 'dot3' ? 2 : 1), yy] : [yy, yy + p.dot];
        const e = edge[side]; if (e && e[1] < band[1] - 20 && e[2] > band[0] + 20) extra = Math.max(0, x - g.adv + cx + half + 44 + p.w * 16 - e[0]);
      }
      if (extra > 0) { if (prev) { cs.unshift(root.NaslGlyphs.bar(p, g.adv - 2, g.adv + extra)); body++; } x -= extra; }
      // تقارب بصري: الأذيال (ر و) تنزل تحت جارها ما لم يكن نازلاً هو أيضاً
      if (i && !prev && info[i - 1]) {
        const pb = info[i - 1][0], low = /^(jeem|ain)$/.test(c[0]) && !next || /^(yeh|reh|waw)$/.test(c[0]) && !next || (c[1] && !c[2] && c[0] !== 'jeem');
        if (pb === 'reh' || pb === 'waw') x += c[1] && !c[2] ? -14 - p.w * 34 : low ? (c[0] === 'jeem' || c[0] === 'ain' ? -48 : -14) : 62; else if (pb === 'dal') x += 22; else if (pb === 'lamalef') x += 10;
      }
      x -= g.adv; if (half) edge[side] = [x + cx - half, ...band]; out.push({ ch: l.ch, form: (base + f), g, c: cs, body, x, adv: g.adv });
    });
    return { items: out, width: -x };
  }

  /* يُرجع {d, width, items}. المبدأ: الحافة اليمنى x=width */
  function text(str, o = {}) {
    const p = o.p || params(o.w, o), s = (o.size || 1000) / 1000, r = shape(str, p, o);
    const x0 = r.width; let all = '';
    for (const it of r.items) all += Pen.d(it.c, it.x + x0, 0, s);
    return { d: all, width: r.width * s, items: r.items.map(i => ({ ...i, x: i.x + x0 })), p };
  }
  // محارف لا يرسمها الخط بعد
  const missing = s => [...new Set([...s].filter(c => !(C[c] || H[c] || P[c] || /[0-9٠-٩٫]/.test(c))))];
  root.Nasl = { text, missing, shape, params, letters: C };
})(typeof globalThis !== 'undefined' ? globalThis : window);
