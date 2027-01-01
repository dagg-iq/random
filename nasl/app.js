{
const $ = i => document.getElementById(i), calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

/* ——— <n-t>: كل كلمة تصبح SVG سطرياً، فيلتف النص طبيعياً ——— */
const cache = new Map();
const word = (t, w) => {
  const k = w + t; if (cache.has(k)) return cache.get(k);
  const r = Nasl.text(t, { w }), W = Math.ceil(r.width);
  const s = `<svg aria-hidden="true" viewBox="0 -1000 ${W} 1450" style="width:${W / 1000}em"><path d="${r.d}"/></svg>`;
  cache.set(k, s); return s;
};
const say = (el, t) => {
  const w = +(el.getAttribute('w') || .5);
  el.innerHTML = t.trim().split(/\s+/).filter(Boolean).map(x => word(x, w)).join(' ') + `<span class="sr">${esc(t)}</span>`;
};
document.querySelectorAll('n-t').forEach(e => say(e, e.textContent));
const nt = (t, w) => `<n-t>${t.split(/\s+/).map(x => word(x, w)).join(' ')}<span class="sr">${esc(t)}</span></n-t>`;

/* الحروف منفصلة عن نقاطها حتى يمكن تلوينها */
const parts = (t, o, dx = 0, dy = 0, s = 1) => {
  const r = Nasl.text(t, o); let a = '', m = '';
  for (const i of r.items) { const n = i.body ?? i.c.length; a += Pen.d(i.c.slice(0, n), i.x + dx / s, dy / s, s); m += Pen.d(i.c.slice(n), i.x + dx / s, dy / s, s); }
  return { a, m, W: r.width * s, r };
};
const svg = (box, inner, cls = '', lab = '') => `<svg viewBox="${box}" class="${cls}" ${lab ? `role="img" aria-label="${esc(lab)}"` : 'aria-hidden="true"'}>${inner}</svg>`;

/* العقد والمقابض */
function bones(items, z = 7) {
  let l = '', d = '';
  for (const it of items) for (const c of it.c) {
    let p = c.s; const f = (x, y) => [(x + it.x).toFixed(1), (-y).toFixed(1)];
    for (const g of c.g) {
      const e = g.slice(-2);
      if (g.length === 6) {
        l += `M${f(...p)}L${f(g[0], g[1])}M${f(...e)}L${f(g[2], g[3])}`;
        for (const q of [[g[0], g[1]], [g[2], g[3]]]) { const [x, y] = f(...q); d += `<circle class="bone-h" cx="${x}" cy="${y}" r="${z * .6}"/>`; }
      }
      const [x, y] = f(...e); d += `<rect class="bone-dot" x="${x - z}" y="${y - z}" width="${z * 2}" height="${z * 2}"/>`; p = e;
    }
  }
  return `<path class="bone" d="${l}"/>${d}`;
}

/* ——— الواجهة ——— */
const heroMax = Nasl.text('نصل', { w: 1 }).width;
const hero = w => {
  const p = parts('نصل', { w }); const x = (heroMax - p.W) / 2;
  $('heroArt').setAttribute('viewBox', `0 -740 ${heroMax} 1030`);
  $('heroArt').innerHTML = `<g transform="translate(${x} 0)"><path d="${p.a}"/><path class="m" d="${p.m}"/></g>`;
};
const hw = $('heroW'); let touched = false;
hw.addEventListener('input', () => { touched = true; hero(hw.value / 100); });
hero(hw.value / 100);
if (!calm) { // افتتاح: من أنحف وزن إلى العريض
  const t0 = performance.now(), end = .82;
  const step = t => { if (touched) return; const k = Math.min(1, (t - t0) / 1500), e = 1 - (1 - k) ** 4; hero(end * e); hw.value = end * e * 100; if (k < 1) requestAnimationFrame(step); };
  requestAnimationFrame(step);
}

/* ——— المختبر ——— */
let bonesOn = false, last = '';
const lab = () => {
  const t = $('labText').value.trim() || 'نصل';
  Pen.square = .9 + $('labQ').value / 100 * .36;
  const o = { w: $('labW').value / 100, contrast: $('labC').value / 100, cut: $('labK').value / 100 }, r = Nasl.text(t, o);
  const W = Math.max(r.width, 900), x = (W - r.width) / 2;
  $('labArt').setAttribute('viewBox', `-20 -960 ${W + 40} 1360`); $('labArt').setAttribute('aria-label', t);
  $('labArt').innerHTML = `<g transform="translate(${x} 0)"><path class="${bonesOn ? 'ghost' : ''}" d="${r.d}"/>${bonesOn ? bones(r.items, Math.max(5, W / 420)) : ''}</g>`;
  last = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -1000 ${Math.ceil(r.width)} 1450"><path d="${r.d}"/></svg>`;
  Pen.square = 1.06;
  const miss = Nasl.missing(t).length; $('labNote').innerHTML = miss ? nt('بعض المحارف غير مرسومة بعد. الخط حالياً للعربية وأرقامها.', .5) : '';
};
['labText', 'labW', 'labC', 'labK', 'labQ'].forEach(i => $(i).addEventListener('input', lab));
$('labBones').addEventListener('click', e => { bonesOn = !bonesOn; e.currentTarget.setAttribute('aria-pressed', bonesOn); lab(); });
$('labCopy').addEventListener('click', async () => {
  let ok = true; try { await navigator.clipboard.writeText(last); } catch { ok = false; }
  say($('copyT'), ok ? 'نُسخ الرسم' : 'تعذّر النسخ'); setTimeout(() => say($('copyT'), 'انسخ الرسم'), 1800);
});
lab();

/* ——— كيف رُسم ——— */
{
  const it = Nasl.text('هـ', { w: .74 }).items[0], i0 = { ...it, x: 0 };
  $('boneArt').setAttribute('viewBox', `-40 -640 ${it.adv + 80} 720`);
  $('boneArt').innerHTML = `<path class="ghost" d="${Pen.d(it.c)}"/>${bones([i0], 7)}`;
}
{
  const S = parts('سـ', { w: .74 }), L = parts('تثبيت', { w: .74 });
  const p = Nasl.params(.74), dot = Pen.d(NaslGlyphs.M.dot1(p, 0, 0, 1), 0, -p.dot / 2, 2.6);
  const cut = (x, y) => `<path class="gl" d="M${x - 130} ${y - 65}L${x + 260} ${y + 130}"/>`;
  const two = parts('لا', { w: .74 });
  const list = [
    ['الشفرة', 'كل قمة مقطوعة بالميل نفسه، كأن قلماً واحداً كتبها.', svg(`${two.W - 1100} -790 1240 810`, `<path d="${two.a}"/>${cut(two.r.items[0].g.ta[0] - 35, -p.asc + 6)}${cut(two.W - 40 - p.V * 1.05, -p.asc)}`)],
    ['الوادي', 'السن حاد من يمينه، منساب من يساره. هكذا يتدفق السطر.', svg(`${S.W - 1240} -560 1240 580`, `<path d="${S.a}"/>`)],
    ['القطرة', 'نقطة بزاويتين حادتين وجانبين أملسين، كحبر سقط من القصبة.', svg(`-1030 -240 1240 480`, `<path class="hl" d="${dot}"/>`)],
    ['الأسنان الحية', 'حين تتتابع الأسنان يعلو بعضها عن بعض فتُقرأ الكلمة بلمحة.', svg(`0 -860 ${L.W} 1130`, `<path d="${L.a}"/><path class="hl" d="${L.m}"/>`)]
  ];
  $('ideas').innerHTML = list.map(([h, t, s]) => `<div>${s}<h3>${nt(h, .72)}</h3><p>${nt(t, .46)}</p></div>`).join('');
  $('ideas').querySelectorAll('svg').forEach(s => s.parentNode.tagName === 'DIV' && s.setAttribute('preserveAspectRatio', 'xMaxYMax'));
}

/* ——— الأوزان ——— */
{
  const ws = [0, .2, .4, .58, .74, .88, 1], t = 'صوت يعلو ولا يصرخ', W = Nasl.text(t, { w: 1 }).width;
  $('weightRows').innerHTML = ws.map(w => { const r = Nasl.text(t, { w }); return `<svg class="ln" viewBox="0 -730 ${W} 1060" preserveAspectRatio="xMaxYMid" role="img" aria-label="${t}"><path transform="translate(${W - r.width} 0)" d="${r.d}"/></svg>`; }).join('');
}

/* ——— الحروف ——— */
{
  const all = ['ا', ...'بتثجحخدذرزسشصضطظعغفقكلمنهوي', 'ء', 'ة', 'ى', 'أ', 'إ', 'آ', 'ؤ', 'لا'], name = { '': 'منفصل', i: 'أول الكلمة', m: 'وسطها', f: 'آخرها' };
  const g = $('grid');
  g.innerHTML = all.map(c => { const r = Nasl.text(c, { w: .72 }), m = Math.max(0, 1000 - r.width) / 2; return `<button data-c="${c}" aria-label="${c}" aria-pressed="false">${svg(`${-m} -1010 ${Math.max(1000, r.width)} 1500`, `<path d="${r.d}"/>`)}</button>`; }).join('');
  const show = c => {
    g.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.c === c));
    const k = c === 'لا' ? 'R' : Nasl.letters[c][3], fs = k === 'D' ? ['', 'i', 'm', 'f'] : k === 'R' ? ['', 'f'] : [''];
    $('forms').innerHTML = fs.map(f => {
      const t = { '': c, i: c + 'ـ', m: 'ـ' + c + 'ـ', f: 'ـ' + c }[f], r = Nasl.text(t, { w: .74 });
      let a = '', j = ''; r.items.forEach(i => { const q = Pen.d(i.c, i.x); i.ch === 'ـ' ? j += q : a += q; });
      const W = Math.max(960, r.width + 60);
      return `<figure>${svg(`${(r.width - W) / 2} -900 ${W} 1280`, `<path class="j" d="${j}"/><path d="${a}"/>`, 'g', `${c} ${name[f]}`)}<figcaption>${nt(name[f], .5)}</figcaption></figure>`;
    }).join('');
  };
  g.addEventListener('click', e => { const b = e.target.closest('button'); if (b) show(b.dataset.c); });
  show('ع');
  const r = Nasl.text('٠١٢٣٤٥٦٧٨٩ ؟!،؛«»', { w: .74 });
  $('digits').setAttribute('viewBox', `0 -800 ${r.width} 860`); $('digits').innerHTML = `<path d="${r.d}"/>`;
}

