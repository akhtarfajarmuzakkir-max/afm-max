const CACHE='macca-ekg-v11';
const FILES=['./','./index.html','./fonts.css','./manifest.webmanifest','./fb.js','./icons/icon-192.png','./icons/icon-512.png','./icons/maskable-512.png','./icons/apple-touch-icon.png',
'./fonts/public-sans-latin-400-normal.woff2','./fonts/public-sans-latin-600-normal.woff2','./fonts/public-sans-latin-800-normal.woff2',
'./fonts/public-sans-latin-ext-400-normal.woff2','./fonts/public-sans-latin-ext-600-normal.woff2','./fonts/public-sans-latin-ext-800-normal.woff2'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;
  e.respondWith(fetch(e.request).then(r=>{const c=r.clone();caches.open(CACHE).then(x=>x.put(e.request,c));return r}).catch(()=>caches.match(e.request,{ignoreSearch:true}).then(r=>r||caches.match('./index.html'))))});
