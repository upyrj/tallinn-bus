/* Service worker for tallinn-bus.
   Цель — установка как PWA и открытие без сети (shows last known data is not cached:
   API-запросы всегда идут в сеть, кэшируется только оболочка страницы). */
const VERSION = "v1";
const CACHE = "tallinn-bus-" + VERSION;
const ASSETS = [
  "./",
  "./index.html",
  "./manifest.webmanifest",
  "./favicon.ico",
  "./icon-192.png",
  "./icon-512.png",
  "./icon-maskable-512.png",
  "./apple-touch-icon.png"
];

self.addEventListener("install", (e) => {
  e.waitUntil(
    caches.open(CACHE)
      .then((c) => c.addAll(ASSETS.map((u) => new URL(u, self.location).href)))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET") return;

  const url = new URL(req.url);
  // чужой origin (в том числе API transport.tallinn.ee) — не трогаем
  if (url.origin !== self.location.origin) return;

  // переход по адресу: сначала сеть, при офлайне — из кэша
  if (req.mode === "navigate") {
    e.respondWith(
      fetch(req, { cache: "reload" })          // обходим HTTP-кэш Pages (max-age=600)
        .then((res) => {
          const copy = res.clone();
          caches.open(CACHE).then((c) => c.put("./index.html", copy));
          return res;
        })
        .catch(() => caches.match("./index.html", { ignoreSearch: true }))
    );
    return;
  }

  // статика: из кэша, в фоне обновляем
  e.respondWith(
    caches.match(req).then((cached) => {
      const network = fetch(req)
        .then((res) => {
          if (res && res.ok) {
            const copy = res.clone();
            caches.open(CACHE).then((c) => c.put(req, copy));
          }
          return res;
        })
        .catch(() => cached);
      return cached || network;
    })
  );
});
