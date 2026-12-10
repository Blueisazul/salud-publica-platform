"""Enrutamiento raiz del backend SANVIA (Fase F3).

En este bloque no se publican catalogos ciudadanos; solo se expone el endpoint
minimo de salud tecnica del servicio y el backoffice administrativo aislado.
"""

from django.conf import settings
from django.contrib import admin
from django.urls import path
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
]
