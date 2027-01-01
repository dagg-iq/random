import type { EnhanceOptions } from './enhance';
import type { Done, Encode, Hold, Job } from './enhance.worker';

type Body = Omit<Job, 'id'> | Omit<Encode, 'id'>;

/** خيط مستقل للصور كي لا يتوقف التصوير المستمر لحظة واحدة. */
class Lab {
  private w: Worker | null = null;
  private next = 1;
  private held = false;
  private jobs = new Map<number, { ok: (b: Blob) => void; no: (e: Error) => void }>();

  private start() {
    const w = new Worker(new URL('./enhance.worker.ts', import.meta.url), { type: 'module' });
    w.onmessage = ({ data: d }: MessageEvent<Done>) => {
      const j = this.jobs.get(d.id);
      this.jobs.delete(d.id);
      if ('blob' in d) j?.ok(d.blob);
      else j?.no(new Error(d.error));
    };
    w.onerror = (e) => {
      this.jobs.forEach((j) => j.no(new Error(e.message || 'image worker')));
      this.jobs.clear();
      this.w = null;
    };
    return w;
  }

  hold(on: boolean) {
    if (on === this.held) return;
    this.held = on;
    this.w?.postMessage({ hold: on } satisfies Hold);
  }

  run(body: Body, transfer: ImageBitmap[]): Promise<Blob> {
    if (!this.w) {
      this.w = this.start();
      if (this.held) this.w.postMessage({ hold: true } satisfies Hold);
    }
    const id = this.next++;
    return new Promise((ok, no) => {
      this.jobs.set(id, { ok, no });
      this.w!.postMessage({ id, ...body }, transfer);
    });
  }
}

// التحسين بطيء والحفظ الخام عاجل، فلكل منهما خيطه.
const enhancer = new Lab();
const saver = new Lab();

export const enhanceFrames = (ref: ImageBitmap, neighbors: ImageBitmap[], options: EnhanceOptions) =>
  enhancer.run({ ref, neighbors, options }, [ref, ...neighbors]);

/** يوقف التحسين فورًا، ولو في منتصف صورة، كي يتفرغ الجهاز لكشف القفز. */
export const holdEnhancing = (on: boolean) => enhancer.hold(on);

export const encodeFrame = (raw: ImageBitmap) => saver.run({ raw }, [raw]);
