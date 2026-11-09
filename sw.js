const CACHE_NAME = 'mcq-cache-v5'; // تحديث رقم الكاش لمسح النسخة القديمة العالقة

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

// 2. التفعيل: تنظيف أي كاش قديم فوراً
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

// 3. جلب البيانات: الشبكة أولاً مع تحديث متزامن لملف الصفحة الرئيسية للأوفلاين
self.addEventListener('fetch', event => {
    if (!event.request.url.startsWith(self.location.origin)) {
        return;
    }

    event.respondWith(
        fetch(event.request)
            .then(networkResponse => {
                if (networkResponse && networkResponse.ok) {
                    const responseToCache = networkResponse.clone();
                    caches.open(CACHE_NAME).then(cache => {
                        cache.put(event.request, responseToCache);

                        // إذا كان الطلب تصفح صفحة، نحدث '/' و '/index.html' معاً لضمان عمل الأوفلاين بأحدث كود دائماً
                        if (event.request.mode === 'navigate') {
                            cache.put('/', networkResponse.clone());
                            cache.put('/index.html', networkResponse.clone());
                        }
                    });
                }
                return networkResponse;
            })
            .catch(async () => {
                // في وضع الأوفلاين: البحث في الكاش أولاً
                const cachedResponse = await caches.match(event.request);
                if (cachedResponse) {
                    return cachedResponse;
                }

                // إذا كان انتقالاً بين الصفحات (مثل وجود ?subject=...) نرجع أحدث نسخة من index.html
                if (event.request.mode === 'navigate') {
                    return (await caches.match('/index.html')) || (await caches.match('/'));
                }

                // محاولة أخيرة بتجاهل معاملات البحث إن وجدت
                return caches.match(event.request, { ignoreSearch: true });
            })
    );
});
