
import os

from django.core.exceptions import ImproperlyConfigured

from .settings import *


CAT_PRODUCTION = (
    os.getenv('CAT_PRODUCTION', '0') == '1'
)


MIDDLEWARE = [
    'core.security.CATSecurityMiddleware',
    *MIDDLEWARE,
]


ALLOWED_HOSTS = [
    'localhost',
    '127.0.0.1',
    '[::1]',
]


SECRET_KEY = os.environ.get(
    'CAT_SECRET_KEY',
    SECRET_KEY,
)


SESSION_COOKIE_HTTPONLY = True

SESSION_COOKIE_SAMESITE = 'Lax'

CSRF_COOKIE_SAMESITE = 'Lax'

CSRF_COOKIE_HTTPONLY = False

SESSION_COOKIE_AGE = 60 * 60 * 24 * 7

SESSION_SAVE_EVERY_REQUEST = False


X_FRAME_OPTIONS = 'DENY'

SECURE_CONTENT_TYPE_NOSNIFF = True

SECURE_REFERRER_POLICY = 'same-origin'


DATA_UPLOAD_MAX_MEMORY_SIZE = (
    12 * 1024 * 1024
)

FILE_UPLOAD_MAX_MEMORY_SIZE = (
    2 * 1024 * 1024
)

DATA_UPLOAD_MAX_NUMBER_FIELDS = 5000

DATA_UPLOAD_MAX_NUMBER_FILES = 1


if CAT_PRODUCTION:

    DEBUG = False

    SECRET_KEY = os.environ.get(
        'CAT_SECRET_KEY',
        '',
    )

    if len(SECRET_KEY) < 50:
        raise ImproperlyConfigured(
            'CAT_SECRET_KEY must be securely configured.'
        )

    ALLOWED_HOSTS = [

        value.strip()

        for value in os.environ.get(
            'CAT_ALLOWED_HOSTS',
            '',
        ).split(',')

        if value.strip()

    ]

    if not ALLOWED_HOSTS or '*' in ALLOWED_HOSTS:
        raise ImproperlyConfigured(
            'Production hosts must be explicit.'
        )

    CSRF_TRUSTED_ORIGINS = [

        value.strip()

        for value in os.environ.get(
            'CAT_TRUSTED_ORIGINS',
            '',
        ).split(',')

        if value.strip()

    ]

    SESSION_COOKIE_SECURE = True

    CSRF_COOKIE_SECURE = True

    SECURE_SSL_REDIRECT = True

    SECURE_HSTS_SECONDS = 3600

    SECURE_HSTS_INCLUDE_SUBDOMAINS = False

    SECURE_HSTS_PRELOAD = False

    STATIC_ROOT = BASE_DIR / 'staticfiles'
