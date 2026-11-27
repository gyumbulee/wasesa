"""Base settings for WASESA. Environment-driven so PostgreSQL is a config change."""
from pathlib import Path

from decouple import Csv, config

BASE_DIR = Path(__file__).resolve().parent.parent.parent

SECRET_KEY = config("DJANGO_SECRET_KEY", default="dev-only-insecure-key-change-me")
DEBUG = config("DJANGO_DEBUG", default=False, cast=bool)
ALLOWED_HOSTS = config("DJANGO_ALLOWED_HOSTS", default="localhost,127.0.0.1", cast=Csv())

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
    # Local apps
    "apps.core",
    "apps.members",
    "apps.leadership",
    "apps.elections",
    "apps.announcements",
    "apps.events",
    "apps.contact",
    "apps.dashboard",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apps.core.context_processors.site_settings",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# --- Database: SQLite by default, PostgreSQL via DB_ENGINE=postgres ---
if config("DB_ENGINE", default="sqlite") == "postgres":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": config("DB_NAME", default="wasesa"),
            "USER": config("DB_USER", default=""),
            "PASSWORD": config("DB_PASSWORD", default=""),
            "HOST": config("DB_HOST", default="localhost"),
            "PORT": config("DB_PORT", default="5432"),
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-gb"
TIME_ZONE = "Africa/Lagos"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- WASESA site-level configuration (placeholders until officially confirmed) ---
SITE_NAME = "WASESA"
SITE_FULL_NAME = "Wase Students Association"
SITE_TAGLINE = "United students of Wase, across every campus in Nigeria."
# Set these only when official details are supplied. Never invent them.
OFFICE_LATITUDE = config("OFFICE_LATITUDE", default="") or None
OFFICE_LONGITUDE = config("OFFICE_LONGITUDE", default="") or None

# Demo fixtures live in /fixtures (loaded by `python manage.py seed_demo`)
FIXTURE_DIRS = [BASE_DIR / "fixtures"]

# --- Public contact details: leave blank until officially confirmed (never invent) ---
CONTACT_PHONE = config("CONTACT_PHONE", default="")
CONTACT_EMAIL = config("CONTACT_EMAIL", default="")
CONTACT_ADDRESS = config("CONTACT_ADDRESS", default="")
SOCIAL_LINKS = {
    "Facebook": config("SOCIAL_FACEBOOK", default=""),
    "X (Twitter)": config("SOCIAL_X", default=""),
    "Instagram": config("SOCIAL_INSTAGRAM", default=""),
    "WhatsApp": config("SOCIAL_WHATSAPP", default=""),
}

# --- Admin portal (/portal/) ---
LOGIN_URL = "portal:login"
LOGIN_REDIRECT_URL = "portal:overview"
LOGOUT_REDIRECT_URL = "core:home"