/* ——— الكشيدة ——— */
const kash = () => {
  const n = +$('kashN').value, t = 'جمـ' + 'ـ'.repeat(n) + 'ال', p = parts(n ? t : 'جمال', { w: .84 }), W = Math.max(p.W, 2600);
  $('kashArt').setAttribute('viewBox', `${p.W - W} -760 ${W} 1100`); $('kashArt').setAttribute('preserveAspectRatio', 'xMaxYMid');
  $('kashArt').innerHTML = `<path d="${p.a}"/><path fill="#d81e3f" d="${p.m}"/>`;
};
$('kashN').addEventListener('input', kash); kash();

/* ——— المقارنة ——— */
{
  const { words, fonts } = COMPARE, rivals = fonts.slice(1); let w = 0, r = 0;
  const mine = k => { const t = Nasl.text(words[k], { w: .8 }); return { d: t.d, W: Math.round(t.width) }; };
  const draw = (s, max, lab) => s.img
    ? `<svg class="samp" preserveAspectRatio="xMaxYMid" viewBox="0 -1120 ${max} 1560" role="img" aria-label="${esc(lab)}"><image href="${s.img}" x="${max - s.W - 20}" y="-1120" width="${s.W + 40}" height="1560"/></svg>`
    : `<svg class="samp" preserveAspectRatio="xMaxYMid" viewBox="0 -1120 ${max} 1560" role="img" aria-label="${esc(lab)}"><path transform="translate(${max - s.W} 0)" d="${s.d}"/></svg>`;
  $('chips').innerHTML = words.map((t, i) => `<button data-i="${i}">${nt(t, .6)}</button>`).join('');
  const paint = () => {
    const m = mine(w), max = Math.max(m.W, ...rivals.map(f => f.w[w].W)) + 20, o = rivals[r], two = Math.max(m.W, o.w[w].W) + 20;
    $('chips').querySelectorAll('button').forEach((b, i) => b.setAttribute('aria-pressed', i === w));
    $('duel').innerHTML = [['نصل', m], [o.n, o.w[w]]].map(([n, s]) => `<figure><figcaption>${nt(n, .6)}</figcaption><div class="s">${draw(s, two, words[w])}</div></figure>`).join('');
    $('list').innerHTML = rivals.map((f, i) => `<button data-i="${i}" aria-pressed="${i === r}"><span>${nt(f.n, .5)}</span><div class="s">${draw(f.w[w], max, words[w])}</div></button>`).join('');
  };
  $('chips').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { w = +b.dataset.i; paint(); } });
  $('list').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { r = +b.dataset.i; paint(); $('list').children[r].focus({ preventScroll: true }); $('duel').scrollIntoView({ block: 'center', behavior: calm ? 'auto' : 'smooth' }); } });
  paint();
  const ar = v => v.toFixed(1).replace('.', '٫').replace(/\d/g, x => '٠١٢٣٤٥٦٧٨٩'[x]);
  const s = [...fonts].sort((a, b) => a.m.len - b.m.len), pos = s.findIndex(f => f.n === 'نصل'), mx = s.at(-1).m.len;
  say($('mTitle'), pos === 0 ? 'أقصر سطر بين الخطوط كلها' : pos === 1 ? `ثاني أقصر سطر، بعد ${s[0].n}` : 'طول السطر');
  $('bars').innerHTML = s.map(f => `<div class="bar${f.n === 'نصل' ? ' me' : ''}"><span>${nt(f.n, .5)}</span><i style="width:${f.m.len / mx * 100}%">${nt(ar(f.m.len), .6)}</i></div>`).join('');
}

