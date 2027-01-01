import { clamp } from '../core/math';

const SPAN = 4000;

/** منحنى ارتفاع الجسم: يُظهر أن الكاميرا ترى، ويثبّت نقطة عند كل ذروة التُقطت. */
export class Trace {
  private pts: { t: number; y: number | null; air: boolean }[] = [];
  private marks: number[] = [];
  private g: CanvasRenderingContext2D;

  constructor(private c: HTMLCanvasElement) {
    this.g = c.getContext('2d')!;
  }

  push(t: number, rise: number | null, air: boolean) {
    this.pts.push({ t, y: rise, air });
    while (this.pts.length && t - this.pts[0].t > SPAN + 300) this.pts.shift();
    this.marks = this.marks.filter((m) => t - m < SPAN);
    this.draw(t);
  }

  mark(t: number) {
    this.marks.push(t);
  }

  clear() {
    this.pts = [];
    this.marks = [];
    this.draw(0);
  }

  private draw(now: number) {
    const { c, g } = this;
    const dpr = Math.min(devicePixelRatio, 3);
    const w = c.clientWidth;
    const h = c.clientHeight;
    if (!w) return;
    if (c.width !== Math.round(w * dpr)) {
      c.width = Math.round(w * dpr);
      c.height = Math.round(h * dpr);
    }
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.clearRect(0, 0, w, h);
    const base = h * 0.76;
    const X = (t: number) => w - 7 - ((now - t) / SPAN) * (w - 7);
    const Y = (r: number) => base - clamp(r, -0.2, 0.32) * (h * 2.05);
    g.strokeStyle = '#3a2b27';
    g.lineWidth = 2;
    g.beginPath();
    g.moveTo(0, base);
    g.lineTo(w, base);
    g.stroke();

    g.lineJoin = g.lineCap = 'round';
    g.lineWidth = 3;
    for (let i = 1; i < this.pts.length; i++) {
      const [a, b] = [this.pts[i - 1], this.pts[i]];
      if (a.y === null || b.y === null || b.t - a.t > 400) continue;
      g.strokeStyle = b.air ? '#ff5a40' : '#fff';
      g.beginPath();
      g.moveTo(X(a.t), Y(a.y));
      g.lineTo(X(b.t), Y(b.y));
      g.stroke();
    }
    for (const m of this.marks) {
      const p = this.pts.reduce<{ t: number; y: number | null } | null>(
        (a, b) => (!a || Math.abs(b.t - m) < Math.abs(a.t - m) ? b : a), null);
      const y = Y(p?.y ?? 0);
      g.fillStyle = '#ff5a40';
      g.beginPath();
      g.arc(X(m), Math.max(7, y), 6.5, 0, 7);
      g.fill();
    }
  }
}
