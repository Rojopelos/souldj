// SoulDJ necesita el servidor local: el service worker no guarda nada en caché. Permite instalar la página
// como aplicación y, si SoulDJ está cerrado, muestra una página que lo arranca.
// Página que se ve si se abre la aplicación instalada con SoulDJ cerrado: lo arranca con souldj:// y espera.
const OFFLINE = `<!doctype html><meta charset="utf-8"><title>SoulDJ</title>
<body style="margin:0;background:#111418;color:#8b95a3;font:15px Segoe UI,sans-serif;display:flex;height:100vh;align-items:center;justify-content:center;flex-direction:column;gap:10px">
<div style="font-size:28px;font-weight:700;color:#e6e9ee"><span style="color:#4fb3ff">Soul</span>DJ</div>
<div id="m">Arrancando SoulDJ…</div>
<a id="b" href="souldj://iniciar" style="display:none;color:#4fb3ff">Arrancar SoulDJ</a>
<script>
let n = 0;
location.href = "souldj://iniciar";
const t = setInterval(async () => {
  n++;
  try { const r = await fetch("/api/info", {cache:"no-store"}); if (r.ok) { clearInterval(t); location.reload(); return; } } catch(e) {}
  if (n === 8) { document.getElementById("m").textContent = "Si Chrome te pregunta, permite abrir SoulDJ. Si no arranca, ábrelo desde el menú Inicio."; document.getElementById("b").style.display = ""; }
}, 1500);
</script>`;
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", e => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", e => {
  if (e.request.mode === "navigate") {
    e.respondWith(fetch(e.request).catch(() => new Response(OFFLINE, { headers: { "Content-Type": "text/html; charset=utf-8" } })));
  }
});
