"""Production settings — strict identity, PostgreSQL, HTTPS, and zero sister-brand startup gates."""
from .base import *  # noqa: F401, F403

ENVIRONMENT = 'production'
DEBUG = False
ALLOW_INDEXING = config('ALLOW_INDEXING', default=True, cast=bool)

if not SECRET_KEY or 'sunfish-dev-only' in SECRET_KEY or len(SECRET_KEY) < 40:
    raise RuntimeError('Production requires a strong SECRET_KEY (>= 40 chars).')

if not ALLOWED_HOSTS or '*' in ALLOWED_HOSTS:
    raise RuntimeError('Production requires explicit ALLOWED_HOSTS without wildcard.')

if 'sqlite3' in DATABASES['default'].get('ENGINE', ''):
    raise RuntimeError('Production requires PostgreSQL via DATABASE_URL, not SQLite.')

if not SUNFISH_PRODUCTION_IDENTITY_VERIFIED:
    raise RuntimeError(
        'Production startup blocked: SUNFISH_PRODUCTION_IDENTITY_VERIFIED must be True '
        'after owner verifies domain, phone, WhatsApp, email, and launch point.'
    )

_identity_blob = ' '.join([
    SITE_DOMAIN,
    SITE_URL,
    SUNFISH_PHONE_DISPLAY,
    SUNFISH_PHONE_E164,
    SUNFISH_WHATSAPP_DIGITS,
    SUNFISH_EMAIL,
]).lower()

if 'invalid' in _identity_blob or '254700000000' in _identity_blob or 'localhost' in _identity_blob:
    raise RuntimeError('Production startup blocked: placeholder staging identity values detected.')

for _sig in FORBIDDEN_SISTER_BRAND_SIGNATURES:
    if _sig in _identity_blob:
        raise RuntimeError(f'Production startup blocked: prohibited sister-brand signature "{_sig}" detected.')

SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_SSL_REDIRECT = config('SECURE_SSL_REDIRECT', default=True, cast=bool)
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = config('SECURE_HSTS_SECONDS', default=31536000, cast=int)
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
