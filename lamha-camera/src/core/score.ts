import { clamp } from './math';
import { measure } from './body';
import { P, type FaceInfo, type Pose, type ShotKind } from './types';

export interface Candidate {
  t: number;
  /** حدة منطقة الشخص (قيمة خام، تُقارن داخل اللقطة نفسها فقط). */
  sharp: number;
  face: FaceInfo | null;
  pose: Pose | null;
}

export interface Ranked {
  index: number;
  score: number;
  parts: { sharp: number; timing: number; face: number; pose: number };
}

/** جمال الوضعية: أطراف ممتدة أو ركب مطوية بوضوح أجمل من وقفة مستقيمة. */
export function poseAppeal(pose: Pose | null, aspect: number): number {
  const b = pose && measure(pose, aspect);
  if (!pose || !b) return 0.5;
  const d = (i: number) => Math.hypot(pose[i].x * aspect - b.cx, pose[i].y - b.cy) / b.size;
  const wide = (i: number) => Math.abs(pose[i].x * aspect - b.cx) / b.size;
  const arms = (Math.max(d(P.wristL), wide(P.wristL)) + Math.max(d(P.wristR), wide(P.wristR))) / 2;
  const legs = (wide(P.ankleL) + wide(P.ankleR)) / 2;
  const armsUp = (b.cy - (pose[P.wristL].y + pose[P.wristR].y) / 2) / b.size;
  return clamp(0.45 * clamp(arms / 0.5) + 0.3 * clamp(legs / 0.28) + 0.25 * clamp(armsUp / 0.45));
}

// الابتسامة يهمها الوجه، والقفزة يهمها التوقيت والحدة.
const WEIGHTS: Record<ShotKind, { sharp: number; timing: number; face: number; pose: number; sigma: number }> = {
  jump: { sharp: 0.38, timing: 0.36, face: 0.16, pose: 0.1, sigma: 75 },
  action: { sharp: 0.42, timing: 0.34, face: 0.12, pose: 0.12, sigma: 65 },
  smile: { sharp: 0.38, timing: 0.1, face: 0.52, pose: 0, sigma: 160 },
  manual: { sharp: 0.45, timing: 0.28, face: 0.27, pose: 0, sigma: 110 },
};

export function rank(cands: readonly Candidate[], kind: ShotKind, peak: number, aspect: number): Ranked[] {
  const w = WEIGHTS[kind];
  const maxSharp = Math.max(...cands.map((c) => c.sharp), 1e-9);
  const anyFace = cands.some((c) => c.face?.found);
  return cands
    .map((c, index) => {
      const parts = {
        // التربيع يعاقب الإطار الضبابي بقوة بدل أن يعوّضه توقيت مثالي.
        sharp: clamp(c.sharp / maxSharp) ** 2,
        timing: Math.exp(-0.5 * ((c.t - peak) / w.sigma) ** 2),
        face: !anyFace ? 0.5 : c.face?.found ? 0.7 * clamp(c.face.eyes) + 0.3 * clamp(c.face.smile) : 0.25,
        pose: poseAppeal(c.pose, aspect),
      };
      const score = w.sharp * parts.sharp + w.timing * parts.timing + w.face * parts.face + w.pose * parts.pose;
      return { index, score, parts };
    })
    .sort((a, b) => b.score - a.score);
}

/**
 * متوسط مربع التدرج منسوبًا إلى السطوع: ينخفض مع ضبابية الحركة،
 * ولا يتأثر بتغير الإضاءة بين الإطارات.
 */
export function sharpness(px: Uint8ClampedArray, w: number, h: number): number {
  const g = new Float32Array(w * h);
  let mean = 0;
  for (let i = 0; i < g.length; i++) {
    g[i] = 0.299 * px[i * 4] + 0.587 * px[i * 4 + 1] + 0.114 * px[i * 4 + 2];
    mean += g[i];
  }
  mean /= g.length || 1;
  let grad = 0;
  let n = 0;
  for (let y = 1; y < h - 1; y++) {
    for (let x = 1; x < w - 1; x++) {
      const i = y * w + x;
      // الفرق عبر بكسلين أقل حساسية لتشويش المستشعر.
      const dx = g[i + 1] - g[i - 1];
      const dy = g[i + w] - g[i - w];
      const e = dx * dx + dy * dy;
      // الحواف القوية وحدها تحمل معلومة الحدة؛ ما دون العتبة تشويش.
      if (e > 64) grad += e;
      n++;
    }
  }
  return n ? grad / n / (mean * mean + 100) : 0;
}