/* ——— الملصقات ——— */
{
  const put = (t, w, size, right, y, fill, mf) => { const s = Math.min(size, (right - 40) / Nasl.text(t, { w }).width * 1000) / 1000, p = parts(t, { w }, 0, 0, s); return `<g transform="translate(${right - p.W} ${y})"><path fill="${fill}" d="${p.a}"/><path fill="${mf || fill}" d="${p.m}"/></g>`; };
  const R = '#d81e3f', K = '#1a0709', P = '#ffd0cb', I = '#b9e3ff', F = '#fff', bg = c => `<rect width="600" height="800" fill="${c}"/>`;
  const drop = (x, y, s, f) => { const p = Nasl.params(.7); return `<path fill="${f}" transform="translate(${x} ${y})" d="${Pen.d(NaslGlyphs.M.dot1(p, 0, 0, 1), 0, -p.dot / 2, s / p.dot)}"/>`; };
  const list = [
    ['ملصق محمصة قهوة', bg(R) + put('قهوة', .96, 470, 560, 420, K, F) + put('محمصة الحي', .6, 78, 556, 700, F) + put('تفتح مع الفجر', .4, 50, 556, 758, F)],
    ['ملصق أمسية موسيقية', bg(I) + [300, 232, 164, 96].map((r, i) => `<circle cx="300" cy="262" r="${r}" fill="${i % 2 ? I : R}"/>`).join('') + drop(300, 262, 92, K) + put('صوت', 1, 420, 560, 640, K) + put('أمسية على العود', .55, 62, 556, 748, K)],
    ['غلاف ديوان شعر', bg(K) + drop(128, 128, 128, P) + put('ليل', .9, 620, 560, 560, P, R) + put('ديوان شعر', .3, 76, 556, 742, P)],
    ['تقويم سنة ٢٠٢٧', bg(F) + `<rect width="600" height="250" fill="${R}"/>` + put('٢٠٢٧', 1, 400, 566, 500, K) + put('سنة', .9, 230, 560, 190, F, K) + put('نبدأ من الصفر', .6, 84, 560, 700, R)]
  ];
  $('posters').innerHTML = list.map(([l, s]) => svg('0 0 600 800', s, '', l)).join('');
}

/* ——— الختام ——— */
{ const p = parts('قلمٌ يقطع الصمت', { w: .9 }); $('footArt').setAttribute('viewBox', `0 -860 ${p.W} 1160`); $('footArt').innerHTML = `<path d="${p.a}"/><path class="m" d="${p.m}"/>`; }
}
