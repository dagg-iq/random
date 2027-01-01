const $ = id => document.getElementById(id), T = Diram.text, E = '#ff4d1f', K = '#160c0a', W = '#fff', Y = '#ffc61a', A = '#ecebe8';
const el = (t, a = {}, h = '') => { const e = document.createElement(t); for (const k in a) e.setAttribute(k, a[k]); e.innerHTML = h; return e; };
const P = (d, fill, extra = '') => `<path d="${d}"${fill ? ` fill="${fill}"` : ''} ${extra}/>`;
// حدود الحبر الفعلية لمسار
const box = d => { const n = d.match(/-?\d*\.?\d+/g).map(Number); let a = 1e9, b = 1e9, c = -1e9, e = -1e9; for (let i = 0; i < n.length; i += 2) { a = Math.min(a, n[i]); c = Math.max(c, n[i]); b = Math.min(b, n[i + 1]); e = Math.max(e, n[i + 1]); } return [a, b, c - a, e - b]; };
const fit = (s, x, y, w, h, fill, al = 'mid') => { const t = T(s), [a, b, c, e] = box(t.d), k = Math.min(w / c, h / e), ox = al === 'r' ? x + w - c * k : al === 'l' ? x : x + (w - c * k) / 2; return P(t.d, fill, `transform="translate(${ox - a * k} ${y + (h - e * k) / 2 - b * k}) scale(${k})"`); };
// يثبت السطر (لا الحدود) عند y
const line = (s, xr, y, size, fill) => { const t = T(s), k = size / 735; return P(t.d, fill, `transform="translate(${xr - t.w * k} ${y}) scale(${k})"`); };

customElements.define('d-t', class extends HTMLElement {
  connectedCallback() { const s = this.textContent.trim(); this.setAttribute('aria-label', s); this.setAttribute('role', 'text'); this.innerHTML = s.split(/\s+/).map(w => { const t = T(w); return `<svg aria-hidden="true" viewBox="0 -880 ${t.w} 1240" style="aspect-ratio:${t.w}/1240">${P(t.d)}</svg>`; }).join(' '); }
});

// الواجهة
{ const t = T('ضرام'), b = box(t.d); $('heroArt').setAttribute('viewBox', b.join(' ')); $('heroArt').innerHTML = t.it.reduce((o, g) => { const d = Diram.shift(g.d, g.x, -(g.y || 0)); if (/_[fm]h?$/.test(g.name)) o[o.length - 1] += d; else o.push(d); return o; }, []).map((d, i) => P(d, '', `style="animation-delay:${i * 130}ms"`)).join(''); }
{ const t = T('أشعلها'), b = box(t.d); $('endArt').setAttribute('viewBox', b.join(' ')); $('endArt').innerHTML = P(t.d); }

