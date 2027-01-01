import '@fontsource-variable/alexandria';
import './style.css';
import type { Advice } from './core/coach';
import { redevelop } from './develop';
import { Engine, type Mode } from './engine';
import { analyzeVideo } from './import';
import { Store, type Shot } from './store';
import { $, freeBlobs, ICON, setBlob, toast } from './ui/dom';
import { drawOverlay } from './ui/overlay';
import { poster } from './ui/poster';
import { loadSettings, renderSettings, saveSettings } from './ui/settings';
import { Sound } from './ui/sound';
import { Trace } from './ui/trace';
import { describe, Viewer } from './ui/viewer';
import { Vision } from './vision/client';

const cfg = loadSettings();
const store = new Store();
const sound = new Sound();
const video = $<HTMLVideoElement>('#video');
const overlay = $<HTMLCanvasElement>('#overlay');
const trace = new Trace($<HTMLCanvasElement>('#trace'));
const viewer = new Viewer(store, () => cfg.height, refresh);

$('#poster').innerHTML = poster();
for (const [id, icon] of Object.entries({
  'to-settings': ICON.tune, flip: ICON.flip, 'v-close': ICON.back, 'v-delete': ICON.trash, 'g-close': ICON.back, 's-close': ICON.back,
}))
  $(`#${id}`).innerHTML = icon;
$('label[for=file-gallery]').insertAdjacentHTML('beforeend', ICON.film);

// ---------- الذكاء الاصطناعي: يبدأ تحميله فورًا ليكون جاهزًا عند فتح الكاميرا ----------
// ‎?cpu يجبر المعالج، للاختبار على أجهزة بلا GPU.
let vision = boot();
function boot() {
  const v = new Vision(cfg.group ? 4 : 1, new URLSearchParams(location.search).has('cpu') ? 'CPU' : 'auto');
  const [text, bar] = [$('#loading span'), $('#loading b')];
  $('#loading').hidden = false;
  text.textContent = 'نحمّل الذكاء الاصطناعي';
  bar.style.width = '0';
  v.onprogress = (done, total) => {
    if (!total) return;
    bar.style.width = `${Math.min(100, (done / total) * 100)}%`;
    if (done >= total) text.textContent = 'نجهّز المحرك';
  };
  v.ready
    .then(() => {
      $('#loading').hidden = true;
      if ($('#advice').textContent?.startsWith('نجهّز')) setAdvice('nobody', true);
    })
    .catch((e: Error) => {
      console.error(e);
      text.textContent = 'تعذر تشغيل الالتقاط التلقائي. زر التصوير يعمل.';
      $('#advice').textContent = 'التصوير اليدوي فقط';
    });
  return v;
}

// ---------- المحرك ----------
const engine = new Engine(video, vision, {
  moment(ev) {
    sound.shutter();
    navigator.vibrate?.(35);
    const b = $('#blink');
    b.classList.remove('on');
    void b.offsetWidth;
    b.classList.add('on');
    trace.mark(ev.t);
  },
  async developed({ shot, final }) {
    // حُذفت قبل أن يكتمل تحسينها.
    if (final && !store.get(shot.id)) return;
    await addShot(shot);
    viewer.updated(shot);
    if (cfg.review && !final) showReview(shot);
    else if (reviewed?.id === shot.id && !$('#review').hidden) setBlob($<HTMLImageElement>('#review img'), shot.photo);
  },
  failed: (m) => toast(m),
  sample(r, d) {
    trace.push(r.sample.t, d.rise, d.airborne);
    if (cfg.overlay) drawOverlay(overlay, r.sample, d.airborne);
  },
  advice: (a) => setAdvice(a),
  reviewing: () => !!document.querySelector('#viewer[open],#gallery[open]'),
});
engine.mode = cfg.mode;
engine.look = cfg.look;
applyTuning();

function applyTuning() {
  engine.jump.sensitivity = engine.action.sensitivity = cfg.sensitivity;
  sound.voice = cfg.voice;
  sound.beeps = cfg.beeps;
}

