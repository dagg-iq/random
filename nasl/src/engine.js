/* نَصْل — محرك الرسم
   كل حرف = أشكال مغلقة من منحنيات Bézier تُشتق من عقد قليلة (نقطة + اتجاه).
   طول المقابض يُحسب بمعادلة Hobby (المستخدمة في METAFONT) فينتج منحنى مشدود بلا نتوءات. */
(function (root) {
  const D = Math.PI / 180;
  const unit = a => [Math.cos(a * D), Math.sin(a * D)];
  const ang = (a, b) => Math.atan2(b[1] - a[1], b[0] - a[0]) / D;

  // شد المنحنيات العام: أكبر من 1 = أقرب للمربّع (حديث)، 1 = دائري
  let SQ = 1.06;

  function hobby(a, da, b, db) {
    const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy), c = Math.atan2(dy, dx);
    if (L < 1e-6) return [a, b, b];
    const norm = x => { while (x > Math.PI) x -= 2 * Math.PI; while (x < -Math.PI) x += 2 * Math.PI; return x; };
    const th = norm(da * D - c), ph = norm(c - db * D) * 1;
    const s = Math.sin, k = Math.cos, r2 = Math.SQRT2;
    const f = (t, p) => (2 + r2 * (s(t) - s(p) / 16) * (s(p) - s(t) / 16) * (k(t) - k(p))) /
      (3 * (1 + .5 * (Math.sqrt(5) - 1) * k(t) + .5 * (3 - Math.sqrt(5)) * k(p)));
    const p = -ph; // اصطلاح Knuth
    const big = Math.min(1, (Math.abs(th) + Math.abs(p)) / (Math.PI / 2));
    const q = 1 + (SQ - 1) * big;
    const r = Math.min(f(th, -p), 1.25) * L * q, z = Math.min(f(-p, th), 1.25) * L * q;
    const u = unit(da), v = unit(db);
    return [[a[0] + u[0] * r, a[1] + u[1] * r], [b[0] - v[0] * z, b[1] - v[1] * z], b];
  }

  /* شكل مغلق. العقدة: [x, y, اتجاه الدخول, اتجاه الخروج]
     عقدة بثلاث قيم = منحنى أملس. null = خط مستقيم من تلك الجهة. */
  function shape(nodes) {
    const n = nodes.length, segs = [];
    for (let i = 0; i < n; i++) {
      const a = nodes[i], b = nodes[(i + 1) % n];
      let o = a.length > 3 ? a[3] : a.length > 2 ? a[2] : null, e = b.length > 2 ? b[2] : null;
      if (o == null && e == null) { segs.push([b[0], b[1]]); continue; }
      const ch = ang(a, b); if (o == null) o = ch; if (e == null) e = ch;
      const h = hobby(a, o, b, e); segs.push([h[0][0], h[0][1], h[1][0], h[1][1], b[0], b[1]]);
    }
    return orient({ s: [nodes[0][0], nodes[0][1]], g: segs }, 1);
  }

  /* جرّة قلم: [x, y, الاتجاه, السُمك, زاوية القطع؟] — الحافتان تُرسمان كمنحنيين مستقلين */
  function stroke(nodes) {
    const L = [], R = [];
    nodes.forEach((q, i) => {
      const [x, y, d, w, pa, dl, dr] = q, a = pa == null ? d + 90 : pa, u = unit(a), h = w / 2;
      L.push([x + u[0] * h, y + u[1] * h, dl == null ? d : dl]);
      R.push([x - u[0] * h, y - u[1] * h, (dr == null ? d : dr) + 180]);
    });
    const n = nodes.length;
    L[0] = [L[0][0], L[0][1], null, L[0][2]]; L[n - 1] = [L[n - 1][0], L[n - 1][1], L[n - 1][2], null];
    R.reverse();
    R[0] = [R[0][0], R[0][1], null, R[0][2]]; R[n - 1] = [R[n - 1][0], R[n - 1][1], R[n - 1][2], null];
    return shape(L.concat(R));
  }

  function area(c) {
    let A = 0, p = c.s;
    const add = q => { A += p[0] * q[1] - q[0] * p[1]; p = q; };
    for (const g of c.g) {
      if (g.length === 2) add(g);
      else { const a = p; for (let i = 1; i <= 8; i++) { const t = i / 8, m = 1 - t; add([0, 1].map(j => m*m*m*a[j] + 3*m*m*t*g[j] + 3*m*t*t*g[2 + j] + t*t*t*g[4 + j])); } }
    }
    add(c.s); return A / 2;
  }
  function reverse(c) {
    const pts = [c.s, ...c.g.map(g => g.slice(-2))], out = [];
    for (let i = c.g.length - 1; i >= 0; i--) {
      const g = c.g[i], e = pts[i];
      out.push(g.length === 2 ? [e[0], e[1]] : [g[2], g[3], g[0], g[1], e[0], e[1]]);
    }
    return { s: pts[pts.length - 1], g: out };
  }
  const orient = (c, sign) => area(c) * sign < 0 ? reverse(c) : c;
  const hole = nodes => orient(shape(nodes), -1);

  const map = (c, f) => ({ s: f(c.s[0], c.s[1]), g: c.g.map(g => { const o = []; for (let i = 0; i < g.length; i += 2) o.push(...f(g[i], g[i + 1])); return o; }) });
  const move = (c, dx, dy) => map(c, (x, y) => [x + dx, y + dy]);
  const r1 = v => Math.round(v * 10) / 10;
  function d(contours, dx = 0, dy = 0, s = 1) { // قلب y لفضاء SVG
    let o = '';
    for (const c of contours) {
      const f = (x, y) => r1((x + dx) * s) + ' ' + r1(-(y + dy) * s);
      o += 'M' + f(c.s[0], c.s[1]);
      for (const g of c.g) o += g.length === 2 ? 'L' + f(g[0], g[1]) : 'C' + f(g[0], g[1]) + ' ' + f(g[2], g[3]) + ' ' + f(g[4], g[5]);
      o += 'Z';
    }
    return o;
  }
  root.Pen = { shape, hole, stroke, move, map, d, area, orient, unit, set square(v) { SQ = v; }, get square() { return SQ; } };
})(typeof globalThis !== 'undefined' ? globalThis : window);
