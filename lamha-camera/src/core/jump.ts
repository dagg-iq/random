import { measure } from './body';
import { clamp, fitParabola, quantile, slope } from './math';
import type { MomentEvent, PoseSample } from './types';

/*
 * كاشف القفز، الإصدار الثاني.
 *
 * الإصدار الأول حاول أن يقرر لحظة الإقلاع. عند قياسه على تسجيلات حقيقية فاتته قفزات كثيرة،
 * لأن لحظة الإقلاع أكثر اللحظات ضبابية، ولأن أصابع القدم تتدلى في الهواء فتخفي الارتفاع.
 *
 * الصور محفوظة في المخزن الدائري، فلا داعي للاستعجال: ننتظر حتى يبدأ الجسم بالنزول ثم نحكم
 * على القفزة كاملة. القفزة «تلة» في ارتفاع الكاحلين معًا: كانا على الأرض، صعدا بسرعة، ثم نزلا،
 * والجذع صعد معهما فوق وضع الوقوف.
 *   - القرفصاء: الكاحلان ثابتان.       - الركلة والمشي: كاحل واحد فقط.
 *   - الانحناء: الجذع منخفض.           - صعود درجة: لا نزول بعده.
 *
 * الأطوال منسوبة إلى طول الجسم H، فلا يهم بُعد الشخص عن الكاميرا.
 */

interface S {
  t: number;
  /** ارتفاع الجذع (للأعلى موجب) بعد حذف حركة الكاميرا. */
  y: number;
  al: number | null;
  ar: number | null;
  x: number;
  size: number;
}

type State = 'ground' | 'air';

interface Track {
  id: number;
  hist: S[];
  state: State;
  last: number;
  /** ذروة آخر قفزة التُقطت؛ أي قفزة جديدة يجب أن تُقلع بعدها. */
  lastApex: number;
  lastReject: number;
  lost: boolean;
}

export interface LiveHeight {
  t: number;
  person: number;
  /** ارتفاع الجذع فوق وضع الوقوف، منسوبًا إلى الطول. */
  rise: number;
  state: State;
}

interface View {
  H: number;
  /** ارتفاع الكاحل الأخفض فوق الأرض لكل عينة. */
  lift: (number | null)[];
  stand: number;
}

const G_BODY = 9.81 / 1.7; // الجاذبية بوحدة «طول جسم/ث²»
const MEMORY = 3000;
/** أقل ارتفاع للكاحلين معًا كي تُعد قفزة (نحو 5 سم لشخص بالغ). */
const MIN_LIFT = 0.03;
/** عند غياب القدمين عن الكادر نطلب ارتفاعًا أوضح للجذع. */
const MIN_TRUNK = 0.055;

export class JumpDetector {
  private tracks: Track[] = [];
  private nextId = 1;
  live: LiveHeight[] = [];
  /** شخص ينثني أو بدأ يرتفع: نحفظ كل إطار من الآن. */
  anticipating = false;

  /** sensitivity: 0.7 صارم … 1 عادي … 1.5 يلتقط أصغر القفزات. */
  constructor(public sensitivity = 1) {}

  /** سبب استبعاد حركة صاعدة، للتشخيص. */
  onreject: (why: string) => void = () => {};

  reset() {
    this.tracks = [];
    this.live = [];
    this.anticipating = false;
  }

  get airborne() {
    return this.tracks.some((k) => k.state === 'air');
  }

  push(s: PoseSample): MomentEvent[] {
    const out: MomentEvent[] = [];
    this.live = [];
    this.anticipating = false;
    const used = new Set<Track>();
    for (const pose of s.poses) {
      const b = measure(pose, s.aspect);
      if (!b || b.size < 0.1) continue;
      const up = (v: number | null) => (v === null ? null : -(v - s.cam.y));
      const cur: S = { t: s.t, y: -(b.cy - s.cam.y), al: up(b.ankles[0]), ar: up(b.ankles[1]), x: b.cx - s.cam.x, size: b.size };
      let tr: Track | undefined;
      let best = Infinity;
      for (const k of this.tracks) {
        if (used.has(k)) continue;
        const p = k.hist[k.hist.length - 1];
        const d = Math.hypot(p.x - cur.x, p.y - cur.y);
        if (d < best && d < Math.max(0.3, cur.size * 0.6)) {
          best = d;
          tr = k;
        }
      }
      if (!tr) {
        tr = { id: this.nextId++, hist: [], state: 'ground', last: s.t, lastApex: -Infinity, lastReject: -Infinity, lost: false };
        this.tracks.push(tr);
      }
      used.add(tr);
      tr.hist.push(cur);
      tr.last = cur.t;
      tr.lost = false;
      while (cur.t - tr.hist[0].t > MEMORY) tr.hist.shift();
      const ev = this.judge(tr);
      if (ev) out.push(ev);
    }
    for (const k of this.tracks) {
      if (used.has(k) || k.lost || s.t - k.last < 110) continue;
      k.lost = true;
      const ev = this.vanished(k);
      if (ev) out.push(ev);
    }
    this.tracks = this.tracks.filter((k) => s.t - k.last < 1200);
    return out;
  }

