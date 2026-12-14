"""Manejo uniforme de errores RFC 7807 (application/problem+json) y throttling DRF (F4-04)."""

from __future__ import annotations

import math
from typing import Any

from django.conf import settings
from django.http import Http404
from rest_framework import status
from rest_framework.exceptions import APIException, MethodNotAllowed, NotFound, Throttled, ValidationError
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework.views import exception_handler as drf_default_exception_handler

PROBLEM_CONTENT_TYPE = "application/problem+json"


class ApiProblemError(APIException):
    """Excepcion estructurada RFC 7807 para la API publica de solo lectura."""

    def __init__(
        self,
        *,
        status_code: int,
        problem_type: str,
        title: str,
        detail: str,
        errors: list[dict[str, Any]] | None = None,
    ) -> None:
        super().__init__(detail=detail)
        self.status_code = status_code
        self.problem_type = problem_type
        self.title = title
        self.problem_detail = detail
        self.problem_errors = errors or []


class EstablishmentsPublicAnonThrottle(AnonRateThrottle):
    """Limite proporcional por IP para /api/v1/establishments* (referencia: 60/min).

    Limitacion documentada: utiliza la cache configurada en Django (por defecto
    LocMemCache por proceso en entorno local). En produccion debe complementarse
    con rate limiting en proxy/edge (Cloudflare/Render) y/o cache compartida.
    """

    scope = "establishments_public"


def build_problem_response(
    *,
    status_code: int,
    problem_type: str,
    title: str,
    detail: str,
    errors: list[dict[str, Any]] | None = None,
    headers: dict[str, str] | None = None,
) -> Response:
    payload = {
        "type": problem_type,
        "title": title,
        "status": status_code,
        "detail": detail,
        "errors": errors or [],
    }
    resp = Response(
        payload,
        status=status_code,
        headers=headers,
        content_type=PROBLEM_CONTENT_TYPE,
    )
    return resp


def public_catalog_disabled_response() -> Response:
    """Respuesta segura 503 RFC 7807 cuando SANVIA_PUBLIC_CATALOG_ENABLED=False."""
    return build_problem_response(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        problem_type="https://sanvia.pe/problems/public-catalog-disabled",
        title="Catalogo publico no habilitado",
        detail=(
            "El catalogo publico de establecimientos de SANVIA se encuentra "
            "deshabilitado en esta etapa."
        ),
        errors=[],
        headers={"Cache-Control": "no-store"},
    )


def rfc7807_exception_handler(exc: Exception, context: dict[str, Any]) -> Response:
    """Convierte excepciones DRF e internas en respuestas RFC 7807 sin fugas de servidor."""
    if isinstance(exc, ApiProblemError):
        return build_problem_response(
            status_code=exc.status_code,
            problem_type=exc.problem_type,
            title=exc.title,
            detail=exc.problem_detail,
            errors=exc.problem_errors,
        )

    if isinstance(exc, Throttled):
        headers: dict[str, str] = {}
        wait_seconds = exc.wait
        if wait_seconds is not None:
            headers["Retry-After"] = str(max(1, int(math.ceil(wait_seconds))))
        return build_problem_response(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            problem_type="https://sanvia.pe/problems/rate-limit-exceeded",
            title="Limite de solicitudes excedido",
            detail="Has superado el limite de solicitudes permitido. Intenta nuevamente mas tarde.",
            errors=[],
            headers=headers,
        )

    if isinstance(exc, (Http404, NotFound)):
        return build_problem_response(
            status_code=status.HTTP_404_NOT_FOUND,
            problem_type="https://sanvia.pe/problems/not-found",
            title="Recurso no encontrado",
            detail="El establecimiento solicitado no existe o no esta disponible en el catalogo publico.",
            errors=[],
        )

    if isinstance(exc, MethodNotAllowed):
        return build_problem_response(
            status_code=status.HTTP_405_METHOD_NOT_ALLOWED,
            problem_type="https://sanvia.pe/problems/method-not-allowed",
            title="Metodo HTTP no permitido",
            detail="Los endpoints publicos de SANVIA admiten unicamente solicitudes de lectura (GET).",
            errors=[],
        )

    if isinstance(exc, ValidationError):
        return build_problem_response(
            status_code=status.HTTP_400_BAD_REQUEST,
            problem_type="https://sanvia.pe/problems/invalid-parameters",
            title="Parametros de consulta invalidos",
            detail="Uno o mas parametros de la consulta no cumplen el formato permitido.",
            errors=[{"detail": str(exc.detail)}],
        )

    drf_resp = drf_default_exception_handler(exc, context)
    if drf_resp is not None:
        code = drf_resp.status_code
        detail_msg = "No fue posible procesar la solicitud."
        if isinstance(drf_resp.data, dict) and "detail" in drf_resp.data:
            detail_msg = str(drf_resp.data["detail"])
        return build_problem_response(
            status_code=code,
            problem_type=f"https://sanvia.pe/problems/http-{code}",
            title=f"Error HTTP {code}",
            detail=detail_msg,
            errors=[],
        )

    # Error 500 saneado: nunca exponer trazas, SQL, rutas locales ni excepciones internas
    return build_problem_response(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        problem_type="https://sanvia.pe/problems/internal-error",
        title="Error interno del servidor",
        detail=(
            "Ocurrio un error interno inesperado al procesar la consulta."
            if not getattr(settings, "DEBUG", False)
            else "Ocurrio un error interno inesperado al procesar la consulta."
        ),
        errors=[],
    )
