import type { Look } from './imaging/enhance';
import type { ShotKind } from './core/types';

export interface Shot {
  id: number;
  kind: ShotKind;
  time: number;
  w: number;
  h: number;
  rise: number | null;
  look: Look;
  /** الصورة النهائية المعالجة. */
  photo: Blob;
  /** إطارات اللقطة الأصلية، لاختيار لحظة أخرى أو إعادة المعالجة. */
  burst: Blob[];
  times: number[];
  pick: number;
  /** لم يكتمل تحسينها بعد (أُغلقت الصفحة أثناء الانتظار مثلًا). */
  raw?: boolean;
  /** الإطار الذي رشّحه الذكاء الاصطناعي. */
  best: number;
  subject: { x0: number; y0: number; x1: number; y1: number } | null;
}

const wrap = <T>(r: IDBRequest<T>) =>
  new Promise<T>((ok, no) => {
    r.onsuccess = () => ok(r.result);
    r.onerror = () => no(r.error);
  });

/** معرض محلي على الجهاز. إن منع المتصفح التخزين نكمل من الذاكرة ونُعلم المستخدم. */
export class Store {
  private db: IDBDatabase | null = null;
  private mem = new Map<number, Shot>();
  persistent = false;

  async open() {
    try {
      const r = indexedDB.open('lamha', 1);
      r.onupgradeneeded = () => r.result.createObjectStore('shots', { keyPath: 'id' });
      this.db = await wrap(r);
      this.persistent = true;
      for (const s of await wrap(this.db.transaction('shots').objectStore('shots').getAll() as IDBRequest<Shot[]>))
        this.mem.set(s.id, s);
      void navigator.storage?.persist?.().catch(() => false);
    } catch {
      this.db = null;
    }
  }

  all() {
    return [...this.mem.values()].sort((a, b) => b.id - a.id);
  }

  get(id: number) {
    return this.mem.get(id);
  }

  /** يعيد false إذا لم تُحفظ الصورة على الجهاز (امتلاء التخزين مثلًا). */
  async put(s: Shot): Promise<boolean> {
    this.mem.set(s.id, s);
    if (!this.db) return false;
    try {
      await wrap(this.db.transaction('shots', 'readwrite').objectStore('shots').put(s));
      return true;
    } catch {
      return false;
    }
  }

  async remove(id: number) {
    this.mem.delete(id);
    if (this.db) await wrap(this.db.transaction('shots', 'readwrite').objectStore('shots').delete(id)).catch(() => {});
  }
}
