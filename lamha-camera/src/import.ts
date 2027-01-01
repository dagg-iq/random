import type { Frame } from './camera/ring';
import { findMoments } from './core/replay';
import type { PoseSample } from './core/types';
import { develop, type Developed } from './develop';
import type { Look } from './imaging/enhance';
import type { Vision } from './vision/client';

const once = (el: HTMLVideoElement, ok: string, ms = 8000) =>
  new Promise<void>((res, rej) => {
    const done = (f: () => void) => () => {
      clearTimeout(timer);
      el.removeEventListener(ok, good);
      el.removeEventListener('error', bad);
      f();
    };
    const good = done(res);
    const bad = done(() => rej(new Error('صيغة هذا الفيديو غير مدعومة في المتصفح')));
    const timer = setTimeout(done(() => rej(new Error('استغرق الفيديو وقتًا طويلًا للاستجابة'))), ms);
    el.addEventListener(ok, good);
    el.addEventListener('error', bad);
  });

async function seek(v: HTMLVideoElement, t: number) {
  if (Math.abs(v.currentTime - t) < 1e-4 && v.readyState >= 2) return;
  const p = once(v, 'seeked');
  v.currentTime = t;
  await p;
}

/**
 * المسح أثناء التشغيل أسرع بكثير من القفز بين المواضع، لأن فك الترميز يبقى متسلسلًا.
 * تتكيف سرعة التشغيل مع سرعة الجهاز بحيث يُحلَّل نحو 24 إطارًا من كل ثانية فيديو.
 * يعيد false إن لم يسمح المتصفح بالتشغيل، فيُستخدم المسح بالمواضع.
 */
async function scanPlaying(
  v: HTMLVideoElement,
  dur: number,
  look: (t: number) => Promise<void>,
  signal: AbortSignal,
): Promise<boolean> {
  if (!('requestVideoFrameCallback' in v)) return false;
  return new Promise<boolean>((resolve, reject) => {
    let over = false;
    let last = -1;
    let gap = 0.04;
    let beat = performance.now();
    const end = (f: () => void) => {
      if (over) return;
      over = true;
      clearInterval(guard);
      v.pause();
      f();
    };
    const step = async (_: number, m: VideoFrameCallbackMetadata) => {
      if (over) return;
      beat = performance.now();
      const t = m.mediaTime;
      try {
        if (t > last) {
          if (last >= 0) {
            gap = gap * 0.8 + (t - last) * 0.2;
            v.playbackRate = Math.min(3, Math.max(0.3, v.playbackRate * Math.min(1.15, Math.max(0.7, 0.042 / gap))));
          }
          last = t;
          await look(t);
        }
      } catch (e) {
        return end(() => reject(e));
      }
      if (v.ended || t >= dur) end(() => resolve(true));
      else v.requestVideoFrameCallback(step);
    };
    // يكشف توقف التشغيل لأي سبب: نهاية الملف، أو منع التشغيل التلقائي.
    const guard = setInterval(() => {
      if (signal.aborted) end(() => reject(new DOMException('أُلغي', 'AbortError')));
      else if (v.ended) end(() => resolve(last > 0));
      else if (performance.now() - beat > 4000) end(() => resolve(false));
    }, 120);
    v.requestVideoFrameCallback(step);
    v.play().catch(() => end(() => resolve(false)));
  });
}

export interface ImportProgress {
  (stage: 'scan' | 'develop', done: number, total: number): void;
}

const MAX_SECONDS = 90;

export async function analyzeVideo(
  file: Blob,
  vision: Vision,
  opts: { look: Look; sensitivity: number; signal: AbortSignal },
  progress: ImportProgress,
  onShot: (d: Developed) => void,
): Promise<number> {
  const v = document.createElement('video');
  v.muted = true;
  v.playsInline = true;
  v.preload = 'auto';
  // يجب أن يكون العنصر داخل الصفحة كي يعرض Safari إطاراته.
  v.style.cssText = 'position:fixed;width:2px;height:2px;opacity:.01;pointer-events:none;inset:0 auto auto 0';
  (document.querySelector('dialog[open]') ?? document.body).append(v);
  const url = URL.createObjectURL(file);
  v.src = url;
  const stopIfAsked = () => {
    if (opts.signal.aborted) throw new DOMException('أُلغي', 'AbortError');
  };
  try {
    await once(v, 'loadeddata', 20000);
    const { videoWidth: w, videoHeight: h } = v;
    if (!w) throw new Error('لا توجد صورة في هذا الملف');
    const dur = Math.min(v.duration || 0, MAX_SECONDS);
    vision.reset();

    const k = Math.min(1, 512 / Math.max(w, h));
    const small = { resizeWidth: Math.round(w * k), resizeHeight: Math.round(h * k), resizeQuality: 'medium' as const };
    const canvas = new OffscreenCanvas(w, h);
    const ctx = canvas.getContext('2d', { alpha: false })!;
    const track: PoseSample[] = [];
    const look = async (t: number) => {
      ctx.drawImage(v, 0, 0, w, h);
      const r = await vision.frame(await createImageBitmap(canvas, small), t * 1000, false);
      if (!r) throw new Error('توقف الذكاء الاصطناعي أثناء التحليل');
      track.push({ ...r.sample, t: t * 1000 });
      progress('scan', t, dur);
    };
    if (!(await scanPlaying(v, dur, look, opts.signal))) {
      track.length = 0;
      vision.reset();
      for (let t = 0; t < dur; t += 1 / 24) {
        stopIfAsked();
        await seek(v, t);
        await look(t);
      }
    }
    stopIfAsked();

    const found = findMoments(track, opts.sensitivity);
    for (const [i, f] of found.entries()) {
      stopIfAsked();
      progress('develop', i, found.length);
      const frames: Frame[] = [];
      const gap = 1000 / 60;
      let last: Uint8ClampedArray | null = null;
      for (let n = -8; n <= 8; n++) {
        const t = f.ev.t / 1000 + (n * gap) / 1000;
        if (t < 0 || t > v.duration) continue;
        await seek(v, t);
        const c = new OffscreenCanvas(w, h);
        const g = c.getContext('2d', { alpha: false })!;
        g.drawImage(v, 0, 0, w, h);
        // في فيديو 30 إطارًا يتكرر الإطار نفسه عند موضعين متقاربين، ودمجه مع نفسه بلا فائدة.
        const probe = new OffscreenCanvas(48, 48);
        const pg = probe.getContext('2d', { willReadFrequently: true })!;
        pg.drawImage(c, 0, 0, 48, 48);
        const px = pg.getImageData(0, 0, 48, 48).data;
        if (last && px.every((x, j) => x === last![j])) continue;
        last = px;
        frames.push({ t: t * 1000, canvas: c });
      }
      if (frames.length) {
        await develop(frames, f.ev, { history: track, near: f.near, look: opts.look, vision, emit: (d) => d.final && onShot(d) });
      }
      for (const x of frames) x.canvas.width = x.canvas.height = 1;
    }
    progress('develop', found.length, found.length);
    return found.length;
  } finally {
    v.remove();
    v.removeAttribute('src');
    v.load();
    URL.revokeObjectURL(url);
  }
}
