"""Development settings for Sunfish Boat Rides Naivasha."""
from .base import *  # noqa: F401, F403

ENVIRONMENT = 'development'
DEBUG = True
ALLOW_INDEXING = False
EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'
