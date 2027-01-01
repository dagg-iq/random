import type { EnhanceOptions } from './enhance';
import type { Done, Job } from './enhance.worker';

let worker: Worker | null = null;
let nextId = 1;
const jobs = new Map<number, { ok: (b: Blob) => void; no: (e: Error) => void }>();

function start() {
  const w = new Worker(new URL('./enhance.worker.ts', import.meta.url), { type: 'module' });
  w.onmessage = ({ data: d }: MessageEvent<Done>) => {
    const j = jobs.get(d.id);
    jobs.delete(d.id);
    if ('blob' in d) j?.ok(d.blob);
    else j?.no(new Error(d.error));
  };
  w.onerror = (e) => {
    jobs.forEach((j) => j.no(new Error(e.message || 'enhance worker')));
    jobs.clear();
    worker = null;
  };
  return w;
}

/** المعالجة في خيط مستقل كي لا يتوقف التصوير المستمر لحظة واحدة. */
export function enhanceFrames(ref: ImageBitmap, neighbors: ImageBitmap[], options: EnhanceOptions): Promise<Blob> {
  worker ??= start();
  const id = nextId++;
  const job: Job = { id, ref, neighbors, options };
  return new Promise((ok, no) => {
    jobs.set(id, { ok, no });
    worker!.postMessage(job, [ref, ...neighbors]);
  });
}
