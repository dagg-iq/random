// يطبع JSON لكل الحروف والأشكال والأوزان: يستهلكه export.py لتوحيد المسارات المتداخلة
['engine', 'glyphs', 'shaper'].forEach(f => require('../src/' + f + '.js'));
const out = {}, Z = { '': c => c, i: c => c + 'ـ', m: c => 'ـ' + c + 'ـ', f: c => 'ـ' + c };
const W = { light: .12, regular: .4, bold: .72, black: 1 };
for (const [wn, w] of Object.entries(W)) for (const [ch, c] of Object.entries(Nasl.letters)) {
  if (ch === 'ـ') continue;
  for (const f of c[3] === 'D' ? ['', 'i', 'm', 'f'] : c[3] === 'R' ? ['', 'f'] : ['']) {
    const it = Nasl.text(Z[f](ch), { w, wave: 0 }).items.find(i => i.ch === ch);
    out[`${wn}/${ch}${f ? '-' + { i: 'أول', m: 'وسط', f: 'آخر' }[f] : ''}`] = { d: Pen.d(it.c), adv: it.adv };
  }
}
for (const t of ['لا', ...'٠١٢٣٤٥٦٧٨٩']) for (const [wn, w] of Object.entries(W)) { const r = Nasl.text(t, { w }); out[`${wn}/${t}`] = { d: r.d, adv: r.width }; }
console.log(JSON.stringify(out));
