import { measure } from './body';
import { clamp, fitParabola, median, quantile, slope } from './math';
import type { MomentEvent, PoseSample } from './types';

/*
 * كاشف القفز.
 *
 * الجسم في الهواء يتبع قطعًا مكافئًا تحكمه الجاذبية وحدها. لذلك لا نسأل «هل ارتفع الشخص؟»
 * بل: هل اندفع الجذع للأعلى، وغادرت القدمان معًا مستوى الأرض، ثم تباطأ بمعدل يوافق الجاذبية؟
 * هذا يستبعد القرفصاء والوقوف ورفع الذراعين واهتزاز الكاميرا، ويعطي زمن الذروة بدقة أعلى
 * من المسافة بين إطارين.
 *
 * كل الأطوال منسوبة إلى طول الجسم H، فلا يهم بُعد الشخص عن الكاميرا.
 */

interface S {
  t: number;
  /** ارتفاع الجذع (للأعلى موجب) بعد حذف حركة الكاميرا. */
  y: number;
  feet: number | null;
  x: number;
  size: number;
}

type State = 'ground' | 'air' | 'falling' | 'rejected';

interface Track {
  id: number;
  hist: S[];
  ground: S[];
  air: S[];
  state: State;
  since: number;
  readyAt: number;
  last: number;
}

export interface LiveHeight {
  t: number;
  person: number;
  /** ارتفاع الجذع فوق وضع الوقوف، منسوبًا إلى الطول. */
  rise: number;
  state: State;
}

/** مدة الذاكرة التي يُستخرج منها وضع الوقوف. */
const BASE_MS = 2400;
const G_BODY = 9.81 / 1.7; // الجاذبية بوحدة «طول جسم/ث²»

export class JumpDetector {
  private tracks: Track[] = [];
  private nextId = 1;
  /** آخر ارتفاع مقيس لكل شخص — يغذي المنحنى الحي. */
  live: LiveHeight[] = [];

  /** sensitivity: 0.6 صارم … 1 عادي … 1.6 يلتقط القفزات الصغيرة. */
  constructor(public sensitivity = 1) {}

  /** سبب استبعاد آخر حركة صاعدة، للتشخيص. */
  onreject: (why: string) => void = () => {};

  reset() {
    this.tracks = [];
    this.live = [];
  }

  get airborne() {
    return this.tracks.some((k) => k.state === 'air');
  }

  push(s: PoseSample): MomentEvent[] {
    const out: MomentEvent[] = [];
    this.live = [];
    const used = new Set<Track>();
    for (const pose of s.poses) {
      const b = measure(pose, s.aspect);
      if (!b || b.size < 0.12) continue;
      const cur: S = {
        t: s.t,
        y: -(b.cy - s.cam.y),
        feet: b.feet === null ? null : -(b.feet - s.cam.y),
        x: b.cx - s.cam.x,
        size: b.size,
      };
      let tr: Track | undefined;
      let best = Infinity;
      for (const k of this.tracks) {
        if (used.has(k)) continue;
        const p = k.hist[k.hist.length - 1];
        const d = Math.hypot(p.x - cur.x, p.y - cur.y);
        if (d < best && d < Math.max(0.25, cur.size * 0.5)) {
          best = d;
          tr = k;
        }
      }
      if (!tr) {
        tr = { id: this.nextId++, hist: [], ground: [], air: [], state: 'ground', since: s.t, readyAt: 0, last: s.t };
        this.tracks.push(tr);
      }
      used.add(tr);
      const ev = this.step(tr, cur);
      if (ev) out.push(ev);
    }
    this.tracks = this.tracks.filter((k) => s.t - k.last < 700);
    return out;
  }

