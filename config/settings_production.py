import os
from pathlib import Path
from django.core.exceptions import ImproperlyConfigured

if os.environ.get('CAT_PRODUCTION') != '1':
    raise ImproperlyConfigured('CAT_PRODUCTION=1 must be provided by service environment.')
from .settings_runtime import *

if DEBUG or not CAT_PRODUCTION:
    raise ImproperlyConfigured('Production must not use DEBUG.')
if (BASE_DIR / '.env').exists():
    raise ImproperlyConfigured('Do not place maintenance .env in the production source tree.')
if not os.environ.get('CAT_SECRET_KEY') or len(os.environ['CAT_SECRET_KEY']) < 50:
    raise ImproperlyConfigured('Set a strong CAT_SECRET_KEY.')
if not CSRF_TRUSTED_ORIGINS or any(not x.startswith('https://') for x in CSRF_TRUSTED_ORIGINS):
    raise ImproperlyConfigured('Explicit HTTPS origins required.')
# Trusted only because Gunicorn is loopback-only and nginx overwrites this header.
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False
MEDIA_ROOT = Path(os.environ.get('CAT_MEDIA_ROOT', '/var/lib/cat/media'))
STATIC_ROOT = Path(os.environ.get('CAT_STATIC_ROOT', '/srv/cat/staticfiles'))
CACHES = {'default': {'BACKEND': 'django.core.cache.backends.redis.RedisCache',
                      'LOCATION': os.environ.get('CAT_REDIS_URL', 'redis://127.0.0.1:6379/2'),
                      'KEY_PREFIX': 'cat-production'}}
REST_FRAMEWORK = {**REST_FRAMEWORK, 'DEFAULT_RENDERER_CLASSES': ['rest_framework.renderers.JSONRenderer']}
LOGGING = {'version': 1, 'disable_existing_loggers': False,
           'handlers': {'console': {'class': 'logging.StreamHandler'}},
           'root': {'handlers': ['console'], 'level': 'WARNING'}}
