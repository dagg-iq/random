export interface Frame {
  t: number;
  canvas: OffscreenCanvas;
}

/**
 * مخزن دائري للإطارات بدقتها الكاملة. يعيد استخدام اللوحات نفسها بدل إنشاء صور جديدة
 * كل 16 مللي ثانية، فلا تتراكم الذاكرة ولا يتقطع التصوير.
 */
export class FrameRing {
  private frames: Frame[] = [];
  private free: OffscreenCanvas[] = [];
  private count = 0;
  private capacity = 24;
  private w = 0;
  private h = 0;
  private gaps: number[] = [];
  private lastT = 0;
  private skipped = 0;
  /** انثناء أو طيران: نكثّف الإطارات حول القفزة على حساب طول الذاكرة. */
  hot = false;

  constructor(private budgetMB: number) {}

  get fps() {
    if (this.gaps.length < 5) return 0;
    const s = [...this.gaps].sort((a, b) => a - b);
    return 1000 / s[s.length >> 1];
  }

  get size() {
    return { w: this.w, h: this.h, capacity: this.capacity, held: this.frames.length };
  }

  push(src: CanvasImageSource, w: number, h: number, t: number): Frame | null {
    if (t <= this.lastT) return null;
    if (w !== this.w || h !== this.h) {
      this.clear();
      this.w = w;
      this.h = h;
      this.capacity = Math.max(12, Math.min(72, Math.floor((this.budgetMB * 1e6) / (w * h * 4))));
    }
    if (this.lastT) this.gaps.push(t - this.lastT);
    if (this.gaps.length > 40) this.gaps.shift();
    this.lastT = t;

    // يجب أن تبقى الذروة في الذاكرة حتى يُحسم أمرها: 0.55 ثانية وقت القفز، و0.9 في السكون.
    const stride = Math.max(1, Math.ceil((this.fps * (this.hot ? 0.55 : 0.9)) / this.capacity - 0.05));
    if (++this.skipped < stride) return null;
    this.skipped = 0;

    while (this.frames.length >= this.capacity) this.free.push(this.frames.shift()!.canvas);
    let canvas = this.free.pop();
    // اللوحات المعارة للمعالجة محسوبة، فلا تتجاوز الذاكرة الحد عند القفز المتتابع.
    if (!canvas && this.count >= this.capacity + 14) canvas = this.frames.shift()?.canvas;
    if (!canvas) {
      canvas = new OffscreenCanvas(w, h);
      this.count++;
    }
    const ctx = canvas.getContext('2d', { alpha: false })!;
    ctx.drawImage(src, 0, 0, w, h);
    const f = { t, canvas };
    this.frames.push(f);
    return f;
  }

  /** يسحب الإطارات حول لحظة معيّنة من المخزن. يجب إعادتها لاحقًا بـ release. */
  take(from: number, to: number, max: number): Frame[] {
    const hit = this.frames.filter((f) => f.t >= from && f.t <= to);
    // عند كثرة الإطارات نأخذ الأقرب إلى المنتصف بدل التخطي، لأن الدمج يحتاج إطارات متجاورة.
    const mid = (from + to) / 2;
    const keep = [...hit].sort((a, b) => Math.abs(a.t - mid) - Math.abs(b.t - mid)).slice(0, max);
    const set = new Set(keep);
    this.frames = this.frames.filter((f) => !set.has(f));
    return keep.sort((a, b) => a.t - b.t);
  }

  release(frames: readonly Frame[]) {
    for (const f of frames) {
      if (f.canvas.width === this.w && f.canvas.height === this.h && this.free.length < this.capacity) this.free.push(f.canvas);
      else this.drop(f.canvas);
    }
  }

  private drop(c: OffscreenCanvas) {
    c.width = c.height = 1; // يحرر ذاكرة GPU فورًا، وخصوصًا على iOS
    this.count--;
  }

  clear() {
    for (const f of this.frames) this.drop(f.canvas);
    for (const c of this.free) this.drop(c);
    this.frames = [];
    this.free = [];
    this.gaps = [];
    this.lastT = 0;
  }
}
