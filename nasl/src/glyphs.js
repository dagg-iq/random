/* نَصْل — رسم الحروف. الوحدة 1000. خط الأساس y=0. الدخول من اليمين x=adv والخروج من اليسار x=0. */
(function (root) {
  const { shape, hole, stroke, move } = root.Pen;
  const lerp = (a, b, t) => a + (b - a) * t;

  function params(w = .72, o = {}) {   // w: 0 نحيل … 1 أسود
    const c = o.contrast ?? .6;        // 0 متساوٍ … 1 تباين عالٍ
    const H = lerp(44, 172, w), V0 = lerp(42, 148, w);
    return {
      w, H, V: V0 * lerp(1.04, .9, c), T: lerp(H * .86, H * .3, c) + 4,
      asc: lerp(676, 694, w), x: lerp(360, 438, w), desc: -lerp(240, 268, w),
      k: o.cut ?? .5, g: lerp(1.04, 1.2, w * w * .6 + w * .4), dot: lerp(84, 164, w), J: H * lerp(1, .8, c)
    };
  }
  const G = {};
  const bar = (p, a, b, y = 0) => shape([[a, y], [b + 2, y], [b + 2, y + p.J], [a, y + p.J]]);

  // ——— الوحدات المشتركة ———
  // قمة مقطوعة بالشفرة: حافة يمنى حادة، وانسياب واسع جهة اليسار
  function tooth(p, xr, h, init, ex) { // ex = x الذي ينتهي عنده الوادي
    const { H, V, k, J } = p, xl = xr - V, R = Math.max(40, xl - (ex ?? 0)), c = Math.min(H * 1.04, h * .42), tall = h > p.x * 1.4;
    const mid = tall ? [[xr - V * .04, h * .5, 270]] : [], low = tall ? 270 : 273;
    const right = init ? [...mid, [xr, c, 270], [xr - c, 0, 180, null]] : [...mid, [xr, J, low, null], [xr, 0]];
    return shape([[xl - V * .05, h], [xr + V * .03, h - k * V * 1.08, null, tall ? 268 : 264], ...right, [xl - R, 0], [xl - R, J, null, 0], [xl, J + Math.min(R * 1.5, 50 + H * .9, h * .56), 89, null]]);
  }
  // صحن الباء: قاعدة مسطحة قوية تنتهي بنصل صاعد
  function plateEnd(p, x1, h = p.x - 4) {
    const { H, V, J } = p, t = V * .72;
    return shape([[x1 + 2, 0], [x1 + 2, J, null, 180], [t + 240, J, 180], [t + 4, h - t * .92, 102, null], [-6, h + 6, null, 280], [215, 0, 0, null]]);
  }
  // كأس النون: نازل عميق، سميك في القاع، رفيع عند الطرف
  function bowl(p, xr, top, o = {}) {
    const { H, V, k } = p, W = o.W ?? 460 * p.g, xl = xr - W, d = o.d ?? p.desc * .92, t = V * .7, ht = o.ht ?? 232, tall = top > p.x * 1.4, y1 = tall ? 190 : 120;
    return shape([[xr - V * 1.05, top], [xr + V * .03, top - k * V * 1.08, null, 267], [xr, y1 * .7, 270], [xr - W * .54, d, 180], [xl - 20, ht + 8, 99, null],
      [xl - 20 + t, ht - t * .8, null, 281], [xr - W * .55, d + H * 1.1, 0], [xr - V, y1, 90, null]]);
  }
  // رأس حلقي: محيط مشدود وعين على هيئة قطرة بزاوية حادة
  function ring(p, cx, y0, w, h, o = {}) {
    const { H, V } = p, rx = w / 2, cy = y0 + h * (o.c ?? .5), top = y0 + h, th = o.th ?? H * .8, tv = o.tv ?? V * .98, tb = o.tb ?? p.J;
    const a = cx - rx + tv, b = cx + rx - tv, yb = y0 + tb, yt = top - th;
    const out = o.peak
      ? shape([[cx + rx, cy, 270], [cx, y0, 180], [cx - rx, cy, 90], [cx - rx * .1, top + o.peak, 32, -38]])
      : shape([[cx + rx, cy, 270], [cx, y0, 180], [cx - rx, cy, 90], [cx, top, 0]]);
    const m = (yb + yt) / 2;
    return [out, hole([[a, yb, null, 90], [cx, yt, 0], [b, m, 270], [cx, yb, 180, null]])];
  }
  // ذيل الراء والواو: نصل يرفّ نحو اليسار
  function tail(p, xr, y, o = {}) {
    const { V, H } = p, L = o.L ?? 300, dy = o.dy ?? -212 - p.w * 14, x0 = xr - L;
    return shape([[xr, y, null, 269], [x0 - 4, dy, o.a ?? 176, null], [x0 + 40 + H * .1, dy + H * .5, null, 13], [xr - V * (o.in ?? 1), y, 88, null]]);
  }

  // ——— النقاط: مربع ورقيّ، زاويتان حادتان وزاويتان ملساوان ———
  function dot(p, cx, cy, s = p.dot) {
    const a = s / 2, q = s * .74, f = (x, y) => [cx + x + y * .05, cy + y - x * .17];
    return root.Pen.map(shape([[-a, a], [a - q, a, null, 0], [a, a - q, 270, null], [a, -a], [-a + q, -a, null, 180], [-a, -a + q, 90, null]]), f);
  }

  // ——— الألف ———
  const alefS = (p, x, h = p.asc, y = 0) => shape([[x - p.V * .05, h], [x + p.V * 1.03, h - p.k * p.V * 1.08, null, 268], [x + p.V * .96, h * .42, 270], [x + p.V, y, 271, null], [x + p.V * .03, y + p.V * .2, null, 89], [x + p.V * .04, h * .5, 90]]);
  G.alef = p => ({ adv: p.V + 84, c: [alefS(p, 42)], t: [42 + p.V / 2, p.asc], b: [42 + p.V / 2, 0] });
  G.alef_f = p => {
    const { H, V, J, k, asc } = p, x = 40, R = H * .5 + 64, a = x + V + R;
    return { adv: a, c: [shape([[x - V * .04, asc], [x + V * 1.03, asc - k * V * 1.08, null, 268], [x + V * .97, J + R * 1.15, 270], [a + 2, J, 0, null], [a + 2, 0], [x + H * 1.02, 0, null, 180], [x, H * 1.02, 90]])], t: [x + V / 2, asc], b: [x + V / 2, 0] };
  };

  // ——— الباء وأخواتها ———
  G.beh_m = (p, h = p.x) => { const a = p.V + 112 + p.H * .2, xr = a - 30; return { adv: a, c: [bar(p, 0, a), tooth(p, xr, h)], t: [xr - p.V / 2, h], b: [xr - p.V / 2, 0] }; };
  G.beh_i = (p, h = p.x) => { const xr = p.V + 82 + p.H * .2; return { adv: xr + 38, c: [tooth(p, xr, h, 1)], t: [xr - p.V / 2, h], b: [xr - p.V / 2 - 26, 0] }; };
  G.beh_f = p => { const a = 600 * p.g; return { adv: a, c: [plateEnd(p, a)], t: [a * .5, p.H + 60], b: [a * .5, 0] }; };
  G.beh = p => {
    const a = 690 * p.g, xr = a - 40;
    return { adv: a, c: [plateEnd(p, xr - p.V - 110), tooth(p, xr, p.x - 20, 1, xr - p.V - 130)], t: [a * .5, p.H + 60], b: [a * .5, 0] };
  };

  // ——— النون ———
  G.noon = p => { const W = 440 * p.g, a = W + 84; return { adv: a, c: [bowl(p, a - 42, p.x - 20)], t: [a * .5 - 6, p.x * .5 + 20], b: [a / 2, p.desc] }; };
  G.noon_f = p => { const W = 440 * p.g, xr = W + 40, a = xr + 40; return { adv: a, c: [bowl(p, xr, p.x), bar(p, xr - p.V / 2, a)], t: [xr - W / 2 - 4, p.x * .5 + 30], b: [xr - W / 2, p.desc] }; };

  // ——— الياء والألف المقصورة ———
  G.yeh = p => {
    const { H, V } = p, g = p.g, W = 560 * g, a = W + 62, t = V * .72, d = p.desc * .84, r = a - 34, e = r - 262 * g;
    return { adv: a, c: [shape([[r - 20, p.x - 34, null, 172], [e + 92, p.x - 58, 196], [e, 168, 268], [r - H * 1.44, -70 + H * .78, null, 205],
      [r - 300 * g, d + H * 1.05, 180], [22 + t, 212 - t * .8, 101, null], [22, 222, null, 279], [r - 300 * g, d, 0], [r, -36 + H * .1, 90], [e + V * 1.0, 168, 84], [e + 130, p.x - 58 - H * .84, 10], [r - 34, p.x - 44 - H * .78, 4, null]])],
      t: [W * .34, 200], b: [W * .48, d] };
  };
  G.yeh_f = p => {
    const { H, V } = p, g = p.g, d = p.desc * .9, W = 560 * g, t = V * .8, a = W + 30;
    return { adv: a, c: [
      shape([[a + 2, p.J], [a - 150 * g, p.J, null, 180], [a - 288 * g, H * .42, 250, null], [a - 40 * g - H * 1.28, -92 + H * .36, null, 204],
        [a - 340 * g, d + H * 1.05, 180], [18 + t, 186 - t * .8, 101, null], [18, 194, null, 279], [a - 340 * g, d, 0], [a - 40 * g, -76, 90], [a - 110 * g, 0, 158, null], [a + 2, 0]])
    ], t: [W * .45, 200], b: [W * .45, d] };
  };

  // ——— الجيم ———
  function jHead(p, xr, conn) { // ذراع مائلة بمنقار، رأسها شفرة
    const { H, V, J } = p, y = p.x + 30, th = H * .96;
    const r = conn ? [[xr + 32, J, -16, null], [xr + 32, 0]] : [[xr, H * .64, 269], [xr - H * .8, 0, 180, null]];
    return shape([[16, y - th - 2], [44, y + 26, null, -48], [128, y - 14, -4], [xr - 120, y - 120, -40], ...r, [0, 0], [0, J], [xr + 26 - H * 1.96, J, null, 134], [128, y - th - 10, 178]]);
  }
  G.jeem_i = p => { const xr = 420 * p.g; return { adv: xr + 34, c: [jHead(p, xr)], t: [xr * .44, p.x + 22], b: [xr * .44, 0] }; };
  G.jeem_m = p => { const xr = 400 * p.g; return { adv: xr + 30, c: [jHead(p, xr, 1)], t: [xr * .44, p.x + 22], b: [xr * .44, 0] }; };
  function cupN(p, xl, xe, s, e) { // تجويف الجيم والعين: من e (الداخل) إلى s (الخارج)
    const { H, V } = p, d = p.desc * 1.34, m = xl + (xe - xl) * .52;
    return [e, [xl + V * 1.1, d * .3, 270], [m + 14, d + H * 1.06, 0], [xe + 8, d + 92 + H * .36, 20, null], [xe + 24, d + 78, null, 204], [m, d, 180], [xl, d * .36, 90], s];
  }
  G.jeem = p => {
    const { H } = p, a = 560 * p.g, xr = a - 30, y = p.x + 10;
    return { adv: a, c: [shape([[34, y - H * .98], [62, y + 34, null, -46], [150, y - 6, -3], [xr + 4, y + 10, 5, null], ...cupN(p, 32, xr + 2, [224 * p.g, y - H * 1.0, 42, null], [xr - 34, y - H * .74, null, 196])])], t: [a * .46, y + 14], b: [a * .6, -8], bs: .84 };
  };
  G.jeem_f = p => {
    const { H, J } = p, xr = 430 * p.g, a = xr + 96, y = p.x + 30;
    return { adv: a, c: [shape([[56, y - H * .98], [84, y + 26, null, -48], [168, y - 14, -4], [xr - 90, y - 124, -42], [a + 2, J, -10, null], [a + 2, 0, null, 180], ...cupN(p, 30, a - 20, [xr - 168, J + 18, 50, null], [a - 40, 0, null, 188]), [174, y - H - 14, 178]])], t: [xr * .5, y], b: [a * .56, -14], bs: .84 };
  };

  // ——— الدال والذال ———
  const dalC = (p, xr, conn) => {
    const { H, V, k, J } = p, h = p.x + 64, tx = xr - 232 * p.g;
    return shape([[tx - V * .3, h], [tx + V * .55, h - k * V * .8, null, 322], [xr, H * 1.15, 270], [xr - H * 1.1, 0, 180, null], [8, 0], [26, J, null, 0], [xr - V - 66, J, 0], [xr - V * 1.02, J + 58, 92], [tx - V * .62, h - V * .92, 152, null]]);
  };
  G.dal = p => { const xr = 372 * p.g; return { adv: xr + 38, c: [dalC(p, xr)], t: [xr * .48, p.x + 60], b: [xr / 2, 0] }; };
  G.dal_f = p => { const xr = 362 * p.g, a = xr + 34; return { adv: a, c: [dalC(p, xr), bar(p, xr - p.H, a)], t: [xr * .48, p.x + 60], b: [xr / 2, 0] }; };

  // ——— الراء والواو ———
  G.reh = p => {
    const { V, k } = p, xr = 300 * p.g - 20, h = p.x - 60;
    return { adv: xr + 38, c: [shape([[xr - V * 1.05, h], [xr + V * .03, h - k * V * 1.08, null, 264], [xr, 60, 271, null], [xr - V, 60, null, 90]]), tail(p, xr, 62, { L: xr + 24 })], t: [xr - V * .5 - 10, h + 6], b: [xr - 150, -200] };
  };
  G.reh_f = p => {
    const { V, k, H } = p, xr = 300 * p.g - 20, h = p.x - 20, a = xr + 34;
    return { adv: a, c: [shape([[xr - V * 1.05, h], [xr + V * .03, h - k * V * 1.08, null, 264], [xr, 60, 271, null], [xr - V, 60, null, 90]]), bar(p, xr - V / 2, a), tail(p, xr, 62, { L: xr + 24 })], t: [xr - V * .5 - 10, h + 6], b: [xr - 150, -200] };
  };
  const wawC = (p, xr) => [...ring(p, xr - 150 * p.g, 0, 300 * p.g, p.x - 12), tail(p, xr, (p.x - 12) * .5, { L: xr + 16, in: .8 })];
  G.waw = p => { const xr = 345 * p.g; return { adv: xr + 38, c: wawC(p, xr), t: [xr - 150 * p.g, p.x], b: [xr - 150, -200] }; };
  G.waw_f = p => { const xr = 335 * p.g, a = xr + 32; return { adv: a, c: [...wawC(p, xr), bar(p, xr - p.V, a)], t: [xr - 150 * p.g, p.x], b: [xr - 150, -200] }; };

  // ——— السين ———
  const SG = p => p.V + 84 + p.H * .08;
  function teeth(p, xr, init, h = p.x - 30) {
    const s = SG(p), e = xr - 3 * s;
    return { c: [tooth(p, xr, h, init, xr - s - 6), tooth(p, xr - s, h - 6, 0, xr - 2 * s - 6), tooth(p, xr - 2 * s, h + 22, 0, Math.max(0, e))], s };
  }
  const seenW = p => SG(p) * 2 + p.V + 82 + p.H * .2;
  G.seen_i = p => { const xr = seenW(p), t = teeth(p, xr, 1); return { adv: xr + 36, c: [bar(p, 0, xr - p.H), ...t.c], t: [xr - t.s - p.V / 2, p.x], b: [xr - t.s - p.V / 2, 0] }; };
  G.seen_m = p => { const xr = seenW(p), t = teeth(p, xr), a = xr + 34; return { adv: a, c: [bar(p, 0, a), ...t.c], t: [xr - t.s - p.V / 2, p.x], b: [xr - t.s - p.V / 2, 0] }; };
  const seenTail = (p, init) => {
    const s = SG(p), W = 420 * p.g, xb = W + 36, xr = xb + 2 * s, a = xr + (init ? 40 : 34);
    return { adv: a, c: [tooth(p, xr, p.x - 30, init, xr - s - 6), tooth(p, xr - s, p.x - 36, 0, xb - 6), bar(p, xb - p.V / 2, init ? xr - p.H : a), bowl(p, xb, p.x - 12, { W })], t: [xr - s - p.V / 2, p.x], b: [xb - W / 2, p.desc] };
  };
  G.seen = p => seenTail(p, 1); G.seen_f = p => seenTail(p, 0);

  // ——— الصاد والطاء ———
  function loop(p, xl, xr, conn, h = p.x + 8) { // لوزة ممتدة، رأسها الأيسر حاد
    const { H, V } = p, w = xr - xl, xm = xl + w * .6, r = w * .34;
    const o = [[xl - 10, 0], [xl - 10, p.J], [xl + w * .2, H + 62, 42], [xm, h, 0], [xr, h * .5, 270], [xr - r, 0, 180, null]];
    return [shape(o), hole([[xl + w * .2 + 12, H, null, 40], [xm, h - H * .9, 0], [xr - V, (H + h - H * .9) / 2, 270], [xr - r - 20, H, 180, null]])];
  }
  G.sad_i = p => { const xl = p.V + 82 + p.H * .2, xr = xl + 440 * p.g; return { adv: xr + 36, c: [bar(p, 0, xl + 30), tooth(p, xl, p.x - 34, 0, 0), ...loop(p, xl - 6, xr)], t: [xl + 250 * p.g, p.x + 8], b: [xl + 200, 0] }; };
  G.sad_m = p => { const g = G.sad_i(p); g.adv -= 6; g.c.push(bar(p, g.adv - 190, g.adv)); return g; };
  const sadTail = (p, conn) => {
    const W = 420 * p.g, xb = W + 36, xr = xb + 425 * p.g, a = xr + (conn ? 30 : 36);
    return { adv: a, c: [bowl(p, xb, p.x - 34, { W }), bar(p, xb - p.V / 2, xb + 40), ...loop(p, xb - 6, xr), ...(conn ? [bar(p, xr - 160, a)] : [])], t: [xb + 250 * p.g, p.x + 8], b: [xb - W / 2, p.desc] };
  };
  G.sad = p => sadTail(p, 0); G.sad_f = p => sadTail(p, 1);
  const tahC = (p, conn, exit) => {
    const { V, H, k } = p, xs = V + 96, xr = xs + 420 * p.g, a = xr + (conn ? 30 : 36);
    return { adv: a, c: [shape([[xs - V * 1.05, p.asc], [xs + V * .03, p.asc - k * V * 1.08, null, 268], [xs - V * .03, p.asc * .45, 270], [xs, H / 2, 271, null], [xs - V, H / 2, null, 90]]), exit ? bar(p, 0, xs + 30) : shape([[18, 0], [36, p.J], [xs + 30, p.J], [xs + 30, 0]]), ...loop(p, xs - 20, xr), ...(conn ? [bar(p, xr - 160, a)] : [])], t: [xs + 190 * p.g, p.x + 8], b: [xs + 150, 0] };
  };
  G.tah = p => tahC(p, 0, 0); G.tah_f = p => tahC(p, 1, 0); G.tah_i = p => tahC(p, 0, 1); G.tah_m = p => tahC(p, 1, 1);

  // ——— العين ———
  const ainArc = (p, x) => { // قوس العين العلوي من الطرف حتى القاع
    const { H, V } = p, h = p.x + 26;
    return { out: [[x + 268, h - 26, null, 160], [x + 160, h, 182], [x, h * .58, 270]], in: [[x + V * 1.02, h * .58, 90], [x + 172, h - H * .88, 2], [x + 236, h - H * .9 - 22, -20, null]] };
  };
  G.ain_i = p => {
    const { H, J } = p, x = 84, a = x + 330 * p.g, q = ainArc(p, x);
    return { adv: a + 18, c: [shape([...q.out, [x + 66, J, -58, null], [0, J], [0, 0], [a - 40, 0], [a, H * 1.12, null, 184], [x + 190, H * 1.06, 180], ...q.in])], t: [x + 150, p.x + 24], b: [x + 140, 0] };
  };
  function ainHead(p, x, w) { // عقدة العين الوسطى: شفرتان متقابلتان وعين مثلثة
    const { H, V, J } = p, h = p.x + 18, m = x + w / 2;
    return [shape([[x, h + 4, null, -12], [m, h - 14, 0], [x + w, h + 4, 12, null], [m + w * .27, J, 262, null], [m + w * .27, 0], [m - w * .27, 0], [m - w * .27, J, null, 98]]),
      hole([[m - w * .5 + V * 1.05, h - H * .86], [m + w * .5 - V * 1.05, h - H * .86], [m, J * 1.02]])];
  }
  G.ain_m = p => { const w = 290 * p.g + p.V * .2, a = w + 60; return { adv: a, c: [bar(p, 0, a), ...ainHead(p, 30, w)], t: [a / 2, p.x + 20], b: [a / 2, 0] }; };
  G.ain = p => {
    const { H } = p, a = 510 * p.g, x = 82, q = ainArc(p, x), xr = a - 34;
    return { adv: a, c: [shape([...q.out, [x + 84, 62, -54, null], ...cupN(p, 30, xr + 6, null, null).slice(1, -1).reverse().map(n => n.length === 4 ? [n[0], n[1], ...(n[2] == null ? [n[3] + 180, null] : [null, n[2] + 180])] : [n[0], n[1], n[2] + 180]), [xr - 30, 34, 12, null], [xr, H * 1.2 + 20, null, 186], [x + 200, H * 1.1 + 14, 180], ...q.in])], t: [x + 150, p.x + 24], b: [a / 2, p.desc] };
  };
  G.ain_f = p => {
    const { J } = p, w = 290 * p.g + p.V * .2, x = 116, a = x + w + 40, m = x + w / 2;
    return { adv: a, c: [...ainHead(p, x, w), bar(p, m, a), shape([...cupN(p, 30, a - 6, [m - w * .24, J + 20, 48, null], [m + w * .3, 0, null, 190]), [m + w * .2, J + 20]])], t: [m, p.x + 20], b: [a / 2, p.desc] };
  };

  // ——— الفاء والقاف ———
  const RW = p => 322 * p.g;
  G.feh_i = p => { const xr = RW(p) + 60; return { adv: xr + 34, c: [...ring(p, xr - RW(p) / 2, 0, RW(p), p.x + 34), bar(p, 0, xr - RW(p) / 2)], t: [xr - RW(p) / 2, p.x + 36], b: [xr - RW(p) / 2, 0] }; };
  G.feh_m = p => { const w = RW(p) * .98, a = w + 84; return { adv: a, c: [...ring(p, a / 2, 0, w, p.x + 30), bar(p, 0, a)], t: [a / 2, p.x + 32], b: [a / 2, 0] }; };
  G.feh_f = p => { const a = 650 * p.g, w = RW(p) * .98; return { adv: a, c: [plateEnd(p, a), ...ring(p, a - 40 - w / 2, 0, w, p.x + 30)], t: [a - 40 - w / 2, p.x + 32], b: [a / 2, 0] }; };
  G.feh = p => { const a = 720 * p.g, w = RW(p), y = 44; return { adv: a, c: [plateEnd(p, a - 40 - w / 2), ...ring(p, a - 38 - w / 2, 0, w, p.x + 60)], t: [a - 38 - w / 2, p.x + 62], b: [a / 2, 0] }; };
  const qafT = (p, conn) => {
    const w = RW(p), W = 470 * p.g, xr = W + 40, a = xr + (conn ? 34 : 38), h = p.x + 10;
    return { adv: a, c: [...ring(p, xr - w / 2, 0, w, h), shape([[xr, h / 2, null, 270], [xr, 20, 270], [xr - W * .54, p.desc * .96, 180], [xr - W - 20, 240, 99, null], [xr - W - 20 + p.V * .7, 232 - p.V * .56, null, 281], [xr - W * .55, p.desc * .96 + p.H * 1.1, 0], [xr - p.V, 30, 90], [xr - p.V, h / 2, 90, null]]), ...(conn ? [bar(p, xr - p.V, a)] : [])], t: [xr - w / 2, h + 4], b: [xr - W / 2, p.desc] };
  };
  G.qaf = p => qafT(p, 0); G.qaf_f = p => qafT(p, 1);

  // ——— الكاف واللام ———
  const kafI = (p, conn) => {
    const { H, V, J, asc } = p, xr = 420 * p.g, a = xr + 32, xl = 86, ym = p.x + 84, ax = xl + V * 1.14;
    return { adv: a, c: [
      shape([[xr - 30, asc + 24], [xr + 2, asc - H * .86], [ax, ym - 30, 218, 308], ...(conn ? [[xr + 34, J, -26, null], [xr + 34, 0]] : [[xr, H * .9, 270], [xr - H * .9, 0, 180, null]]),
        [0, 0], [0, J], [xr + 30 - H * 1.76, J, null, 136], [xl - 6, ym - 20, 90], [xl + 56, ym + 84, 38, null]])
    ], t: [xr * .5, asc], b: [xr / 2, 0] };
  };
  G.kaf_i = p => kafI(p, 0); G.kaf_m = p => kafI(p, 1);
  const kafMark = (p, x, y) => { // الكاف الصغيرة: نصلان
    const q = 26 + p.H * .42, h = p.x - p.J - 6;
    return shape([[x + 118, y + h, null, 196], [x + 12, y + h * .6, 268], [x + 70, y + h * .36, 330, null], [x - 18, y + h * .16], [x - 8, y + h * .16 - q], [x + 158, y + h * .28 - q * .55], [x + 150, y + h * .28 + q * .5, null, 168], [x + 12 + q * 1.05, y + h * .64, 90], [x + 128, y + h - q * .9, 18, null]]);
  };
  G.kaf = p => { const a = 640 * p.g, xr = a - 40; return { adv: a, c: [plateEnd(p, xr - p.V - 110, p.x - 20), tooth(p, xr, p.asc, 1, xr - p.V - 130), kafMark(p, a * .37, p.J + 84 - p.w * 6)], t: [a / 2, p.asc], b: [a / 2, 0] }; };
  G.kaf_f = p => { const a = 620 * p.g, xr = a - 36; return { adv: a, c: [plateEnd(p, a, p.x - 20), tooth(p, xr, p.asc, 0, xr - p.V - 130), kafMark(p, a * .37, p.J + 84 - p.w * 6)], t: [a / 2, p.asc], b: [a / 2, 0] }; };
  G.lam_i = p => { const g = G.beh_i(p, p.asc); return g; };
  G.lam_m = p => G.beh_m(p, p.asc);
  G.lam = p => { const W = 420 * p.g, a = W + 84; return { adv: a, c: [bowl(p, a - 42, p.asc, { W })], t: [a / 2, p.asc], b: [a / 2, p.desc] }; };
  G.lam_f = p => { const W = 420 * p.g, xr = W + 40, a = xr + 34; return { adv: a, c: [bowl(p, xr, p.asc, { W }), bar(p, xr - p.V / 2, a)], t: [xr / 2, p.asc], b: [a / 2, p.desc] }; };
  const la = (p, conn) => {
    const { H, V, J, asc, k } = p, xr = 450 * p.g, a = xr + (conn ? 34 : 40), bx = xr - 292 * p.g;
    return { adv: a, c: [
      shape([[xr - V * 1.05, asc], [xr + V * .03, asc - k * V * 1.08, null, 266], [xr - V * .05, asc * .45, 270], ...(conn ? [[xr, J, 271, null], [a + 2, J], [a + 2, 0]] : [[xr, H * 1.1, 270]]), [xr - (conn ? 0 : H * 1.1), 0, conn ? null : 180, null], [bx + 20, 0, null, 180], [bx - 34, H * .5, 112], [30 - V * .04, asc - 6, 106, null],
        [30 + V * 1.05, asc - 6 - k * V * 1.08, null, 286], [bx + V * .9, H + 40, 284], [bx + V * .9 + 54, H * .98, 0], [xr - V - 48, H * .98, 0], [xr - V, H + 84, 90], [xr - V * 1.0, asc * .5, 90]])
    ], t: [60, asc], b: [a / 2, 0], ta: [64, asc] };
  };
  G.lamalef = p => la(p, 0); G.lamalef_f = p => la(p, 1);

  // ——— الميم ———
  const MW = p => 292 * p.g;
  G.meem_i = p => { const w = MW(p), xr = w + 56; return { adv: xr + 34, c: [...ring(p, xr - w / 2, 0, w, p.x - 14), bar(p, 0, xr - w / 2)], t: [xr - w / 2, p.x], b: [xr - w / 2, 0] }; };
  G.meem_m = p => { const w = MW(p) * .98, a = w + 76; return { adv: a, c: [...ring(p, a / 2, 0, w, p.x - 14), bar(p, 0, a)], t: [a / 2, p.x], b: [a / 2, 0] }; };
  const meemT = (p, conn) => {
    const { V, H, k } = p, w = MW(p), xl = 40, xr = xl + w + 70, a = xr + (conn ? 34 : 38);
    return { adv: a, c: [...ring(p, xr - w / 2, 0, w, p.x - 14), shape([[xr - w / 2, 0], [xr - w / 2, p.J], [xl + H * .9, p.J, null, 180], [xl, H * .1, 270, null], [xl, p.desc - 20 + k * V], [xl + V, p.desc - 20], [xl + V, -44, null, 90], [xl + V + 46, 0, 0, null]]), ...(conn ? [bar(p, xr - w / 2, a)] : [])], t: [xr - w / 2, p.x], b: [xl + 50, p.desc] };
  };
  G.meem = p => meemT(p, 0); G.meem_f = p => meemT(p, 1);

  // ——— الهاء ———
  G.heh = p => { const w = 330 * p.g, a = w + 76; return { adv: a, c: ring(p, a / 2, 0, w, p.x - 6, { peak: 44 }), t: [a / 2, p.x + 46], b: [a / 2, 0] }; };
  G.heh_f = p => { const w = 310 * p.g, a = w + 70; return { adv: a, c: [...ring(p, 34 + w / 2, 0, w, p.x - 6, { peak: 52 }), bar(p, 34 + w / 2, a)], t: [34 + w / 2 - 6, p.x + 52], b: [a / 2, 0] }; };
  G.heh_i = p => {
    const { H, V, J } = p, x = 56, W = 520 * p.g, xr = x + W, h = p.x + 108, a = xr + 34, q = H * .86, n = V * .74;
    const P1 = [x + W * .4, h - 14 - q], P3 = [P1[0] - n * .62, P1[1] - n * .66], bx = xr - W * .33;
    return { adv: a, c: [bar(p, 0, x + W * .6),
      shape([[x + 4, h + 28, null, -28], [x + W * .3, h - 12, -6], [xr, h * .44, 270], [x + W * .58, 0, 180], [x, J + 56, 90], [P3[0] - n * .7, P3[1] + n * .48, 40, null], [x - 18, h - q * .96]]),
      hole([[...P1, null, -8], [xr - V, h * .43, 270], [bx, J, 180, null], [bx - 4, J, null, 99], [P1[0], P1[1], 138, null]].slice(0, 4).concat([[P1[0] - 1, P1[1] - 1, 140, null]])),
      hole([[x + V * .95, J, null, 86], [...P3, 34, -44], [bx - n * 1.02, J, 277, null]])
    ], t: [x + W / 2, h], b: [x + W / 2, 0] };
  };
  G.heh_m = p => {
    const { H, V } = p, w = 320 * p.g, a = w + 70, c = a / 2;
    return { adv: a, c: [bar(p, 0, a), ...ring(p, c, 0, w, p.x + 24), ...ring(p, c, p.desc * .92, w * .96, -p.desc * .92 + H, { th: H, tb: H * .9 })], t: [c, p.x + 26], b: [c, p.desc] };
  };

  // ——— الهمزة والحركات ———
  const hamzaC = (p, x, y, s) => { // x مركز
    const u = s / 2, q = Math.min(p.H * .8, s * .3);
    return shape([[x + u * .56, y + s * .98, null, 190], [x - u * .74, y + s * .64, 268], [x - u * .12, y + s * .3, -32, null], [x - u, y + s * .08], [x - u * .9, y + s * .08 - q], [x + u, y + s * .34 - q * .55], [x + u * .88, y + s * .34 + q * .42, null, 166], [x - u * .74 + q * 1.12, y + s * .64, 92], [x + u * .68, y + s * .98 - q, 14, null]]);
  };
  G.hamza = p => { const s = 300 * p.g; return { adv: s + 70, c: [hamzaC(p, s / 2 + 35, 50, s)], t: [s / 2, 340], b: [s / 2, 0] }; };
  const slash = (p, x, y, w, t) => shape([[x - w / 2, y - w * .17], [x + w / 2, y + w * .17], [x + w / 2 - t * .1, y + w * .17 + t], [x - w / 2 - t * .1, y - w * .17 + t]]);
  const M = {}; // علامات: تُرسم حول (x,y) أعلى أو أسفل
  const mt = p => 22 + p.w * 26;
  M.dot1 = (p, x, y, up) => [dot(p, x, y + (up ? 1 : -1) * p.dot / 2)];
  M.dot2 = (p, x, y, up) => { const s = p.dot * .96, e = s * .56 + 5; return [dot(p, x + e, y + (up ? 1 : -1) * s / 2, s), dot(p, x - e, y + (up ? 1 : -1) * s / 2, s)]; };
  M.dot3 = (p, x, y, up) => { const s = p.dot * .92, e = s * .55 + 4, v = (up ? 1 : -1); return [dot(p, x + e, y + v * s / 2, s), dot(p, x - e, y + v * s / 2, s), dot(p, x + 4, y + v * (s * 1.5 + 24), s)]; };
  M.hamza = (p, x, y, up) => { const s = 168 + p.w * 50; return [hamzaC(p, x, up ? y + s * .2 : y - s * .88, s)]; };
  M.madda = (p, x, y) => { const t = mt(p) * 1.15, w = 128; return [shape([[x - w, y + 18, null, 62], [x - w * .42, y + 34 + t, 0], [x + w * .42, y + 22 + t, 0], [x + w * 1.05, y + 56 + t, 52, null], [x + w * .5, y + 22, 184], [x - w * .36, y + 34, 180], [x - w * .8, y + 6, 222, null]])]; };
  M.fatha = (p, x, y, up) => [slash(p, x, y + (up ? 30 : -30 - mt(p)), 170, mt(p))];
  M.fathatan = (p, x, y, up) => [slash(p, x, y + (up ? 30 : -30 - mt(p)), 170, mt(p)), slash(p, x, y + (up ? 62 : -62 - mt(p)) + (up ? 1 : -1) * mt(p), 170, mt(p))];
  M.damma = (p, x, y) => { const t = mt(p) * .95, q = { ...p, H: t, V: t }, c = x + 10, w = 84 + t; return [...ring(q, c, y + 46, w, 76 + t, { th: t, tb: t, tv: t }), shape([[c + w / 2, y + 84 + t / 2, null, 268], [x - 84, y + 6, 182, null], [x - 70, y + 10 + t * .7, null, 12], [c + w / 2 - t, y + 84 + t / 2, 86, null]])]; };
  M.dammatan = (p, x, y) => [...M.damma(p, x + 62, y), ...M.damma(p, x - 78, y + 14)];
  M.alefk = (p, x, y) => { const t = mt(p) * .95; return [shape([[x - t * .5, y + 170], [x + t * .55, y + 170 - t * .5], [x + t * .5, y], [x - t * .4, y + t * .2]])]; };
  M.sukun = (p, x, y) => { const t = mt(p) * .9; return ring({ ...p, H: t, V: t }, x, y + 20, 112 + t * .6, 108 + t * .6); };
  M.shadda = (p, x, y) => { const t = mt(p), g = 62 + t * .5, h = 104, c = y + 14; const o = [[x - g - t / 2, c + h + 16], [x - g + t / 2, c + h + 16 - t * .5]];
    for (const i of [0, 1]) { const b = x + g * i; o.push([b - g + t / 2, c + t * 1.3, null, 274], [b - g / 2, c + t * .9, 0], [b - t / 2, c + h * .6, 86, null], [b - t / 2, c + h], [b + t / 2, c + h - t * .5]); }
    o.push([x + g + t / 2, c + t * 1.1, null, 270], [x + g - t * .7, c, 180, null], [x - g - t / 2, c, 180, null]);
    return [shape(o)]; };

  // ——— الأرقام والترقيم ———
  const N = p => ({ S: p.V, h: 560 + p.w * 20, t: p.H * .92 });
  G.d0 = p => { const s = p.dot * 1.12; return { adv: s + 110, c: [dot(p, s / 2 + 55, 255, s)] }; };
  G.d1 = p => { const { S, h } = N(p); return { adv: S + 120, c: [shape([[40, h], [40 + S, h - p.k * S], [66 + S, 0], [66, 0]])] }; };
  // ٢ و٣: ساق واحدة وأودية متتابعة في محيط واحد
  const valley = (p, W, n) => {
    const { S, h, t } = N(p), x0 = 40 + S, w = (W + 40 - x0) / n, lo = h - 126, o = [[36, h], [x0, h - p.k * S, null, 285]];
    for (let i = 0; i < n; i++) { const b = x0 + w * (i + 1); o.push([b - w * .5 - S * .18, lo, 0], [b - S * .74, h + 4, 82, null], [b, h + 4 - p.k * S * .74, null, i < n - 1 ? 282 : 265]); }
    o.push([W + 40 - w * .46, lo - t, 180], [76 + S, h - 150 - t * .86, 184, null], [78 + S, 0], [78, 0, null, 93]);
    return { adv: W + 76, c: [shape(o)] };
  };
  G.d2 = p => valley(p, 350 * p.g, 1);
  G.d3 = p => valley(p, 510 * p.g, 2);
  G.d4 = p => { const { S, h, t } = N(p), W = 320 * p.g, m = h * .53; return { adv: W + 74, c: [shape([[W + 10, h - t * .1 + 8, null, 176], [70, h * .76, 268], [150 + S * .2, m + 4, -10, null], [150 + S * .2, m - 10, null, 180], [40, h * .25, 270], [W + 30, 0, -4, null], [W + 20, t, null, 174], [40 + S, h * .27, 88], [W - 10, m - t * .45, 8, null], [W - 10, m + t * .45, null, 176], [70 + S, h * .75, 92], [W + 6, h - t, 4, null]])] }; };
  G.d5 = p => { const w = 400 * p.g, h = 430 + p.w * 20; return { adv: w + 76, c: ring(p, w / 2 + 38, 0, w, h, { peak: 60, th: p.H * .9, tb: p.H * .96 }) }; };
  G.d6 = p => { const { S, h, t } = N(p), W = 320 * p.g; return { adv: W + 76, c: [shape([[30, h + 10], [60, h - t * .9 + 10, null, 350], [W - S + 24, h - t - 20, -2, null], [W - S + 30, 0], [W + 34, 0], [W + 34, h], [140, h - 14, 176]])] }; };
  G.d7 = p => { const { S, h } = N(p), W = 440 * p.g; return { adv: W + 76, c: [shape([[30, h], [30 + S, h - p.k * S], [W / 2 + 38, 150, null], [W + 46 - S, h - p.k * S * .2 - 20], [W + 46, h], [W / 2 + 38 + S * .46, 0], [W / 2 + 38 - S * .46, 0]])] }; };
  G.d8 = p => { const { S, h } = N(p), W = 440 * p.g; return { adv: W + 76, c: [shape([[W / 2 + 38 - S * .46, h], [W / 2 + 38 + S * .46, h], [W + 46, 0], [W + 46 - S, 0], [W / 2 + 38, h - 150 - S * .2], [30 + S, 0], [30, 0]])] }; };
  G.d9 = p => { const { S, h } = N(p), w = 310 * p.g, xr = w + 36; return { adv: xr + 40, c: [...ring(p, xr - w / 2, h - p.x + 6, w, p.x - 6), shape([[xr - S, h - p.x * .5], [xr, h - p.x * .5], [xr + 8, 0], [xr + 8 - S, 0]])] }; };
  G.period = p => ({ adv: p.dot + 76, c: [dot(p, p.dot / 2 + 38, p.dot * .5)] });
  G.colon = p => ({ adv: p.dot + 76, c: [dot(p, p.dot / 2 + 38, p.dot * .5), dot(p, p.dot / 2 + 38, p.dot * .5 + 250)] });
  const comma = (p, x, y) => shape([[x + p.dot * .86, y + 200 + p.dot * .5, null, 190], [x, y + p.dot * .45, 262], [x + p.dot * .6, y, -14], [x + p.dot * 1.1, y + p.dot * .55, 90], [x + p.dot * .72, y + p.dot * .98, 176], [x + p.dot * .9, y + 160 + p.dot * .5, 50, null]]);
  G.comma = p => ({ adv: p.dot * 1.1 + 70, c: [comma(p, 34, 0)] });
  G.semi = p => ({ adv: p.dot * 1.1 + 70, c: [comma(p, 34, p.dot + 34), dot(p, 34 + p.dot * .55, p.dot * .5)] });
  G.bang = p => ({ adv: p.V + 90, c: [dot(p, p.V / 2 + 45, p.dot * .5), shape([[40, p.asc], [50 + p.V, p.asc - p.k * p.V], [45 + p.V * .8, p.dot + 46], [45 + p.V * .2, p.dot + 46]])] });
  G.quest = p => { const { H, V, asc } = p, W = 320 * p.g, x = 40; return { adv: W + 80, c: [dot(p, x + W * .5, p.dot * .5), shape([[x + W, asc - 130, null, 110], [x + W * .46, asc, 180], [x, asc - 170, 270], [x + W * .5 - V * .1, p.dot + 130, -60], [x + W * .5 + V * .1, p.dot + 62, 270, null], [x + W * .5 + V, p.dot + 62 - V * .4, null, 90], [x + V + 10, asc - 180, 100], [x + W * .46, asc - H, 0], [x + W - V * .82, asc - 190, 290, null]])] }; };
  G.dash = p => ({ adv: 420, c: [bar(p, 40, 380, 150)] });
  G.slash = p => ({ adv: 360, c: [shape([[20, -80], [20 + p.V * .8, -80], [340, p.asc], [340 - p.V * .8, p.asc]])] });
  const gu = (p, x, f) => { const t = p.V * .8, W = 130; return shape([[x + W * f, 60], [x + W * f + t * f, 60], [x + t * f, 230], [x + W * f + t * f, 400], [x + W * f, 400], [x, 230]]); };
  G.gl = p => ({ adv: 300 + p.V, c: [gu(p, 30, 1), gu(p, 150 + p.V * .3, 1)] });
  G.gr = p => ({ adv: 300 + p.V, c: [gu(p, 270 + p.V, -1), gu(p, 150 + p.V * .7, -1)] });
  const par = (p, f) => { const t = p.V * .85, x = f > 0 ? 40 : 240; return shape([[x + 180 * f, asc2(p), null, f > 0 ? 220 : 320], [x, 280, 270], [x + 180 * f, -160, f > 0 ? -40 : 220, null], [x + 180 * f + t * .4 * f, -110, null, f > 0 ? 140 : 40], [x + t * f, 280, 90], [x + 180 * f + t * .4 * f, asc2(p) - 50, f > 0 ? 40 : 140, null]]); };
  const asc2 = p => p.asc;
  G.pl = p => ({ adv: 290, c: [par(p, 1)] }); G.pr = p => ({ adv: 290, c: [par(p, -1)] });
  G.space = p => ({ adv: 205 + p.w * 15, c: [] });
  // كشيدة الموج: تنخفض وترقّ في وسطها ثم تعود، فلا تبدو خطاً ميتاً
  G.tatweel = (p, n = 1, wave = 1) => {
    const w = 130 * n + 20, k = Math.max(0, Math.min(64, (w - 260) * .11)) * wave, m = w * .5;
    return { adv: w, c: [shape([[0, p.J, null, 0], [m, p.J - k * 1.05, 0], [w + 2, p.J, 0, null], [w + 2, 0, null, 180], [m, -k * .55, 180], [0, 0, 180, null]])], t: [w / 2, p.J], b: [w / 2, 0] };
  };

  root.NaslGlyphs = { G, M, params, bar };
})(typeof globalThis !== 'undefined' ? globalThis : window);
