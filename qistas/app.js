{
const $ = i => document.getElementById(i), W = Qistas.weights, calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])), ar = v => String(v).replace(/\d/g, x => '٠١٢٣٤٥٦٧٨٩'[x]);

/* كل كلمة في الصفحة رسم SVG من الخط نفسه، ومعها نصها لقارئ الشاشة */
const cache = {}, word = (t, w) => cache[w + t] ??= (r => `<svg aria-hidden="true" viewBox="0 -960 ${Math.ceil(r.width)} 1400" style="width:${Math.ceil(r.width) / 1000}em"><path d="${r.d}"/></svg>`)(Qistas.text(t, { weight: w }));
const nt = (t, w = 'متوسط') => `<n-t>${t.trim().split(/\s+/).map(x => word(x, w)).join(' ')}<span class="sr">${esc(t)}</span></n-t>`;
const say = (e, t) => { e.innerHTML = nt(t, e.getAttribute('w') || 'عادي').slice(5, -6); };
document.querySelectorAll('n-t').forEach(e => say(e, e.textContent));
const press = (box, b) => box.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b));
const weights = (id, now, fn) => { $(id).innerHTML = W.map(w => `<button data-w="${w}" aria-pressed="${w === now}">${nt(w, w)}</button>`).join(''); $(id).addEventListener('click', e => { const b = e.target.closest('button'); if (b) { press($(id), b); fn(b.dataset.w); } }); };
const svg = (box, inner, cls = '', lab = '', par = 'xMaxYMid') => `<svg viewBox="${box}" preserveAspectRatio="${par}" class="${cls}" ${lab ? `role="img" aria-label="${esc(lab)}"` : 'aria-hidden="true"'}>${inner}</svg>`;

/* خطوط القياس: [الارتفاع، الاسم] */
const phone = innerWidth < 600;
const lines = F => [[720, 'الألف'], [F.R, 'الرأس'], [0, 'السطر'], [F.D, 'النزول']];
const guides = (F, x0, x1, size, names = lines(F)) => names.map(([y, n]) => { const t = Qistas.text(n, { weight: 'متوسط', size }); return `<path class="gl" d="M${x0} ${-y}H${x1}"/><path class="lb" transform="translate(${x1 - t.width} ${-y - size * .3})" d="${t.d}"/>`; }).join('');

/* العقد والمقابض من المسار النهائي */
const nodes = (d, z) => {
  let h = '', p = '', n = 0, c;
  for (const [, k, a] of d.matchAll(/([MLC])([^MLCZ]*)/g)) {
    const v = a.trim().split(/[\s,]+/).map(Number), e = v.slice(-2);
    if (k === 'C') { h += `M${c}L${v[0]} ${v[1]}M${e}L${v[2]} ${v[3]}`; for (const q of [[v[0], v[1]], [v[2], v[3]]]) p += `<circle class="hp" cx="${q[0]}" cy="${q[1]}" r="${z * .62}"/>`; }
    p += `<rect class="nd" x="${e[0] - z}" y="${e[1] - z}" width="${2 * z}" height="${2 * z}"/>`; c = e.join(' '); n++;
  }
  return [`<path class="hd" d="${h}"/>${p}`, n];
};

