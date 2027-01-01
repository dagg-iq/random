import { measure } from './body';
import { P, type PoseSample } from './types';

export type Advice = 'nobody' | 'dark' | 'feet' | 'headroom' | 'closer' | 'side' | 'ready';

/** يرشد من يقف بعيدًا عن الجوال إلى المكان المناسب قبل القفز. */
export function advise(s: PoseSample, needsSpace: boolean): Advice {
  const bodies = s.poses.map((p) => ({ p, b: measure(p, s.aspect) })).filter((o) => o.b);
  if (!bodies.length) return s.luma < 0.12 ? 'dark' : 'nobody';
  if (s.luma < 0.14) return 'dark';
  if (!needsSpace) return 'ready';
  for (const { p, b } of bodies) {
    if (!b) continue;
    if (b.feet === null) return 'feet';
    if (b.size < 0.26) return 'closer';
    if (b.cx / s.aspect < 0.1 || b.cx / s.aspect > 0.9) return 'side';
    // قمة الرأس فوق الأنف بنحو 8% من الطول، ونترك 15% أخرى للقفزة.
    if (p[P.nose].y - b.size * 0.23 < 0) return 'headroom';
  }
  return 'ready';
}

/** لا تتغير النصيحة إلا بعد ثباتها، كي لا يتذبذب النص ولا الصوت. */
export class Steady<T> {
  value: T;
  private next: T;
  private since = 0;
  constructor(initial: T, private holdMs: number) {
    this.value = initial;
    this.next = initial;
  }
  push(v: T, t: number): boolean {
    if (v !== this.next) {
      this.next = v;
      this.since = t;
    }
    if (this.next !== this.value && t - this.since >= this.holdMs) {
      this.value = this.next;
      return true;
    }
    return false;
  }
}
