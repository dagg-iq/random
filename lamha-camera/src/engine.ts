import { Camera } from './camera/camera';
import { FrameRing, type Frame } from './camera/ring';
import { ActionDetector } from './core/action';
import { advise, Steady, type Advice } from './core/coach';
import { JumpDetector } from './core/jump';
import { SmileDetector } from './core/smile';
import type { MomentEvent, PoseSample, ShotKind } from './core/types';
import { develop, type Developed } from './develop';
import type { Look } from './imaging/enhance';
import type { FrameResult, Vision } from './vision/client';

export type Mode = 'auto' | 'jump' | 'action' | 'smile';

/** ما نحتفظ به قبل الذروة وبعدها. */
const BEFORE = 210;
const AFTER = 190;
const MAX_FRAMES = 13;

interface Pending {
  ev: MomentEvent;
  due: number;
  near: { x: number; y: number } | null;
}

export interface EngineEvents {
  /** التُقطت اللحظة: تنبيه فوري قبل المعالجة. */
  moment(ev: MomentEvent): void;
  developed(d: Developed): void;
  failed(message: string): void;
  sample(r: FrameResult, d: { rise: number | null; airborne: boolean }): void;
  advice(a: Advice): void;
}

function memoryBudget(): number {
  const gb = (navigator as { deviceMemory?: number }).deviceMemory;
  if (!gb) return /Mobi|iP(hone|ad)|Mac/.test(navigator.userAgent) ? 210 : 320;
  return gb >= 8 ? 400 : gb >= 4 ? 230 : 130;
}

/**
 * قلب التطبيق. مساران مستقلان:
 *  1. كل إطار من الكاميرا يدخل المخزن الدائري فور وصوله.
 *  2. الذكاء الاصطناعي يحلل أحدث إطار كلما فرغ.
 * عند اكتشاف لحظة نعود إلى المخزن ونأخذ ما سبقها وما تلاها، فلا يهم أن يتأخر الاكتشاف
 * عُشر ثانية: الصورة مسجلة مسبقًا.
 */
export class Engine {
  readonly camera = new Camera();
  readonly ring = new FrameRing(memoryBudget());
  readonly jump = new JumpDetector();
  readonly action = new ActionDetector();
  private smile = new SmileDetector();
  private advice = new Steady<Advice>('nobody', 700);
  private history: PoseSample[] = [];
  private pending: Pending[] = [];
  private jobs = 0;
  private stop: (() => void) | null = null;
  private lastShotT = -Infinity;
  private lastFaceT = 0;
  private lastMeterT = 0;
  mode: Mode = 'auto';
  armed = true;
  look: Look = 'natural';

  constructor(
    private video: HTMLVideoElement,
    private vision: Vision,
    private on: EngineEvents,
  ) {
    this.jump.onreject = (why) => console.debug(`[لمحة] استُبعدت حركة: ${why}`);
  }

  get running() {
    return this.stop !== null;
  }

  start() {
    this.halt();
    this.forget();
    let live = true;
    let handle = 0;
    const v = this.video;
    const useVfc = 'requestVideoFrameCallback' in v;
    const tick = (now: number, meta?: VideoFrameCallbackMetadata) => {
      if (!live) return;
      // وقت الالتقاط الفعلي أدق من وقت وصول الإطار، وعليه تُحسب الجاذبية.
      this.onFrame(meta?.captureTime ?? now);
      next();
    };
    const next = () => {
      handle = useVfc ? v.requestVideoFrameCallback(tick) : requestAnimationFrame((n) => tick(n));
    };
    next();
    this.stop = () => {
      live = false;
      if (useVfc) v.cancelVideoFrameCallback(handle);
      else cancelAnimationFrame(handle);
    };
  }

  halt() {
    this.stop?.();
    this.stop = null;
    this.ring.clear();
    this.pending = [];
  }

  private forget() {
    this.jump.reset();
    this.action.reset();
    this.smile.reset();
    this.history = [];
    this.pending = [];
    this.lastShotT = -Infinity;
    this.vision.reset();
  }

  private onFrame(t: number) {
    const { videoWidth: w, videoHeight: h } = this.video;
    if (!w || this.video.readyState < 2) return;
    const f = this.ring.push(this.video, w, h, t);
    if (f && !this.vision.busy && this.vision.delegate) void this.look_(f);
    while (this.pending.length && t >= this.pending[0].due) void this.collect(this.pending.shift()!);
  }