/* ——— الواجهة ——— */
const heroW = Math.max(...W.map(w => Qistas.text('قسطاس', { weight: w }).width));
const hero = w => {
  const r = Qistas.text('قسطاس', { weight: w }), x = (heroW - r.width) / 2;
  $('heroArt').setAttribute('viewBox', phone ? `-40 -790 ${heroW + 80} 1110` : `-330 -790 ${heroW + 440} 1110`);
  $('heroArt').innerHTML = `<g>${guides(r.F, -330, heroW + 110, phone ? 1 : 74).replace(/translate\([\d.-]+ /g, m => `translate(-330 `)}</g><path transform="translate(${x} 0)" d="${r.d}"/>`;
};
weights('heroW', 'أسود', hero); hero('أسود');

/* ——— الكتابة ——— */
const T = { w: 'عريض', grid: true, nodes: false }; let out = '';
const draw = () => {
  const t = $('tryText').value.trim() || 'قسطاس', r = Qistas.text(t, { weight: T.w }), V = Math.max(r.width, 1500), x = (V - r.width) / 2, k = V / 1240;
  $('tryArt').setAttribute('viewBox', `${-30 * k} -1000 ${V + 60 * k} 1420`); $('tryArt').setAttribute('aria-label', t);
  $('tryArt').innerHTML = (T.grid ? [720, r.F.R, 0, r.F.D].map(y => `<path class="gl" d="M${-400 * k} ${-y}H${V + 400 * k}"/>`).join('') : '') + `<g transform="translate(${x} 0)"><path class="${T.nodes ? 'soft' : ''}" d="${r.d}"/>${T.nodes ? `<path class="off" d="${r.d}"/>` + nodes(r.d, 4.4 * k)[0] : ''}</g>`;
  out = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -1000 ${Math.ceil(r.width)} 1420"><path d="${r.d}"/></svg>`;
  $('tryNote').innerHTML = Qistas.missing(t).length ? nt('بعض المحارف لم تُرسم بعد. الخط الآن للعربية وأرقامها.') : '';
};
weights('tryW', T.w, w => { T.w = w; draw(); });
$('tryText').addEventListener('input', draw);
for (const [id, k] of [['tGrid', 'grid'], ['tNodes', 'nodes']]) $(id).addEventListener('click', e => { T[k] = !T[k]; e.currentTarget.setAttribute('aria-pressed', T[k]); draw(); });
$('tCopy').addEventListener('click', async () => { let ok = true; try { await navigator.clipboard.writeText(out); } catch { ok = false; } say($('copyT'), ok ? 'نُسخ الرسم' : 'تعذّر النسخ'); setTimeout(() => say($('copyT'), 'انسخ الرسم'), 1800); });
draw();

/* ——— الاستوديو ——— */
{
  const all = [...'ابتثجحخدذرزسشصضطظعغفقكلمنهوي', 'ء', 'ة', 'ى', 'أ', 'إ', 'آ', 'ؤ', 'ئ', 'لا'], name = { '': 'منفصل', i: 'أول', m: 'وسط', f: 'آخر' };
  const S = { c: 'ع', f: '', ink: true, pen: true, node: true }, kind = c => c === 'لا' ? 'R' : Qistas.letters[c][3], sel = c => ({ D: ['', 'i', 'm', 'f'], R: ['', 'f'], U: [''] }[kind(c)]);
  const spell = (c, f) => ({ '': c, i: c + 'ـ', m: 'ـ' + c + 'ـ', f: 'ـ' + c }[f]);
  $('grid').innerHTML = all.map(c => { const r = Qistas.text(c, { weight: 'عريض' }), w = Math.max(1000, r.width); return `<button data-c="${c}" aria-label="${c}">${svg(`${(r.width - w) / 2} -960 ${w} 1420`, `<path d="${r.d}"/>`, '', '', 'xMidYMid')}</button>`; }).join('');
  const board = () => {
    const r = Qistas.text(spell(S.c, S.f), { weight: 'عريض' }), it = r.items.find(i => i.ch !== 'ـ'), F = r.F, mid = it.x + it.adv / 2, w = 1560, x0 = mid - w / 2;
    const [nd, n] = nodes(it.d, 7), rest = r.items.filter(i => i !== it).map(i => i.d).join('');
    $('board').setAttribute('viewBox', `${x0} -1000 ${w} 1460`); $('board').setAttribute('aria-label', `الحرف ${S.c} ${name[S.f]}`);
    $('board').innerHTML = guides(F, x0 - 900, x0 + w, phone ? 78 : 46, [...lines(F), [F.DD, 'الغور']]) + `<path class="j" d="${rest}"/>` + `<path class="${S.ink ? (S.pen || S.node ? 'soft' : '') : 'off'}" d="${it.d}"/>` + (S.node && S.ink ? `<path class="off" d="${it.d}"/>` : '') + (S.pen && SKELETON[it.form] ? `<path class="pen" transform="translate(${it.x} 0)" d="${SKELETON[it.form]}"/>` : '') + (S.node ? nd : '');
    const fs = sel(S.c); $('forms').className = 'forms n' + fs.length;
    $('forms').innerHTML = fs.map(f => { const q = Qistas.text(spell(S.c, f), { weight: 'عريض' }); let a = '', j = ''; q.items.forEach(i => i.ch === 'ـ' ? j += i.d : a += i.d); const m = Math.max(1150, q.width + 60); return `<button data-f="${f}" aria-pressed="${f === S.f}">${svg(`${(q.width - m) / 2} -960 ${m} 1400`, `<path class="j" d="${j}"/><path d="${a}"/>`, 'f', '', 'xMidYMid')}${nt(name[f])}</button>`; }).join('');
    const ys = [...it.body.matchAll(/(-?[\d.]+) (-?[\d.]+)/g)].map(m => [+m[1], +m[2]]), X = ys.map(p => p[0]), Y = ys.map(p => -p[1]);
    $('facts').innerHTML = [['عرض الحبر', Math.round(Math.max(...X) - Math.min(...X))], ['أعلى نقطة', Math.round(Math.max(...Y))], ['أدنى نقطة', Math.round(Math.min(...Y))], ['سماكة القلم أفقياً', Math.round(F.H)], ['سماكته عمودياً', Math.round(F.V)], ['عدد العقد', n]].map(([a, b]) => `<div><dt>${nt(a, 'عادي')}</dt><dd>${nt((b < 0 ? '-' : '') + ar(Math.abs(b)), 'عريض')}</dd></div>`).join('');
  };
  const choose = c => { S.c = c; if (!sel(c).includes(S.f)) S.f = ''; $('grid').querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.c === c)); board(); };
  $('grid').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { choose(b.dataset.c); const t = $('board').getBoundingClientRect(); if (t.top < 0 || t.bottom > innerHeight) $('board').scrollIntoView({ block: 'center', behavior: calm ? 'auto' : 'smooth' }); } });
  $('forms').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { S.f = b.dataset.f; board(); $('forms').querySelector('[aria-pressed=true]').focus({ preventScroll: true }); } });
  for (const [id, k] of [['lInk', 'ink'], ['lPen', 'pen'], ['lNode', 'node']]) $(id).addEventListener('click', e => { S[k] = !S[k]; e.currentTarget.setAttribute('aria-pressed', S[k]); board(); });
  choose('ع');
}

