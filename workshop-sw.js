const shell = "workshop-shell-v1";
const assets = ["workshop.html","workshop.webmanifest","assets/workshop.css","assets/workshop.js","assets/workshop.svg","data/workshop.json"];
const urls = new Set(assets.map(path=>new URL(path,self.registration.scope).href));
self.addEventListener("install",event=>event.waitUntil(caches.open(shell).then(cache=>cache.addAll(assets))));
self.addEventListener("activate",event=>event.waitUntil(self.clients.claim()));
self.addEventListener("fetch", event=>{
  const url = new URL(event.request.url);
  if (event.request.method !== "GET" || !url.href.startsWith(self.registration.scope)) return;
  if (url.pathname.endsWith("/workshop.html")) url.search = "";
  const shellRequest = urls.has(url.href);
  if (!shellRequest && !url.pathname.includes("/videos/")) return;
  event.respondWith((async()=>{
    try {
      const response=await fetch(event.request);
      if (response.ok && shellRequest) await (await caches.open(shell)).put(url.href,response.clone());
      return response;
    } catch {
      return (await caches.match(url.href)) || Response.error();
    }
  })());
});
