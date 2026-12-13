"""Vistas DRF de solo lectura para la API del directorio de establecimientos (F4-04).

Endpoints implementados (ux-ui-and-api-contracts.md §4.1–§4.3):
- GET /api/v1/establishments
- GET /api/v1/establishments/{cod_ipress}
- GET /api/v1/establishments/locations

Salvaguarda obligatoria:
- Mientras `settings.SANVIA_PUBLIC_CATALOG_ENABLED` sea `False`, todos los
  endpoints devuelven 503 RFC 7807 sin ejecutar consultas ni revelar datos.
"""

from __future__ import annotations

import math

from django.conf import settings
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.establishments.api_exceptions import (
    ApiProblemError,
    EstablishmentsPublicAnonThrottle,
    public_catalog_disabled_response,
    rfc7807_exception_handler,
)
from apps.establishments.api_queries import (
    filter_and_sort_establishments,
    get_public_establishments_queryset,
    parse_list_query_params,
    parse_locations_query_params,
    query_mappable_locations,
    validate_cod_ipress,
)
from apps.establishments.api_serializers import (
    EstablishmentDetailSerializer,
    EstablishmentListItemSerializer,
    serialize_geojson_feature,
)

PUBLIC_CACHE_CONTROL = "public, max-age=300, stale-while-revalidate=3600"


class EstablishmentPublicBaseAPIView(APIView):
    """Base de solo lectura con feature flag estricto, throttling DRF y errores RFC 7807."""

    authentication_classes: list = []
    permission_classes = [AllowAny]
    throttle_classes = [EstablishmentsPublicAnonThrottle]
    http_method_names = ["get", "head", "options"]

    def get_exception_handler(self):
        return rfc7807_exception_handler

    def initial(self, request: Request, *args, **kwargs) -> None:
        super().initial(request, *args, **kwargs)

    def _guard_public_catalog(self) -> Response | None:
        if not bool(getattr(settings, "SANVIA_PUBLIC_CATALOG_ENABLED", False)):
            return public_catalog_disabled_response()
        return None


class EstablishmentListAPIView(EstablishmentPublicBaseAPIView):
    """GET /api/v1/establishments — Busqueda paginada con filtros territoriales y lista blanca."""

    def get(self, request: Request) -> Response:
        blocked = self._guard_public_catalog()
        if blocked is not None:
            return blocked

        params = parse_list_query_params(request.query_params)
        qs = filter_and_sort_establishments(params)

        total = qs.count()
        total_pages = math.ceil(total / params.page_size) if total > 0 else 0
        offset = (params.page - 1) * params.page_size
        page_items = list(qs[offset : offset + params.page_size])

        serializer = EstablishmentListItemSerializer(page_items, many=True)
        return Response(
            {
                "meta": {
                    "total": total,
                    "page": params.page,
                    "page_size": params.page_size,
                    "total_pages": total_pages,
                },
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
            headers={"Cache-Control": PUBLIC_CACHE_CONTROL},
        )


class EstablishmentDetailAPIView(EstablishmentPublicBaseAPIView):
    """GET /api/v1/establishments/{cod_ipress} — Ficha publica de una IPRESS."""

    def get(self, request: Request, cod_ipress: str) -> Response:
        blocked = self._guard_public_catalog()
        if blocked is not None:
            return blocked

        valid_cod = validate_cod_ipress(cod_ipress)
        establishment = get_public_establishments_queryset().filter(cod_ipress=valid_cod).first()
        if establishment is None:
            raise ApiProblemError(
                status_code=status.HTTP_404_NOT_FOUND,
                problem_type="https://sanvia.pe/problems/not-found",
                title="Establecimiento no encontrado",
                detail=(
                    f"No existe un establecimiento activo y publicable con codigo "
                    f"COD_IPRESS '{valid_cod}'."
                ),
            )

        serializer = EstablishmentDetailSerializer(establishment)
        return Response(
            {"data": serializer.data},
            status=status.HTTP_200_OK,
            headers={"Cache-Control": PUBLIC_CACHE_CONTROL},
        )


class EstablishmentLocationsAPIView(EstablishmentPublicBaseAPIView):
    """GET /api/v1/establishments/locations — GeoJSON ligero de ubicaciones mapeables."""

    def get(self, request: Request) -> Response:
        blocked = self._guard_public_catalog()
        if blocked is not None:
            return blocked

        params = parse_locations_query_params(request.query_params)
        items, total_mapped, unmapped_matching_count = query_mappable_locations(params)

        features = []
        for obj in items:
            feat = serialize_geojson_feature(obj)
            if feat is not None:
                features.append(feat)

        return Response(
            {
                "type": "FeatureCollection",
                "meta": {
                    "mapped_count": len(features),
                    "total_mapped_matching": total_mapped,
                    "unmapped_matching_count": unmapped_matching_count,
                    "limit": params.limit,
                    "truncated": total_mapped > len(features),
                    "crs": "EPSG:4326",
                },
                "features": features,
            },
            status=status.HTTP_200_OK,
            headers={"Cache-Control": PUBLIC_CACHE_CONTROL},
        )
