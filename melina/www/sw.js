/*
  Service Worker do Melina.

  O que ele faz:
  1) Guarda o app em cache para abrir mesmo sem internet (necessário também
     para o navegador considerar o app "instalável").
  2) Recebe o pedido de notificação vindo da página (via registration.showNotification)
     e mostra a notificação do sistema — isso tende a ser entregue de forma mais
     confiável do que "new Notification()" direto na página, inclusive com o app
     em 2º plano (mas com o processo ainda vivo — ver observação abaixo).
  3) Ao tocar na notificação, foca ou abre o app.

  Limitação importante (sem servidor de push):
  Sem um back-end enviando Web Push, o disparo do alarme continua dependendo do
  relógio da própria página (setTimeout/setInterval). Isso funciona com o app
  aberto, minimizado ou em segundo plano — mas não sobrevive ao app sendo
  totalmente fechado/encerrado pelo sistema. Não incluímos Periodic Background
  Sync aqui porque, na prática (principalmente fora do Android/Chrome), o
  navegador controla o intervalo mínimo de execução (geralmente muitas horas),
  o que não seria preciso o suficiente para um alarme de soneca.
*/

const CACHE_NAME = 'melina-cache-v2';
const APP_SHELL = [
  './', './index.html', './manifest.json', './vendor/chart.umd.js',
  './fonts/fredoka-latin-wght-normal.woff2', './fonts/nunito-sans-latin-wght-normal.woff2',
  './icon-192.png', './icon-512.png', './favicon-32.png', './apple-touch-icon.png'
];

self.addEventListener('install', (event) => {
  self.skipWaiting();
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then((cache) => cache.addAll(APP_SHELL))
      .catch(() => {}) // não bloqueia a instalação se algum recurso não puder ser cacheado
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((names) =>
      Promise.all(names.filter((n) => n !== CACHE_NAME).map((n) => caches.delete(n)))
    ).then(() => self.clients.claim())
  );
});

/*
  Rede primeiro, cache como reserva: quem está on-line sempre recebe a versão nova
  (antes, com cache primeiro, uma atualização do site nunca chegava ao aparelho).
*/
self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== self.location.origin) return;
  event.respondWith((async () => {
    const cache = await caches.open(CACHE_NAME);
    const cached = await cache.match(req, { ignoreSearch: true });
    const network = fetch(req).then((res) => {
      if (res.ok) event.waitUntil(cache.put(req, res.clone()));
      return res;
    });
    network.catch(() => {}); // evita erro solto se a cópia guardada responder antes
    // conexão ruim: depois de 3s usa a cópia guardada
    const timeout = cached && new Promise((ok) => setTimeout(() => ok(cached), 3000));
    try {
      return await (timeout ? Promise.race([network, timeout]) : network);
    } catch (e) {
      if (cached) return cached;
      if (req.mode === 'navigate') return (await cache.match('./index.html')) || Response.error();
      return Response.error();
    }
  })());
});

self.addEventListener('notificationclick', (event) => {
  event.notification.close();
  event.waitUntil(
    self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then((clientList) => {
      for (const client of clientList) {
        if ('focus' in client) return client.focus();
      }
      if (self.clients.openWindow) return self.clients.openWindow('./index.html');
    })
  );
});
