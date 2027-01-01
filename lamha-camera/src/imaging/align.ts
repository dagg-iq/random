/** صورة رمادية بقيم 0..255. */
export interface Gray {
  d: Float32Array;
  w: number;
  h: number;
}

export function half(g: Gray): Gray {
  const w = g.w >> 1;
  const h = g.h >> 1;
  const d = new Float32Array(w * h);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const i = y * 2 * g.w + x * 2;
      d[y * w + x] = (g.d[i] + g.d[i + 1] + g.d[i + g.w] + g.d[i + g.w + 1]) / 4;
    }
  return { d, w, h };
}

/** متوسط الفرق المطلق بين نافذة في المرجع والنافذة المزاحة في الإطار الآخر. */
function sad(a: Gray, b: Gray, x0: number, y0: number, x1: number, y1: number, dx: number, dy: number, step: number) {
  let s = 0;
  let n = 0;
  const xa = Math.max(x0, -dx, 0);
  const xb = Math.min(x1, a.w, b.w - dx);
  const ya = Math.max(y0, -dy, 0);
  const yb = Math.min(y1, a.h, b.h - dy);
  for (let y = ya; y < yb; y += step) {
    const ra = y * a.w;
    const rb = (y + dy) * b.w + dx;
    for (let x = xa; x < xb; x += step) {
      s += Math.abs(a.d[ra + x] - b.d[rb + x]);
      n++;
    }
  }
  return n > 8 ? s / n : 1e9;
}

export interface Field {
  /** إزاحة كل بلاطة (dx, dy) ببكسلات الصورة الممررة. */
  v: Float32Array;
  cols: number;
  rows: number;
  /** متوسط الفرق بعد المحاذاة، لتقدير التشويش. */
  residual: number;
}

const TILE = 32;

/**
 * محاذاة بلاطات من الخشن إلى الدقيق: إزاحة عامة أولًا (اهتزاز اليد)، ثم لكل بلاطة إزاحتها
 * (حركة الجسم)، ثم دقة دون البكسل.
 */
export function align(ref: Gray, other: Gray): Field {
  const A = [ref];
  const B = [other];
  while (A.length < 4) {
    A.push(half(A[A.length - 1]));
    B.push(half(B[B.length - 1]));
  }
  const [a3, b3] = [A[3], B[3]];
  let gx = 0;
  let gy = 0;
  let best = Infinity;
  for (let dy = -6; dy <= 6; dy++)
    for (let dx = -6; dx <= 6; dx++) {
      const c = sad(a3, b3, 0, 0, a3.w, a3.h, dx, dy, 1) + 0.02 * Math.hypot(dx, dy);
      if (c < best) {
        best = c;
        gx = dx;
        gy = dy;
      }
    }

  const cols = Math.ceil(ref.w / TILE);
  const rows = Math.ceil(ref.h / TILE);
  const v = new Float32Array(cols * rows * 2);
  const rest: number[] = [];
  for (let r = 0; r < rows; r++)
    for (let c = 0; c < cols; c++) {
      let dx = gx;
      let dy = gy;
      for (let level = 2; level >= 0; level--) {
        dx *= 2;
        dy *= 2;
        const size = TILE >> level;
        const pad = level === 0 ? 0 : size >> 1;
        const x0 = c * size - pad;
        const y0 = r * size - pad;
        const R = level === 2 ? 3 : 1;
        const [cx, cy] = [dx, dy];
        let low = Infinity;
        for (let oy = -R; oy <= R; oy++)
          for (let ox = -R; ox <= R; ox++) {
            // ترجيح طفيف لعدم الحركة يثبّت البلاطات الملساء.
            const s =
              sad(A[level], B[level], x0, y0, x0 + size + pad * 2, y0 + size + pad * 2, cx + ox, cy + oy, level ? 1 : 2) +
              0.12 * (Math.abs(ox) + Math.abs(oy));
            if (s < low) {
              low = s;
              dx = cx + ox;
              dy = cy + oy;
            }
          }
      }
      const x0 = c * TILE;
      const y0 = r * TILE;
      const at = (ox: number, oy: number) => sad(ref, other, x0, y0, x0 + TILE, y0 + TILE, dx + ox, dy + oy, 1);
      const mid = at(0, 0);
      rest.push(mid);
      const fine = (m: number, p: number) => {
        // لدالة الفرق المطلق شكل V، فالصيغة الخطية أدق من القطع المكافئ.
        if (m > 1e8 || p > 1e8) return 0;
        const top = Math.max(m, p) - mid;
        return top > 0.6 ? Math.max(-0.5, Math.min(0.5, (0.5 * (m - p)) / top)) : 0;
      };
      const k = (r * cols + c) * 2;
      v[k] = dx + fine(at(-1, 0), at(1, 0));
      v[k + 1] = dy + fine(at(0, -1), at(0, 1));
    }
  rest.sort((p, q) => p - q);
  return { v, cols, rows, residual: rest[Math.floor(rest.length * 0.3)] ?? 0 };
}
