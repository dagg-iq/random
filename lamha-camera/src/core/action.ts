import { measure } from './body';
import { P, type MomentEvent, type PoseSample } from './types';

/*
 * كاشف الحركة (ركلة، رمية، رقصة…).
 * أفضل صورة لركلة ليست لحظة أقصى سرعة — تلك أكثر اللحظات ضبابية — بل لحظة امتداد الطرف
 * حين تهبط سرعته فجأة. لذلك ننتظر اندفاعًا سريعًا ثم نلتقط عند أقصى امتداد بعده.
 */

const LIMBS = [P.wristL, P.wristR, P.ankleL, P.ankleR];

interface Reach {
  t: number;
  r: number[];
  px: number[];
  py: number[];
}

export class ActionDetector {
  private hist: Reach[] = [];
  private armed: { limb: number; t: number; max: number; maxT: number } | null = null;
  private readyAt = 0;

  constructor(public sensitivity = 1) {}

  reset() {
    this.hist = [];
    this.armed = null;
  }

  push(s: PoseSample): MomentEvent | null {
    let pose = null;
    let body = null;
    for (const p of s.poses) {
      const b = measure(p, s.aspect);
      if (b && (!body || b.size > body.size)) {
        body = b;
        pose = p;
      }
    }
    if (!pose || !body || body.size < 0.12) {
      this.reset();
      return null;
    }
    const cur: Reach = { t: s.t, r: [], px: [], py: [] };
    for (const i of LIMBS) {
      const q = pose[i];
      const dx = (q.x * s.aspect - body.cx) / body.size;
      const dy = (q.y - body.cy) / body.size;
      const seen = q.v > 0.5;
      cur.px.push(seen ? dx : NaN);
      cur.py.push(seen ? dy : NaN);
      cur.r.push(seen ? Math.hypot(dx, dy) : NaN);
    }
    const prev = this.hist[this.hist.length - 1];
    this.hist.push(cur);
    if (this.hist.length > 12) this.hist.shift();
    if (!prev || s.t <= prev.t || s.t - prev.t > 250) return null;

    const speed = LIMBS.map((_, i) => (Math.hypot(cur.px[i] - prev.px[i], cur.py[i] - prev.py[i]) / (s.t - prev.t)) * 1000);

    if (!this.armed) {
      if (s.t < this.readyAt) return null;
      let top = -1;
      speed.forEach((v, i) => {
        if (v > 2.4 / this.sensitivity && cur.r[i] > prev.r[i] && (top < 0 || v > speed[top])) top = i;
      });
      if (top >= 0) this.armed = { limb: top, t: s.t, max: cur.r[top], maxT: s.t };
      return null;
    }

    const a = this.armed;
    const r = cur.r[a.limb];
    if (r > a.max) {
      a.max = r;
      a.maxT = s.t;
    }
    const settled = r < a.max - 0.015 || speed[a.limb] < 0.8;
    if (settled || s.t - a.t > 500) {
      this.armed = null;
      // امتداد قصير يعني ارتجافًا في التتبع، لا حركة حقيقية.
      if (!settled || a.max < 0.38) return null;
      this.readyAt = s.t + 1300;
      return { kind: 'action', t: a.maxT, person: -1, confidence: 0.7 };
    }
    return null;
  }
}
