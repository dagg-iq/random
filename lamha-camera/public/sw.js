// يجعل التطبيق يعمل بلا إنترنت بعد أول زيارة.
const CACHE = 'lamha-v1';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) =>
  e.waitUntil(
    caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()),
  ),
);
self.addEventListener('fetch', (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin) return;
  const keep = async (res) => {
    if (res.ok && res.status === 200) await (await caches.open(CACHE)).put(e.request, res.clone());
    return res;
  };
  // الصفحة من الشبكة أولًا كي يصل التحديث؛ والملفات الثابتة والنماذج من الذاكرة أولًا.
  e.respondWith(
    e.request.mode === 'navigate'
      ? fetch(e.request).then(keep).catch(() => caches.match(e.request, { ignoreSearch: true }))
      : caches.match(e.request).then((hit) => hit || fetch(e.request).then(keep)),
  );
});
