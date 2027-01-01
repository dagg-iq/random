import { ActionDetector } from './action';
import { JumpDetector } from './jump';
import { median } from './math';
import type { MomentEvent, PoseSample } from './types';

export interface Found {
  ev: MomentEvent;
  /** معامل البطء: 1 للسرعة العادية، 4 أو 8 لفيديو الحركة البطيئة. */
  slow: number;
  near: { x: number; y: number } | null;
}

/** يعيد تشغيل الكاشف على المسار المسجّل مع افتراض أن الفيديو مُبطّأ عددًا من المرات. */
export function findJumps(track: readonly PoseSample[], slow: number, sensitivity: number): Found[] {
  const d = new JumpDetector(sensitivity);
  const out: Found[] = [];
  for (const s of track) {
    for (const ev of d.push({ ...s, t: s.t / slow })) out.push({ ev, slow, near: d.where(ev.person, ev.t) });
    for (const f of out) if (s.t / slow - f.ev.t < 180) f.ev.t = d.refine(f.ev);
  }
  return out.map((f) => ({ ...f, ev: { ...f.ev, t: f.ev.t * slow } }));
}

/**
 * الفيديو البطيء يُحفظ غالبًا ممدودًا زمنيًا، فتبدو الجاذبية فيه أضعف.
 * نجرب السرعات الشائعة ونختار التي تجعل الجاذبية المقيسة أقرب إلى الحقيقية.
 */
export function findMoments(track: readonly PoseSample[], sensitivity: number): Found[] {
  let best: Found[] = [];
  let error = Infinity;
  for (const slow of [1, 2, 4, 8]) {
    const j = findJumps(track, slow, sensitivity);
    if (!j.length) continue;
    const g = j.flatMap((f) => f.ev.gravity ?? []);
    // كل مضاعفة للسرعة تغيّر الجاذبية المقيسة أربع مرات، فالتمييز واضح. والسرعة العادية مرجّحة.
    const e = (g.length ? Math.abs(Math.log2(median(g))) : 3) + (slow === 1 ? -0.5 : 0);
    if (e < error) {
      error = e;
      best = j;
    }
  }
  if (best.length) return best;
  const a = new ActionDetector(sensitivity);
  return track.flatMap((s) => {
    const ev = a.push(s);
    return ev ? [{ ev, slow: 1, near: null }] : [];
  });
}
