// Offline scorecard: keep the page shell; the last score is read from localStorage
self.addEventListener('install', e => e.waitUntil(caches.open('v1').then(c => c.add('/'))));
self.addEventListener('fetch', e => {
  if (e.request.mode !== 'navigate') return;
  e.respondWith(fetch(e.request).then(r => {
    const copy = r.clone(); caches.open('v1').then(c => c.put('/', copy)); return r;
  }).catch(() => caches.match('/')));
});
