// SoulDJ funciona solo con el servidor local en marcha: el service worker no guarda nada en caché,
// solo hace que Chrome/Edge permitan instalar la página como aplicación.
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", e => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", e => {
  if (e.request.mode === "navigate") {
    e.respondWith(fetch(e.request).catch(() => new Response(
      '<meta charset="utf-8"><body style="background:#111418;color:#c9d1d9;font:16px Segoe UI;padding:40px">' +
      '<h2>SoulDJ no está en marcha</h2><p>Ábrelo con el acceso directo o con <b>iniciar_app.bat</b> y vuelve a intentarlo.</p>',
      { headers: { "Content-Type": "text/html; charset=utf-8" } })));
  }
});
