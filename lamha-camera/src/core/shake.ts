import type { Box } from './body';

/**
 * يقيس حركة الكاميرا نفسها بمطابقة خلفية إطارين متتاليين مع استثناء الأشخاص.
 * بدونه ستبدو إمالة الجوال للأسفل كأن الجميع قفزوا.
 */
export class ShakeEstimator {
  private prev: Float32Array | null = null;
  private w = 0;
  private h = 0;
  /** الإزاحة المتراكمة بوحدة ارتفاع الصورة. */
  cam = { x: 0, y: 0 };

  reset() {
    this.prev = null;
    this.cam = { x: 0, y: 0 };
  }

  push(gray: Float32Array, w: number, h: number, people: readonly Box[]): { x: number; y: number } {
    const prev = this.prev;
    const same = prev && this.w === w && this.h === h;
    this.prev = gray;
    this.w = w;
    this.h = h;
    if (!same) return this.cam;

    const R = 7;
    const pts: number[] = [];
    for (let y = R; y < h - R; y += 2) {
      for (let x = R; x < w - R; x += 2) {
        const u = x / w;
        const v = y / h;
        if (people.some((b) => u > b.x0 - 0.04 && u < b.x1 + 0.04 && v > b.y0 - 0.06 && v < b.y1 + 0.04)) continue;
        pts.push(y * w + x);
      }
    }
    if (pts.length < 150) return this.cam;

    const cost = (dx: number, dy: number) => {
      let s = 0;
      const o = dy * w + dx;
      for (const i of pts) s += Math.min(40, Math.abs(gray[i + o] - prev[i]));
      return s / pts.length;
    };
    const still = cost(0, 0);
    // خلفية متطابقة تقريبًا: الكاميرا ثابتة على حامل.
    if (still < 1.2) return this.cam;
    let best = still;
    let bx = 0;
    let by = 0;
    for (let dy = -R + 1; dy < R; dy++) {
      for (let dx = -R + 1; dx < R; dx++) {
        if (!dx && !dy) continue;
        const c = cost(dx, dy);
        if (c < best) {
          best = c;
          bx = dx;
          by = dy;
        }
      }
    }
    // الخلفية الملساء (سماء، جدار) لا تكفي للحكم.
    if (!bx && !by && still < 2.5) return this.cam;
    const sub = (m: number, c: number, p: number) => {
      const d = m - 2 * c + p;
      return d > 1e-6 ? Math.max(-0.5, Math.min(0.5, (m - p) / (2 * d))) : 0;
    };
    const fx = bx + sub(cost(bx - 1, by), best, cost(bx + 1, by));
    const fy = by + sub(cost(bx, by - 1), best, cost(bx, by + 1));
    if ((bx || by) && best > still * 0.85) return this.cam;
    this.cam = { x: this.cam.x + fx / h, y: this.cam.y + fy / h };
    return this.cam;
  }
}
