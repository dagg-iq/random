import { describe, expect, it } from 'vitest';
import { ActionDetector } from '../src/core/action';
import { advise } from '../src/core/coach';
import { fitParabola } from '../src/core/math';
import { rank, sharpness } from '../src/core/score';
import { ShakeEstimator } from '../src/core/shake';
import { SmileDetector } from '../src/core/smile';
import { findMoments } from '../src/core/replay';
import { jump, rng, samples } from './sim';

it('القطع المكافئ يستعيد الذروة بين الإطارات', () => {
  const pts = [0, 33, 66, 99, 132].map((t) => ({ t: 1e7 + t, y: 5 - 0.002 * (t - 71) ** 2 }));
  const f = fitParabola(pts)!;
  expect(f.apexT - 1e7).toBeCloseTo(71, 3);
  expect(f.apexY).toBeCloseTo(5, 3);
});

describe('كاشف الحركة', () => {
  const punch = (t: number) => {
    const u = t - 2;
    const k = u < 0 ? 0 : u < 0.15 ? Math.sin((Math.PI / 2) * (u / 0.15)) : u < 0.25 ? 1 : Math.max(0, 1 - (u - 0.25) / 0.3);
    return { feet: 0, trunk: 0, punch: k };
  };
  it('يلتقط عند أقصى امتداد لا عند أقصى سرعة', () => {
    for (let seed = 1; seed <= 10; seed++) {
      const d = new ActionDetector();
      const ev = [...samples(5, punch, { seed })].flatMap((s) => d.push(s) ?? []);
      expect(ev).toHaveLength(1);
      const t = (ev[0].t - 1000) / 1000;
      expect(t).toBeGreaterThan(2.09);
      expect(t).toBeLessThan(2.3);
    }
  });
  it('يتجاهل الوقوف والحركة البطيئة', () => {
    const d = new ActionDetector();
    const ev = [...samples(8, (t) => ({ feet: 0, trunk: 0, punch: 0.5 - 0.5 * Math.cos(t * 2) }))].flatMap((s) => d.push(s) ?? []);
    expect(ev).toHaveLength(0);
  });
});

it('الابتسامة: لقطة واحدة لكل ابتسامة، ولا لقطة والعين مغمضة', () => {
  const d = new SmileDetector();
  const ev = [];
  for (let t = 0; t < 8000; t += 50) {
    const smile = (t > 1000 && t < 3000) || t > 5000 ? 0.9 : 0.1;
    const eyes = t > 5000 && t < 6000 ? 0.1 : 0.95;
    const e = d.push(t, [{ found: true, smile, eyes }]);
    if (e) ev.push(e.t);
  }
  expect(ev).toHaveLength(2);
  expect(ev[0]).toBeLessThan(1400);
  expect(ev[1]).toBeGreaterThanOrEqual(6000);
});

describe('اختيار الإطار', () => {
  const f = (eyes: number) => ({ found: true, eyes, smile: 0.5 });
  const c = (t: number, sharp: number, eyes = 1) => ({ t, sharp, face: f(eyes), pose: null });
  it('يفضّل الإطار الحاد المجاور على إطار الذروة الضبابي', () => {
    expect(rank([c(-33, 90), c(0, 40), c(33, 60)], 'jump', 0, 1)[0].index).toBe(0);
  });
  it('يتجنب العين المغمضة عند تساوي الباقي', () => {
    expect(rank([c(-20, 100, 0.05), c(20, 100, 1)], 'jump', 0, 1)[0].index).toBe(1);
  });
  it('يلتزم بالذروة عند تساوي الحدة', () => {
    expect(rank([c(-120, 100), c(0, 98), c(120, 100)], 'jump', 0, 1)[0].index).toBe(1);
  });
  it('مقياس الحدة ينخفض مع ضبابية الحركة', () => {
    const w = 128, h = 96;
    const r = rng(3);
    const src = Float32Array.from({ length: w * h }, (_, i) => ((((i % w) >> 3) + (Math.floor(i / w) >> 3)) % 2 ? 200 : 60) + r() * 4);
    const px = (len: number) => {
      const o = new Uint8ClampedArray(w * h * 4);
      for (let y = 0; y < h; y++)
        for (let x = 0; x < w; x++) {
          let s = 0;
          for (let k = 0; k < len; k++) s += src[y * w + Math.min(w - 1, x + k)];
          o.fill(s / len, (y * w + x) * 4, (y * w + x) * 4 + 3);
        }
      return o;
    };
    const [a, b, d] = [1, 4, 9].map((n) => sharpness(px(n), w, h));
    expect(a).toBeGreaterThan(b * 1.2);
    expect(b).toBeGreaterThan(d * 1.2);
  });
});

