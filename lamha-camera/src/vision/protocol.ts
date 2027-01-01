import type { FaceInfo, PoseSample } from '../core/types';

export type Delegate = 'GPU' | 'CPU';

export type ToWorker =
  | { type: 'init'; base: string; people: number; delegate: Delegate | 'auto' }
  | { type: 'people'; people: number }
  | { type: 'reset' }
  | { type: 'frame'; t: number; bitmap: ImageBitmap; faces: boolean }
  | { type: 'heads'; id: number; bitmaps: (ImageBitmap | null)[] };

export type FromWorker =
  | { type: 'progress'; loaded: number; total: number }
  | { type: 'ready'; delegate: Delegate }
  | { type: 'fatal'; message: string }
  | { type: 'frame'; sample: PoseSample; faces: FaceInfo[] | null; ms: number }
  | { type: 'heads'; id: number; faces: (FaceInfo | null)[] };
