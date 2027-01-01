import type { Frame } from './camera/ring';
import { headBox, poseAt, poseBox, type Box } from './core/body';
import { rank, sharpness, type Candidate } from './core/score';
import type { MomentEvent, Pose, PoseSample } from './core/types';
import { enhanceFrames } from './imaging/client';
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

async function headCrop(c: OffscreenCanvas, pose: Pose | null, aspect: number): Promise<ImageBitmap | null> {
  const b = pose && headBox(pose, aspect);
  if (!b) return null;
  const sx = Math.round(b.x0 * c.width);
  const sy = Math.round(b.y0 * c.height);
  const sw = Math.round((b.x1 - b.x0) * c.width);
  const sh = Math.round((b.y1 - b.y0) * c.height);
  if (sw < 24 || sh < 24) return null;
  const k = 256 / Math.max(sw, sh);
  return createImageBitmap(c, sx, sy, sw, sh, { resizeWidth: Math.round(sw * k), resizeHeight: Math.round(sh * k) });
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
  /** الزمن من بدء المعالجة حتى جاهزية الصورة. */
  ms: number;
  enhanced: boolean;
}

/** من مجموعة إطارات خام إلى صورة نهائية: قياس ← ترتيب ← فحص الوجوه ← دمج وتحسين. */
export async function develop(
  frames: readonly Frame[],
  ev: MomentEvent,
  history: readonly PoseSample[],
  near: { x: number; y: number } | null,
  look: Look,
  vision: Vision | null,
): Promise<Developed> {
  const t0 = performance.now();
  const { width: w, height: h } = frames[0].canvas;
  const aspect = w / h;
  const cands: Candidate[] = frames.map((f) => {
    const pose = poseAt(history, f.t, near);
    return { t: f.t, pose, face: null, sharp: measureSharp(f.canvas, focusBox(pose, aspect)) };
  });

  const first = rank(cands, ev.kind, ev.t, aspect);
  if (vision) {
    const top = first.slice(0, 6).map((r) => r.index);
    const crops = await Promise.all(top.map((i) => headCrop(frames[i].canvas, cands[i].pose, aspect)));
    if (crops.some(Boolean)) {
      const faces = await vision.checkHeads(crops);
      top.forEach((i, k) => (cands[i].face = faces[k] ?? null));
      // إطار لم يُفحص وجهه لا يجوز أن يتفوق على إطار فُحص.
      first.slice(6).forEach((r) => (cands[r.index].face = { found: false, eyes: 0, smile: 0 }));
    }
  }
  const tFaces = performance.now();
  const pick = rank(cands, ev.kind, ev.t, aspect)[0].index;
  const times = frames.map((f) => f.t);
  const subject = cands[pick].pose ? poseBox(cands[pick].pose!) : null;

  let photo: Blob;
  let enhanced = true;
  try {
    const ref = await createImageBitmap(frames[pick].canvas);
    const nbs = await Promise.all(neighborsOf(times, pick).map((i) => createImageBitmap(frames[i].canvas)));
    photo = await enhanceFrames(ref, nbs, { look, subject });
  } catch (e) {
    // جهاز بلا WebGL2 أو بذاكرة ممتلئة: تبقى اللقطة نفسها محفوظة بلا تحسين.
    console.warn('تعذر التحسين، حُفظ الإطار الأصلي', e);
    photo = await frames[pick].canvas.convertToBlob({ type: 'image/jpeg', quality: 0.95 });
    enhanced = false;
  }
  const ms = performance.now() - t0;
  console.debug(`[لمحة] اختيار ${Math.round(tFaces - t0)}ms، تحسين ${Math.round(t0 + ms - tFaces)}ms`);
  const burst: Blob[] = [];
  for (const f of frames) burst.push(await f.canvas.convertToBlob({ type: 'image/jpeg', quality: 0.92 }));

  const shot: Shot = {
    id: Date.now(),
    kind: ev.kind,
    time: Date.now(),
    w,
    h,
    rise: ev.rise ?? null,
    look,
    photo,
    burst,
    times,
    pick,
    best: pick,
    subject,
  };
  return { shot, ms, enhanced };
}

/** إعادة المعالجة من الإطارات المحفوظة بعد تغيير اللحظة أو الطابع. */
export async function redevelop(shot: Shot, pick: number, look: Look): Promise<Blob> {
  const ref = await createImageBitmap(shot.burst[pick]);
  const nbs = await Promise.all(neighborsOf(shot.times, pick).map((i) => createImageBitmap(shot.burst[i])));
  return enhanceFrames(ref, nbs, { look, subject: shot.subject });
}
