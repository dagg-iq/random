import { describe, expect, it } from 'vitest';
import { JumpDetector } from '../src/core/jump';
import { P, type PoseSample } from '../src/core/types';
import { jump, samples, type BodyState, type RunOpts } from './sim';

function detect(dur: number, state: (t: number) => BodyState, o: RunOpts = {}, sens = 1) {
  const d = new JumpDetector(sens);
  const hist: PoseSample[] = [];
  const events = [];
  for (const s of samples(dur, state, o)) {
    hist.push(s);
    for (const e of d.push(s)) events.push({ e, at: s.t, refined: 0 });
    for (const x of events) if (s.t - x.e.t < 180) x.refined = d.refine(x.e);
  }
  return events.map((x) => ({ ...x, apex: (x.refined - 1000) / 1000 }));
}

describe('القفز الحقيقي يُلتقط مرة واحدة وفي وقته', () => {
  for (const fps of [12, 20, 30, 60]) {
    for (const height of [0.1, 0.15, 0.3, 0.5]) {
      it(`ارتفاع ${height * 100} سم عند ${fps} إطار/ث`, () => {
        let worst = 0;
        for (let seed = 1; seed <= 20; seed++) {
          const j = jump(height, 1.5);
          const ev = detect(j.end + 1, j.state, { fps, seed });
          expect(ev, `seed ${seed}`).toHaveLength(1);
          worst = Math.max(worst, Math.abs(ev[0].apex - j.apex));
          // يجب أن يصل الحدث قبل خروج إطارات الذروة من المخزن الدائري.
          expect(ev[0].at / 1000 - 1 - j.apex).toBeLessThan(0.28);
        }
        expect(worst).toBeLessThan(0.045);
      });
    }
  }

  it('شخص بعيد وصغير في الكادر', () => {
    for (let seed = 1; seed <= 10; seed++) {
      const j = jump(0.35, 1.5);
      expect(detect(j.end + 1, j.state, { H: 0.3, sigma: 0.0018, seed })).toHaveLength(1);
    }
  });

  for (const fps of [8, 10, 15]) {
    it(`جهاز بطيء: تحليل متقطع حول ${fps} مرات/ث، قفزة 20 سم، كل الأطوار`, () => {
      let hit = 0;
      let extra = 0;
      const N = 60;
      for (let seed = 1; seed <= N; seed++) {
        const j = jump(0.2, 1.5 + seed * 0.0041);
        // يُسقط بعض العينات عشوائيًا كما يفعل معالج مشغول.
        const ev = detect(j.end + 1, j.state, { fps: fps * 1.25, drop: 0.2, seed });
        if (ev.length) hit++;
        extra += Math.max(0, ev.length - 1);
      }
      expect(extra).toBe(0);
      expect(hit / N).toBeGreaterThanOrEqual(fps < 10 ? 0.9 : 0.97);
    });
  }

  for (const fps of [12, 20, 30])
    it(`قفز متواصل بلا توقف عند ${fps} إطار/ث: كل قفزة تُلتقط`, () => {
      const g = 9.81;
      const h = 0.14;
      const flight = 2 * Math.sqrt((2 * h) / g);
      const ground = 0.22; // تلامس قصير كما في القفز المتتابع
      const T = flight + ground;
      for (let seed = 1; seed <= 15; seed++) {
        const ev = detect(8, (t) => {
          const u = t - 1 < 0 || t > 1 + 8 * T ? -1 : (t - 1) % T;
          if (u < 0) return { feet: 0, trunk: 0 };
          if (u < ground) return { feet: 0, trunk: -0.1 * Math.sin((Math.PI * u) / ground) };
          const w = u - ground;
          const y = (g * flight * w) / 2 - (g * w * w) / 2;
          return { feet: y, trunk: y, toes: 1 };
        }, { fps, seed });
        expect(ev, `seed ${seed}`).toHaveLength(8);
      }
    });

  it('يضيع الشخص من النموذج وهو يصعد (ضبابية أو خروج من الكادر)', () => {
    for (let seed = 1; seed <= 15; seed++) {
      const j = jump(0.35, 1.5);
      const ev = detect(j.end + 1, j.state, { seed, gone: [j.apex - 0.12, j.apex + 0.2] });
      expect(ev).toHaveLength(1);
      expect(Math.abs((ev[0].e.t - 1000) / 1000 - j.apex)).toBeLessThan(0.09);
    }
  });

  it('ثلاث قفزات متتالية = ثلاث لقطات', () => {
    const js = [1.5, 3.2, 4.9].map((a) => jump(0.3, a));
    const ev = detect(7, (t) => (js.findLast((j, i) => t >= [1.5, 3.2, 4.9][i]) ?? js[0]).state(t));
    expect(ev).toHaveLength(3);
    ev.forEach((e, i) => expect(Math.abs(e.apex - js[i].apex)).toBeLessThan(0.04));
  });

  it('مع يد مهتزة وتعويض حركة الكاميرا', () => {
    const j = jump(0.3, 1.5);
    const ev = detect(j.end + 1, (t) => ({ ...j.state(t), camY: 0.03 * Math.sin(t * 7), camX: 0.02 * Math.sin(t * 5) }));
    expect(ev).toHaveLength(1);
    expect(Math.abs(ev[0].apex - j.apex)).toBeLessThan(0.05);
  });

  it('القدمان خارج الكادر (تصوير نصفي)', () => {
    const j = jump(0.35, 1.5);
    const hide = (p: import('../src/core/types').Pose) =>
      p.map((q, i) => (i >= P.kneeL ? { ...q, v: 0.05 } : q));
    expect(detect(j.end + 1, j.state, { tweak: hide })).toHaveLength(1);
  });
});

