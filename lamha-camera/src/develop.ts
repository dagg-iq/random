import type { Frame } from './camera/ring';
import { headBox, poseAt, poseBox, type Box } from './core/body';
import { rank, sharpness, type Candidate } from './core/score';
import type { MomentEvent, Pose, PoseSample } from './core/types';
import { encodeFrame, enhanceFrames } from './imaging/client';
import { MAX_NEIGHBORS, type Look } from './imaging/enhance';
import type { Shot } from './store';
import type { Vision } from './vision/client';

const probe = new OffscreenCanvas(1, 1);
const pctx = probe.getContext('2d', { willReadFrequently: true })!;

/** منطقة قياس الحدة: الرأس والجذع، لأنهما ما تقع عليه العين أولًا. */
function focusBox(pose: Pose | null, aspect: number): Box {
  if (!pose) return { x0: 0.15, y0: 0.15, x1: 0.85, y1: 0.85 };
  const b = poseBox(pose, 0);
  const head = headBox(pose, aspect);
  return { x0: b.x0, x1: b.x1, y0: Math.min(head?.y0 ?? 1, b.y0), y1: b.y0 + (b.y1 - b.y0) * 0.62 };
}

function measureSharp(c: OffscreenCanvas, b: Box) {
  const sw = Math.max(8, (b.x1 - b.x0) * c.width);
  const sh = Math.max(8, (b.y1 - b.y0) * c.height);
  // نبقى قريبين من الدقة الأصلية: التصغير الكبير يخفي ضبابية الحركة.
  const k = Math.min(1, 520 / Math.max(sw, sh));
  const w = Math.max(8, Math.round(sw * k));
  const h = Math.max(8, Math.round(sh * k));
  probe.width = w;
  probe.height = h;
  pctx.drawImage(c, b.x0 * c.width, b.y0 * c.height, sw, sh, 0, 0, w, h);
  return sharpness(pctx.getImageData(0, 0, w, h).data, w, h);
}

async function headCrop(src: Blob, w: number, h: number, pose: Pose | null, aspect: number): Promise<ImageBitmap | null> {
  const b = pose && headBox(pose, aspect);
  if (!b) return null;
  const sx = Math.round(b.x0 * w);
  const sy = Math.round(b.y0 * h);
  const sw = Math.round((b.x1 - b.x0) * w);
  const sh = Math.round((b.y1 - b.y0) * h);
  if (sw < 24 || sh < 24) return null;
  const k = 256 / Math.max(sw, sh);
  return createImageBitmap(src, sx, sy, sw, sh, { resizeWidth: Math.round(sw * k), resizeHeight: Math.round(sh * k) });
}

/** أقرب الإطارات زمنيًا للإطار المختار: كلما قلّت الحركة بينها كان الدمج أنظف. */
export function neighborsOf(times: readonly number[], pick: number): number[] {
  return times
    .map((t, i) => ({ i, d: Math.abs(t - times[pick]) }))
    .filter((x) => x.i !== pick && x.d <= 140)
    .sort((a, b) => a.d - b.d)
    .slice(0, MAX_NEIGHBORS)
    .map((x) => x.i);
}

export interface Developed {
  shot: Shot;
  /** false: الصورة الخام محفوظة والتحسين ما زال جاريًا. */
  final: boolean;
}

let lastId = 0;
const newId = () => (lastId = Math.max(Date.now(), lastId + 1));

/** صورة واحدة تُحسَّن في كل وقت؛ التالية تنتظر دورها بملفات مضغوطة لا بذاكرة خام. */
let turn: Promise<unknown> = Promise.resolve();
const pause = () => new Promise<void>((r) => setTimeout(r));

export interface DevelopContext {
  history: readonly PoseSample[];
  near: { x: number; y: number } | null;
  look: Look;
  vision: Vision | null;
  emit: (d: Developed) => void;
  /** يعيد الإطار إلى المخزن الدائري فور نسخه. */
  release?: (f: Frame) => void;
  /** يكتمل حين لا يكون أحد في حركة: التحسين ينافس الكشف على المعالج، والكشف أولى. */
  calm?: () => Promise<void>;
}

