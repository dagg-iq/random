/// <reference lib="webworker" />
import { FaceLandmarker, FilesetResolver, PoseLandmarker, type FaceLandmarkerResult } from '@mediapipe/tasks-vision';
import { poseBox } from '../core/body';
import { median } from '../core/math';
import { ShakeEstimator } from '../core/shake';
import type { FaceInfo, Pose } from '../core/types';
import type { Delegate, FromWorker, ToWorker } from './protocol';

declare const self: DedicatedWorkerGlobalScope;
const post = (m: FromWorker) => self.postMessage(m);

type Fileset = Awaited<ReturnType<typeof FilesetResolver.forVisionTasks>>;
let files: Fileset;
let poseModel: Uint8Array;
let faceModel: Uint8Array;
let poser: PoseLandmarker | null = null;
let facer: FaceLandmarker | null = null;
let delegate: Delegate = 'GPU';
let people = 1;
let auto = false;
let costs: number[] = [];
let gpuCost = 0;

const shake = new ShakeEstimator();
let lastStamp = 0;

const probe = new OffscreenCanvas(1, 1);
const pctx = probe.getContext('2d', { willReadFrequently: true })!;

async function download(urls: string[]): Promise<Uint8Array[]> {
  const got = urls.map(() => 0);
  const size = urls.map(() => 0);
  const tell = () =>
    post({ type: 'progress', loaded: got.reduce((a, b) => a + b, 0), total: size.reduce((a, b) => a + b, 0) });
  return Promise.all(
    urls.map(async (url, i) => {
      const res = await fetch(url);
      if (!res.ok || !res.body) throw new Error(`تعذر تحميل ${url} (${res.status})`);
      size[i] = Number(res.headers.get('content-length')) || 0;
      const parts: Uint8Array[] = [];
      const rd = res.body.getReader();
      for (;;) {
        const { done, value } = await rd.read();
        if (done) break;
        parts.push(value);
        got[i] += value.length;
        tell();
      }
      const out = new Uint8Array(got[i]);
      let o = 0;
      for (const p of parts) {
        out.set(p, o);
        o += p.length;
      }
      return out;
    }),
  );
}

/**
 * تمحو MediaPipe مصنع WebAssembly بعد كل إنشاء وتتوقع أن يعيد import تسجيله، لكن الوحدات
 * تُنفَّذ مرة واحدة فقط، فيفشل إنشاء أي نموذج ثانٍ. نحتفظ بالمصنع ونعيده قبل كل إنشاء.
 */
let factory: unknown;
async function rearm() {
  factory ??= ((await import(/* @vite-ignore */ files.wasmLoaderPath)) as { default: unknown }).default;
  (self as unknown as { ModuleFactory: unknown }).ModuleFactory = factory;
}

// يُمرَّر لكل نموذج نسخته من البيانات لأن MediaPipe قد يستهلك المخزن.
const makePoser = async (d: Delegate) => {
  await rearm();
  return PoseLandmarker.createFromOptions(files, {
    baseOptions: { modelAssetBuffer: poseModel.slice(), delegate: d },
    runningMode: 'VIDEO',
    numPoses: people,
    minPoseDetectionConfidence: 0.5,
    minPosePresenceConfidence: 0.5,
    minTrackingConfidence: 0.5,
  });
};

const makeFacer = async (d: Delegate) => {
  await rearm();
  return FaceLandmarker.createFromOptions(files, {
    baseOptions: { modelAssetBuffer: faceModel.slice(), delegate: d },
    runningMode: 'IMAGE',
    numFaces: 4,
    outputFaceBlendshapes: true,
  });
};

async function init(m: Extract<ToWorker, { type: 'init' }>) {
  people = m.people;
  auto = m.delegate === 'auto';
  delegate = m.delegate === 'CPU' ? 'CPU' : 'GPU';
  files = await FilesetResolver.forVisionTasks(`${m.base}wasm`, true);
  [poseModel, faceModel] = await download([
    `${m.base}models/pose_landmarker_lite.task`,
    `${m.base}models/face_landmarker.task`,
  ]);
  try {
    poser = await makePoser(delegate);
    warm();
  } catch (e) {
    if (delegate === 'CPU') throw e;
    delegate = 'CPU';
    auto = false;
    poser = await makePoser(delegate);
    warm();
  }
  if (auto) await race();
  // يُجهَّز نموذج الوجه الآن لا عند أول لقطة، وإلا توقف التحليل ثانية كاملة قد تضيع فيها قفزة.
  facer = await makeFacer(delegate);
  facer.detect(blank());
  post({ type: 'ready', delegate });
}

/** أول استدلال أبطأ بكثير لأنه يجهّز المعالج؛ ننفذه قبل أن يراه المستخدم. */
function warm() {
  poser!.detectForVideo(blank(), (lastStamp += 1));
}

function blank() {
  const c = new OffscreenCanvas(256, 256);
  c.getContext('2d')!.fillRect(0, 0, 256, 256);
  return c;
}

