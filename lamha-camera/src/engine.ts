import { Camera } from './camera/camera';
import { FrameRing, type Frame } from './camera/ring';
import { ActionDetector } from './core/action';
import { advise, Steady, type Advice } from './core/coach';
import { JumpDetector } from './core/jump';
import { SmileDetector } from './core/smile';
import type { MomentEvent, PoseSample, ShotKind } from './core/types';
import { develop, type Developed } from './develop';
import { holdEnhancing } from './imaging/client';
import type { Look } from './imaging/enhance';
import type { FrameResult, Vision } from './vision/client';

export type Mode = 'auto' | 'jump' | 'action' | 'smile';

/** ما نحتفظ به قبل الذروة وبعدها. */
const BEFORE = 210;
const AFTER = 190;
const MAX_FRAMES = 13;

/** حركة الذراعين عند الإقلاع تشبه «حركة»، فننتظر قليلًا لنرى إن كانت جزءًا من قفزة. */
const ACTION_WAIT = 330;

interface Pending {
  ev: MomentEvent;
  due: number;
  near: { x: number; y: number } | null;
}

export interface EngineEvents {
  /** التُقطت اللحظة: تنبيه فوري قبل المعالجة. */
  moment(ev: MomentEvent): void;
  /** تُستدعى مرتين لكل لقطة: فور حفظها خامًا، ثم بعد تحسينها. */
  developed(d: Developed): void;
  failed(message: string): void;
  sample(r: FrameResult, d: { rise: number | null; airborne: boolean }): void;
  advice(a: Advice): void;
  /** المستخدم يتصفح صوره الآن، فلا معنى لتأجيل تحسينها. */
  reviewing(): boolean;
}