/**
 * مرحلتان. العاجلة: قياس الحدة واختيار مبدئي وحفظ الإطارات، خلال أجزاء من الثانية.
 * المؤجلة حتى الهدوء: فحص الوجوه، والاختيار النهائي، ودمج الإطارات وتحسينها.
 */
export async function develop(frames: readonly Frame[], ev: MomentEvent, c: DevelopContext): Promise<void> {
  const t0 = performance.now();
  const { width: w, height: h } = frames[0].canvas;
  const aspect = w / h;
  const held = new Set(frames);
  const free = (f: Frame) => {
    if (held.delete(f)) c.release?.(f);
  };
  try {
    const cands: Candidate[] = [];
    for (const f of frames) {
      const pose = poseAt(c.history, f.t, c.near);
      cands.push({ t: f.t, pose, face: null, sharp: measureSharp(f.canvas, focusBox(pose, aspect)) });
      if (cands.length % 4 === 0) await pause(); // يترك الفرصة للإطار التالي من الكاميرا
    }
    const first = rank(cands, ev.kind, ev.t, aspect);
    const draft = first[0].index;
    const times = frames.map((f) => f.t);
    const around = (i: number) => (cands[i].pose ? poseBox(cands[i].pose!) : null);

    // الإطار المختار أولًا ثم الأقرب إليه.
    const burst: Blob[] = new Array(frames.length);
    const order = frames.map((_, i) => i).sort((a, b) => Math.abs(a - draft) - Math.abs(b - draft));
    for (const i of order) {
      burst[i] = await encodeFrame(await createImageBitmap(frames[i].canvas));
      free(frames[i]);
    }
    const id = newId();
    const look = c.look;
    const shot: Shot = {
      id, kind: ev.kind, time: id, w, h, rise: ev.rise ?? null, look,
      photo: burst[draft], burst, times, pick: draft, best: draft, subject: around(draft), raw: true,
    };
    c.emit({ shot, final: false });
    const saved = performance.now();

    const finish = async () => {
      await c.calm?.();
      const untouched = () => shot.pick === draft && shot.look === look;
      try {
        if (c.vision) {
          const top = first.slice(0, 5).map((r) => r.index);
          const crops = await Promise.all(top.map((i) => headCrop(burst[i], w, h, cands[i].pose, aspect)));
          if (crops.some(Boolean)) {
            const faces = await c.vision.checkHeads(crops);
            top.forEach((i, k) => (cands[i].face = faces[k] ?? null));
            // إطار لم يُفحص وجهه لا يجوز أن يتفوق على إطار فُحص.
            first.slice(5).forEach((r) => (cands[r.index].face = { found: false, eyes: 0, smile: 0 }));
          }
        }
        const best = rank(cands, ev.kind, ev.t, aspect)[0].index;
        shot.best = best;
        // إن غيّر المستخدم اللحظة أو الطابع أثناء الانتظار فاختياره أولى.
        if (untouched()) {
          const photo = await redevelop({ ...shot, subject: around(best) }, best, look);
          if (untouched()) Object.assign(shot, { photo, pick: best, subject: around(best) });
        }
        console.debug(`[لمحة] محفوظة بعد ${Math.round(saved - t0)}ms، محسّنة بعد ${Math.round(performance.now() - t0)}ms`);
      } catch (e) {
        // بلا WebGL2 أو بذاكرة ممتلئة: تبقى اللقطة الخام محفوظة.
        console.warn('تعذر التحسين، بقي الإطار الأصلي', e);
      }
      shot.raw = false;
      c.emit({ shot, final: true });
    };
    turn = turn.then(finish);
    await turn;
  } finally {
    held.forEach((f) => c.release?.(f));
  }
}

/** إعادة المعالجة من الإطارات المحفوظة بعد تغيير اللحظة أو الطابع. */
export async function redevelop(shot: Shot, pick: number, look: Look): Promise<Blob> {
  const ref = await createImageBitmap(shot.burst[pick]);
  const nbs = await Promise.all(neighborsOf(shot.times, pick).map((i) => createImageBitmap(shot.burst[i])));
  return enhanceFrames(ref, nbs, { look, subject: shot.subject });
}
