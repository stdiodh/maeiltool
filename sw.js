// 매일툴 서비스 워커: 한 번 본 페이지는 인터넷이 끊겨도 열리게. 페이지는 항상 새 버전을 먼저 받음
const C = 'maeiltool-v1';
self.addEventListener('install', e => { e.waitUntil(caches.open(C).then(c => c.add('/')).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== C).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== location.origin || u.pathname.startsWith('/api/')) return;
  const keep = res => { if (res.ok && res.type === 'basic') { const cp = res.clone(); caches.open(C).then(c => c.put(r, cp)); } return res; };
  if (r.mode === 'navigate') {   // 페이지: 네트워크 먼저, 안 되면 저장본
    e.respondWith(fetch(r).then(keep).catch(() => caches.match(r, {ignoreSearch: true}).then(m => m || caches.match('/'))));
  } else if (u.pathname.startsWith('/assets/') || u.pathname.startsWith('/og/')) {   // 주소에 버전이 붙은 파일: 저장본 먼저
    e.respondWith(caches.match(r).then(m => m || fetch(r).then(keep)));
  }
});