function memoryBudget(): number {
  const gb = (navigator as { deviceMemory?: number }).deviceMemory;
  if (!gb) return /Mobi|iP(hone|ad)|Mac/.test(navigator.userAgent) ? 250 : 320;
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
  private stop: (() => void) | null = null;
  private lastJumpT = -Infinity;
  private lastShotT = -Infinity;
  private heldAction: MomentEvent | null = null;
  /** للتقرير التشخيصي. */
  readonly stats = { seen: 0, shots: 0, rate: 0, ms: 0, log: [] as string[] };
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
    this.jump.onreject = (why) => this.note(`استُبعدت: ${why}`);
  }

  private note(text: string) {
    console.debug(`[لمحة] ${text}`);
    this.stats.log.push(`${new Date().toTimeString().slice(0, 8)} ${text}`);
    if (this.stats.log.length > 25) this.stats.log.shift();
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
    holdEnhancing(false);
    this.ring.clear();
    this.latest = null;
    this.pending = [];
  }

  private forget() {
    this.jump.reset();
    this.action.reset();
    this.smile.reset();
    this.history = [];
    this.pending = [];
    this.lastShotT = this.lastJumpT = -Infinity;
    this.heldAction = null;
    this.vision.reset();
  }

  private onFrame(t: number) {
    const { videoWidth: w, videoHeight: h } = this.video;
    if (!w || this.video.readyState < 2) return;
    const f = this.ring.push(this.video, w, h, t);
    if (f) this.latest = f;
    this.analyze();
    while (this.pending.length && t >= this.pending[0].due) void this.collect(this.pending.shift()!);
  }

  /** يحلل أحدث إطار إن كان الذكاء الاصطناعي متفرغًا. */
  private analyze() {
    const f = this.latest;
    if (!f || this.vision.busy || this.preparing || !this.vision.delegate) return;
    this.latest = null;
    void this.look_(f);
  }

  private async look_(f: Frame) {
    const { width: w, height: h } = f.canvas;
    const k = Math.min(1, 512 / Math.max(w, h));
    const wantFaces =
      (this.mode === 'smile' && f.t - this.lastFaceT > 90) ||
      (this.mode === 'auto' && f.t - this.lastFaceT > 350 && !this.jump.airborne && this.closeUp());
    if (wantFaces) this.lastFaceT = f.t;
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
      if (r && this.running) {
        // الإطار التالي ينطلق قبل معالجة النتيجة، فلا يضيع وقت بينهما.
        this.analyze();
        this.onSample(r);
      }
    } catch {
      this.preparing = false;
    }
  }
  private preparing = false;
  private latest: Frame | null = null;
  private lastMotion = 0;

  /** لا داعي لفحص الوجوه إن كان الجميع بعيدين. */
  private closeUp() {
    const s = this.history[this.history.length - 1];
    if (!s) return false;
    return s.poses.some((p) => Math.hypot((p[11].x - p[12].x) * s.aspect, p[11].y - p[12].y) > 0.14);
  }

  private onSample(r: FrameResult) {
    const s = r.sample;
    const prev = this.history[this.history.length - 1];
    if (prev && s.t > prev.t) {
      const st = this.stats;
      st.rate = st.rate ? st.rate * 0.95 + (1000 / (s.t - prev.t)) * 0.05 : 1000 / (s.t - prev.t);
      st.ms = st.ms ? st.ms * 0.95 + r.ms * 0.05 : r.ms;
    }
    this.history.push(s);
    while (this.history.length && s.t - this.history[0].t > 2500) this.history.shift();

    const wantsJump = this.mode === 'auto' || this.mode === 'jump';
    const wantsAction = this.mode === 'auto' || this.mode === 'action';
    const wantsSmile = this.mode === 'auto' || this.mode === 'smile';
    const jumps = this.jump.push(s);
    for (const e of jumps) {
      this.stats.seen++;
      this.note(`قفزة ${this.armed ? '' : '(الالتقاط متوقف) '}${((e.rise ?? 0) * 100).toFixed(1)}% من الطول، حُسمت بعد ${Math.round(s.t - e.t)}ms`);
    }
    const act = this.action.push(s);
    const smi = r.faces ? this.smile.push(s.t, r.faces) : null;
    this.ring.hot = this.jump.anticipating || this.pending.length > 0;
    if (this.ring.hot) this.lastMotion = performance.now();
    holdEnhancing(this.moving);
    for (const p of this.pending) if (p.ev.kind === 'jump') p.ev.t = this.jump.refine(p.ev);

    if (this.armed) {
      if (wantsJump) for (const e of jumps) this.fire(e);
      if (wantsAction && act) {
        if (this.mode === 'action') this.fire(act);
        else this.heldAction ??= act;
      }
      const held = this.heldAction;
      if (held) {
        if (Math.abs(held.t - this.lastJumpT) < 700 || this.jump.airborne) this.heldAction = null;
        else if (s.t - held.t > ACTION_WAIT) {
          this.heldAction = null;
          this.fire(held);
        }
      }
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
    // القفزة لا يمنعها إلا قفزة؛ أما غيرها فلا يزاحم لقطة قريبة.
    if (ev.kind === 'jump') {
      if (ev.t - this.lastJumpT < 200) return;
      this.lastJumpT = ev.t;
      this.pending = this.pending.filter((p) => p.ev.kind !== 'action' || Math.abs(p.ev.t - ev.t) > 500);
    } else if (ev.kind !== 'manual' && Math.abs(ev.t - Math.max(this.lastShotT, this.lastJumpT)) < 500) return;
    this.lastShotT = ev.t;
    this.pending.push({ ev, due: ev.t + AFTER, near: this.jump.where(ev.person, ev.t) });
    this.ring.hot = true;
    this.on.moment(ev);
  }

  /** زر الالتقاط: يختار أوضح إطار قبيل الضغطة وبعدها مباشرة، فلا يفوتك شيء بسبب زمن رد الفعل. */
  manual() {
    const now = Math.max(this.history[this.history.length - 1]?.t ?? 0, performance.now() - 120);
    // ضُغط الزر بعد قفزة لم تُلتقط: نعود إليها لأنها ما زالت في الذاكرة.
    const missed = this.jump.recentPeak(now, 420);
    if (missed !== null) this.note('أنقذ الزر اليدوي لحظة سابقة');
    this.fire({ kind: 'manual', t: missed ?? now, person: -1, confidence: 1 });
  }

  /** أحد يتحرك الآن أو تحرك قبل لحظة، والمستخدم لا يتصفح صوره. */
  private get moving() {
    return this.running && !this.on.reviewing() && performance.now() - this.lastMotion < 800;
  }

  private async calm() {
    while (this.moving) await new Promise((r) => setTimeout(r, 150));
  }

  private async collect(p: Pending) {
    const frames = this.ring.take(p.ev.t - BEFORE, p.ev.t + AFTER, MAX_FRAMES);
    if (!frames.length) {
      this.on.failed('لم تتوفر إطارات لهذه اللحظة');
      return;
    }
    this.stats.shots++;
    try {
      await develop(frames, p.ev, {
        history: [...this.history],
        near: p.near,
        look: this.look,
        vision: this.vision,
        emit: (d) => this.on.developed(d),
        release: (f) => this.ring.release([f]),
        calm: () => this.calm(),
      });
    } catch (e) {
      this.note(`فشلت لقطة: ${e instanceof Error ? e.message : String(e)}`);
      this.on.failed('تعذر حفظ لقطة. أغلق تطبيقات أخرى لتوفير الذاكرة');
    }
  }
}

export const KIND_NAME: Record<ShotKind, string> = { jump: 'قفزة', action: 'حركة', smile: 'ابتسامة', manual: 'يدوي' };
