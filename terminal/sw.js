// Rede primeiro para os arquivos do app, cache primeiro para o Python; assim abre sem internet.
const C = 'terminal-v1';
self.addEventListener('install', e => e.waitUntil(caches.open(C).then(c => c.addAll(['./', 'app.js', 'lib/editor.js', 'lib/editor.css', 'manifest.webmanifest', 'icon-192.png'])).then(() => skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(clients.claim()));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url), py = u.href.startsWith('https://cdn.jsdelivr.net/pyodide/');
  if (e.request.method !== 'GET' || (!py && u.origin !== location.origin) || /^\/(api|ws)\//.test(u.pathname)) return;
  const net = () => fetch(e.request).then(r => { if (r.ok || (py && r.type === 'opaque')) { const k = r.clone(); caches.open(C).then(c => c.put(e.request, k)); } return r; });
  e.respondWith(py ? caches.match(e.request).then(r => r && r.type !== 'opaque' ? r : net().catch(x => { if (r) return r; throw x; })) : net().catch(() => caches.match(e.request).then(r => r || Response.error())));
});
