"""Aggiorna sw.js, che tiene l'app sul telefono per giocare senza internet.
Da lanciare dopo ogni modifica, prima di pubblicare: se la versione non cambia, i telefoni tengono quella vecchia."""
import hashlib,json,os
R=os.path.dirname(os.path.abspath(__file__))+'/..'
F=['index.html','lettore.js','archivo.woff2','app.webmanifest','icona-180.png','icona-512.png','voci/numeri.json','voci/smorfia.json','voci/premi.json']
h=hashlib.sha256()
for f in F:h.update(open(f'{R}/{f}','rb').read())
open(R+'/sw.js','w').write('''// Generato da addestramento/offline.py: non modificare a mano.
const V='tombola-%s',F=%s;
// Tutto o niente: la versione nuova vale solo quando è scaricata per intero
addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>c.addAll(F.map(f=>new Request(f==='index.html'?'./':f,{cache:'reload'})))).then(()=>skipWaiting())));
addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('tombola-')&&x!==V).map(x=>caches.delete(x)))).then(()=>clients.claim())));
addEventListener('fetch',e=>{
  const u=new URL(e.request.url);if(e.request.method!=='GET'||!u.href.startsWith(registration.scope))return;
  const casa=e.request.mode==='navigate'&&/\\/(index\\.html)?$/.test(u.pathname);
  e.respondWith(caches.open(V).then(c=>c.match(casa?registration.scope:e.request,{ignoreSearch:true})).then(r=>r||fetch(e.request)));
});
'''%(h.hexdigest()[:12],json.dumps(F)))