const ADVICE: Record<Advice, string> = {
  nobody: 'قف أمام الكاميرا',
  dark: 'المكان مظلم، زد الإضاءة',
  feet: 'ارجع للخلف حتى تظهر قدماك',
  headroom: 'اترك مساحة فوق رأسك',
  closer: 'اقترب قليلًا',
  side: 'تحرك نحو الوسط',
  ready: '',
};
const READY: Record<Mode, string> = { auto: 'جاهز، اقفز متى شئت', jump: 'جاهز، اقفز متى شئت', action: 'جاهز، ابدأ الحركة', smile: 'جاهز، ابتسم' };
let advice: Advice = 'nobody';

function setAdvice(a: Advice, silent = false) {
  advice = a;
  const el = $('#advice');
  const text = a === 'ready' ? (engine.armed ? READY[engine.mode] : 'الالتقاط التلقائي متوقف') : ADVICE[a];
  el.textContent = text;
  el.classList.toggle('ready', a === 'ready' && engine.armed);
  if (silent || !engine.running || !engine.armed) return;
  if (a === 'ready') sound.ready();
  if (a !== 'nobody') sound.say(text);
}

// ---------- اللقطات ----------
let warned = false;
async function addShot(s: Shot) {
  const kept = await store.put(s);
  if (!kept && !warned) {
    warned = true;
    toast('لا يمكن الحفظ الدائم هنا. نزّل صورك قبل إغلاق الصفحة', 5000);
  }
  refresh();
}

function refresh() {
  const all = store.all();
  const thumb = $<HTMLImageElement>('#to-gallery img');
  thumb.hidden = !all.length;
  if (all[0]) setBlob(thumb, all[0].photo);
  $('#count').textContent = all.length ? String(all.length) : '';
  $('#start-gallery').hidden = !all.length;
  if ($<HTMLDialogElement>('#gallery').open) drawGallery();
}

function drawGallery() {
  const grid = $('#g-grid');
  freeBlobs(grid);
  const all = store.all();
  $('#g-empty').hidden = all.length > 0;
  grid.replaceChildren(
    ...all.map((s) => {
      const b = document.createElement('button');
      const im = document.createElement('img');
      im.alt = '';
      im.loading = 'lazy';
      setBlob(im, s.photo);
      const t = document.createElement('span');
      t.textContent = describe(s, cfg.height);
      b.append(im, t);
      b.onclick = () => viewer.open(s);
      return b;
    }),
  );
}

function openGallery() {
  $<HTMLDialogElement>('#gallery').showModal();
  drawGallery();
}
$('#to-gallery').onclick = openGallery;
$('#start-gallery').onclick = openGallery;
$('#g-close').onclick = () => $<HTMLDialogElement>('#gallery').close();
$('#gallery').addEventListener('close', () => freeBlobs($('#g-grid')));

let reviewTimer = 0;
let reviewed: Shot | null = null;
function showReview(s: Shot) {
  reviewed = s;
  const r = $('#review');
  setBlob($<HTMLImageElement>('#review img'), s.photo);
  $('#review span').textContent = describe(s, cfg.height);
  r.hidden = false;
  clearTimeout(reviewTimer);
  reviewTimer = window.setTimeout(() => (r.hidden = true), 2200);
}
$('#review').onclick = () => {
  $('#review').hidden = true;
  if (reviewed) viewer.open(reviewed);
};

// ---------- الكاميرا ----------
let wake: WakeLockSentinel | null = null;
async function stayAwake() {
  try {
    wake = (await navigator.wakeLock?.request('screen')) ?? null;
  } catch {
    wake = null;
  }
}

function cameraError(e: unknown): string {
  const n = e instanceof DOMException ? e.name : '';
  if (n === 'NotAllowedError')
    return 'لم يُسمح بالكاميرا هنا. اسمح بها من إعدادات المتصفح، أو افتح الرابط في Chrome أو Safari بدل التطبيق. استخراج الصور من فيديو يعمل في كل الأحوال.';
  if (n === 'NotFoundError') return 'لا توجد كاميرا على هذا الجهاز. جرّب استخراج الصور من فيديو.';
  if (n === 'NotReadableError') return 'الكاميرا مشغولة في تطبيق آخر. أغلقه ثم حاول مجددًا.';
  if (n === 'SecurityError') return 'تحتاج الكاميرا إلى رابط يبدأ بـ https.';
  return 'تعذر تشغيل الكاميرا. حاول مجددًا.';
}

