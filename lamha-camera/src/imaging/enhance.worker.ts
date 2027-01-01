/// <reference lib="webworker" />
import { enhance, type EnhanceOptions } from './enhance';

declare const self: DedicatedWorkerGlobalScope;

export interface Job {
  id: number;
  ref: ImageBitmap;
  neighbors: ImageBitmap[];
  options: EnhanceOptions;
}
export type Done = { id: number; blob: Blob } | { id: number; error: string };

self.onmessage = async ({ data: j }: MessageEvent<Job>) => {
  let out: Done;
  try {
    out = { id: j.id, blob: await enhance(j.ref, j.neighbors, j.options) };
  } catch (e) {
    out = { id: j.id, error: e instanceof Error ? e.message : String(e) };
  }
  j.ref.close();
  j.neighbors.forEach((b) => b.close());
  self.postMessage(out);
};
