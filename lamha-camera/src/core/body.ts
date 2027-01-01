import { P, type Lm, type Pose } from './types';

const VIS = 0.45;

export interface Body {
  /** مركز الجذع؛ x مضروبة في نسبة العرض كي تكون المسافات متساوية المقياس. */
  cx: number;
  cy: number;
  /** أخفض نقطة في القدمين، أو null إن كانتا خارج الكادر. */
  feet: number | null;
  /** ارتفاع كل كاحل في الصورة، أو null إن لم يظهر. */
  ankles: [number | null, number | null];
  /** تقدير طول الجسم من هذا الإطار وحده. */
  size: number;
}

const ok = (p: Lm | undefined): p is Lm => !!p && p.v >= VIS;
const inside = (p: Lm) => p.y > -0.02 && p.y < 1.0 && p.x > -0.02 && p.x < 1.02;

export function measure(pose: Pose, aspect: number): Body | null {
  const [sl, sr, hl, hr] = [pose[P.shoulderL], pose[P.shoulderR], pose[P.hipL], pose[P.hipR]];
  if (!ok(sl) || !ok(sr) || !ok(hl) || !ok(hr)) return null;
  const sx = ((sl.x + sr.x) / 2) * aspect;
  const sy = (sl.y + sr.y) / 2;
  const hx = ((hl.x + hr.x) / 2) * aspect;
  const hy = (hl.y + hr.y) / 2;

  const footPts = [P.ankleL, P.ankleR, P.heelL, P.heelR, P.toeL, P.toeR]
    .map((i) => pose[i])
    .filter((p) => ok(p) && inside(p));
  // يلزم ظهور القدمين معًا، وإلا فقد نظن أن رفع قدم واحدة قفزة.
  const both = ok(pose[P.ankleL]) && ok(pose[P.ankleR]) && inside(pose[P.ankleL]) && inside(pose[P.ankleR]);
  const feet = both ? Math.max(...footPts.map((p) => p.y)) : null;

  // الجذع (كتف←ورك) نحو 29% من الطول، والأنف←الكاحل نحو 89%.
  const torso = Math.hypot(sx - hx, sy - hy) / 0.29;
  const nose = pose[P.nose];
  const tall = both && ok(nose) ? ((pose[P.ankleL].y + pose[P.ankleR].y) / 2 - nose.y) / 0.89 : 0;
  // الضبابية أثناء القفز تخفض ثقة النموذج بالقدمين، فنقبل ثقة أدنى هنا.
  const ankle = (i: number) => (pose[i].v >= 0.25 && inside(pose[i]) ? pose[i].y : null);
  const ankles: Body['ankles'] = [ankle(P.ankleL), ankle(P.ankleR)];
  return { cx: (sx + hx) / 2, cy: (sy + hy) / 2, feet, ankles, size: Math.max(torso, tall) };
}

export interface Box {
  x0: number;
  y0: number;
  x1: number;
  y1: number;
}

/** الإطار المحيط بالجسم بإحداثيات 0..1، مع هامش. */
export function poseBox(pose: Pose, pad = 0.06): Box {
  let x0 = 1, y0 = 1, x1 = 0, y1 = 0;
  for (const p of pose) {
    if (p.v < 0.3) continue;
    x0 = Math.min(x0, p.x);
    y0 = Math.min(y0, p.y);
    x1 = Math.max(x1, p.x);
    y1 = Math.max(y1, p.y);
  }
  if (x1 <= x0 || y1 <= y0) return { x0: 0, y0: 0, x1: 1, y1: 1 };
  const px = (x1 - x0) * pad + 0.01;
  const py = (y1 - y0) * pad + 0.01;
  const c = (v: number) => Math.min(1, Math.max(0, v));
  return { x0: c(x0 - px), y0: c(y0 - py * 1.6), x1: c(x1 + px), y1: c(y1 + py) };
}

/** مربع الرأس، لفحص العينين والابتسامة على أعلى دقة متاحة. */
export function headBox(pose: Pose, aspect: number): Box | null {
  const nose = pose[P.nose];
  if (!ok(nose) || !inside(nose)) return null;
  const sl = pose[P.shoulderL];
  const sr = pose[P.shoulderR];
  const hl = pose[P.hipL];
  const hr = pose[P.hipR];
  const torso = Math.hypot(((sl.x + sr.x - hl.x - hr.x) / 2) * aspect, (sl.y + sr.y - hl.y - hr.y) / 2);
  const r = Math.max(torso * 0.5, 0.03);
  const box = { x0: nose.x - r / aspect, x1: nose.x + r / aspect, y0: nose.y - r, y1: nose.y + r };
  const c = (v: number) => Math.min(1, Math.max(0, v));
  return { x0: c(box.x0), y0: c(box.y0), x1: c(box.x1), y1: c(box.y1) };
}

const lerp = (a: number, b: number, k: number) => a + (b - a) * k;

/** يستنتج الهيكل عند زمن إطار لم يحلَّل، بالاستيفاء بين أقرب تحليلين. */
export function poseAt(
  history: readonly { t: number; aspect: number; poses: Pose[] }[],
  t: number,
  near: { x: number; y: number } | null,
): Pose | null {
  const pick = (poses: Pose[], aspect: number): Pose | null => {
    let best: Pose | null = null;
    let bestD = Infinity;
    for (const p of poses) {
      const b = measure(p, aspect);
      if (!b) continue;
      const d = near ? Math.hypot(b.cx - near.x, b.cy - near.y) : -b.size;
      if (d < bestD) {
        bestD = d;
        best = p;
      }
    }
    return best ?? poses[0] ?? null;
  };
  let before: Pose | null = null;
  let after: Pose | null = null;
  let tb = -Infinity;
  let ta = Infinity;
  for (const s of history) {
    if (Math.abs(s.t - t) > 250 || !s.poses.length) continue;
    if (s.t <= t && s.t > tb) {
      tb = s.t;
      before = pick(s.poses, s.aspect);
    } else if (s.t > t && s.t < ta) {
      ta = s.t;
      after = pick(s.poses, s.aspect);
    }
  }
  if (!before || !after) return before ?? after;
  const k = (t - tb) / (ta - tb);
  const A = after;
  return before.map((p, i) => ({
    x: lerp(p.x, A[i].x, k),
    y: lerp(p.y, A[i].y, k),
    v: Math.min(p.v, A[i].v),
  }));
}
