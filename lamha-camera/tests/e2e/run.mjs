// اختبار التطبيق المبني في متصفح حقيقي. الاستخدام: node run.mjs live|rapid|import|face
// يحتاج: npm run build ثم make-video.mjs
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import http from 'node:http';
import { createRequire } from 'node:module';
import { extname } from 'node:path';
import { fileURLToPath } from 'node:url';

const { chromium } = createRequire('/')('playwright');
const here = fileURLToPath(new URL('.', import.meta.url));
const dist = `${here}../../dist/`;
const out = `${here}out/`;
const truth = JSON.parse(readFileSync(`${out}truth.json`, 'utf8'));
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.wasm': 'application/wasm', '.svg': 'image/svg+xml', '.webmanifest': 'application/manifest+json' };
const srv = http.createServer((q, r) => {
  const p = decodeURIComponent(q.url.split('?')[0]);
  const f = dist + (p === '/' ? 'index.html' : p.slice(1));
  if (!existsSync(f)) return r.writeHead(404).end();
  const d = readFileSync(f);
  r.writeHead(200, { 'content-type': MIME[extname(f)] ?? 'application/octet-stream', 'content-length': d.length });
  r.end(d);
}).listen(0);
const url = `http://localhost:${srv.address().port}/${process.env.GPU ? "" : "?cpu"}`;

/** يقرأ كل اللقطات، ويفك رقم الإطار المكتوب في زاوية كل صورة أصلية. */
const readShots = (p) =>
  p.evaluate(async () => {
    const db = await new Promise((r) => (indexedDB.open('lamha', 1).onsuccess = (e) => r(e.target.result)));
    const all = await new Promise((r) => (db.transaction('shots').objectStore('shots').getAll().onsuccess = (e) => r(e.target.result)));
    const num = async (blob) => {
      const b = await createImageBitmap(blob);
      const c = new OffscreenCanvas(b.width, b.height).getContext('2d');
      c.drawImage(b, 0, 0);
      let n = 0;
      for (let k = 0; k < 10; k++) if (c.getImageData(k * 32 + 16, 1064, 1, 1).data[0] > 128) n |= 1 << k;
      return n;
    };
    const url = (b) => new Promise((r) => { const f = new FileReader(); f.onload = () => r(f.result); f.readAsDataURL(b); });
    return Promise.all(all.map(async (s) => ({
      kind: s.kind, rise: s.rise, w: s.w, h: s.h, pick: s.pick, frames: await Promise.all(s.burst.map(num)),
      photo: await url(s.photo), raw: await url(s.burst[s.pick]), kb: Math.round(s.photo.size / 1024),
    })));
  });

function report(shots, loops) {
  let bad = 0;
  for (const s of shots) {
    const n = s.frames[s.pick];
    const err = truth.apex.map((a) => Math.round((n / truth.fps - a) * 1000)).sort((a, b) => Math.abs(a) - Math.abs(b))[0];
    const ok = s.kind === 'jump' && Math.abs(err) <= 70;
    if (!ok) bad++;
    console.log(`${ok ? '✓' : '✗'} ${s.kind} إطار ${n} (من ${s.frames[0]}..${s.frames.at(-1)}) خطأ التوقيت ${err}ms ارتفاع ${(s.rise * 170).toFixed(0)}سم ${s.w}x${s.h} ${s.kb}KB`);
  }
  console.log(`لقطات: ${shots.length}، المتوقع: ${loops}`);
  return bad === 0;
}

