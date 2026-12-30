// Service worker: guarda la app (no el contenido del curso ni los vídeos) para abrir rápido y sin red.
// Sube VERSION en cada cambio de archivos de la app para que los móviles descarguen la nueva.
const VERSION = 'lobo-v12';
const APP = [
  './',
  'index.html',
  'app.css',
  'manifest.json',
  'js/main.js',
  'js/api.js',
  'js/almacen.js',
  'js/biblioteca.js',
  'js/diagnostico.js',
  'js/entrada.js',
  'js/guia.js',
  'js/mision.js',
  'js/prompt.js',
  'js/premio.js',
  'js/progreso.js',
  'js/reto.js',
  'js/ruta.js',
  'js/sonido.js',
  'js/sync.js',
  'js/util.js',
  'fonts/Montserrat.woff2',
  'img/lobo-512.webp',
  'img/icon-192.webp',
];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(VERSION).then((c) => c.addAll(APP)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((claves) => Promise.all(claves.filter((k) => k !== VERSION).map((k) => caches.delete(k))))
      .then(() => self.clients.claim()),
  );
});

self.addEventListener('fetch', (e) => {
  const url = new URL(e.request.url);
  // Fuera de la caché: otras webs, la API (contenido protegido) y los vídeos (bajo demanda).
  if (e.request.method !== 'GET' || url.origin !== location.origin) return;
  if (url.pathname.startsWith('/api/') || url.pathname.includes('/videos/')) return;

  // Red primero para la app (así ves los cambios al momento) y caché si no hay conexión.
  e.respondWith(
    fetch(e.request)
      .then((res) => {
        if (res.ok && url.pathname.startsWith('/app/')) {
          const copia = res.clone();
          caches.open(VERSION).then((c) => c.put(e.request, copia));
        }
        return res;
      })
      .catch(() => caches.match(e.request).then((r) => r || caches.match('index.html'))),
  );
});
