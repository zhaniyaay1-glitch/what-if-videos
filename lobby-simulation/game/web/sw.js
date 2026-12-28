// keeps the whole game in the browser, so that it opens without Wi-Fi. The list and the version are written by publish.sh
const V='dev',FILES=[];
self.addEventListener('install',e=>e.waitUntil((async()=>{const c=await caches.open('game-'+V);let n=0,i=0;const tell=async p=>{for(const w of await self.clients.matchAll({includeUncontrolled:true}))w.postMessage({kept:p});};
  const work=async()=>{while(i<FILES.length){const f=FILES[i++];const r=await fetch(new Request(f,{cache:'no-cache'}));if(!r.ok)throw new Error(f+' '+r.status);await c.put(f,r);n++;if(n%8==0)tell(Math.min(99,Math.round(100*n/FILES.length)));}};await Promise.all([1,2,3,4,5,6].map(work));})()));
self.addEventListener('message',e=>{if(e.data=='go')self.skipWaiting();});
self.addEventListener('activate',e=>e.waitUntil((async()=>{for(const k of await caches.keys())if(k!='game-'+V)await caches.delete(k);await self.clients.claim();})()));
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!='GET'||u.origin!=location.origin||!u.pathname.startsWith(new URL('./',location).pathname))return;e.respondWith((async()=>{const c=await caches.open('game-'+V),p=u.pathname,k=p.endsWith('/')?p+'index.html':p;return await c.match(k)||fetch(e.request);})());});