const which = process.argv[2] ?? 'import';
const live = which !== 'import';
const b = await chromium.launch({
  args: live ? ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', `--use-file-for-fake-video-capture=${out}${which === 'live' ? 'cam' : which}.mjpeg`] : [],
});
const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, permissions: live ? ['camera'] : [] });
const p = await ctx.newPage();
const errors = [];
p.on('pageerror', (e) => errors.push(e.message));
p.on('console', (m) => m.type() === 'error' && !/^[IWE]\d{4}|INFO:|XNNPACK|gl_context/.test(m.text()) && errors.push(m.text()));
const began = Date.now();
p.on('console', (m) => m.text().includes('[لمحة]') && console.log(`  ${((Date.now() - began) / 1000).toFixed(1)}s ${m.text()}`));
let good = false;
try {
  await p.goto(url);
  await p.waitForFunction(() => document.querySelector('#loading').hidden, null, { timeout: 20000 })
    .catch(async () => { throw new Error(`لم يكتمل التحميل: ${await p.textContent('#loading')} | ${errors.join(' | ')}`); });
  await p.screenshot({ path: `${out}${which}-start.png` });
  if (which === 'face') {
    await p.click('#open-camera');
    await p.click('[data-mode=smile]');
    await p.waitForFunction(() => document.querySelector('#count').textContent, null, { timeout: 15000 });
    await p.screenshot({ path: `${out}face.png` });
    await p.waitForTimeout(3500);
    const shots = await readShots(p);
    // ابتسامة واحدة مستمرة = لقطة واحدة لا سيل من اللقطات.
    good = shots.length === 1 && shots[0].kind === 'smile';
    console.log(good ? '✓ ابتسامة واحدة التُقطت وحدها' : `✗ ${JSON.stringify(shots.map((s) => s.kind))}`);
  } else if (which === 'rapid') {
    // قفزتان كل 63 إطارًا بلا توقف: لا يجوز إسقاط أي منها لأن السابقة ما زالت تُعالج.
    const SEC = 16;
    await p.click('#open-camera');
    await p.waitForTimeout(SEC * 1000);
    await p.click('#arm');
    await p.waitForTimeout(2500);
    const expected = (SEC * 30 * 2) / 63;
    const shots = await readShots(p);
    good = report(shots, expected.toFixed(1)) && shots.length >= expected - 2 && shots.length <= expected + 1;
  } else if (live) {
    await p.click('#open-camera');
    await p.waitForFunction(() => document.body.dataset.screen === 'live');
    await p.waitForTimeout(1600);
    await p.screenshot({ path: `${out}live-1.png` });
    // عدد الإطارات وفجواتها أثناء المعالجة: هل يتعطل التصوير المستمر؟
    await p.evaluate(() => {
      const v = document.querySelector('#video');
      const g = (window.__gaps = []);
      let last = 0;
      const f = (n) => { if (last) g.push([Math.round(n), Math.round(n - last)]); last = n; v.requestVideoFrameCallback(f); };
      v.requestVideoFrameCallback(f);
    });
    await p.waitForTimeout(17000);
    const g = await p.evaluate(() => window.__gaps.map((x) => x[1]).sort((a, b) => a - b));
    console.log(`فجوات الإطارات: وسيط ${g[g.length >> 1]}ms، 95% ${g[(g.length * 0.95) | 0]}ms، أقصى ${g.at(-1)}ms`);
    await p.screenshot({ path: `${out}live-2.png` });
    const shots = await readShots(p);
    good = report(shots, '4 إلى 5') && shots.length >= 4 && shots.length <= 6;
  } else {
    const t0 = Date.now();
    await p.setInputFiles('#file-start', `${out}jump.webm`);
    await p.waitForFunction(() => document.querySelector('#gallery').open || document.querySelector('#viewer').open, null, { timeout: 90000 });
    console.log(`زمن التحليل ${((Date.now() - t0) / 1000).toFixed(1)}ث`);
    await p.waitForTimeout(500);
    await p.screenshot({ path: `${out}gallery.png` });
    const shots = await readShots(p);
    good = report(shots, 2) && shots.length === 2;
    shots.forEach((s, i) => {
      writeFileSync(`${out}photo${i}.jpg`, Buffer.from(s.photo.split(',')[1], 'base64'));
      writeFileSync(`${out}raw${i}.jpg`, Buffer.from(s.raw.split(',')[1], 'base64'));
    });
    await p.click('#g-grid button');
    await p.waitForTimeout(600);
    await p.screenshot({ path: `${out}viewer.png` });
    await p.click('#v-strip button:first-child');
    await p.click('[data-look=cinema]');
    await p.waitForFunction(() => document.querySelector('#v-busy').hidden, null, { timeout: 30000 });
    await p.screenshot({ path: `${out}viewer-cinema.png` });
    const after = await readShots(p);
    const edited = after.some((s) => s.pick === 0);
    console.log(edited ? '✓ تغيير اللحظة والطابع حُفظ' : '✗ لم يُحفظ التغيير');
    good &&= edited;
  }
} finally {
  if (errors.length) console.log('أخطاء الصفحة:', [...new Set(errors)].slice(0, 8));
  await b.close();
  srv.close();
}
process.exit(good && !errors.length ? 0 : 1);
