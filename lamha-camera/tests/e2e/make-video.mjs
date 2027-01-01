// يصنع فيديو اختبار: قصاصة شخص حقيقي تقفز وفق الجاذبية، مع ضبابية تعريض وتشويش واهتزاز يد.
// كل إطار يحمل رقمه كشيفرة ثنائية في الزاوية، فنعرف أي إطار اختاره التطبيق.
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import http from 'node:http';
import { createRequire } from 'node:module';
import { extname } from 'node:path';
import { fileURLToPath } from 'node:url';

const { chromium } = createRequire('/')('playwright');
const here = fileURLToPath(new URL('.', import.meta.url));
const root = `${here}../../`;
const out = `${here}out/`;
mkdirSync(`${out}frames`, { recursive: true });
// صورة الشخص ونموذج القص من مستودع MediaPipe العام؛ لا يُودعان في المشروع.
const CDN = 'https://storage.googleapis.com/';
const need = async (name, url) => {
  if (!existsSync(out + name)) writeFileSync(out + name, Buffer.from(await (await fetch(CDN + url)).arrayBuffer()));
};
await need('person.jpg', 'mediapipe-assets/pose.jpg');
await need('seg.tflite', 'mediapipe-models/image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite');
const seg = `${out}seg.tflite`;
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.wasm': 'application/wasm', '.jpg': 'image/jpeg' };
const srv = http.createServer((q, r) => {
  const p = q.url.split('?')[0];
  const f = p === '/seg' ? seg : p === '/' ? null : root + p.slice(1);
  if (f && !existsSync(f)) return r.writeHead(404).end();
  r.writeHead(200, { 'content-type': f ? (MIME[extname(f)] ?? 'application/octet-stream') : 'text/html' });
  r.end(f ? readFileSync(f) : '<canvas id=c></canvas>');
}).listen(0);
const b = await chromium.launch();
const p = await b.newPage();
p.on('pageerror', (e) => console.error(e));
await p.goto(`http://localhost:${srv.address().port}/`);

