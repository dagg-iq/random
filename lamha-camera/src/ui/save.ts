import type { Shot } from '../store';

interface ClaudeHost {
  use(name: 'downloads'): Promise<{ save(f: { filename: string; data: Blob }): Promise<unknown> } | null>;
}
const host = (window as unknown as { claude?: ClaudeHost }).claude;
const downloads = host?.use('downloads').catch(() => null);

export const fileName = (s: Shot) => {
  const d = new Date(s.time);
  const p = (n: number) => String(n).padStart(2, '0');
  return `lamha-${d.getFullYear()}${p(d.getMonth() + 1)}${p(d.getDate())}-${p(d.getHours())}${p(d.getMinutes())}${p(d.getSeconds())}.jpg`;
};

const asFile = (s: Shot) => new File([s.photo], fileName(s), { type: 'image/jpeg' });

/** داخل إطار claude.ai لا تعمل المشاركة ولا التنزيل المباشر، بل قناة المضيف فقط. */
export const canShare = (s: Shot) => !host && !!navigator.canShare?.({ files: [asFile(s)] });

export async function share(s: Shot) {
  await navigator.share({ files: [asFile(s)] });
}

export async function save(s: Shot) {
  if (host) {
    const d = await downloads;
    if (!d) throw new Error('الحفظ غير متاح هنا. اضغط مطولًا على الصورة لحفظها');
    await d.save({ filename: fileName(s), data: s.photo });
    return;
  }
  const a = document.createElement('a');
  a.href = URL.createObjectURL(s.photo);
  a.download = fileName(s);
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 10000);
}