/* ——— القواعد ——— */
{
  const L = (t, w = 'عريض') => Qistas.text(t, { weight: w }), list = [];
  { const r = L('سـ'), i = r.items[0]; list.push(['قلم واحد', 'لكل وزن قلم بيضاوي واحد. يمشي على محور الحرف فيحسب الحاسوب حدّيه، فتبقى السماكة واحدة بين الحروف، ولا تخفّ إلا في التفاصيل الصغيرة كعلامة الكاف.', svg(`0 -560 ${r.width} 620`, `<path class="soft" d="${i.d}"/><path class="pen" transform="translate(${i.x} 0)" d="${SKELETON[i.form]}"/><ellipse class="off" cx="${i.x + 300}" cy="${-r.F.H / 2}" rx="${r.F.V / 2}" ry="${r.F.H / 2}"/>`, 'r')]); }
  { const r = L('مستقبل'); list.push(['سطر واحد', 'الوصل شريط مستقيم يبدأ من الصفر تماماً، بسماكة واحدة من أول الكلمة إلى آخرها.', svg(`0 -960 ${r.width} 1230`, `<path d="${r.d}"/><path fill="#1b36ff" d="M0 0H${r.width}V${-r.F.H}H0Z" opacity=".9" style="mix-blend-mode:screen"/>`, 'r')]); }
  { const r = L('تحقيق'), y = -(r.F.R + 6 + 50 + 6 * .72); list.push(['صف نقاط واحد', 'نقاط الحروف القصيرة ترتكز على خط واحد، سواء وقفت فوق سن أو حلقة أو رأس.', svg(`0 -760 ${r.width} 1120`, `<path d="${r.items.map(i => i.body).join('')}"/><path fill="#1b36ff" d="${r.items.map(i => i.mark).join('')}"/><path class="gl" d="M0 ${y}H${r.width}"/>`, 'r')]); }
  { const r = L('كرع'); list.push(['نهايات قائمة', 'كل طرف حر مقطوع أفقياً أو عمودياً. لا زوايا عشوائية، ولا نهايات مدورة هنا وحادة هناك.', svg(`0 -760 ${r.width} 1120`, `<path d="${r.d}"/>`, 'r')]); }
  $('rules').innerHTML = list.map(([h, t, s]) => `<div>${s}<h3>${nt(h, 'ثقيل')}</h3><p>${nt(t, 'عادي')}</p></div>`).join('');
}

/* ——— الأوزان ——— */
{
  const t = 'الصبر مفتاح كل باب مغلق', m = Qistas.text(t, { weight: 'أسود' }).width;
  $('rows').innerHTML = W.map(w => { const r = Qistas.text(t, { weight: w }); return `<div>${svg(`0 -800 ${m} 1130`, `<path transform="translate(${m - r.width} 0)" d="${r.d}"/>`, '', t)}<span>${nt(w, 'متوسط')}</span></div>`; }).join('');
}

/* ——— الفحص: أرقام تقرير studio/check.py و studio/pairs.py ——— */
$('figs').innerHTML = [['99', 'شكلاً مرسوماً في كل وزن'], ['18٬398', 'قياس سماكة على الأوزان السبعة، كلها داخل الحد'], ['5172', 'تركيباً لأزواج الحروف في كل وزن'], ['صفر', 'ملاحظات في آخر تقرير فحص']].map(([n, t]) => `<div><b>${nt(ar(n).replace('٬', ''), 'ثقيل')}</b><span>${nt(t, 'متوسط')}</span></div>`).join('');

{ const r = Qistas.text('٠١٢٣٤٥٦٧٨٩ ؟!،؛«»', { weight: 'ثقيل' }); $('digits').setAttribute('viewBox', `0 -800 ${r.width} 940`); $('digits').innerHTML = `<path d="${r.d}"/>`; }

