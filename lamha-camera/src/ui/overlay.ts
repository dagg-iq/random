import { measure, poseBox } from '../core/body';
import type { PoseSample } from '../core/types';

/** زوايا تؤطر كل شخص، وخط عند قدميه. تتحول للمرجاني لحظة مغادرته الأرض. */
export function drawOverlay(c: HTMLCanvasElement, s: PoseSample | null, air: boolean) {
  const dpr = Math.min(devicePixelRatio, 2);
  const w = c.clientWidth;
  const h = c.clientHeight;
  if (c.width !== Math.round(w * dpr) || c.height !== Math.round(h * dpr)) {
    c.width = Math.round(w * dpr);
    c.height = Math.round(h * dpr);
  }
  const g = c.getContext('2d')!;
  g.setTransform(dpr, 0, 0, dpr, 0, 0);
  g.clearRect(0, 0, w, h);
  if (!s) return;
  g.lineWidth = 3;
  g.lineCap = g.lineJoin = 'round';
  g.strokeStyle = air ? '#ff5a40' : '#fff';
  for (const p of s.poses) {
    const b = poseBox(p, 0.08);
    const [x0, y0, x1, y1] = [b.x0 * w, b.y0 * h, b.x1 * w, b.y1 * h];
    const k = Math.min(22, (x1 - x0) / 3);
    g.beginPath();
    for (const [x, y, sx, sy] of [[x0, y0, 1, 1], [x1, y0, -1, 1], [x0, y1, 1, -1], [x1, y1, -1, -1]]) {
      g.moveTo(x + k * sx, y);
      g.lineTo(x, y);
      g.lineTo(x, y + k * sy);
    }
    g.stroke();
    const m = measure(p, s.aspect);
    if (m?.feet && !air) {
      g.globalAlpha = 0.5;
      g.beginPath();
      g.moveTo(x0 + k, m.feet * h);
      g.lineTo(x1 - k, m.feet * h);
      g.stroke();
      g.globalAlpha = 1;
    }
  }
}
