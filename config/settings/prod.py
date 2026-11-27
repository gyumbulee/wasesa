"""Production settings. Required environment variables are read without defaults on purpose:
the site refuses to start if they are missing, rather than running insecurely."""
from decouple import Csv, config

from .base import *  # noqa

DEBUG = False
SECRET_KEY = config("DJANGO_SECRET_KEY")  # required
ALLOWED_HOSTS = config("DJANGO_ALLOWED_HOSTS", cast=Csv())  # required, e.g. example.org,www.example.org
CSRF_TRUSTED_ORIGINS = config("DJANGO_CSRF_TRUSTED_ORIGINS", default="", cast=Csv())

# HTTPS hardening (set DJANGO_SSL=False only for a trial run without HTTPS).
_ssl = config("DJANGO_SSL", default=True, cast=bool)
SECURE_SSL_REDIRECT = _ssl
SESSION_COOKIE_SECURE = _ssl
CSRF_COOKIE_SECURE = _ssl
SECURE_HSTS_SECONDS = config("DJANGO_HSTS_SECONDS", default=3600, cast=int) if _ssl else 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = _ssl
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"
if config("DJANGO_BEHIND_PROXY", default=False, cast=bool):
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
