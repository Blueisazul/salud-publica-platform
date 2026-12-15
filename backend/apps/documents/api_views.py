"""Vistas DRF de solo lectura para la API de biblioteca documental y normativa (F5).

Endpoints implementados (ux-ui-and-api-contracts.md §4.4–§4.5):
- GET /api/v1/documents
- GET /api/v1/documents/{id}

Salvaguardas:
- Mientras `settings.SANVIA_PUBLIC_CATALOG_ENABLED` sea `False`, devuelven
  `503 Service Unavailable` (RFC 7807) sin ejecutar consultas SQL.
- Solo lectura (`GET`, `HEAD`, `OPTIONS`), lista blanca estricta, throttling 60/min
  y cabecera `X-Robots-Tag: noindex` en documentos `SUSTITUIDO` (ADR-11 Opcion 1).
"""

from __future__ import annotations

import math

from django.conf import settings
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework.views import APIView

from apps.documents.api_queries import (
    filter_and_sort_documents,
    get_public_documents_queryset,
    parse_document_list_params,
)
from apps.documents.api_serializers import DocumentDetailSerializer, DocumentListItemSerializer
from apps.establishments.api_exceptions import (
    ApiProblemError,
    public_catalog_disabled_response,
    rfc7807_exception_handler,
)

PUBLIC_CACHE_CONTROL = "public, max-age=300, stale-while-revalidate=3600"


class DocumentsPublicAnonThrottle(AnonRateThrottle):
    """Throttling anonimo para endpoints publicos de biblioteca normativa (60/min)."""

    scope = "documents_public"


class DocumentPublicBaseAPIView(APIView):
    authentication_classes: list = []
    permission_classes = [AllowAny]
    throttle_classes = [DocumentsPublicAnonThrottle]
    http_method_names = ["get", "head", "options"]

    def get_exception_handler(self):
        return rfc7807_exception_handler

    def _guard_public_catalog(self) -> Response | None:
        if not bool(getattr(settings, "SANVIA_PUBLIC_CATALOG_ENABLED", False)):
            return public_catalog_disabled_response()
        return None


class DocumentListAPIView(DocumentPublicBaseAPIView):
    """GET /api/v1/documents — Busqueda paginada de documentos normativos aprobados."""

    def get(self, request: Request) -> Response:
        blocked = self._guard_public_catalog()
        if blocked is not None:
            return blocked

        params = parse_document_list_params(request.query_params)
        qs = filter_and_sort_documents(params)

        total = qs.count()
        total_pages = math.ceil(total / params.page_size) if total > 0 else 0
        offset = (params.page - 1) * params.page_size
        page_items = list(qs[offset : offset + params.page_size])

        serializer = DocumentListItemSerializer(page_items, many=True)
        return Response(
            {
                "meta": {
                    "total": total,
                    "page": params.page,
                    "page_size": params.page_size,
                    "total_pages": total_pages,
                    "include_superseded": params.include_superseded,
                },
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
            headers={"Cache-Control": PUBLIC_CACHE_CONTROL},
        )


class DocumentDetailAPIView(DocumentPublicBaseAPIView):
    """GET /api/v1/documents/{id} — Ficha documental publica o historica (SUSTITUIDO)."""

    def get(self, request: Request, document_id: str) -> Response:
        blocked = self._guard_public_catalog()
        if blocked is not None:
            return blocked

        if not document_id.isdigit() or int(document_id) <= 0:
            raise ApiProblemError(
                status_code=status.HTTP_400_BAD_REQUEST,
                problem_type="https://sanvia.pe/problems/invalid-parameters",
                title="Identificador documental invalido",
                detail="El identificador del documento debe ser un entero positivo.",
                errors=[{"field": "id", "message": "Debe ser un numero entero positivo."}],
            )

        doc = (
            get_public_documents_queryset(include_superseded=True, detailed=True)
            .filter(pk=int(document_id))
            .first()
        )
        if doc is None:
            raise ApiProblemError(
                status_code=status.HTTP_404_NOT_FOUND,
                problem_type="https://sanvia.pe/problems/not-found",
                title="Documento normativo no encontrado",
                detail=f"No existe un documento publicable con identificador '{document_id}'.",
            )

        headers = {"Cache-Control": PUBLIC_CACHE_CONTROL}
        if doc.requires_noindex:
            headers["X-Robots-Tag"] = "noindex"

        serializer = DocumentDetailSerializer(doc)
        return Response(
            {"data": serializer.data},
            status=status.HTTP_200_OK,
            headers=headers,
        )
