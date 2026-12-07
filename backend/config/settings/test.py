"""Perfil determinista de pruebas automatizadas locales (logica no espacial).

Usa SQLite en memoria exclusivamente para validar logica no espacial, modelos
relacionales, conectores simulados, idempotencia y auditoria. No valida PostGIS,
PostgreSQL FTS, unaccent ni pg_trgm (ver backend/tests/integration_postgis/).
"""

from .base import *  # noqa: F401, F403

DEBUG = False
SECRET_KEY = "sanvia-test-suite-ephemeral-secret-key"
ALLOWED_HOSTS = ["127.0.0.1", "localhost", "testserver"]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]
