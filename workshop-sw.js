const shell = "workshop-shell-v5";
const assets = ["workshop.html","assets/garage/tomorrow.ttf","assets/garage/search.svg","assets/garage/menu.svg","assets/garage/file-text.svg","workshop.webmanifest","assets/workshop.css","assets/workshop.js","assets/workshop.svg","data/library.json"];
const urls = new Set(assets.map(path=>new URL(path,self.registration.scope).href));
self.addEventListener("install",event=>event.waitUntil(caches.open(shell).then(cache=>cache.addAll(assets))));
self.addEventListener("activate",event=>event.waitUntil(self.clients.claim()));
self.addEventListener("fetch", event=>{
  const url = new URL(event.request.url);
  if (event.request.method !== "GET" || !url.href.startsWith(self.registration.scope)) return;
  if (url.pathname.endsWith("/workshop.html")) url.search = "";
  const shellRequest = urls.has(url.href);
  if (!shellRequest && !url.pathname.includes("/guides/") && !url.pathname.includes("/illustrated/")) return;
  event.respondWith((async()=>{
    try {
      const response=await fetch(event.request);
      if (response.ok && shellRequest) await (await caches.open(shell)).put(url.href,response.clone());
      return response;
    } catch {
      const cached = shellRequest ? await (await caches.open(shell)).match(url.href) : await caches.match(url.href);
      return cached || Response.error();
    }
  })());
});
