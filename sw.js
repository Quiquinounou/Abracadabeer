// Abracadabeer : garde le jeu en mémoire sur le téléphone (lancement rapide, hors ligne après la première visite)
const C = 'abracadabeer-v25';
const CORE = ['./', './index.html', './manifest.webmanifest', './icon-192.png', './icon-512.png', './a/ual.json'];
self.addEventListener('install', e => { e.waitUntil(caches.open(C).then(c => c.addAll(CORE)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== C).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => { const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.pathname.includes('/m/') || e.request.headers.has('range')) return;
  const page = e.request.mode === 'navigate' || u.pathname.endsWith('/index.html');
  if (page) { e.respondWith(fetch(e.request).then(r => { const cp = r.clone(); caches.open(C).then(c => c.put(e.request, cp)); return r; }).catch(() => caches.match(e.request).then(r => r || caches.match('./index.html')))); return; }
  e.respondWith(caches.match(e.request).then(hit => hit || fetch(e.request).then(r => { if (r.ok || r.type === 'opaque') { const cp = r.clone(); caches.open(C).then(c => c.put(e.request, cp)); } return r; }))); });