  private view(k: Track): View {
    const h = k.hist;
    const H = quantile(h.map((p) => p.size), 0.75);
    // مستوى الأرض هو الشريحة الدنيا لا المتوسط: من يقفز باستمرار يقضي نصف وقته في الهواء.
    const floor = (pick: (p: S) => number | null) => {
      const v = h.flatMap((p) => pick(p) ?? []);
      return v.length >= 4 ? quantile(v, 0.3) : null;
    };
    const fl = floor((p) => p.al);
    const fr = floor((p) => p.ar);
    const lift = h.map((p) =>
      fl === null || fr === null || p.al === null || p.ar === null ? null : Math.min(p.al - fl, p.ar - fr) / H,
    );
    const ground = h.filter((_, i) => (lift[i] ?? 0) < 0.015).map((p) => p.y);
    const stand = quantile(ground.length ? ground : h.map((p) => p.y), 0.8);
    return { H, lift, stand };
  }

  private judge(k: Track): MomentEvent | null {
    const h = k.hist;
    const n = h.length - 1;
    const cur = h[n];
    const v = this.view(k);
    const { H, lift, stand } = v;
    const sens = this.sensitivity;
    const trunk = (p: S) => (p.y - stand) / H;
    const now = lift[n];
    k.state = (now ?? 0) > MIN_LIFT / sens && trunk(cur) > 0 ? 'air' : 'ground';
    if (now === null && trunk(cur) > MIN_TRUNK / sens) k.state = 'air';
    this.live.push({ t: cur.t, person: k.id, rise: trunk(cur), state: k.state });
    if (trunk(cur) < -0.035 || (now ?? 0) > 0.012 || trunk(cur) > 0.02) this.anticipating = true;
    if (n < 4 || cur.t - h[0].t < 250) return null;

    const feetKnown = lift.slice(-8).filter((x) => x !== null).length >= 3;
    const sig = feetKnown ? lift : h.map(trunk);
    const min = (feetKnown ? MIN_LIFT : MIN_TRUNK) / sens;

    // قمة التلة خلال نصف الثانية الأخيرة، وبعد آخر قفزة.
    let p = -1;
    for (let i = n; i >= 0 && cur.t - h[i].t <= 520; i--) {
      const x = sig[i];
      if (x !== null && h[i].t > k.lastApex + 90 && (p < 0 || x > sig[p]!)) p = i;
    }
    if (p < 1 || p === n) return null;
    const L = sig[p]!;
    if (L < min) return null;
    // في القفزات العالية يكفي نزول 4% من الطول، فلا ننتظر ثلث ارتفاع كبير.
    const falling = (sig[n] ?? Infinity) <= Math.max(0.68 * L, L - 0.04);
    if (!falling) return null;

    const no = (why: string) => {
      if (h[p].t - k.lastReject > 300) {
        k.lastReject = h[p].t;
        this.onreject(`${why} (ارتفاع ${(L * 100).toFixed(1)}% من الطول)`);
      }
      return null;
    };

    // آخر لحظة كانت فيها القدمان على الأرض قبل الذروة.
    let off = -1;
    for (let i = p - 1; i >= 0; i--) {
      const x = sig[i];
      if (x !== null && x <= 0.34 * L) {
        off = i;
        break;
      }
    }
    if (off < 0 || h[p].t - h[off].t > 560) return no('صعود بطيء');
    if (h[off].t <= k.lastApex) return null;

    const near = h.filter((q) => Math.abs(q.t - h[p].t) <= 100);
    const top = Math.max(...near.map(trunk));
    const low = Math.min(...h.filter((q) => q.t >= h[off].t - 120 && q.t <= h[p].t).map(trunk));
    if (feetKnown) {
      if (top < Math.max(0.008 / sens, 0.2 * L)) return no('الجذع لم يرتفع فوق وضع الوقوف');
      if (top - low < 0.45 * L) return no('ارتفعت القدمان دون الجذع');
      // قفزة وهمية في إطار واحد سببها خطأ في تتبع القدم.
      const wide = h.filter((q, i) => Math.abs(q.t - h[p].t) < 200 && (sig[i] ?? 0) > 0.45 * L).length;
      if (wide < 2 && h[p + 1].t - h[p - 1].t < 130) return no('ومضة في التتبع');
    } else {
      const f = fitParabola(h.filter((q) => Math.abs(q.t - h[p].t) <= 200 && trunk(q) > 0.25 * L));
      const g = f ? (-2 * f.a * 1e6) / H : 0;
      if (f && (g < G_BODY * 0.3 || g > G_BODY * 3.5)) return no('لا توافق الجاذبية');
      if (h[p].t - h[off].t > 420) return no('صعود بطيء');
    }

    const t = this.apex(h, h[p].t);
    k.lastApex = Math.max(t, h[p].t);
    const arc = fitParabola(h.filter((q) => Math.abs(q.t - t) <= 260 && (sig[h.indexOf(q)] ?? 0) > 0.3 * L));
    return {
      kind: 'jump',
      t,
      person: k.id,
      confidence: clamp(0.5 + L * 4),
      gravity: arc && arc.a < 0 ? (-2 * arc.a * 1e6) / H / G_BODY : undefined,
      // القدم تتدلى في الهواء نحو 2% من الطول، فيُحذف ذلك من الارتفاع المعلن.
      rise: Math.max(0.01, feetKnown ? Math.min(L, Math.max(top, L - 0.03)) : top),
    };
  }

