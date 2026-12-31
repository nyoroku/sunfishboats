"""Staging settings — authenticated/noindex enforced, PostgreSQL expected."""
from .base import *  # noqa: F401, F403

ENVIRONMENT = 'staging'
DEBUG = False
ALLOW_INDEXING = False  # Defense-in-depth: staging must NEVER be indexed

SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SESSION_COOKIE_SECURE = config('SESSION_COOKIE_SECURE', default=True, cast=bool)
CSRF_COOKIE_SECURE = config('CSRF_COOKIE_SECURE', default=True, cast=bool)
