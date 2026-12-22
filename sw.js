// Network first, cache as fallback, so the app opens on a Wi-Fi without internet.
const CACHE='chat-v1', FILES=['./','vendor/qrcode.js','vendor/jsQR.js'];
self.oninstall=e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)));
self.onfetch=e=>{
  if(e.request.method!=='GET') return;
  e.respondWith(fetch(e.request).then(r=>{
    if(r.ok){const copy=r.clone(); e.waitUntil(caches.open(CACHE).then(c=>c.put(e.request,copy)))}
    return r;
  }).catch(async()=>await caches.match(e.request,{ignoreSearch:true})??Response.error()));
};