  /** ضاع الشخص وهو يصعد (ضبابية أو خروج من أعلى الكادر): نتوقع الذروة من سرعته. */
  private vanished(k: Track): MomentEvent | null {
    const h = k.hist;
    if (h.length < 6) return null;
    const { H, lift, stand } = this.view(k);
    const n = h.length - 1;
    const v = (slope(h.filter((p) => h[n].t - p.t <= 102)) * 1000) / H;
    const rise = (h[n].y - stand) / H;
    const up = (lift[n] ?? 0) > MIN_LIFT / this.sensitivity || (lift[n] === null && rise > MIN_TRUNK);
    if (!up || rise < 0.03 || v < 0.35 || h[n].t - k.lastApex < 250) return null;
    const t = h[n].t + Math.min(260, (v / G_BODY) * 1000);
    k.lastApex = t;
    return { kind: 'jump', t, person: k.id, confidence: 0.5, rise: rise + (v * v) / (2 * G_BODY) };
  }

  private apex(h: readonly S[], t0: number): number {
    const near = h.filter((p) => Math.abs(p.t - t0) <= 130);
    const top = near.reduce((a, b) => (b.y > a.y ? b : a));
    const pts = h.filter((p) => Math.abs(p.t - top.t) <= 150);
    const f = fitParabola(pts);
    return f && f.a < 0 && pts.length >= 4 ? clamp(f.apexT, top.t - 60, top.t + 60) : top.t;
  }

  /** بعد وصول إطارات ما بعد الذروة، تُحسب الذروة من جديد على جانبيها معًا. */
  refine(ev: MomentEvent): number {
    const k = this.tracks.find((x) => x.id === ev.person);
    if (!k || !k.hist.some((p) => Math.abs(p.t - ev.t) <= 130)) return ev.t;
    return this.apex(k.hist, ev.t);
  }

  /** أعلى لحظة قريبة لم تُلتقط، كي ينقذها الزر اليدوي إن ضُغط بعد القفزة. */
  recentPeak(now: number, within: number): number | null {
    let best: { t: number; r: number } | null = null;
    for (const k of this.tracks) {
      if (k.hist.length < 6) continue;
      const { H, lift, stand } = this.view(k);
      k.hist.forEach((p, i) => {
        const r = (p.y - stand) / H;
        if (now - p.t > within || p.t < k.lastApex + 200 || r < 0.02 || (lift[i] ?? 0.02) < 0.012) return;
        if (!best || r > best.r) best = { t: p.t, r };
      });
    }
    return (best as { t: number } | null)?.t ?? null;
  }

  /** موقع الشخص الحالي، لربط الحدث بالهيكل الصحيح عند وجود عدة أشخاص. */
  where(person: number, t: number): { x: number; y: number } | null {
    const k = this.tracks.find((x) => x.id === person);
    if (!k) return null;
    const h = k.hist.reduce<S | null>((a, b) => (!a || Math.abs(b.t - t) < Math.abs(a.t - t) ? b : a), null);
    return h ? { x: h.x, y: -h.y } : null;
  }
}
