"""Overrides for the PGSQL.CC application host.

Copy the private settings first to retain the secret key, application password,
and mail settings, then append these overrides. The application host's local
5436 endpoint routes to the writable primary of the ``pgweb`` database.
"""

DATABASES['default'].update({
    'NAME': 'pgweb',
    'USER': 'pgweb',
    'HOST': '127.0.0.1',
    'PORT': 5436,
    'CONN_MAX_AGE': 30,
    'CONN_HEALTH_CHECKS': True,
})
DATABASES['default']['OPTIONS'] = {
    **DATABASES['default'].get('OPTIONS', {}),
    'connect_timeout': 5,
    'application_name': 'pgweb-web',
}
DATABASES['default']['TEST'] = {
    **DATABASES['default'].get('TEST', {}),
    'NAME': 'test_pgweb',
}
SITE_SEARCH_ENABLED = True

DEBUG = False
SITE_ROOT = 'https://pgsql.cc'
ALLOWED_HOSTS = ['pgsql.cc', 'localhost', '127.0.0.1']
CSRF_TRUSTED_ORIGINS = ['https://pgsql.cc']
SESSION_COOKIE_DOMAIN = None
CSRF_COOKIE_DOMAIN = None
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_PROXY_SSL_HEADER = ('HTTP_X_REAL_SCHEME', 'https')
STATIC_ROOT = '/data/app/pgweb/static_collected'
STATIC_CHECKOUT = '/data/app/pgweb/static'
FTP_PICKLE = '/data/app/pgweb/data/ftpsite.pickle'
YUM_JSON = '/data/app/pgweb/data/yum.json'
