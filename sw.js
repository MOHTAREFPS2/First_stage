const CACHE_NAME = 'mcq-cache-v3'; // كاش واحد فقط لكل شيء

const STATIC_ASSETS = [
    '/',
    '/index.html',
    '/manifest.json'
];

// 1. التثبيت: حفظ الملفات الأساسية
self.addEventListener('install', event => {
    self.skipWaiting(); 
    event.waitUntil(
        caches.open(CACHE_NAME).then(cache => {
            return cache.addAll(STATIC_ASSETS);
        })
    );
});

// 2. التفعيل: تنظيف أي كاش قديم (سيمسح v1 و v2 المنفصلين)
self.addEventListener('activate', event => {
    event.waitUntil(
        caches.keys().then(keys => {
            return Promise.all(
                keys.map(key => {
                    if (key !== CACHE_NAME) {
                        return caches.delete(key);
                    }
                })
            );
        }).then(() => self.clients.claim())
    );
});

// 3. جلب البيانات: الشبكة أولاً، وتحديث نفس الكاش دائماً
self.addEventListener('fetch', event => {
    if (!event.request.url.startsWith(self.location.origin)) {
        return;
    }

    event.respondWith(
        fetch(event.request)
            .then(networkResponse => {
                if (networkResponse && networkResponse.ok) {
                    const responseToCache = networkResponse.clone();
                    // التحديث يتم على نفس الكاش، مما يلغي وجود نسختين متضاربتين
                    caches.open(CACHE_NAME).then(cache => {
                        cache.put(event.request.url, responseToCache);
                    });
                }
                return networkResponse;
            })
            .catch(() => {
                // في وضع الأوفلاين، سيبحث في الكاش الموحد
                return caches.match(event.request).then(cachedResponse => {
                    if (cachedResponse) {
                        return cachedResponse;
                    }
                    if (event.request.mode === 'navigate') {
                        return caches.match('/index.html');
                    }
                });
            })
    );
});
