"""Enrutamiento de la API de consulta del directorio de establecimientos (F4-04)."""

from __future__ import annotations

from django.urls import re_path

from apps.establishments.api_views import (
    EstablishmentDetailAPIView,
    EstablishmentListAPIView,
    EstablishmentLocationsAPIView,
)

urlpatterns = [
    re_path(r"^establishments/?$", EstablishmentListAPIView.as_view(), name="api-v1-establishments-list"),
    re_path(
        r"^establishments/locations/?$",
        EstablishmentLocationsAPIView.as_view(),
        name="api-v1-establishments-locations",
    ),
    re_path(
        r"^establishments/(?P<cod_ipress>[^/]+)/?$",
        EstablishmentDetailAPIView.as_view(),
        name="api-v1-establishments-detail",
    ),
]
