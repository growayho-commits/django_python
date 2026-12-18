/* Brovex Offline-First Service Worker (v2026.12.18.1)
 * - Cache-First for /static/ assets (instant load, offline UI ready)
 * - Network-First with cache fallback for GET HTML pages
 * - Never caches POST/PUT/DELETE or live payment/API JSON
 */
const CACHE_NAME = "brovex-pwa-v2026-12-18-1";
const PRECACHE = [
  "/static/css/brovex_ui.css?v=20261218.2",
  "/static/pwa/icon-192.png",
  "/static/pwa/icon-512.png"
];

self.addEventListener("install", function (event) {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(function (cache) { return cache.addAll(PRECACHE).catch(function () {}); })
      .then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener("activate", function (event) {
  event.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(
        keys.filter(function (k) { return k !== CACHE_NAME; }).map(function (k) { return caches.delete(k); })
      );
    }).then(function () { return self.clients.claim(); })
  );
});

self.addEventListener("fetch", function (event) {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  // Cache-first for static assets
  if (url.pathname.startsWith("/static/")) {
    event.respondWith(
      caches.match(req).then(function (cached) {
        if (cached) return cached;
        return fetch(req).then(function (resp) {
          if (resp && resp.status === 200) {
            const copy = resp.clone();
            caches.open(CACHE_NAME).then(function (c) { c.put(req, copy); });
          }
          return resp;
        });
      })
    );
    return;
  }

  // Network-first with fallback for HTML navigations only
  if (req.mode === "navigate") {
    event.respondWith(
      fetch(req).then(function (resp) {
        if (resp && resp.status === 200) {
          const copy = resp.clone();
          caches.open(CACHE_NAME).then(function (c) { c.put(req, copy); });
        }
        return resp;
      }).catch(function () {
        return caches.match(req).then(function (cached) {
          return cached || new Response(
            "<html><body style='font-family:sans-serif;padding:24px;text-align:center'><h2>You are offline</h2><p>Saved items remain safe in your offline queue and will sync automatically when online.</p></body></html>",
            { headers: { "Content-Type": "text/html; charset=utf-8" } }
          );
        });
      })
    );
  }
});
