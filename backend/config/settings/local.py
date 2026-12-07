"""Perfil de desarrollo local en Windows (sin servicios externos ni despliegues)."""

import os

from .base import *  # noqa: F401, F403

DEBUG = os.environ.get("DJANGO_DEBUG", "True").lower() == "true"

if not SECRET_KEY:
    # Clave efimera exclusiva para desarrollo local en loopback.
    SECRET_KEY = "sanvia-local-dev-only-not-for-production"
