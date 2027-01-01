/// <reference lib="webworker" />
import { enhance, type EnhanceOptions } from './enhance';

declare const self: DedicatedWorkerGlobalScope;

export interface Job {
  id: number;
  ref: ImageBitmap;
  neighbors: ImageBitmap[];
  options: EnhanceOptions;
}
/** حفظ إطار كما هو. */
export interface Encode {
  id: number;
  raw: ImageBitmap;
}
/** إيقاف التحسين مؤقتًا أو استئنافه. */
export interface Hold {
  hold: boolean;
}
export type Done = { id: number; blob: Blob } | { id: number; error: string };

async function encode(b: ImageBitmap): Promise<Blob> {
  const c = new OffscreenCanvas(b.width, b.height);
  c.getContext('2d', { alpha: false })!.drawImage(b, 0, 0);
  b.close();
  const blob = await c.convertToBlob({ type: 'image/jpeg', quality: 0.96 });
  c.width = c.height = 1;
  return blob;
}

// تُنفَّذ الطلبات بالدور: كلها ترسم على اللوحة نفسها، وتداخلها يخلط صورتين.
let chain: Promise<void> = Promise.resolve();
let held = false;
const gate = async () => {
  do await new Promise((r) => setTimeout(r, held ? 50 : 3));
  while (held);
};
self.onmessage = ({ data }: MessageEvent<Job | Encode | Hold>) => {
  if ('hold' in data) {
    held = data.hold;
    return;
  }
  chain = chain.then(() => handle(data));
};

async function handle(j: Job | Encode) {
  let out: Done;
  if ('raw' in j) {
    try {
      out = { id: j.id, blob: await encode(j.raw) };
    } catch (e) {
      out = { id: j.id, error: e instanceof Error ? e.message : String(e) };
    }
    self.postMessage(out);
    return;
  }
  try {
    out = { id: j.id, blob: await enhance(j.ref, j.neighbors, j.options, gate) };
  } catch (e) {
    out = { id: j.id, error: e instanceof Error ? e.message : String(e) };
  }
  j.ref.close();
  j.neighbors.forEach((b) => b.close());
  self.postMessage(out);
}