let opening = false;
let torchOn = false;
async function openCamera(facing = engine.camera.facing) {
  if (opening) return;
  opening = true;
  engine.halt();
  trace.clear();
  drawOverlay(overlay, null, false);
  torchOn = false;
  try {
    await engine.camera.open(video, facing, cfg.quality);
    document.body.dataset.screen = 'live';
    $('#start-error').hidden = true;
    $('#frame').classList.toggle('mirror', engine.camera.facing === 'user');
    fitFrame();
    drawZooms();
    engine.start();
    if (cfg.freeze) await engine.camera.freeze(true);
    void stayAwake();
  } catch (e) {
    console.warn(e);
    engine.camera.close();
    document.body.dataset.screen = 'start';
    const box = $('#start-error');
    box.textContent = cameraError(e);
    box.hidden = false;
    box.scrollIntoView({ block: 'nearest' });
  } finally {
    opening = false;
  }
}

function fitFrame() {
  if (video.videoWidth) $('#frame').style.setProperty('--ar', String(video.videoWidth / video.videoHeight));
}
video.addEventListener('resize', fitFrame);

function drawZooms() {
  const z = engine.camera.caps.zoom;
  const box = $('#zooms');
  const steps = z ? [0.5, 0.6, 1, 2, 3].filter((v) => v >= z.min - 0.01 && v <= z.max) : [];
  box.hidden = steps.length < 2;
  box.replaceChildren(
    ...steps.map((v) => {
      const b = document.createElement('button');
      b.textContent = `${v}×`;
      b.setAttribute('aria-pressed', String(v === 1));
      b.onclick = () => {
        void engine.camera.zoom(v);
        [...box.children].forEach((c) => c.setAttribute('aria-pressed', String(c === b)));
      };
      return b;
    }),
  );
}

$('#open-camera').onclick = () => {
  sound.unlock();
  void openCamera();
};
$('#flip').onclick = () => void openCamera(engine.camera.facing === 'user' ? 'environment' : 'user');
$('#shutter').onclick = () => engine.manual();

const MODES: [Mode, string][] = [['auto', 'ذكي'], ['jump', 'قفز'], ['action', 'حركة'], ['smile', 'ابتسامة']];
$('#modes').innerHTML = MODES.map(([k, n]) => `<button role="radio" data-mode="${k}">${n}</button>`).join('');
function setMode(m: Mode) {
  engine.mode = cfg.mode = m;
  saveSettings(cfg);
  document.querySelectorAll<HTMLElement>('#modes button').forEach((b) => b.setAttribute('aria-checked', String(b.dataset.mode === m)));
  if (vision.delegate) setAdvice(advice, true);
}
$('#modes').onclick = (e) => {
  const m = (e.target as HTMLElement).closest<HTMLElement>('[data-mode]')?.dataset.mode as Mode | undefined;
  if (m) setMode(m);
};
setMode(cfg.mode);

$('#arm').onclick = () => {
  engine.armed = !engine.armed;
  $('#arm').setAttribute('aria-pressed', String(engine.armed));
  if (vision.delegate) setAdvice(advice, true);
};

// ---------- الإعدادات ----------
const settingsDlg = $<HTMLDialogElement>('#settings');
$('#to-settings').onclick = () => {
  const cam = engine.camera;
  renderSettings(
    $<HTMLFormElement>('#s-form'),
    cfg,
    { canFreeze: cam.stream ? cam.canFreeze : null, torch: !!cam.caps.torch, torchOn },
    (key, value) => {
      if (key === 'torch') {
        torchOn = Boolean(value);
        void cam.torch(torchOn);
        return;
      }
      Object.assign(cfg, { [key]: value });
      saveSettings(cfg);
      applyTuning();
      if (key === 'group') vision.setPeople(cfg.group ? 4 : 1);
      if (key === 'freeze') void cam.freeze(cfg.freeze);
      if (key === 'quality' && cam.stream) void openCamera(cam.facing);
      if (key === 'overlay' && !cfg.overlay) drawOverlay(overlay, null, false);
    },
  );
  $('#s-report').textContent = report();
  settingsDlg.showModal();
};
function report() {
  const { stats, ring, camera } = engine;
  const set = camera.track?.getSettings();
  return [
    `الكاميرا: ${set ? `${set.width}×${set.height}` : 'مغلقة'}، ${ring.fps.toFixed(0)} إطار/ث`,
    `التحليل: ${stats.rate.toFixed(0)} مرة/ث، ${stats.ms.toFixed(0)}ms، ${vision.delegate ?? 'لم يجهز'}`,
    `الذاكرة: ${ring.size.held}/${ring.size.capacity} إطارًا، غالق سريع: ${camera.frozen ? 'نعم' : 'لا'}`,
    `قفزات مكتشفة: ${stats.seen}، لقطات: ${stats.shots}، الوضع: ${engine.mode}، الحساسية: ${cfg.sensitivity}`,
    ...stats.log,
    navigator.userAgent,
  ].join('\n');
}
$('#s-copy').onclick = async () => {
  try {
    await navigator.clipboard.writeText(report());
    toast('نُسخ التقرير');
  } catch {
    getSelection()?.selectAllChildren($('#s-report'));
    toast('حُدد النص، انسخه يدويًا');
  }
};
$('#s-close').onclick = () => settingsDlg.close();

