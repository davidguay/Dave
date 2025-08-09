// Job Cité Service Worker
const CACHE_NAME = 'job-cite-v1.0.0';
const STATIC_CACHE_NAME = 'job-cite-static-v1.0.0';

// Files to cache for offline functionality
const STATIC_FILES = [
  '/',
  '/static/css/main.css',
  '/static/js/main.js',
  '/manifest.json',
  '/icon-192x192.png',
  '/icon-512x512.png'
];

// API endpoints to cache
const API_CACHE_PATTERNS = [
  '/api/data/neighborhoods',
  '/api/data/job-types', 
  '/api/data/soft-skills',
  '/api/jobs'
];

// Install event - cache static files
self.addEventListener('install', (event) => {
  console.log('Job Cité SW: Installing...');
  
  event.waitUntil(
    caches.open(STATIC_CACHE_NAME)
      .then((cache) => {
        console.log('Job Cité SW: Caching static files');
        return cache.addAll(STATIC_FILES.filter(url => url !== '/'));
      })
      .then(() => {
        console.log('Job Cité SW: Installation complete');
        return self.skipWaiting();
      })
      .catch((error) => {
        console.error('Job Cité SW: Installation failed', error);
      })
  );
});

// Activate event - clean up old caches
self.addEventListener('activate', (event) => {
  console.log('Job Cité SW: Activating...');
  
  event.waitUntil(
    caches.keys()
      .then((cacheNames) => {
        return Promise.all(
          cacheNames
            .filter((cacheName) => {
              return cacheName !== CACHE_NAME && 
                     cacheName !== STATIC_CACHE_NAME;
            })
            .map((cacheName) => {
              console.log('Job Cité SW: Deleting old cache', cacheName);
              return caches.delete(cacheName);
            })
        );
      })
      .then(() => {
        console.log('Job Cité SW: Activation complete');
        return self.clients.claim();
      })
  );
});

// Fetch event - serve from cache when offline
self.addEventListener('fetch', (event) => {
  const { request } = event;
  const url = new URL(request.url);

  // Handle API requests
  if (url.pathname.startsWith('/api/')) {
    event.respondWith(handleApiRequest(request));
    return;
  }

  // Handle static files and pages
  event.respondWith(
    caches.match(request)
      .then((cachedResponse) => {
        if (cachedResponse) {
          return cachedResponse;
        }

        return fetch(request)
          .then((response) => {
            // Don't cache non-successful responses
            if (!response || response.status !== 200 || response.type !== 'basic') {
              return response;
            }

            // Clone the response
            const responseToCache = response.clone();

            caches.open(CACHE_NAME)
              .then((cache) => {
                cache.put(request, responseToCache);
              });

            return response;
          })
          .catch(() => {
            // Return offline page if available
            if (request.mode === 'navigate') {
              return caches.match('/');
            }
          });
      })
  );
});

// Handle API requests with cache-first strategy for static data
async function handleApiRequest(request) {
  const url = new URL(request.url);
  const isStaticData = API_CACHE_PATTERNS.some(pattern => 
    url.pathname.includes(pattern)
  );

  if (isStaticData && request.method === 'GET') {
    try {
      const cachedResponse = await caches.match(request);
      if (cachedResponse) {
        // Return cached version and update in background
        fetch(request)
          .then(response => response.clone())
          .then(response => {
            caches.open(CACHE_NAME)
              .then(cache => cache.put(request, response));
          })
          .catch(() => {}); // Ignore errors for background updates
        
        return cachedResponse;
      }

      // Fetch and cache
      const response = await fetch(request);
      if (response.ok) {
        const cache = await caches.open(CACHE_NAME);
        cache.put(request, response.clone());
      }
      return response;

    } catch (error) {
      // Return cached version if network fails
      const cachedResponse = await caches.match(request);
      if (cachedResponse) {
        return cachedResponse;
      }
      throw error;
    }
  }

  // For non-static API requests, always try network
  return fetch(request);
}

// Background sync for job applications (when online)
self.addEventListener('sync', (event) => {
  if (event.tag === 'background-sync-job-applications') {
    event.waitUntil(syncJobApplications());
  }
});

async function syncJobApplications() {
  // Handle pending job applications when back online
  console.log('Job Cité SW: Syncing job applications...');
  // Implementation would depend on your offline storage strategy
}

// Push notifications (for future implementation)
self.addEventListener('push', (event) => {
  if (!event.data) return;

  const data = event.data.json();
  const options = {
    body: data.body,
    icon: '/icon-192x192.png',
    badge: '/icon-192x192.png',
    tag: data.tag || 'job-cite-notification',
    data: data.data || {},
    actions: [
      {
        action: 'view',
        title: 'Voir',
        icon: '/icon-192x192.png'
      },
      {
        action: 'dismiss',
        title: 'Ignorer'
      }
    ]
  };

  event.waitUntil(
    self.registration.showNotification(data.title || 'Job Cité', options)
  );
});

// Handle notification clicks
self.addEventListener('notificationclick', (event) => {
  event.notification.close();

  if (event.action === 'view') {
    event.waitUntil(
      clients.openWindow(event.notification.data.url || '/')
    );
  }
});