"""Base Django settings for Sunfish Boat Rides Naivasha (modular monolith, v2.0)."""
from pathlib import Path
import hashlib
import re
from decouple import config, Csv
import dj_database_url

BASE_DIR = Path(__file__).resolve().parent.parent.parent

ENVIRONMENT = config('ENVIRONMENT', default='development')
DEBUG = config('DEBUG', default=False, cast=bool)
SECRET_KEY = config('SECRET_KEY', default='sunfish-dev-only-insecure-key-replace-in-production-51234987')

# Strict ALLOWED_HOSTS — never inject '*' wildcard
ALLOWED_HOSTS = [
    h.strip()
    for h in config('ALLOWED_HOSTS', default='localhost,127.0.0.1,testserver', cast=Csv())
    if h.strip() and h.strip() != '*'
]

CSRF_TRUSTED_ORIGINS = [
    o.strip()
    for o in config('CSRF_TRUSTED_ORIGINS', default='http://localhost:8000,http://127.0.0.1:8000', cast=Csv())
    if o.strip()
]

ALLOW_INDEXING = config('ALLOW_INDEXING', default=False, cast=bool)

SITE_DOMAIN = config('SITE_DOMAIN', default='localhost:8000').strip().rstrip('/')
SITE_URL = config('SITE_URL', default=f'http://{SITE_DOMAIN}').strip().rstrip('/')

# Single Brand Identity Defaults (Dev/Staging synthetic defaults; production requires verified values)
SITE_OFFICIAL_NAME = 'Sunfish Boat Rides Naivasha'
SITE_SHORT_NAME = 'Sunfish'
SITE_WORDMARK = 'sunfish.'
SITE_DESCRIPTOR = 'BOAT RIDES NAIVASHA'

SUNFISH_PRODUCTION_IDENTITY_VERIFIED = config('SUNFISH_PRODUCTION_IDENTITY_VERIFIED', default=False, cast=bool)
SUNFISH_PHONE_DISPLAY = config('SUNFISH_PHONE_DISPLAY', default='+254 742 410 325')
SUNFISH_PHONE_E164 = config('SUNFISH_PHONE_E164', default='+254742410325')
SUNFISH_WHATSAPP_DIGITS = config('SUNFISH_WHATSAPP_DIGITS', default='254742410325')
SUNFISH_EMAIL = config('SUNFISH_EMAIL', default='reservations@sunfish-staging.invalid')
SUNFISH_OPS_ALERT_EMAIL = config('SUNFISH_OPS_ALERT_EMAIL', default='ops@sunfish-staging.invalid')

# Prohibited sister-brand signatures that must NEVER appear in Sunfish production config
FORBIDDEN_SISTER_BRAND_SIGNATURES = (
    'novaboatridesnaivasha',
    'novaboatrider',
    '254701215295',
    '0701215295',
    'velaboatridesnaivasha',
    '254743246291',
    '0743246291',
    'salambo',
    'captain-peninah',
    'captain-kennedy',
    'aizo gateru',
    'josphat muriuki',
)

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sitemaps',

    # Sunfish Boat Rides Naivasha Modular Monolith
    'apps.core.apps.CoreConfig',
    'apps.catalogue.apps.CatalogueConfig',
    'apps.pricing.apps.PricingConfig',
    'apps.partners.apps.PartnersConfig',
    'apps.bookings.apps.BookingsConfig',
    'apps.editorial.apps.EditorialConfig',
    'apps.seo.apps.SeoConfig',
    'apps.syntra.apps.SyntraConfig',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.middleware.gzip.GZipMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'apps.core.middleware.RequestIDAndSecurityHeadersMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'apps.core.middleware.AttributionMiddleware',
    'django.middleware.locale.LocaleMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'apps.seo.middleware.RedirectMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'django.template.context_processors.i18n',
                'apps.core.context_processors.sunfish_context',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'
ASGI_APPLICATION = 'config.asgi.application'

