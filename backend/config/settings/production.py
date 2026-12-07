"""Plantilla de configuracion de produccion (NO desplegada en este bloque F3).

Exige variables de entorno reales y PostgreSQL + PostGIS (ADR-03 / ADR-08).
"""

import os

from .base import *  # noqa: F401, F403

DEBUG = False

if not SECRET_KEY or SECRET_KEY.startswith("replace-with"):
    raise RuntimeError("DJANGO_SECRET_KEY es obligatorio en produccion.")

if os.environ.get("SANVIA_DB_ENGINE", "").lower() != "postgresql":
    raise RuntimeError("Produccion requiere SANVIA_DB_ENGINE=postgresql (PostgreSQL + PostGIS).")

SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
