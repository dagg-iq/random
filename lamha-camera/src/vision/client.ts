import type { FaceInfo, PoseSample } from '../core/types';
import type { Delegate, FromWorker, ToWorker } from './protocol';

export interface FrameResult {
  sample: PoseSample;
  faces: FaceInfo[] | null;
  ms: number;
}

/** واجهة الخيط الرئيسي لعامل الرؤية. إطار واحد فقط قيد التحليل في كل لحظة. */
export class Vision {
  private w = new Worker(new URL('./worker.ts', import.meta.url), { type: 'module' });
  private waiting: ((r: FrameResult | null) => void) | null = null;
  private heads = new Map<number, (f: (FaceInfo | null)[]) => void>();
  private nextId = 1;
  delegate: Delegate | null = null;
  onprogress: (done: number, total: number) => void = () => {};
  onerror: (message: string) => void = () => {};
  readonly ready: Promise<void>;

  constructor(people: number, delegate: Delegate | 'auto') {
    this.ready = new Promise((resolve, reject) => {
      const fail = (message: string) => {
        console.error('[لمحة] عامل الرؤية:', message);
        reject(new Error(message));
        this.onerror(message);
        this.waiting?.(null);
        this.waiting = null;
        this.heads.forEach((f) => f([]));
        this.heads.clear();
      };
      this.w.onerror = (e) => fail(e.message || 'تعذر تشغيل عامل الذكاء الاصطناعي');
      this.w.onmessage = ({ data: m }: MessageEvent<FromWorker>) => {
        if (m.type === 'progress') this.onprogress(m.loaded, m.total);
        else if (m.type === 'ready') {
          this.delegate = m.delegate;
          resolve();
        } else if (m.type === 'fatal') fail(m.message);
        else if (m.type === 'frame') {
          const f = this.waiting;
          this.waiting = null;
          f?.(m);
        } else {
          this.heads.get(m.id)?.(m.faces);
          this.heads.delete(m.id);
        }
      };
    });
    this.ready.catch(() => {});
    this.send({ type: 'init', base: new URL('./', document.baseURI).href, people, delegate });
  }

  private send(m: ToWorker, transfer: Transferable[] = []) {
    this.w.postMessage(m, transfer);
  }

  get busy() {
    return this.waiting !== null;
  }

  frame(bitmap: ImageBitmap, t: number, faces: boolean): Promise<FrameResult | null> {
    return new Promise((res) => {
      this.waiting = res;
      this.send({ type: 'frame', bitmap, t, faces }, [bitmap]);
    });
  }

  /** وجه واحد في كل رسالة، فيتخللها تحليل الإطارات ولا تفوت قفزة تالية أثناء الفحص. */
  async checkHeads(bitmaps: (ImageBitmap | null)[]): Promise<(FaceInfo | null)[]> {
    const out = await Promise.all(
      bitmaps.map((b) => {
        if (!b) return Promise.resolve([null]);
        const id = this.nextId++;
        return new Promise<(FaceInfo | null)[]>((res) => {
          this.heads.set(id, res);
          this.send({ type: 'heads', id, bitmaps: [b] }, [b]);
        });
      }),
    );
    return out.map((f) => f[0] ?? null);
  }

  setPeople(people: number) {
    this.send({ type: 'people', people });
  }

  reset() {
    this.send({ type: 'reset' });
  }
}