// ---------- استخراج من فيديو ----------
async function importVideo(input: HTMLInputElement) {
  const file = input.files?.[0];
  input.value = '';
  if (!file) return;
  const dlg = $<HTMLDialogElement>('#importing');
  const [title, bar, text] = [$('#i-title'), $('#importing b'), $('#i-text')];
  const ctl = new AbortController();
  $('#i-cancel').onclick = () => ctl.abort();
  dlg.oncancel = () => ctl.abort();
  title.textContent = 'نجهّز الذكاء الاصطناعي';
  text.textContent = '';
  bar.style.width = '0';
  // الكاميرا والفيديو يتشاركان النموذج نفسه، فنوقف الأولى مؤقتًا.
  const wasLive = engine.running;
  engine.halt();
  dlg.showModal();
  const shots: Shot[] = [];
  try {
    await vision.ready;
    const n = await analyzeVideo(
      file,
      vision,
      { look: cfg.look, sensitivity: cfg.sensitivity, signal: ctl.signal },
      (stage, done, total) => {
        const k = total ? done / total : 1;
        bar.style.width = `${stage === 'scan' ? k * 80 : 80 + k * 20}%`;
        title.textContent = stage === 'scan' ? 'نبحث عن القفزات' : 'نستخرج أوضح صورة';
        text.textContent = stage === 'scan' ? `الثانية ${done.toFixed(1)} من ${total.toFixed(1)}` : `${done} من ${total}`;
      },
      (d) => {
        shots.push(d.shot);
        void addShot(d.shot);
      },
    );
    dlg.close();
    if (!n) toast('لم نجد قفزة أو حركة واضحة في الفيديو. جرّب رفع الحساسية', 4500);
    else if (shots.length === 1) viewer.open(shots[0]);
    else if (!$<HTMLDialogElement>('#gallery').open) openGallery();
  } catch (e) {
    dlg.close();
    if (!(e instanceof DOMException && e.name === 'AbortError')) toast(e instanceof Error ? e.message : 'تعذر تحليل الفيديو', 4500);
  } finally {
    if (wasLive && engine.camera.stream) engine.start();
  }
}
for (const id of ['file-start', 'file-gallery']) {
  const el = $<HTMLInputElement>(`#${id}`);
  el.onchange = () => void importVideo(el);
}

// ---------- دورة حياة الصفحة ----------
document.addEventListener('visibilitychange', () => {
  if (document.body.dataset.screen !== 'live') return;
  if (document.hidden) {
    // إيقاف الكاميرا في الخلفية يحفظ البطارية والخصوصية.
    engine.halt();
    engine.camera.close();
    void wake?.release();
  } else void openCamera();
});

void store.open().then(async () => {
  refresh();
  // لقطات أُغلقت الصفحة قبل تحسينها.
  for (const s of store.all().filter((x) => x.raw)) {
    try {
      const { pick, look } = s;
      const photo = await redevelop(s, pick, look);
      if (!store.get(s.id)) continue;
      if (s.pick === pick && s.look === look) s.photo = photo;
      s.raw = false;
      await store.put(s);
      viewer.updated(s);
      refresh();
    } catch {
      break;
    }
  }
});

if (import.meta.env.PROD && 'serviceWorker' in navigator && window.top === window) void navigator.serviceWorker.register('./sw.js').catch(() => {});