const truth = await p.evaluate(async () => {
  const { ImageSegmenter, FilesetResolver } = await import('/node_modules/@mediapipe/tasks-vision/vision_bundle.mjs');
  const files = await FilesetResolver.forVisionTasks('/node_modules/@mediapipe/tasks-vision/wasm');
  const s = await ImageSegmenter.createFromOptions(files, {
    baseOptions: { modelAssetPath: '/seg', delegate: 'CPU' }, runningMode: 'IMAGE', outputConfidenceMasks: true,
  });
  const img = new Image();
  img.src = '/tests/e2e/out/person.jpg';
  await img.decode();
  const W = img.width, H = img.height;
  const mk = (w, h) => Object.assign(document.createElement('canvas'), { width: w, height: h });
  const src = mk(W, H).getContext('2d', { willReadFrequently: true });
  src.drawImage(img, 0, 0);
  const d = src.getImageData(0, 0, W, H);
  const masks = s.segment(src.canvas).confidenceMasks;
  const mask = masks[masks.length - 1];
  const m = mask.getAsFloat32Array();
  const at = (x, y) => m[Math.min(mask.height - 1, (y * mask.height / H) | 0) * mask.width + Math.min(mask.width - 1, (x * mask.width / W) | 0)];
  const man = mk(W, H).getContext('2d');
  const cut = new ImageData(new Uint8ClampedArray(d.data), W, H);
  const bg = new ImageData(new Uint8ClampedArray(d.data), W, H);
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) cut.data[(y * W + x) * 4 + 3] = Math.max(0, Math.min(1, (at(x, y) - 0.35) / 0.4)) * 255 * (y < 640 ? 1 : 0);
    // الخلفية أفقية الطابع (سماء وبحر ورمل)، فنملأ مكان الشخص من جانبيه.
    let a = 1e9, z = -1;
    for (let x = 0; x < W; x++) if (at(x, y) > 0.06) { a = Math.min(a, x); z = Math.max(z, x); }
    a = Math.max(3, a - 10); z = Math.min(W - 4, z + 10);
    for (let x = a; x < z; x++) for (let c = 0; c < 3; c++) {
      const k = (x - a) / (z - a);
      const l = d.data[(y * W + Math.max(0, a - ((x - a) % Math.max(1, a)))) * 4 + c];
      const r = d.data[(y * W + Math.min(W - 1, z + ((z - x) % Math.max(1, W - z)))) * 4 + c];
      bg.data[(y * W + x) * 4 + c] = l * (1 - k) + r * k;
    }
  }
  man.putImageData(cut, 0, 0);
  const back = mk(W, H).getContext('2d');
  back.putImageData(bg, 0, 0);

  const PXM = 335, FPS = 30, G = 9.81, FLOOR = 636;
  const jumps = [{ at: 2.0, h: 0.32 }, { at: 5.0, h: 0.2 }];
  const dur = 7.5;
  const motion = (t) => {
    for (const j of jumps) {
      const v = Math.sqrt(2 * G * j.h), f = (2 * v) / G, u = t - j.at;
      if (u > -0.55 && u < -0.15) return { y: 0, s: 1 - 0.13 * Math.sin(((u + 0.55) / 0.4) * Math.PI / 2) };
      if (u >= -0.15 && u < 0) return { y: 0, s: 1 - 0.13 * (1 - ((u + 0.15) / 0.15) ** 2) };
      if (u >= 0 && u < f) return { y: v * u - 0.5 * G * u * u, s: 1 };
      if (u >= f && u < f + 0.4) return { y: 0, s: 1 - 0.1 * Math.sin(((u - f) / 0.4) * Math.PI) };
    }
    return { y: 0, s: 1 };
  };
  const K = 1.92, CROP = 96;
  const o = mk(1920, 1080).getContext('2d', { willReadFrequently: true });
  window.frame = (n) => {
    const t = n / FPS;
    const sub = 10, exp = 1 / 60;
    const shx = 5 * Math.sin(t * 5.1) + 2 * Math.sin(t * 13), shy = 5 * Math.sin(t * 4.3 + 1) + 2 * Math.sin(t * 11);
    o.setTransform(K, 0, 0, K, shx - 10, -CROP * K + shy);
    o.globalAlpha = 1;
    o.drawImage(back.canvas, 0, 0, W + 14, H);
    const acc = mk(1920, 1080).getContext('2d');
    acc.globalCompositeOperation = 'lighter';
    for (let i = 0; i < sub; i++) {
      const q = motion(t + (i / (sub - 1) - 0.5) * exp);
      acc.globalAlpha = 1 / sub;
      acc.setTransform(K, 0, 0, K * q.s, shx - 10, shy - CROP * K + (FLOOR * (1 - q.s) - q.y * PXM) * K);
      acc.drawImage(man.canvas, 0, 0);
    }
    o.setTransform(1, 0, 0, 1, 0, 0);
    o.drawImage(acc.canvas, 0, 0);
    const im = o.getImageData(0, 0, 1920, 1080);
    for (let i = 0; i < im.data.length; i += 4) {
      const e = (Math.random() + Math.random() + Math.random() - 1.5) * 15;
      im.data[i] += e; im.data[i + 1] += e; im.data[i + 2] += e;
    }
    o.putImageData(im, 0, 0);
    for (let k = 0; k < 10; k++) {
      o.fillStyle = (n >> k) & 1 ? '#fff' : '#000';
      o.fillRect(k * 32, 1048, 32, 32);
    }
    return o.canvas.toDataURL('image/jpeg', 0.93);
  };
  return { fps: FPS, frames: Math.round(dur * FPS), apex: jumps.map((j) => j.at + Math.sqrt((2 * j.h) / G)), rise: jumps.map((j) => j.h) };
});
for (let n = 0; n < truth.frames; n++) {
  const u = await p.evaluate((i) => window.frame(i), n);
  writeFileSync(`${out}frames/${String(n).padStart(4, '0')}.jpg`, Buffer.from(u.split(',')[1], 'base64'));
}
await b.close();
srv.close();
writeFileSync(`${out}truth.json`, JSON.stringify(truth));
const ff = (...a) => execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', '30', '-i', `${out}frames/%04d.jpg`, ...a]);
ff('-c:v', 'copy', `${out}cam.mjpeg`);
// قفز متواصل: نقتطع ما حول القفزتين فقط، فتصبح قفزة كل ثانية تقريبًا.
ff('-vf', "select='between(n,46,79)+between(n,137,165)',setpts=N/30/TB", '-c:v', 'mjpeg', '-q:v', '2', `${out}rapid.mjpeg`);
ff('-c:v', 'libvpx-vp9', '-deadline', 'realtime', '-cpu-used', '6', '-b:v', '14M', '-pix_fmt', 'yuv420p', `${out}jump.webm`);
await need('face.jpg', 'mediapipe-assets/portrait.jpg');
execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-loop', '1', '-framerate', '30', '-t', '3', '-i', `${out}face.jpg`,
  '-vf', 'scale=-2:720,pad=1280:720:(ow-iw)/2:0', '-c:v', 'mjpeg', '-q:v', '3', '-pix_fmt', 'yuvj420p', `${out}face.mjpeg`]);
console.log(truth);