  private async look_(f: Frame) {
    const { width: w, height: h } = f.canvas;
    const k = Math.min(1, 512 / Math.max(w, h));
    const wantFaces =
      (this.mode === 'smile' && f.t - this.lastFaceT > 90) ||
      (this.mode === 'auto' && f.t - this.lastFaceT > 350 && !this.jump.airborne && this.closeUp());
    if (wantFaces) this.lastFaceT = f.t;
    // الوعد يُنشأ هنا بشكل متزامن، لكن العامل يُحجز بعد تجهيز الصورة؛ لذا نمنع التداخل بعلم.
    if (this.preparing) return;
    this.preparing = true;
    try {
      const bmp = await createImageBitmap(f.canvas, {
        resizeWidth: Math.round(w * k),
        resizeHeight: Math.round(h * k),
        resizeQuality: 'medium',
      });
      const job = this.vision.frame(bmp, f.t, wantFaces);
      this.preparing = false;
      const r = await job;
      if (r && this.running) this.onSample(r);
    } catch {
      this.preparing = false;
    }
  }
  private preparing = false;

  /** لا داعي لفحص الوجوه إن كان الجميع بعيدين. */
  private closeUp() {
    const s = this.history[this.history.length - 1];
    if (!s) return false;
    return s.poses.some((p) => Math.hypot((p[11].x - p[12].x) * s.aspect, p[11].y - p[12].y) > 0.14);
  }

  private onSample(r: FrameResult) {
    const s = r.sample;
    this.history.push(s);
    while (this.history.length && s.t - this.history[0].t > 2500) this.history.shift();

    const wantsJump = this.mode === 'auto' || this.mode === 'jump';
    const wantsAction = this.mode === 'auto' || this.mode === 'action';
    const wantsSmile = this.mode === 'auto' || this.mode === 'smile';
    const jumps = this.jump.push(s);
    for (const e of jumps) console.debug(`[لمحة] قفزة عند ${Math.round(e.t)}، تأخر الكشف ${Math.round(s.t - e.t)}ms`);
    const act = this.action.push(s);
    const smi = r.faces ? this.smile.push(s.t, r.faces) : null;
    this.ring.hot = this.jump.airborne || this.pending.length > 0;
    for (const p of this.pending) if (p.ev.kind === 'jump') p.ev.t = this.jump.refine(p.ev);

    if (this.armed) {
      if (wantsJump) for (const e of jumps) this.fire(e);
      // أثناء القفز تتحرك الأطراف بسرعة أيضًا؛ القفزة أولى.
      if (wantsAction && act && !this.jump.airborne && !jumps.length) this.fire(act);
      if (wantsSmile && smi) this.fire(smi);
    }
    if (this.advice.push(advise(s, this.mode === 'auto' || this.mode === 'jump'), s.t)) this.on.advice(this.advice.value);
    if (s.t - this.lastMeterT > 500) {
      this.lastMeterT = s.t;
      void this.camera.meter(s.luma);
    }
    const live = this.jump.live.reduce<number | null>((m, x) => (m === null || x.rise > m ? x.rise : m), null);
    this.on.sample(r, { rise: live, airborne: this.jump.airborne });
  }

  private fire(ev: MomentEvent) {
    // قفزة جماعية: من يقفز خلال ثلث ثانية من الآخر يُعد ضمن اللقطة نفسها.
    const mate = this.pending.find((p) => p.ev.kind === 'jump' && ev.kind === 'jump' && Math.abs(p.ev.t - ev.t) < 330);
    if (mate) {
      mate.ev.t = (mate.ev.t + ev.t) / 2;
      mate.ev.rise = Math.max(mate.ev.rise ?? 0, ev.rise ?? 0);
      mate.ev.person = -1;
      mate.due = Math.max(mate.due, mate.ev.t + AFTER);
      return;
    }
    if (ev.t - this.lastShotT < 320) return;
    this.lastShotT = ev.t;
    this.pending.push({ ev, due: ev.t + AFTER, near: this.jump.where(ev.person, ev.t) });
    this.ring.hot = true;
    this.on.moment(ev);
  }

  /** زر الالتقاط: يختار أوضح إطار قبيل الضغطة وبعدها مباشرة، فلا يفوتك شيء بسبب زمن رد الفعل. */
  manual() {
    const now = this.history[this.history.length - 1]?.t ?? performance.now();
    this.fire({ kind: 'manual', t: Math.max(now, performance.now() - 120), person: -1, confidence: 1 });
  }

  private async collect(p: Pending) {
    if (this.jobs >= 2) {
      this.on.failed('لقطات كثيرة متلاحقة — انتظر لحظة');
      return;
    }
    const frames = this.ring.take(p.ev.t - BEFORE, p.ev.t + AFTER, MAX_FRAMES);
    if (!frames.length) {
      this.on.failed('لم تتوفر إطارات لهذه اللحظة');
      return;
    }
    this.jobs++;
    const history = [...this.history];
    try {
      this.on.developed(await develop(frames, p.ev, history, p.near, this.look, this.vision));
    } catch (e) {
      this.on.failed(e instanceof Error ? e.message : String(e));
    } finally {
      this.ring.release(frames);
      this.jobs--;
    }
  }
}

export const KIND_NAME: Record<ShotKind, string> = { jump: 'قفزة', action: 'حركة', smile: 'ابتسامة', manual: 'يدوي' };
