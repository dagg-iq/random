import type { Quality } from '../camera/camera';
import type { Mode } from '../engine';
import type { Look } from '../imaging/enhance';

export interface Settings {
  mode: Mode;
  look: Look;
  group: boolean;
  sensitivity: number;
  freeze: boolean;
  quality: Quality;
  voice: boolean;
  beeps: boolean;
  review: boolean;
  overlay: boolean;
  height: number;
}

const DEFAULTS: Settings = {
  mode: 'auto',
  look: 'natural',
  group: false,
  sensitivity: 1,
  freeze: true,
  quality: 'hd',
  voice: true,
  beeps: true,
  review: true,
  overlay: true,
  height: 170,
};

export function loadSettings(): Settings {
  try {
    return { ...DEFAULTS, ...JSON.parse(localStorage.getItem('lamha') ?? '{}') };
  } catch {
    return { ...DEFAULTS };
  }
}

export function saveSettings(s: Settings) {
  try {
    localStorage.setItem('lamha', JSON.stringify(s));
  } catch {
    /* التخزين محجوب: تبقى الإعدادات لهذه الجلسة */
  }
}

type Row =
  | { key: 'group' | 'freeze' | 'voice' | 'beeps' | 'review' | 'overlay'; name: string; hint: string }
  | { key: 'sensitivity' | 'quality'; name: string; hint: string; options: [string | number, string][] }
  | { key: 'height'; name: string; hint: string; number: [number, number] };

const ROWS: Row[] = [
  { key: 'freeze', name: 'تجميد الحركة', hint: 'غالق سريع يمنع ضبابية القفز. يحتاج إضاءة جيدة.' },
  { key: 'group', name: 'قفز جماعي', hint: 'يتابع حتى أربعة أشخاص، ويبطئ التحليل قليلًا.' },
  { key: 'sensitivity', name: 'الحساسية', hint: 'ارفعها لالتقاط قفزات الأطفال والقفزات الصغيرة.', options: [[0.7, 'منخفضة'], [1, 'عادية'], [1.5, 'عالية']] },
  { key: 'quality', name: 'الدقة', hint: 'القصوى تصل إلى 4K على الأجهزة القوية، بإطارات أقل للاختيار منها.', options: [['hd', '1080p سريع'], ['max', 'القصوى']] },
  { key: 'voice', name: 'إرشاد صوتي', hint: 'ينبهك من بعيد إن كنت خارج الكادر.' },
  { key: 'beeps', name: 'أصوات التنبيه', hint: 'نغمة عند الجاهزية وعند كل لقطة.' },
  { key: 'review', name: 'عرض اللقطة فورًا', hint: 'تظهر على الشاشة ثانيتين ثم تعود الكاميرا.' },
  { key: 'overlay', name: 'إطار التتبّع', hint: 'زوايا حول الشخص على الشاشة فقط، لا تظهر في الصورة.' },
  { key: 'height', name: 'طولك بالسنتيمتر', hint: 'لحساب ارتفاع القفزة بشكل تقريبي.', number: [80, 220] },
];

export function renderSettings(
  form: HTMLFormElement,
  s: Settings,
  ctx: { canFreeze: boolean | null; torch: boolean; torchOn: boolean },
  change: (key: keyof Settings | 'torch', value: unknown) => void,
) {
  const rows = ROWS.map((r) => {
    let hint = r.hint;
    let off = false;
    if (r.key === 'freeze' && ctx.canFreeze === false) {
      hint = 'كاميرا هذا المتصفح لا تسمح بالتحكم بالغالق. متاح غالبًا في Chrome على أندرويد.';
      off = true;
    }
    const id = `set-${r.key}`;
    const field =
      'options' in r
        ? `<select id="${id}">${r.options.map(([v, n]) => `<option value="${v}"${String(s[r.key]) === String(v) ? ' selected' : ''}>${n}</option>`).join('')}</select>`
        : 'number' in r
          ? `<input id="${id}" type="number" inputmode="numeric" min="${r.number[0]}" max="${r.number[1]}" value="${s.height}">`
          : `<input id="${id}" type="checkbox"${s[r.key] && !off ? ' checked' : ''}${off ? ' disabled' : ''}>`;
    return `<label for="${id}"${off ? ' class="off"' : ''}>${r.name}<small>${hint}</small>${field}</label>`;
  });
  if (ctx.torch)
    rows.splice(1, 0, `<label for="set-torch">إضاءة الكشاف<small>مفيدة في الأماكن المظلمة والقريبة.</small><input id="set-torch" type="checkbox"${ctx.torchOn ? ' checked' : ''}></label>`);
  form.innerHTML = rows.join('');
  form.onchange = (e) => {
    const el = e.target as HTMLInputElement | HTMLSelectElement;
    const key = el.id.slice(4) as keyof Settings | 'torch';
    if (el instanceof HTMLInputElement && el.type === 'checkbox') return change(key, el.checked);
    if (key === 'sensitivity') return change(key, Number(el.value));
    if (key === 'height') {
      const v = Math.min(220, Math.max(80, Number(el.value) || 170));
      el.value = String(v);
      return change(key, v);
    }
    change(key, el.value);
  };
}
