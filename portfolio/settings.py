"""Django settings. Domain configuration also drives the recovery worker and admin CLI."""
import base64
from pathlib import Path
from urllib.parse import parse_qsl, unquote, urlsplit

from app.core import Settings

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG = Settings.load()
SECRET_KEY = base64.urlsafe_b64encode(CONFIG.secret).decode()
DEBUG = False
# The portfolio middleware enforces the canonical production hostname on every request.
ALLOWED_HOSTS = ["*"]
ROOT_URLCONF = "portfolio.urls"
MIDDLEWARE = ["portfolio.middleware.PortfolioMiddleware"]
INSTALLED_APPS = ["portfolio"]
TEMPLATES = [{"BACKEND": "django.template.backends.django.DjangoTemplates",
              "DIRS": [BASE_DIR / "portfolio" / "templates"], "APP_DIRS": False}]
USE_TZ = True
TIME_ZONE = "UTC"
APPEND_SLASH = False
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
DATA_UPLOAD_MAX_MEMORY_SIZE = max(CONFIG.image_bytes, 524288)
FILE_UPLOAD_MAX_MEMORY_SIZE = 262144
LOGGING = {"version": 1, "disable_existing_loggers": False,
           "loggers": {"django.request": {"handlers": ["null"], "propagate": False}},
           "handlers": {"null": {"class": "logging.NullHandler"}}}

if CONFIG.database_url.startswith("sqlite:///"):
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3",
                             "NAME": CONFIG.database_url.removeprefix("sqlite:///")}}
else:
    db = urlsplit(CONFIG.database_url)
    DATABASES = {"default": {"ENGINE": "django.db.backends.postgresql",
        "NAME": unquote(db.path.lstrip("/")), "USER": unquote(db.username or ""),
        "PASSWORD": unquote(db.password or ""), "HOST": db.hostname, "PORT": db.port or 5432,
        "OPTIONS": dict(parse_qsl(db.query))}}
