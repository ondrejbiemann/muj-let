// Díky tomuhle souboru jde appka přidat na plochu telefonu a otevře se i bez připojení.
// Zapíná se jen na vlastní adrese (https), uvnitř Claude ne. Co už jednou načetla, má příště po ruce.
const VERZE = 'mujlet-1', ZAKLAD = ['./', 'index.html', 'app.js', 'data.js', 'dopravci.js', 'pudorys.js', 'okoli.js', 'mapakres.js', 'mapa.js', 'cesta.js', 'pruvodce.js', 'svet3d.js', 'databaze.json', 'pismo/text.woff2', 'pismo/text-ext.woff2', 'pismo/tabule.woff2', 'pismo/tabule-ext.woff2', 'manifest.webmanifest', 'ikona-192.png'];
self.addEventListener('install', (e) => { e.waitUntil(caches.open(VERZE).then((c) => Promise.all(ZAKLAD.map((u) => c.add(u).catch(() => null)))).then(() => self.skipWaiting())); });
self.addEventListener('activate', (e) => { e.waitUntil(caches.keys().then((k) => Promise.all(k.filter((n) => n !== VERZE).map((n) => caches.delete(n)))).then(() => self.clients.claim())); });
const uloz = (q, r) => { if (r && r.ok && r.type === 'basic') { const k = r.clone(); caches.open(VERZE).then((c) => c.put(q, k)).catch(() => {}); } return r; };
self.addEventListener('fetch', (e) => {
  const q = e.request, u = new URL(q.url); if (q.method !== 'GET' || u.origin !== location.origin || q.headers.has('range')) return;
  const p = u.pathname, zeSite = () => fetch(q).then((r) => uloz(q, r));
  // mraky a déšť se mění několikrát denně: nejdřív síť, bez ní poslední uložené
  if (/\/(oblacnost|dest)[^/]*$/.test(p)) return e.respondWith(zeSite().catch(() => caches.match(q)));
  // krajina, terén, písma a obrázky se nemění: stačí uložená kopie
  if (/\/(svet|teren|pismo)\/|\.webp$|\.png$/.test(p)) return e.respondWith(caches.match(q).then((r) => r || zeSite()));
  // stránka a kód appky: nejdřív síť (nejdéle 4 s), aby byla vždy poslední verze. Bez připojení poslední uložená
  if (q.mode === 'navigate' || /\/$|\.(html|js|webmanifest)$|\/databaze\.json$/.test(p)) return e.respondWith(new Promise((ok) => { let hot = false; const zal = () => caches.match(q, { ignoreSearch: q.mode === 'navigate' }), t = setTimeout(() => zal().then((r) => { if (r && !hot) { hot = true; ok(r); } }), 4000); fetch(q, { cache: 'no-cache' }).then((r) => { clearTimeout(t); uloz(q, r); if (!hot) { hot = true; ok(r); } }).catch(() => { clearTimeout(t); zal().then((r) => { if (!hot) { hot = true; ok(r || Response.error()); } }); }); }));
  // všechno ostatní: hned uložená kopie a na pozadí se stáhne čerstvá pro příští otevření
  e.respondWith(caches.match(q, { ignoreSearch: q.mode === 'navigate' }).then((r) => { const s = zeSite().catch(() => r); return r || s; }));
});
