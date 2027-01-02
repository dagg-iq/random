{
const $ = s => document.querySelector(s), N = ['خفيف', 'عادي', 'متوسط', 'عريض', 'أسود'], V = [300, 400, 500, 700, 900], F = ['Light', 'Regular', 'Medium', 'Bold', 'Black'];
const ed = $('#ed'), w = $('#w'), s = $('#s'), wide = innerWidth;
if (wide < 700) s.value = 44;
const set = () => { ed.style.fontWeight = V[w.value]; ed.style.fontSize = s.value + 'px'; ed.style.lineHeight = s.value < 30 ? 1.85 : 1.5; $('#wo').textContent = N[w.value]; $('#so').textContent = s.value; };
w.oninput = s.oninput = set; set();
const T = [['عنوان', 'المدن التي لا تنام تكتب حكاياتها ليلاً', 4, 78], ['فقرة', 'يكتب الناس كل يوم رسائل وعناوين، ويقرؤون صفحات طويلة على شاشات صغيرة؛ لذلك يحتاج الخط الجيد إلى وضوح وهدوء قبل أي شيء آخر. وحين يكبر في عنوان أو ملصق، عليه أن يقف وحده بلا زينة.', 1, 22], ['تشكيل', 'إنَّ اللُّغَةَ بَيْتُ الوُجودِ، والخَطُّ بابُها.', 2, 60], ['أرقام ولاتيني', 'موعد الرحلة ٧:٤٥ مساءً، بوابة B12، والسعر 1,250 ريالاً', 3, 48]];
T.forEach(([n, t, a, b]) => { const e = document.createElement('button'); e.textContent = n; e.onclick = () => { ed.textContent = t; w.value = a; s.value = wide < 700 ? Math.min(b, 44) : b; set(); }; $('#ch').append(e); });
$('#ws').innerHTML = N.map((n, i) => `<div style="font-weight:${V[i]}"><span>${n} ${V[i]}</span><p>كل صباح يبدأ بكلمة واضحة</p></div>`).join('');
$('#sz').innerHTML = [[13, 400], [16, 400], [20, 400], [28, 500], [44, 700]].map(([z, g]) => `<div><span>${z} بكسل</span><p style="font-size:${z}px;font-weight:${g};line-height:${z > 30 ? 1.5 : 1.8}">${z > 30 ? 'القراءة عادة هادئة، والخط صديقها الصامت.' : 'القراءة عادة هادئة، والخط صديقها الصامت. حين تنسى أنك تقرأ حروفاً وتبقى مع المعنى وحده، يكون الخط قد أدّى عمله كاملاً.'}</p></div>`).join('');
const R = [['sawi', 'سويّ'], ['thm-sans', 'ثمانية سانس'], ['thm-serif', 'ثمانية للنصوص'], ['plex', 'IBM Plex'], ['vazirmatn', 'وزير متن'], ['noto-sans', 'Noto Sans'], ['noto-naskh', 'Noto Naskh'], ['cairo', 'القاهرة'], ['tajawal', 'تجوّل'], ['almarai', 'المراعي'], ['markazi', 'مركزي']];
const list = k => { $('#list').innerHTML = R.map(([f, n], i) => `<div class="row${i ? '' : ' me'}"><b>${n}</b><img alt="عينة ${n}" src="img/${f}-${k}.${f.startsWith('thm') ? 'png' : 'svg'}"></div>`).join(''); $('#th').ariaPressed = k === 'h'; $('#tp').ariaPressed = k === 'p'; };
$('#th').onclick = () => list('h'); $('#tp').onclick = () => list('p'); list('h');
const A = [...'ابتثجحخدذرزسشصضطظعغفقكلمنهوي', 'ة', 'ى', 'ء', 'أ', 'إ', 'آ', 'ؤ', 'ئ', 'لا', 'پ', 'چ', 'ژ', 'ڤ', 'ک', 'گ', ...'٠١٢٣٤٥٦٧٨٩', '؟', '!', '،', '؛', ':', '«', '»', '٪', 'ٱ', 'ـ', '(', ')', '.', '…', '-', '/', '*', '+', '='], J = 'بتثجحخسشصضطظعغفقكلمنهيئپچڤکگ', E = 'اأإآدذرزوؤةىژ', Z = '\u200d';
const show = c => { $('#bg').textContent = c; const j = J.includes(c), e = E.includes(c) || c === 'لا'; $('#fm').innerHTML = [['منفصل', c], ['أول', j && c + Z], ['وسط', j && Z + c + Z], ['آخر', (j || e) && Z + c]].filter(x => x[1]).map(([n, t]) => `<div><b>${t}</b>${n}</div>`).join(''); document.querySelectorAll('#gr button').forEach(b => b.ariaPressed = b.textContent === c); };
A.forEach(c => { const b = document.createElement('button'); b.textContent = c; b.onclick = () => show(c); $('#gr').append(b); }); show('ع');
$('#dl').innerHTML = F.map((f, i) => `<a href="fonts/Sawi-${f}.otf" download style="font-weight:${V[i]}">${N[i]}<small>OTF</small></a>`).join('');
}
