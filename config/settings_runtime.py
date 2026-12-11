
import os

from django.core.exceptions import ImproperlyConfigured

from .settings_hardened import *


RUNTIME_DB_USER = os.environ.get(
    'CAT_RUNTIME_DB_USER',
    'cat_runtime',
)

RUNTIME_DB_PASSWORD = os.environ.get(
    'CAT_RUNTIME_DB_PASSWORD',
    '',
)


if not RUNTIME_DB_PASSWORD:

    raise ImproperlyConfigured(
        'CAT_RUNTIME_DB_PASSWORD is required.'
    )


if RUNTIME_DB_USER != 'cat_runtime':

    raise ImproperlyConfigured(
        'CAT must use the restricted runtime role.'
    )


DATABASES = {

    **DATABASES,

    'default': {

        **DATABASES['default'],

        'USER': RUNTIME_DB_USER,

        'PASSWORD': RUNTIME_DB_PASSWORD,

        'CONN_MAX_AGE': 0,

        'OPTIONS': {

            **DATABASES['default'].get(
                'OPTIONS',
                {},
            ),

            'connect_timeout': 5,

            'application_name': 'CAT Runtime',

        },

    },

}
