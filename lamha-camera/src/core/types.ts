/** نقطة من الهيكل العظمي، بإحداثيات منسوبة إلى أبعاد الصورة (0..1)، و v مدى وضوحها. */
export interface Lm {
  x: number;
  y: number;
  v: number;
}

export type Pose = Lm[];

/** نتيجة تحليل إطار واحد. */
export interface PoseSample {
  /** زمن الإطار بالمللي ثانية. */
  t: number;
  /** العرض ÷ الارتفاع. */
  aspect: number;
  poses: Pose[];
  /** إزاحة الكاميرا المتراكمة (اهتزاز اليد)، بوحدة ارتفاع الصورة. */
  cam: { x: number; y: number };
  /** متوسط الإضاءة 0..1. */
  luma: number;
}

export interface FaceInfo {
  found: boolean;
  /** 1 = العينان مفتوحتان تمامًا. */
  eyes: number;
  smile: number;
}

export type ShotKind = 'jump' | 'action' | 'smile' | 'manual';

export interface MomentEvent {
  kind: ShotKind;
  /** لحظة الذروة المقدّرة، وقد تقع بين إطارين. */
  t: number;
  person: number;
  confidence: number;
  /** ارتفاع القفزة كنسبة من طول الجسم (للقفز فقط). */
  rise?: number;
  /** الجاذبية المقيسة من مسار الجسم ÷ المتوقعة؛ 1 يعني فيديو بسرعته الطبيعية. */
  gravity?: number;
}

/** فهارس نقاط MediaPipe Pose. */
export const P = {
  nose: 0,
  earL: 7,
  earR: 8,
  shoulderL: 11,
  shoulderR: 12,
  elbowL: 13,
  elbowR: 14,
  wristL: 15,
  wristR: 16,
  hipL: 23,
  hipR: 24,
  kneeL: 25,
  kneeR: 26,
  ankleL: 27,
  ankleR: 28,
  heelL: 29,
  heelR: 30,
  toeL: 31,
  toeR: 32,
} as const;
