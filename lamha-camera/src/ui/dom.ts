export const $ = <T extends Element = HTMLElement>(sel: string): T => {
  const el = document.querySelector<T>(sel);
  if (!el) throw new Error(`لا يوجد عنصر ${sel}`);
  return el;
};

const I = (d: string) =>
  `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;

export const ICON = {
  back: I('<path d="M9 5l7 7-7 7"/>'),
  trash: I('<path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13M10 11v5M14 11v5"/>'),
  flip: I('<path d="M4 9a8 8 0 0 1 14-3l2 2M20 3v5h-5M20 15a8 8 0 0 1-14 3l-2-2M4 21v-5h5"/>'),
  tune: I('<path d="M4 7h9M19 7h1M4 17h1M11 17h9"/><circle cx="16" cy="7" r="2.6"/><circle cx="8" cy="17" r="2.6"/>'),
  film: I('<rect x="3" y="5" width="18" height="14" rx="3"/><path d="M10 9l5 3-5 3z"/>'),
};

let timer = 0;
export function toast(text: string, ms = 2600) {
  const t = $('#toast');
  // داخل نافذة مفتوحة يُحجب كل ما خارجها، فننقل الإشعار إليها.
  const host = [...document.querySelectorAll('dialog[open]')].pop() ?? document.body;
  if (t.parentElement !== host) host.append(t);
  t.textContent = text;
  requestAnimationFrame(() => t.classList.add('on'));
  clearTimeout(timer);
  timer = window.setTimeout(() => t.classList.remove('on'), ms);
}

/** روابط الصور المؤقتة تُحرَّر عند استبدالها، وإلا بقيت كل صورة في الذاكرة. */
const urls = new WeakMap<HTMLImageElement, string>();
export function setBlob(img: HTMLImageElement, blob: Blob) {
  const old = urls.get(img);
  const url = URL.createObjectURL(blob);
  urls.set(img, url);
  img.src = url;
  if (old) setTimeout(() => URL.revokeObjectURL(old), 1000);
}
export function freeBlobs(root: Element) {
  root.querySelectorAll('img').forEach((i) => {
    const u = urls.get(i);
    if (u) URL.revokeObjectURL(u);
    urls.delete(i);
  });
}
