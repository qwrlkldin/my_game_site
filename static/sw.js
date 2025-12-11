const CACHE_NAME = 'birdemee-v2';
const urlsToCache = [
  '/',
  '/static/style.css',
  '/static/backround.jpg',
  '/manifest.json',
  '/static/icons/icon-192x192.png',
  '/static/icons/icon-512x512.png'
];

// Cache жасау
self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => {
        console.log('Cache ашылды');
        return cache.addAll(urlsToCache);
      })
  );
});

// Cache-тен немесе желіден алу
self.addEventListener('fetch', event => {
  event.respondWith(
    caches.match(event.request)
      .then(response => {
        // Cache-тен табылса
        if (response) {
          return response;
        }

        // Желіден алу
        return fetch(event.request)
          .then(response => {
            // Text, CSS, JS, Image файлдарын сақтау
            if (!response || response.status !== 200 || response.type !== 'basic') {
              return response;
            }

            const responseToCache = response.clone();
            caches.open(CACHE_NAME)
              .then(cache => {
                cache.put(event.request, responseToCache);
              });

            return response;
          })
          .catch(() => {
            // Интернет жоқ кезде әдеттегі бет көрсету
            if (event.request.mode === 'navigate') {
              return caches.match('/');
            }
          });
      })
  );
});

// Ескі cache-терді өшіру
self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(cacheNames => {
      return Promise.all(
        cacheNames.map(cacheName => {
          if (cacheName !== CACHE_NAME) {
            console.log('Ескі cache өшірілді:', cacheName);
            return caches.delete(cacheName);
          }
        })
      );
    })
  );
});