describe('حركة الكاميرا', () => {
  const w = 160, h = 90;
  const world = (x: number, y: number) => 120 + 50 * Math.sin(x * 0.31) * Math.cos(y * 0.23) + 30 * Math.sin(x * 0.11 + y * 0.17);
  const shot = (dx: number, dy: number, person = 0) =>
    Float32Array.from({ length: w * h }, (_, i) => {
      const x = i % w;
      const y = Math.floor(i / w);
      return x > 60 && x < 100 && y > 20 - person && y < 80 - person ? 250 : world(x - dx, y - dy);
    });
  const box = (p: number) => [{ x0: 60 / w, x1: 100 / w, y0: (20 - p) / h, y1: (80 - p) / h }];
  it('تقيس الإزاحة بدقة أقل من بكسل', () => {
    const e = new ShakeEstimator();
    e.push(shot(0, 0), w, h, box(0));
    const c = e.push(shot(1.5, -2.4), w, h, box(0));
    expect(c.x * h).toBeCloseTo(1.5, 0);
    expect(Math.abs(c.y * h + 2.4)).toBeLessThan(0.3);
  });
  it('لا تخلط قفزة الشخص بحركة الكاميرا', () => {
    const e = new ShakeEstimator();
    e.push(shot(0, 0, 0), w, h, box(0));
    const c = e.push(shot(0, 0, 6), w, h, box(6));
    expect(Math.abs(c.y * h)).toBeLessThan(0.2);
  });
});

it('الإرشاد: يطلب الرجوع أو ترك مساحة أو يعلن الجاهزية', () => {
  const one = (o: object) => [...samples(0.01, () => ({ feet: 0, trunk: 0 }), o)][0];
  expect(advise(one({}), true)).toBe('ready');
  expect(advise(one({ H: 0.85, floor: 1.3 }), true)).toBe('feet');
  expect(advise(one({ H: 0.9, floor: 0.97 }), true)).toBe('headroom');
  expect(advise(one({ H: 0.18 }), true)).toBe('closer');
  expect(advise({ ...one({}), poses: [] }, true)).toBe('nobody');
});

describe('تحليل فيديو مسجّل', () => {
  for (const slow of [1, 4, 8]) {
    it(`يجد الذروة في فيديو مُبطّأ ${slow}×`, () => {
      const j = jump(0.3, 1.5);
      // الفيديو الممدود يُمسح بمعدل 24 من كل ثانية عرض.
      const track = [...samples(j.end + 1, j.state, { fps: 24 * slow })].map((s) => ({ ...s, t: (s.t - 1000) * slow }));
      const f = findMoments(track, 1);
      expect(f).toHaveLength(1);
      expect(f[0].slow).toBe(slow);
      expect(Math.abs(f[0].ev.t / slow / 1000 - j.apex)).toBeLessThan(0.03);
    });
  }
  it('لا يخترع لحظات من فيديو ساكن', () => {
    expect(findMoments([...samples(8, () => ({ feet: 0, trunk: 0 }), { fps: 24 })], 1)).toHaveLength(0);
  });
});
