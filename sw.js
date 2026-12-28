// an earlier version kept the game in the browser; this one takes that away again, so that the page is always the newest
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil((async()=>{for(const k of await caches.keys())if(k.startsWith('game-'))await caches.delete(k);await self.registration.unregister();for(const w of await self.clients.matchAll({type:'window'}))w.navigate(w.url);})()));
