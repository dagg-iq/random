import { P, type Lm, type Pose, type PoseSample } from '../src/core/types';

/** مولّد عشوائي ثابت البذرة كي تكون النتائج قابلة للتكرار. */
export function rng(seed: number) {
  let s = seed >>> 0;
  const u = () => {
    s = (s + 0x6d2b79f5) | 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  return () => Math.sqrt(-2 * Math.log(u() + 1e-9)) * Math.cos(2 * Math.PI * u());
}

export interface BodyState {
  /** ارتفاع القدمين والجذع بالمتر فوق الأرض / وضع الوقوف. */
  feet: number;
  trunk: number;
  oneFoot?: number;
  armsUp?: number;
  x?: number;
  /** امتداد المعصم الأيمن جانبيًا (0..1). */
  punch?: number;
  /** تدلي أصابع القدم في الهواء (0..1)، كما في كل قفزة حقيقية. */
  toes?: number;
  camY?: number;
  camX?: number;
  scale?: number;
}

const TALL = 1.7;

export function pose(s: BodyState, H: number, floor: number, aspect: number, noise: () => number, sigma: number): Pose {
  const h = H * (s.scale ?? 1);
  const m = h / TALL;
  const cx = 0.5 + (s.x ?? 0) * (m / aspect);
  const lm: Lm[] = Array.from({ length: 33 }, () => ({ x: cx, y: 0, v: 0.99 }));
  const set = (i: number, dx: number, up: number, base: number) => {
    lm[i] = {
      x: cx + (dx * h) / aspect + (noise() * sigma) / aspect + (s.camX ?? 0) / aspect,
      y: floor - up * h - base * m + noise() * sigma + (s.camY ?? 0),
      v: 0.99,
    };
  };
  const arm = s.armsUp ?? 0;
  for (let i = 0; i <= 10; i++) set(i, 0, 0.92, s.trunk);
  set(P.shoulderL, 0.12, 0.82, s.trunk);
  set(P.shoulderR, -0.12, 0.82, s.trunk);
  set(P.elbowL, 0.16, 0.64 + arm * 0.3, s.trunk);
  set(P.elbowR, -0.16, 0.64 + arm * 0.3, s.trunk);
  set(P.wristL, 0.17, 0.48 + arm * 0.65, s.trunk);
  set(P.wristR, -0.17 - (s.punch ?? 0) * 0.35, 0.48 + arm * 0.65 + (s.punch ?? 0) * 0.3, s.trunk);
  set(P.hipL, 0.08, 0.53, s.trunk);
  set(P.hipR, -0.08, 0.53, s.trunk);
  set(P.kneeL, 0.08, 0.28, (s.trunk + s.feet) / 2);
  set(P.kneeR, -0.08, 0.28, (s.trunk + s.feet) / 2);
  const drop = 0.055 * (s.toes ?? 0);
  for (const [i, up] of [[P.ankleL, 0.04], [P.heelL, 0.015], [P.toeL, -drop]] as const) set(i, 0.08, up, s.feet + (s.oneFoot ?? 0));
  for (const [i, up] of [[P.ankleR, 0.04], [P.heelR, 0.015], [P.toeR, -drop]] as const) set(i, -0.08, up, s.feet);
  return lm;
}

/** قفزة كاملة: وقوف ← انثناء ← دفع ← طيران حر ← امتصاص الهبوط. */
export function jump(height: number, at: number) {
  const g = 9.81;
  const v0 = Math.sqrt(2 * g * height);
  const flight = (2 * v0) / g;
  const dip = 0.28;
  const push = (2 * dip) / v0; // تسارع ثابت من القاع حتى سرعة الإقلاع
  const down = 0.35;
  const t0 = at + down + push;
  return {
    apex: t0 + flight / 2,
    end: t0 + flight + 0.5,
    state(t: number): BodyState {
      if (t < at) return { feet: 0, trunk: 0 };
      if (t < at + down) return { feet: 0, trunk: -dip * (1 - Math.cos((Math.PI * (t - at)) / down)) * 0.5 };
      if (t < t0) return { feet: 0, trunk: -dip + 0.5 * (v0 / push) * (t - at - down) ** 2 };
      if (t < t0 + flight) {
        const u = t - t0;
        const y = v0 * u - 0.5 * g * u * u;
        return { feet: y, trunk: y, toes: Math.min(1, u / 0.06, (flight - u) / 0.06) };
      }
      const u = t - t0 - flight;
      return u < 0.5 ? { feet: 0, trunk: -0.2 * Math.sin((Math.PI * u) / 0.5) } : { feet: 0, trunk: 0 };
    },
  };
}

export interface RunOpts {
  fps?: number;
  H?: number;
  floor?: number;
  aspect?: number;
  sigma?: number;
  seed?: number;
  /** هل تعويض الكاميرا متاح للكاشف؟ */
  compensate?: boolean;
  tweak?: (p: Pose) => Pose;
  /** فترة لا يرى فيها النموذج أحدًا. */
  gone?: [number, number];
  /** احتمال إسقاط عينة (معالج مشغول). */
  drop?: number;
}

export function* samples(dur: number, state: (t: number) => BodyState, o: RunOpts = {}): Generator<PoseSample> {
  const { fps = 30, H = 0.6, floor = 0.9, aspect = 9 / 16, sigma = 0.0025, seed = 1, compensate = true } = o;
  const n = rng(seed);
  const lot = rng(seed + 999);
  for (let t = 0; t < dur; t += 1 / fps) {
    // للتوزيع الطبيعي: P(|x| < 1.27p) ≈ p عند القيم الصغيرة.
    if (o.drop && Math.abs(lot()) < o.drop * 1.27) continue;
    const s = state(t);
    let p = pose(s, H, floor, aspect, n, sigma);
    if (o.tweak) p = o.tweak(p);
    yield {
      t: 1000 + t * 1000,
      aspect,
      poses: o.gone && t > o.gone[0] && t < o.gone[1] ? [] : [p],
      cam: compensate ? { x: s.camX ?? 0, y: s.camY ?? 0 } : { x: 0, y: 0 },
      luma: 0.5,
    };
  }
}
