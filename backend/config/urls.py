"""Enrutamiento raiz del backend SANVIA (Fases F3–F4).

Expone el endpoint tecnico de salud, el backoffice administrativo aislado y
los endpoints de consulta de solo lectura `/api/v1/establishments*` (F4-04),
estrictamente bloqueados (503 RFC 7807) mientras SANVIA_PUBLIC_CATALOG_ENABLED=False.
"""

from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthCheckView(APIView):
    """Endpoint tecnico de verificacion local del arranque Django + DRF."""

    permission_classes = [AllowAny]

    def get(self, request: Request) -> Response:
        return Response(
            {
                "service": "sanvia-backend",
                "phase": "F3",
                "status": "ok",
                "public_catalog_enabled": bool(settings.SANVIA_PUBLIC_CATALOG_ENABLED),
            }
        )


urlpatterns = [
    path(settings.SANVIA_ADMIN_URL, admin.site.urls),
    path("api/v1/health/", HealthCheckView.as_view(), name="api-v1-health"),
    path("api/v1/", include("apps.establishments.api_urls")),
    path("api/v1/", include("apps.documents.api_urls")),
]
