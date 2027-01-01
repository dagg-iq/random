export const clamp = (v: number, lo = 0, hi = 1) => Math.min(hi, Math.max(lo, v));

export function quantile(values: readonly number[], q: number): number {
  if (!values.length) return NaN;
  const s = [...values].sort((a, b) => a - b);
  const i = (s.length - 1) * q;
  const lo = Math.floor(i);
  const hi = Math.ceil(i);
  return s[lo] + (s[hi] - s[lo]) * (i - lo);
}

export const median = (values: readonly number[]) => quantile(values, 0.5);

/** ميل أفضل خط مستقيم عبر النقاط. */
export function slope(pts: readonly { t: number; y: number }[]): number {
  const n = pts.length;
  if (n < 2) return 0;
  let mt = 0;
  let my = 0;
  for (const p of pts) {
    mt += p.t;
    my += p.y;
  }
  mt /= n;
  my /= n;
  let num = 0;
  let den = 0;
  for (const p of pts) {
    num += (p.t - mt) * (p.y - my);
    den += (p.t - mt) ** 2;
  }
  return den ? num / den : 0;
}

/** يلائم y = a·t² + b·t + c بالمربعات الصغرى. يُعيد null إن كانت النقاط غير كافية. */
export function fitParabola(
  pts: readonly { t: number; y: number }[],
): { a: number; b: number; c: number; t0: number; apexT: number; apexY: number } | null {
  if (pts.length < 3) return null;
  // إزاحة الزمن إلى المتوسط ضرورية لثبات الحساب العددي.
  const t0 = pts.reduce((s, p) => s + p.t, 0) / pts.length;
  let s1 = 0, s2 = 0, s3 = 0, s4 = 0, y0 = 0, y1 = 0, y2 = 0;
  for (const p of pts) {
    const t = p.t - t0;
    const t2 = t * t;
    s1 += t;
    s2 += t2;
    s3 += t2 * t;
    s4 += t2 * t2;
    y0 += p.y;
    y1 += p.y * t;
    y2 += p.y * t2;
  }
  const n = pts.length;
  const det = s4 * (s2 * n - s1 * s1) - s3 * (s3 * n - s1 * s2) + s2 * (s3 * s1 - s2 * s2);
  if (Math.abs(det) < 1e-12) return null;
  const a = (y2 * (s2 * n - s1 * s1) - s3 * (y1 * n - s1 * y0) + s2 * (y1 * s1 - s2 * y0)) / det;
  const b = (s4 * (y1 * n - y0 * s1) - y2 * (s3 * n - s1 * s2) + s2 * (s3 * y0 - y1 * s2)) / det;
  const c = (s4 * (s2 * y0 - s1 * y1) - s3 * (s3 * y0 - s2 * y1) + y2 * (s3 * s1 - s2 * s2)) / det;
  if (a === 0) return null;
  const at = -b / (2 * a);
  return { a, b, c, t0, apexT: t0 + at, apexY: a * at * at + b * at + c };
}