describe('الحركات الخادعة لا تُلتقط كقفز', () => {
  const quiet = (name: string, dur: number, f: (t: number) => BodyState, o: RunOpts = {}) =>
    it(name, () => {
      for (let seed = 1; seed <= 15; seed++) expect(detect(dur, f, { seed, ...o }), `seed ${seed}`).toHaveLength(0);
    });
  quiet('وقوف ثابت مع تشويش مضاعف', 10, () => ({ feet: 0, trunk: 0 }), { sigma: 0.005 });
  quiet('قرفصاء سريعة متكررة', 10, (t) => ({ feet: 0, trunk: -0.2 * (1 - Math.cos(t * 5)) }));
  quiet('رفع الذراعين بسرعة', 8, (t) => ({ feet: 0, trunk: 0, armsUp: 0.5 - 0.5 * Math.cos(t * 6) }));
  quiet('رفع قدم واحدة', 8, (t) => ({ feet: 0, trunk: 0.01, oneFoot: 0.35 * Math.max(0, Math.sin(t * 4)) }));
  quiet('المشي في الكادر', 8, (t) => ({
    feet: 0, trunk: 0.025 * Math.sin(t * 12), x: 0.25 * (t - 4), oneFoot: 0.1 * Math.max(0, Math.sin(t * 6)),
  }));
  quiet('الاقتراب من الكاميرا', 6, (t) => ({ feet: 0, trunk: 0.02 * Math.sin(t * 12), scale: 1 + t * 0.06 }));
  quiet('اهتزاز الكاميرا مع التعويض', 8, (t) => ({ feet: 0, trunk: 0, camY: 0.05 * Math.sin(t * 9) }));
  quiet('قرفصاء ومشي مع تحليل بطيء', 8, (t) => ({
    feet: 0, trunk: -0.15 * (1 - Math.cos(t * 5)), x: 0.1 * t, oneFoot: 0.12 * Math.max(0, Math.sin(t * 6)),
  }), { fps: 10, drop: 0.2 });
  quiet('صعود درجة مع تحليل بطيء', 6, (t) => {
    const k = Math.min(1, Math.max(0, (t - 2) / 0.7));
    return { feet: 0.18 * k, trunk: 0.18 * k };
  }, { fps: 10 });
  quiet('صعود درجة ببطء', 6, (t) => {
    const k = Math.min(1, Math.max(0, (t - 2) / 0.8));
    return { feet: 0.18 * k, trunk: 0.18 * k };
  });
});