/* ——— المقارنة ——— */
{
  const { words, fonts } = COMPARE; let w = 0, r = 0;
  const mine = k => { const t = Qistas.text(words[k], { weight: 'عريض' }); return { d: t.d, W: Math.round(t.width) }; };
  const one = (s, max, lab) => svg(`0 -1080 ${max} 1500`, s.img ? `<image href="${s.img}" x="${max - s.W - 20}" y="-1120" width="${s.W + 40}" height="1560"/>` : `<path transform="translate(${max - s.W} 0)" d="${s.d}"/>`, '', lab);
  $('words').innerHTML = words.map((t, i) => `<button data-i="${i}">${nt(t)}</button>`).join('');
  const paint = () => {
    const m = mine(w), max = Math.max(m.W, ...fonts.map(f => f.w[w].W)) + 20, o = fonts[r], two = Math.max(m.W, o.w[w].W) + 20;
    press($('words'), $('words').children[w]);
    $('duel').innerHTML = [['قسطاس', m], [o.n, o.w[w]]].map(([n, s]) => `<figure><figcaption>${nt(n)}</figcaption><div class="s">${one(s, two, words[w])}</div></figure>`).join('');
    $('list').innerHTML = fonts.map((f, i) => `<button data-i="${i}" aria-pressed="${i === r}"><span>${nt(f.n)}</span><div class="s">${one(f.w[w], max, words[w])}</div></button>`).join('');
  };
  $('words').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { w = +b.dataset.i; paint(); } });
  $('list').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { r = +b.dataset.i; paint(); $('list').children[r].focus({ preventScroll: true }); $('duel').scrollIntoView({ block: 'center', behavior: calm ? 'auto' : 'smooth' }); } });
  paint();
}

/* ——— الملصقات ——— */
{
  const Y = '#ffd60a', K = '#0d0d0d', B = '#1b36ff', F = '#fff', R = '#ff3d14', bg = c => `<rect width="600" height="800" fill="${c}"/>`;
  const put = (t, w, size, x, y, f, m = f) => { const s = Math.min(size, (x - 36) / Qistas.text(t, { weight: w }).width * 1000), r = Qistas.text(t, { weight: w, size: s }); return `<g transform="translate(${x - r.width} ${y})"><path fill="${f}" d="${r.items.map(i => i.body).join('')}"/><path fill="${m}" d="${r.items.map(i => i.mark).join('')}"/></g>`; };
  const rays = [...Array(9)].map((_, i) => `<path fill="${i % 2 ? Y : R}" d="M0 ${i * 42}H600V${(i + 1) * 42}H0Z"/>`).join('');
  $('posters').innerHTML = [
    ['ملصق معرض عمارة', bg(B) + `<path fill="${Y}" d="M60 400V150H150V290H240V60H330V400Z"/><path fill="${F}" d="M330 400V190a110 110 0 0 1 220 0V400Z"/><path fill="${B}" d="M395 401V205a45 45 0 0 1 90 0V401Z"/>` + put('عمارة', 'أسود', 330, 560, 640, F, Y) + put('معرض البناء الحديث', 'متوسط', 60, 556, 742, F)],
    ['غلاف كتاب عن الصمت', bg('#e4e1d6') + `<circle cx="300" cy="250" r="170" fill="${K}"/><circle cx="300" cy="250" r="64" fill="#e4e1d6"/>` + put('صمت', 'نحيل', 420, 556, 620, K) + put('مقالات في الإصغاء', 'عادي', 54, 552, 742, K)],
    ['ملصق مهرجان صيفي', rays + `<circle cx="300" cy="378" r="190" fill="${F}"/><rect y="378" width="600" height="422" fill="${K}"/>` + put('صيف', 'أسود', 400, 560, 634, Y, F) + put('ثلاث ليال على الشاطئ', 'متوسط', 56, 556, 756, F)],
    ['عبوة قهوة', bg(Y) + `<path fill="${K}" d="M150 90H450L420 400H180Z"/><path fill="${R}" d="M160 190H440L428 310H172Z"/><path fill="none" stroke="${K}" stroke-width="34" d="M440 150h58a50 50 0 0 1 0 130h-66"/>` + put('قهوة', 'أسود', 380, 560, 610, K, B) + put('حمصة داكنة ٢٥٠ غ', 'عريض', 60, 556, 742, K)]
  ].map(([l, s]) => svg('0 0 600 800', s, '', l, 'xMidYMid')).join('');
}
{ const r = Qistas.text('كل حرف بميزان', { weight: 'أسود' }); $('footArt').setAttribute('viewBox', `0 -800 ${r.width} 1180`); $('footArt').innerHTML = `<path d="${r.d}"/>`; }
}