// التجربة
const themes = [[K, E], [E, K], [Y, K], [W, K], ['#5a0f22', '#ffb3a1']]; let th = 0;
function stage() {
  const L = $('txt').value.split('\n').filter(s => s.trim()).slice(0, 3).map(s => T(s)), LH = 1260; let miss = 0, out = '';
  const w = Math.max(900, ...L.map(t => t.w)); L.forEach((t, i) => { miss += t.miss; out += P(t.d, '', `transform="translate(${w - t.w} ${i * LH})"`); });
  const b = L.length ? box(L.map(t => t.d).join('')) : [0, 0, 0, 0], top = L.length ? Math.min(-760, box(L[0].d)[1]) : -760, bot = L.length ? box(L[L.length - 1].d) : [0, 0, 0, 0];
  $('stage').setAttribute('viewBox', `-80 ${top - 20} ${w + 110} ${(L.length - 1) * LH + bot[1] + bot[3] - top + 50}`); $('stage').innerHTML = out; $('stage').setAttribute('aria-label', $('txt').value.replace(/\n/g, ' '));
  $('note').textContent = miss ? 'بعض المحارف لم تُرسم بعد. الخط الآن للعربية وأرقامها وعلاماتها.' : '';
}
themes.forEach(([b, f], i) => { const n = el('button', { 'aria-pressed': i === 0, 'aria-label': ['برتقالي على فحمي', 'فحمي على برتقالي', 'أسود على أصفر', 'أسود على أبيض', 'وردي على عنابي'][i], style: `background:linear-gradient(135deg,${b} 50%,${f} 50%)` }); n.onclick = () => { th = i; [...$('sw').children].forEach((c, j) => c.setAttribute('aria-pressed', j === i)); $('try').style.cssText = `--bg:${b};--fg:${f}`; }; $('sw').append(n); });
$('txt').oninput = stage; stage();
$('copy').onclick = async e => { const s = $('stage'), x = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${s.getAttribute('viewBox')}" fill="${themes[th][1]}">${s.innerHTML}</svg>`, b = e.currentTarget; let ok = true; try { await navigator.clipboard.writeText(x); } catch { const a = el('textarea'); a.value = x; document.body.append(a); a.select(); ok = document.execCommand('copy'); a.remove(); } b.textContent = ok ? 'نُسخ' : 'تعذّر النسخ'; setTimeout(() => b.textContent = 'انسخ SVG', 1800); };

// الأفكار
document.querySelectorAll('[data-g]').forEach(s => { const t = T(s.dataset.g); s.setAttribute('viewBox', box(t.d).join(' ')); s.setAttribute('preserveAspectRatio', 'xMaxYMid meet'); s.innerHTML = P(t.d); });

// المقارنة
let wi = 0, ri = 0;
const sample = (f, h) => { const w = f.w[wi], vb = `viewBox="-20 -1180 ${w.W + 40} 1760" preserveAspectRatio="xMaxYMid meet"`; return w.img ? `<svg ${vb} role="img" aria-label="عينة ${f.n}"><image href="${w.img}" x="-20" y="-1180" width="${w.W + 40}" height="1760"/></svg>` : `<svg ${vb} role="img" aria-label="عينة ${f.n}">${P(w.d)}</svg>`; };
function cmp() {
  const t = T(COMPARE.words[wi]), f = COMPARE.fonts[ri], mw = Math.max(t.w, f.w[wi].W) + 60, pad = (w, inner) => `<svg viewBox="0 -1020 ${mw} 1500" preserveAspectRatio="xMaxYMid meet" role="img" aria-label="${COMPARE.words[wi]}"><g transform="translate(${mw - w - 30} 0)">${inner}</g></svg>`, w = f.w[wi];
  $('duel').innerHTML = `<div><span>ضرام</span>${pad(t.w, P(t.d))}</div><div><span>${f.n}</span>${pad(w.W, w.img ? `<image href="${w.img}" x="-20" y="-1180" width="${w.W + 40}" height="1760"/>` : P(w.d))}</div>`;
  $('list').innerHTML = ''; COMPARE.fonts.forEach((g, i) => { const b = el('button', { 'aria-pressed': i === ri }, `<span>${g.n}</span>${sample(g)}`); b.onclick = () => { ri = i; cmp(); $('duel').scrollIntoView({ block: 'nearest' }); }; $('list').append(b); });
  [...$('words').children].forEach((b, i) => b.setAttribute('aria-pressed', i === wi));
}
COMPARE.words.forEach((w, i) => { const b = el('button', { class: 'btn' }, w); b.onclick = () => { wi = i; cmp(); }; $('words').append(b); }); cmp();

// الملصقات
const dot = T('.').d, D0 = box(dot), ember = (x, y, s, fill, r = 0) => P(dot, fill, `transform="translate(${x} ${y}) rotate(${r}) scale(${s / D0[3]}) translate(${-D0[0] - D0[2] / 2} ${-D0[1] - D0[3] / 2})"`);
const poster = (label, bg, inner) => `<svg viewBox="0 0 600 800" role="img" aria-label="${label}"><rect width="600" height="800" fill="${bg}"/>${inner}</svg>`;
const leaves = () => { let o = ''; for (let r = 0; r < 5; r++) for (let c = 0; c < 6; c++) o += ember(50 + c * 100, 60 + r * 92, 74, (r * 2 + c) % 5 === 0 ? '#c9f26b' : '#1f8a4c', r % 2 ? 90 : 0); return o; };
const stripes = Array.from({ length: 9 }, (_, i) => `<rect x="${i * 75}" width="37.5" height="800" fill="#12309e"/>`).join('');
$('posters').innerHTML = [
  poster('ملصق فيلم: رحلة الصقر', '#f2b705', `<circle cx="210" cy="250" r="150" fill="${E}"/>${fit('ح', 40, 90, 540, 420, K)}<circle cx="338" cy="176" r="13" fill="#f2b705"/>${fit('رحلة الصقر', 40, 590, 520, 160, K)}`),
  poster('علبة شاي بالنعناع', '#0d4a2b', `${leaves()}<rect y="500" width="600" height="300" fill="#c9f26b"/>${fit('شاي النعناع', 40, 560, 520, 180, '#0d4a2b')}`),
  poster('ملصق أمسية: ليلة الشموع', '#23103a', `${fit('م', 170, 70, 260, 400, '#ff8a3c')}<rect x="215" y="478" width="170" height="110" fill="#ffd9c2"/>${fit('ليلة الشموع', 40, 636, 520, 124, '#ffd9c2')}`),
  poster('قميص لاعب رقمه تسعة', '#1e46e0', `${stripes}${fit('٩', 150, 270, 300, 420, W)}${fit('العاصفة', 120, 90, 360, 130, W)}`),
  poster('غلاف مجلة: من يملك المدينة؟', E, `${line('من', 560, 205, 158, K)}${line('يملك', 560, 430, 158, K)}${line('المدينة؟', 560, 655, 158, W)}`),
  poster('ملصق مهرجان: طبول الليل', K, `${[300, 236, 172, 108].map((r, i) => `<circle cx="300" cy="300" r="${r}" fill="${[E, K, Y, K][i]}"/>`).join('')}${ember(300, 300, 120, W)}${fit('طبول الليل', 40, 600, 520, 160, W)}`)
].join('');

// لوحة الحروف
const list = 'ا أ إ آ ب ت ث ج ح خ د ذ ر ز س ش ص ض ط ظ ع غ ف ق ك ل م ن ه ة و ؤ ي ى ئ ء لا لأ لإ لآ ٱ ـ پ چ ژ ڤ ک گ'.split(' '), FN = ['منفصل', 'أول', 'وسط', 'آخر']; let ch = 'ع', fi = 0;
list.forEach(c => { const t = T(c), b = el('button', { 'aria-label': c }, `<svg viewBox="${t.w / 2 - 640} -900 1280 1280">${P(t.d)}</svg>`); b.dataset.c = c; b.onclick = () => { ch = c; fi = 0; board(); }; $('grid').append(b); });
function board() {
  const F = Diram.F, fs = F.f[ch]; if (fs[fi] == null) fi = 0; const g = F.g[fs[fi]], [d, adv] = g, cx = adv / 2, x0 = cx - 520; let o = `<path d="M${x0} 0h1040" stroke="${K}" stroke-width="3" opacity=".35"/>` + P(d, K);
  let p = null, s0 = null; for (const [, c, a] of d.matchAll(/([MLCZ])([^MLCZ]*)/g)) { const n = (a.match(/-?\d*\.?\d+/g) || []).map(Number), hd = (x, y, u, v) => `<path d="M${x} ${y}L${u} ${v}" stroke="${Y}" stroke-width="3.5"/><circle cx="${u}" cy="${v}" r="8" fill="${Y}"/>`, nd = (x, y) => `<rect x="${x - 9}" y="${y - 9}" width="18" height="18" fill="${W}" stroke="${K}" stroke-width="4"/>`; if (c === 'C') { o += hd(...p, n[0], n[1]) + hd(n[4], n[5], n[2], n[3]) + nd(...p); p = [n[4], n[5]]; } else if (c !== 'Z') { if (c === 'L') o += nd(...p); p = n; } else o += ''; }
  $('board').setAttribute('viewBox', `${x0} -930 1040 1300`); $('board').innerHTML = o; $('board').setAttribute('aria-label', `الحرف ${ch}، ${FN[fi]}`);
  $('forms').innerHTML = ''; fs.forEach((v, i) => { if (v == null) return; const b = el('button', { 'aria-pressed': i === fi }, FN[i]); b.onclick = () => { fi = i; board(); }; $('forms').append(b); });
  [...$('grid').children].forEach(b => b.setAttribute('aria-pressed', b.dataset.c === ch));
}
board();
{ const a = T('٩٨٧٦٥٤٣٢١٠'.split('').reverse().join('')), b = T('؟ ! ، ؛ : « » ( ) ٪ * + = /'), w = Math.max(a.w, b.w); $('marks').setAttribute('viewBox', `0 -680 ${w} 1900`); $('marks').innerHTML = P(a.d, '', `transform="translate(${w - a.w})"`) + P(b.d, E, `transform="translate(${w - b.w} 1000)"`); }
