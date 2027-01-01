import { clamp } from '../core/math';
import type { Box } from '../core/body';

export interface Tone {
  black: number;
  white: number;
  /** أس فتح الظلال: أقل من 1 يعني تفتيحًا. */
  shadow: number;
  gamma: number;
  wb: [number, number, number];
}

/** يقرأ نسخة مصغرة من الصورة ويقرر التصحيح. كل تعديل مقيّد كي تبقى النتيجة طبيعية. */
export function analyze(px: Uint8ClampedArray, w: number, h: number, subject: Box | null): Tone {
  const hist = new Uint32Array(256);
  const sub = new Uint32Array(256);
  let n = 0;
  let ns = 0;
  const neutral = [0, 0, 0];
  let nn = 0;
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const i = (y * w + x) * 4;
      const [r, g, b] = [px[i], px[i + 1], px[i + 2]];
      const l = Math.round(0.2126 * r + 0.7152 * g + 0.0722 * b);
      hist[l]++;
      n++;
      if (subject && x / w > subject.x0 && x / w < subject.x1 && y / h > subject.y0 && y / h < subject.y1) {
        sub[l]++;
        ns++;
      }
      const hi = Math.max(r, g, b);
      const lo = Math.min(r, g, b);
      if (l > 110 && hi < 250 && hi - lo < hi * 0.14) {
        neutral[0] += r;
        neutral[1] += g;
        neutral[2] += b;
        nn++;
      }
    }
  const q = (hg: Uint32Array, total: number, f: number) => {
    let s = 0;
    for (let i = 0; i < 256; i++) {
      s += hg[i];
      if (s >= total * f) return i / 255;
    }
    return 1;
  };
  const black = Math.min(q(hist, n, 0.004), 0.07);
  const white = Math.max(q(hist, n, 0.996), 0.82);
  const all = q(hist, n, 0.5);
  const key = ns > 50 ? 0.4 * all + 0.6 * q(sub, ns, 0.5) : all;
  const gamma = clamp(1 + 0.45 * (Math.log(0.44) / Math.log(clamp(key, 0.03, 0.97)) - 1), 0.72, 1.08);
  // شخص داكن أمام خلفية ساطعة: نفتح الظلال موضعيًا بدل تفتيح الصورة كلها.
  const back = ns > 50 ? clamp((all - q(sub, ns, 0.5)) * 1.2) : 0;
  const shadow = clamp(0.94 - 0.28 * back, 0.7, 1);
  const wb: [number, number, number] = [1, 1, 1];
  if (nn > n * 0.03) {
    const m = (neutral[0] + neutral[1] + neutral[2]) / 3;
    for (let c = 0; c < 3; c++) wb[c] = clamp(1 + 0.5 * (m / neutral[c] - 1), 0.94, 1.06);
  }
  return { black, white, shadow, gamma, wb };
}