/** زمن الاستدلال المعتاد بعد التسخين. */
function bench() {
  const ms: number[] = [];
  for (let i = 0; i < 5; i++) {
    const t = performance.now();
    warm();
    ms.push(performance.now() - t);
  }
  return median(ms);
}

/** يُحسم الأبطأ الواضح أثناء التحميل، كي لا يتوقف التحليل للتبديل بينما يقفز أحدهم. */
async function race() {
  const gpu = bench();
  if (gpu < 35) return;
  const old = poser;
  poser = await makePoser('CPU');
  warm();
  const cpu = bench();
  auto = false;
  console.debug(`[لمحة] GPU ${gpu.toFixed(0)}ms، CPU ${cpu.toFixed(0)}ms`);
  if (cpu < gpu) {
    old?.close();
    delegate = 'CPU';
  } else {
    poser.close();
    poser = old;
  }
}

/** بعض الأجهزة يكون فيها GPU أبطأ من المعالج؛ نقيس ثم نختار الأسرع. */
async function tune(ms: number) {
  if (!auto) return;
  costs.push(ms);
  if (costs.length < 14) return;
  const mid = median(costs.slice(4));
  costs = [];
  if (delegate === 'GPU' && !gpuCost) {
    gpuCost = mid;
    if (mid < 60) {
      auto = false;
      return;
    }
    await swap('CPU');
  } else {
    auto = false;
    if (mid > gpuCost) await swap('GPU');
  }
}

async function swap(d: Delegate) {
  const next = await makePoser(d);
  poser?.close();
  poser = next;
  delegate = d;
  warm();
  console.debug(`[لمحة] التحويل إلى ${d}`);
}

function readFaces(r: FaceLandmarkerResult): FaceInfo[] {
  return r.faceBlendshapes.map((b) => {
    const at = (n: string) => b.categories.find((c) => c.categoryName === n)?.score ?? 0;
    return {
      found: true,
      eyes: 1 - Math.max(at('eyeBlinkLeft'), at('eyeBlinkRight')),
      smile: (at('mouthSmileLeft') + at('mouthSmileRight')) / 2,
    };
  });
}

async function frame(m: Extract<ToWorker, { type: 'frame' }>) {
  const { bitmap, t } = m;
  const t0 = performance.now();
  // يشترط النموذج طوابع زمنية متصاعدة حتى عند الانتقال بين الكاميرا وملف فيديو.
  lastStamp = Math.max(lastStamp + 1, t);
  const res = poser!.detectForVideo(bitmap, lastStamp);
  const poses: Pose[] = res.landmarks.map((l) => l.map((p) => ({ x: p.x, y: p.y, v: p.visibility ?? 1 })));
  const ms = performance.now() - t0;

  const k = 160 / Math.max(bitmap.width, bitmap.height);
  const w = Math.round(bitmap.width * k);
  const h = Math.round(bitmap.height * k);
  if (probe.width !== w || probe.height !== h) {
    probe.width = w;
    probe.height = h;
  }
  pctx.drawImage(bitmap, 0, 0, w, h);
  const px = pctx.getImageData(0, 0, w, h).data;
  const gray = new Float32Array(w * h);
  let sum = 0;
  for (let i = 0; i < gray.length; i++) {
    gray[i] = 0.299 * px[i * 4] + 0.587 * px[i * 4 + 1] + 0.114 * px[i * 4 + 2];
    sum += gray[i];
  }
  const cam = { ...shake.push(gray, w, h, poses.map((p) => poseBox(p))) };

  let faces: FaceInfo[] | null = null;
  if (m.faces) {
    faces = facer ? readFaces(facer.detect(bitmap)) : [];
  }
  const aspect = bitmap.width / bitmap.height;
  bitmap.close();
  post({ type: 'frame', sample: { t, aspect, poses, cam, luma: sum / gray.length / 255 }, faces, ms });
  await tune(ms);
}

async function heads(m: Extract<ToWorker, { type: 'heads' }>) {
  const faces = m.bitmaps.map((b) => {
    if (!b) return null;
    const f = readFaces(facer!.detect(b));
    b.close();
    return f[0] ?? { found: false, eyes: 0, smile: 0 };
  });
  post({ type: 'heads', id: m.id, faces });
}

async function handle(m: ToWorker) {
  if (m.type === 'init') return init(m);
  if (m.type === 'frame') return frame(m);
  if (m.type === 'heads') return heads(m);
  if (m.type === 'reset') return shake.reset();
  people = m.people;
  await poser?.setOptions({ numPoses: people });
}

// الرسائل تُنفَّذ بالترتيب: لا يجوز أن يتداخل تبديل النموذج مع استدلال جارٍ.
let chain: Promise<void> = Promise.resolve();
self.onmessage = (e: MessageEvent<ToWorker>) => {
  chain = chain
    .then(() => handle(e.data))
    .catch((err: unknown) => post({ type: 'fatal', message: err instanceof Error ? err.message : String(err) }));
};