  private step(k: Track, cur: S): MomentEvent | null {
    const H = quantile([...k.hist.filter((h) => cur.t - h.t < 2000).map((h) => h.size), cur.size], 0.75);
    k.hist.push(cur);
    k.last = cur.t;
    while (k.hist.length && cur.t - k.hist[0].t > 3000) k.hist.shift();

    const since = (ms: number) => k.ground.filter((g) => cur.t - g.t < ms);
    // الانثناء قبل القفز وبعده يخفض الجذع فقط، لذا نأخذ شريحة عليا لا الوسيط.
    const trunkBase = k.ground.length ? quantile(since(BASE_MS).map((g) => g.y), 0.7) : cur.y;
    const feetSeen = since(1500).flatMap((g) => (g.feet === null ? [] : [g.feet]));
    const feetBase = feetSeen.length >= 2 ? median(feetSeen) : null;
    const rise = (cur.y - trunkBase) / H;
    const feetRise = (f: S) => (feetBase !== null && f.feet !== null ? (f.feet - feetBase) / H : null);

    // السرعة من آخر 100 مللي ثانية، أو من عينتين على الأقل إن كان الجهاز بطيئًا.
    const recent = k.hist.filter((h, i) => i >= k.hist.length - 2 || cur.t - h.t <= 102);
    const vy = (slope(recent) * 1000) / H;
    const feetPts = recent.flatMap((r) => (r.feet === null ? [] : [{ t: r.t, y: r.feet }]));
    const vf = (slope(feetPts) * 1000) / H;
    const sens = this.sensitivity;
    const fr = feetRise(cur);

    this.live.push({ t: cur.t, person: k.id, rise, state: k.state });

    if (k.state === 'ground') {
      const g = k.ground;
      const armed = g.length >= 5 && cur.t - g[0].t >= 300 && cur.t >= k.readyAt;
      const lifted = fr !== null ? fr > 0.018 / sens && vf > 0.3 / sens : cur.feet === null && rise > 0.05 / sens;
      // في قفزة صغيرة تهبط السرعة خلال عُشر ثانية، وقد تقع كلها بين عينتين على جهاز بطيء.
      // لذا نقبل أيضًا من وُجد مرتفعًا بوضوح وكانت قدماه على الأرض قبل لحظات.
      const before = k.hist.slice(-3, -1);
      const wasDown = g.some((x) => (before.includes(x) || cur.t - x.t < 160) && (feetRise(x) ?? 1) < 0.015);
      const aloft = fr !== null && fr > 0.05 / sens && rise > 0.04 / sens && wasDown;
      if (armed && ((vy > 0.55 / sens && lifted) || aloft)) {
        k.state = 'air';
        k.since = cur.t;
        k.air = k.hist.slice(-2);
      } else {
        g.push(cur);
        while (g.length && cur.t - g[0].t > BASE_MS) g.shift();
      }
      return null;
    }

    if (k.state === 'air') {
      k.air.push(cur);
      const top = Math.max(...k.air.map((a) => a.y));
      const fit = fitParabola(k.air.filter((a) => a.y > top - 0.16 * H));
      const passed =
        (fit && fit.a < 0 && k.air.length >= 4 && fit.apexT <= cur.t && vy < 0.25) ||
        (vy < 0 && cur.y < top - 0.008 * H);
      if (!passed) {
        if (cur.t - k.since > 1100) {
          this.onreject('لا ذروة خلال 1.1 ثانية');
          this.toGround(k, cur);
        }
        return null;
      }
      const maxFeet = Math.max(...k.air.map((a) => feetRise(a) ?? -1));
      const maxRise = (top - trunkBase) / H;
      const gravity = fit && fit.a < 0 ? (-2 * fit.a * 1e6) / H : null;
      const highEnough =
        feetBase !== null && maxFeet > -1 ? maxFeet >= 0.032 / sens && maxRise >= 0.03 / sens : maxRise >= 0.07 / sens;
      // الفحص الفيزيائي يحتاج عينات كافية ليكون ذا معنى.
      const ballistic = k.air.length < 5 || gravity === null || (gravity > G_BODY * 0.25 && gravity < G_BODY * 3);
      k.since = cur.t;
      if (!highEnough || !ballistic) {
        k.state = 'rejected';
        this.onreject(`قدم ${maxFeet.toFixed(3)} جذع ${maxRise.toFixed(3)} جاذبية ${gravity?.toFixed(1)} عينات ${k.air.length}`);
        return null;
      }
      k.state = 'falling';
      const apex = this.apex(k.air, cur.t) ?? cur.t;
      const fitQ = gravity ? 1 - clamp(Math.abs(Math.log2(gravity / G_BODY)) / 2) : 0.5;
      const ev: MomentEvent = {
        kind: 'jump',
        t: apex,
        person: k.id,
        confidence: clamp(0.45 + 0.3 * fitQ + 0.25 * clamp(Math.max(maxFeet, maxRise) / 0.15)),
        rise: maxFeet > -1 ? Math.min(maxRise, maxFeet) : maxRise,
      };
      return ev;
    }

    // falling / rejected: ننتظر الهبوط كي لا تُحسب القفزة مرتين.
    const landed = fr !== null ? fr < 0.025 : rise < 0.03;
    if (landed || cur.t - k.since > 800) this.toGround(k, cur);
    return null;
  }

  private toGround(k: Track, cur: S) {
    k.state = 'ground';
    k.air = [];
    // بلا قدمين مرئيتين يشبه النهوض من امتصاص الهبوط قفزةً ثانية، فننتظر حتى يستقر.
    k.readyAt = cur.t + (cur.feet === null ? 700 : 120);
    k.ground = k.ground.filter((g) => cur.t - g.t < BASE_MS);
    k.ground.push(cur);
  }

  private apex(pts: readonly S[], tGuess: number): number | null {
    if (!pts.length) return null;
    const top = pts.reduce((a, b) => (b.y > a.y ? b : a));
    const near = pts.filter((p) => Math.abs(p.t - top.t) <= 150);
    const f = fitParabola(near);
    if (f && f.a < 0 && near.length >= 4) return clamp(f.apexT, top.t - 60, Math.min(tGuess, top.t + 60));
    return top.t;
  }

  /** بعد وصول إطارات ما بعد الذروة، تُحسب الذروة من جديد على جانبيها معًا. */
  refine(ev: MomentEvent): number {
    const k = this.tracks.find((x) => x.id === ev.person);
    if (!k) return ev.t;
    const pts = k.hist.filter((h) => Math.abs(h.t - ev.t) <= 170);
    return pts.length >= 4 ? (this.apex(pts, Infinity) ?? ev.t) : ev.t;
  }

  /** موقع الشخص الحالي، لربط الحدث بالهيكل الصحيح عند وجود عدة أشخاص. */
  where(person: number, t: number): { x: number; y: number } | null {
    const k = this.tracks.find((x) => x.id === person);
    if (!k) return null;
    const h = k.hist.reduce<S | null>((a, b) => (!a || Math.abs(b.t - t) < Math.abs(a.t - t) ? b : a), null);
    return h ? { x: h.x, y: -h.y } : null;
  }
}