# Database: PostgreSQL via DATABASE_URL (dev.py provides isolated SQLite fallback only when DATABASE_URL is unset)
_db_url = config('DATABASE_URL', default='')
if _db_url:
    DATABASES = {'default': dj_database_url.parse(_db_url, conn_max_age=60)}
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en'
LANGUAGES = [
    ('en', 'English'),
    ('sw', 'Kiswahili'),
    ('de', 'Deutsch'),
    ('fr', 'Français'),
    ('es', 'Español'),
    ('it', 'Italiano'),
    ('pt', 'Português'),
    ('nl', 'Nederlands'),
    ('zh-hans', '中文 (简体)'),
    ('ar', 'العربية'),
]
LOCALE_PATHS = [BASE_DIR / 'locale']
TIME_ZONE = 'Africa/Nairobi'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

_HAS_MANIFEST = (STATIC_ROOT / 'staticfiles.json').exists()
STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {
        'BACKEND': (
            'whitenoise.storage.CompressedManifestStaticFilesStorage'
            if _HAS_MANIFEST and not DEBUG
            else 'django.contrib.staticfiles.storage.StaticFilesStorage'
        ),
    },
}
WHITENOISE_MAX_AGE = 31536000
WHITENOISE_MANIFEST_STRICT = False

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

LOGIN_URL = '/admin/login/'
LOGIN_REDIRECT_URL = '/staff/inbox/'
LOGOUT_REDIRECT_URL = '/'

# Security Defaults
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'
SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'
CSRF_COOKIE_SAMESITE = 'Lax'

# Feature Flags (independently toggleable without breaking direct native WhatsApp)
SUNFISH_FEATURES = {
    'GUIDED_PLANNER': config('FF_GUIDED_PLANNER', default=True, cast=bool),
    'PREMIUM_MOTION': config('FF_PREMIUM_MOTION', default=True, cast=bool),
    'B2B_AGENCY_PAGE': config('FF_B2B_AGENCY_PAGE', default=True, cast=bool),
    'PARTNER_WORKSPACE': config('FF_PARTNER_WORKSPACE', default=False, cast=bool),
    'CAPACITY_HOLDS': config('FF_CAPACITY_HOLDS', default=False, cast=bool),
    'ONLINE_PAYMENTS': config('FF_ONLINE_PAYMENTS', default=False, cast=bool),
    'SYNTRA_ASSISTANT': config('FF_SYNTRA_ASSISTANT', default=False, cast=bool),
}

# SLA Pilot Thresholds (configurable minutes)
SLA_ACK_ESCALATE_MINUTES = config('SLA_ACK_ESCALATE_MINUTES', default=5, cast=int)
SLA_FIRST_REPLY_ESCALATE_MINUTES = config('SLA_FIRST_REPLY_ESCALATE_MINUTES', default=15, cast=int)

# Asset Cache-Busting Version
def compute_asset_version() -> str:
    paths = [
        BASE_DIR / 'static/css/sunfish-bundle.min.css',
        BASE_DIR / 'static/css/tokens.css',
        BASE_DIR / 'static/css/electric.css',
        BASE_DIR / 'static/js/sunfish-bundle.min.js',
        BASE_DIR / 'static/js/sunfish.js',
        BASE_DIR / 'static/js/sunfish-motion.min.js',
    ]
    raw = b''.join(p.read_bytes() for p in paths if p.exists()) or b'sunfish-v2'
    return hashlib.sha256(raw).hexdigest()[:12]

SUNFISH_ASSET_VERSION = compute_asset_version()

# Redacted Logging Formatter (never log PII phone/email in structured logs)
class RedactingFilter:
    PHONE_RE = re.compile(r'(?:\+?\d[\d\s\-()]{7,15}\d)')
    EMAIL_RE = re.compile(r'[\w.+-]+@[\w-]+\.[\w.-]+')

    def filter(self, record):
        if isinstance(record.msg, str):
            record.msg = self.EMAIL_RE.sub('[REDACTED_EMAIL]', record.msg)
            record.msg = self.PHONE_RE.sub('[REDACTED_PHONE]', record.msg)
        return True

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'filters': {
        'redact_pii': {'()': RedactingFilter},
    },
    'formatters': {
        'structured': {
            'format': '%(asctime)s level=%(levelname)s logger=%(name)s msg="%(message)s"',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'filters': ['redact_pii'],
            'formatter': 'structured',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
}

ADMIN_TITLE = 'Sunfish Boat Rides Naivasha Admin'
ADMIN_HEADER = 'Sunfish Boat Rides Naivasha'
ADMIN_INDEX_TITLE = 'Sunfish Operations & Reservations'
