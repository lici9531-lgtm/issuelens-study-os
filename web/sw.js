/**
 * IssueLens 研习手账 — Lightweight Static Shell Service Worker
 * - Caches static shell assets (HTML/CSS/JS/icons/covers) with stale-while-revalidate for fast repeat loads
 * - NEVER caches authenticated /api/* or private /assets/imported/* / /assets/pdf_figs/* / /assets/studio_figs/* responses
 */

const CACHE_NAME = "issuelens-shell-v11";
const SHELL_ASSETS = [
  "/",
  "/index.html",
  "/manifest.json",
  "/css/editorial.css",
  "/js/app.js",
  "/js/utils.js",
  "/js/math_render.js",
  "/js/glossary.js",
  "/js/note_view.js",
  "/js/quick_capture.js",
  "/js/hot100_tutor.js",
  "/js/mock_interview.js",
  "/js/bookshelf_3d.js",
  "/js/labs.js",
  "/js/live_flow_sim.js",
  "/js/steppers.js",
  "/js/trace_sim.js",
  "/js/diagrams.js",
  "/js/highlighter.js",
  "/js/acp_drawer.js",
  "/assets/app-icon.svg",
  "/assets/app-icon-192.png",
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(SHELL_ASSETS).catch(() => {}))
  );
  self.skipWaiting();
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    )
  );
  self.clients.claim();
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  // Never cache private API or auth-gated user assets
  if (
    url.pathname.startsWith("/api/") ||
    url.pathname.startsWith("/assets/imported/") ||
    url.pathname.startsWith("/assets/pdf_figs/") ||
    url.pathname.startsWith("/assets/studio_figs/")
  ) {
    return;
  }

  event.respondWith(
    caches.match(req).then((cached) => {
      const networkFetch = fetch(req)
        .then((resp) => {
          if (resp && resp.status === 200 && resp.type === "basic") {
            const copy = resp.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put(req, copy)).catch(() => {});
          }
          return resp;
        })
        .catch(
          () =>
            cached ||
            new Response("Offline", {
              status: 503,
              statusText: "Service Unavailable",
              headers: { "Content-Type": "text/plain; charset=utf-8" },
            })
        );
      return cached || networkFetch;
    })
  );
});
