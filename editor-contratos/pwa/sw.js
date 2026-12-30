/* Guarda o app inteiro no aparelho, para abrir sem internet. O gerar.js preenche a versão e a lista. */
const VERSAO = '__VERSAO__';
const ARQUIVOS = __ARQUIVOS__;

self.addEventListener('install', (ev) => {
  ev.waitUntil((async () => {
    const cache = await caches.open(VERSAO);
    await cache.addAll(ARQUIVOS.map((a) => new Request(a, { cache: 'reload' })));
    await self.skipWaiting();
  })());
});
self.addEventListener('activate', (ev) => {
  ev.waitUntil((async () => {
    for (const nome of await caches.keys()) if (nome.startsWith('contratos-') && nome !== VERSAO) await caches.delete(nome);
    await self.clients.claim();
  })());
});
self.addEventListener('fetch', (ev) => {
  if (ev.request.method !== 'GET' || new URL(ev.request.url).origin !== location.origin) return;
  ev.respondWith((async () => {
    const cache = await caches.open(VERSAO);
    return (await cache.match(ev.request.mode === 'navigate' ? './' : ev.request, { ignoreSearch: true })) || fetch(ev.request);
  })());
});
