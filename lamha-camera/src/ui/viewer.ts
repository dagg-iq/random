import { KIND_NAME } from '../engine';
import { redevelop } from '../develop';
import type { Look } from '../imaging/enhance';
import type { Shot, Store } from '../store';
import { $, freeBlobs, setBlob, toast } from './dom';
import { canShare, save, share } from './save';

const LOOK_NAMES: [Look, string][] = [['natural', 'طبيعي'], ['vivid', 'حيوي'], ['cinema', 'سينمائي'], ['mono', 'رمادي']];

export const describe = (s: Shot, height: number) =>
  s.kind === 'jump' && s.rise ? `قفزة نحو ${Math.round(s.rise * height)} سم` : KIND_NAME[s.kind];

export class Viewer {
  private dlg = $<HTMLDialogElement>('#viewer');
  private img = $<HTMLImageElement>('#v-img');
  private strip = $('#v-strip');
  private shot: Shot | null = null;
  private job = 0;

  constructor(private store: Store, private height: () => number, private changed: () => void) {
    $('#v-close').onclick = () => this.dlg.close();
    this.dlg.addEventListener('close', () => {
      this.shot = null;
      this.job++;
      freeBlobs(this.strip);
      this.strip.replaceChildren();
    });
    $('#v-looks').innerHTML = LOOK_NAMES.map(([k, n]) => `<button role="radio" data-look="${k}">${n}</button>`).join('');
    $('#v-looks').onclick = (e) => {
      const k = (e.target as HTMLElement).closest<HTMLElement>('[data-look]')?.dataset.look as Look | undefined;
      if (k && this.shot) void this.edit(this.shot.pick, k);
    };
    const cmp = $('#v-compare');
    const original = (on: boolean) => {
      if (this.shot) setBlob(this.img, on ? this.shot.burst[this.shot.pick] : this.shot.photo);
    };
    cmp.onpointerdown = (e) => {
      cmp.setPointerCapture(e.pointerId);
      original(true);
    };
    cmp.onpointerup = cmp.onpointercancel = () => original(false);
    cmp.onkeydown = (e) => e.key === ' ' && !e.repeat && original(true);
    cmp.onkeyup = (e) => e.key === ' ' && original(false);
    cmp.oncontextmenu = (e) => e.preventDefault();

    $('#v-save').onclick = async () => {
      if (!this.shot) return;
      try {
        await save(this.shot);
        toast('حُفظت الصورة');
      } catch (e) {
        toast(e instanceof Error && /[\u0600-\u06ff]/.test(e.message) ? e.message : 'لم تُحفظ الصورة');
      }
    };
    $('#v-share').onclick = () => this.shot && share(this.shot).catch((e: Error) => e.name !== 'AbortError' && toast('تعذرت المشاركة'));

    const del = $('#v-delete');
    let sure = 0;
    del.onclick = async () => {
      if (!this.shot) return;
      // ضغطتان خلال 3 ثوانٍ بدل نافذة تأكيد.
      if (Date.now() - sure > 3000) {
        sure = Date.now();
        toast('اضغط مرة أخرى للحذف نهائيًا');
        return;
      }
      sure = 0;
      const { id } = this.shot;
      this.dlg.close();
      await this.store.remove(id);
      this.changed();
    };
  }

  open(s: Shot) {
    this.shot = s;
    $('#v-busy').hidden = true;
    setBlob(this.img, s.photo);
    $('#v-title').textContent = describe(s, this.height());
    $('#v-share').hidden = !canShare(s);
    freeBlobs(this.strip);
    this.strip.replaceChildren(
      ...s.burst.map((b, i) => {
        const el = document.createElement('button');
        el.role = 'option';
        el.ariaLabel = i === s.best ? `اللحظة ${i + 1}، الأفضل` : `اللحظة ${i + 1}`;
        if (i === s.best) el.className = 'best';
        const im = document.createElement('img');
        im.alt = '';
        im.onload = () => i === s.pick && el.scrollIntoView({ inline: 'center', block: 'nearest' });
        setBlob(im, b);
        el.append(im);
        el.onclick = () => this.shot && void this.edit(i, this.shot.look);
        return el;
      }),
    );
    this.sync();
    if (!this.dlg.open) this.dlg.showModal();
  }

  /** اكتمل تحسين صورة معروضة الآن. */
  updated(s: Shot) {
    if (this.shot?.id === s.id && $('#v-busy').hidden) setBlob(this.img, s.photo);
  }

  private sync() {
    const s = this.shot;
    if (!s) return;
    [...this.strip.children].forEach((c, i) => c.setAttribute('aria-selected', String(i === s.pick)));
    document.querySelectorAll<HTMLElement>('#v-looks [data-look]').forEach((b) => b.setAttribute('aria-checked', String(b.dataset.look === s.look)));
  }

  private async edit(pick: number, look: Look) {
    const s = this.shot;
    if (!s || (pick === s.pick && look === s.look)) return;
    const job = ++this.job;
    const before = { pick: s.pick, look: s.look };
    Object.assign(s, { pick, look });
    this.sync();
    $('#v-busy').hidden = false;
    try {
      const photo = await redevelop(s, pick, look);
      if (job !== this.job) return;
      s.photo = photo;
      setBlob(this.img, photo);
      await this.store.put(s);
      this.changed();
    } catch {
      if (job !== this.job) return;
      Object.assign(s, before);
      this.sync();
      toast('تعذرت معالجة هذه اللحظة');
    } finally {
      if (job === this.job) $('#v-busy').hidden = true;
    }
  }
}
