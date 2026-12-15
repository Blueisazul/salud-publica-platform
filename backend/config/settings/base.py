"""Configuracion base compartida del backend Django + DRF de SANVIA.

Respeta ADR-02 (Django + DRF monolito modular), ADR-03 (PostgreSQL + PostGIS
como destino de integracion; SQLite reservado exclusivamente a pruebas locales
no espaciales), ADR-06 (17 entidades) y security-privacy-model.md.
"""

from __future__ import annotations

import os
from pathlib import Path
from urllib.parse import urlparse

BACKEND_DIR = Path(__file__).resolve().parents[2]
REPO_ROOT = BACKEND_DIR.parent

DEBUG = os.environ.get("DJANGO_DEBUG", "False").lower() == "true"

# Nunca incluir secretos de produccion en el repositorio.
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")

ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get("DJANGO_ALLOWED_HOSTS", "127.0.0.1,localhost").split(",")
    if host.strip()
]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    # Apps modulares de dominio SANVIA (ADR-02 / ADR-06)
    "apps.sources.apps.SourcesConfig",
    "apps.ingestion.apps.IngestionConfig",
    "apps.establishments.apps.EstablishmentsConfig",
    "apps.documents.apps.DocumentsConfig",
    "apps.validation.apps.ValidationConfig",
    "apps.audit.apps.AuditConfig",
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
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"


def build_database_config() -> dict:
    """Construye la configuracion de BD segun entorno.

    - Perfil `postgresql`: utiliza PostgreSQL (con soporte PostGIS en BD).
    - Perfil `sqlite`: exclusivamente desarrollo/pruebas locales no espaciales.
    """
    engine_choice = os.environ.get("SANVIA_DB_ENGINE", "sqlite").lower()
    if engine_choice == "postgresql":
        db_url = os.environ.get("SANVIA_POSTGIS_DATABASE_URL", "")
        if not db_url:
            raise RuntimeError(
                "SANVIA_DB_ENGINE=postgresql requiere definir SANVIA_POSTGIS_DATABASE_URL."
            )
        parsed = urlparse(db_url)
        return {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": parsed.path.lstrip("/"),
            "USER": parsed.username or "",
            "PASSWORD": parsed.password or "",
            "HOST": parsed.hostname or "127.0.0.1",
            "PORT": str(parsed.port or 5432),
            "CONN_MAX_AGE": 60,
        }

    sqlite_path = os.environ.get("SANVIA_SQLITE_PATH", str(BACKEND_DIR / "db.sqlite3"))
    return {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": sqlite_path,
    }


DATABASES = {"default": build_database_config()}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 12}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "es-pe"
TIME_ZONE = "America/Lima"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Django REST Framework (ADR-02 / ux-ui-and-api-contracts.md)
# Politica de minimo privilegio: lectura publica solo en endpoints explicitamente
# autorizados; ninguna escritura anonima.
REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",
    ],
    "DEFAULT_PARSER_CLASSES": [
        "rest_framework.parsers.JSONParser",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAdminUser",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 20,
    "DEFAULT_THROTTLE_RATES": {
        # Referencia de diseno (ux-ui-and-api-contracts.md §5.3): 60 req/min por IP.
        # Nota: sobre LocMemCache el contador es por proceso; en produccion debe
        # respaldarse con rate limiting en proxy/edge o cache compartida.
        "establishments_public": os.environ.get(
            "SANVIA_ESTABLISHMENTS_THROTTLE_RATE",
            "60/min",
        ),
        "documents_public": os.environ.get(
            "SANVIA_DOCUMENTS_THROTTLE_RATE",
            "60/min",
        ),
    },
    "UNAUTHENTICATED_USER": None,
}

# Seguridad base (security-privacy-model.md)
X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"

# Identificador transparente para conectores HTTP (ADR-09)
SANVIA_CONNECTOR_USER_AGENT = os.environ.get(
    "SANVIA_CONNECTOR_USER_AGENT",
    "SANVIA-Bot/0.1 (+https://github.com/Blueisazul/salud-publica-platform)",
)
SANVIA_ADMIN_URL = os.environ.get("SANVIA_ADMIN_URL", "admin/")

# Compuerta estricta de publicacion ciudadana (F4-02: obligatoriamente False)
SANVIA_PUBLIC_CATALOG_ENABLED = False
