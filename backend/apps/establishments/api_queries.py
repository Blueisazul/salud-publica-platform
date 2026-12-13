"""Capa de consultas, validacion de parametros y filtrado espacial PostGIS (F4-04).

Reglas de gobernanza y rendimiento:
- Unico punto de entrada para consultas publicas (`get_public_establishments_queryset`):
  exige simultaneamente `operational_status=ACTIVO`, `editorial_status=PUBLICADO`
  e `is_publicly_visible=True` (cero bypass del flujo editorial).
- Evita N+1 mediante `select_related` + `Prefetch` de direccion/ubicacion vigente.
- En PostgreSQL + PostGIS aprovecha `sanvia_unaccent`, `to_tsvector('spanish', ...)`,
  `pg_trgm` y `geom_point && ST_MakeEnvelope(..., 4326)` sobre indice GiST parcial.
- Preserva ceros iniciales en UBIGEO y COD_IPRESS y mantiene `160109` en `NO_COVERAGE`.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from decimal import Decimal

from django.db import connection
from django.db.models import F, Prefetch, Q, QuerySet, Value
from django.db.models.expressions import RawSQL
from rest_framework import status

from apps.establishments.api_exceptions import ApiProblemError
from apps.establishments.models import (
    PERU_LAT_MAX,
    PERU_LAT_MIN,
    PERU_LON_MAX,
    PERU_LON_MIN,
    Address,
    Establishment,
    GeographicLocation,
    Organization,
)

COD_IPRESS_RE = re.compile(r"^\d{8}$")
DEPT_CODE_RE = re.compile(r"^\d{2}$")
PROV_CODE_RE = re.compile(r"^\d{4}$")
UBIGEO_CODE_RE = re.compile(r"^\d{6}$")

MAX_QUERY_LEN = 120
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100
DEFAULT_LOCATIONS_LIMIT = 500
MAX_LOCATIONS_LIMIT = 2000

ALLOWED_SECTORS = frozenset(choice[0] for choice in Organization.SectorType.choices)
ALLOWED_CONFIDENCE_STATES = frozenset(
    choice[0] for choice in GeographicLocation.ConfidenceState.choices
)
ALLOWED_SORTS = frozenset({"relevance", "name_asc", "name_desc", "category_asc"})
ALLOWED_CATEGORIES = frozenset(
    {
        "I-1",
        "I-2",
        "I-3",
        "I-4",
        "II-1",
        "II-2",
        "II-E",
        "III-1",
        "III-2",
        "III-E",
        "SIN_CATEGORIA",
    }
)


@dataclass(frozen=True)
class ListQueryParams:
    q: str = ""
    department_code: str = ""
    province_code: str = ""
    ubigeo: str = ""
    sector: str = ""
    organization: str = ""
    category: str = ""
    mappable_only: bool = False
    confidence_states: tuple[str, ...] = ()
    sort: str = "name_asc"
    page: int = 1
    page_size: int = DEFAULT_PAGE_SIZE


@dataclass(frozen=True)
class LocationsQueryParams:
    bbox: tuple[float, float, float, float] | None = None
    ubigeo: str = ""
    sector: str = ""
    category: str = ""
    q: str = ""
    limit: int = DEFAULT_LOCATIONS_LIMIT


def _raise_400(errors: list[dict[str, str]]) -> None:
    raise ApiProblemError(
        status_code=status.HTTP_400_BAD_REQUEST,
        problem_type="https://sanvia.pe/problems/invalid-parameters",
        title="Parametros de consulta invalidos",
        detail="Uno o mas parametros de la consulta no cumplen el formato permitido.",
        errors=errors,
    )


def _parse_bool(raw: str | None, *, field: str, errors: list[dict[str, str]]) -> bool:
    if raw is None or raw == "":
        return False
    val = raw.strip().lower()
    if val in {"true", "1", "yes"}:
        return True
    if val in {"false", "0", "no"}:
        return False
    errors.append({"field": field, "message": "Debe ser un valor booleano (true o false)."})
    return False


def _parse_int_range(
    raw: str | None,
    *,
    field: str,
    default: int,
    min_val: int,
    max_val: int,
    errors: list[dict[str, str]],
) -> int:
    if raw is None or raw == "":
        return default
    try:
        num = int(raw.strip())
    except ValueError:
        errors.append({"field": field, "message": "Debe ser un numero entero valido."})
        return default
    if num < min_val or num > max_val:
        errors.append(
            {
                "field": field,
                "message": f"Debe estar entre {min_val} y {max_val}.",
            }
        )
        return default
    return num


def _parse_bbox(
    raw: str | None, *, errors: list[dict[str, str]]
) -> tuple[float, float, float, float] | None:
    if raw is None or raw.strip() == "":
        return None
    parts = [p.strip() for p in raw.split(",")]
    if len(parts) != 4:
        errors.append(
            {
                "field": "bbox",
                "message": "Formato invalido; esperado: min_lon,min_lat,max_lon,max_lat.",
            }
        )
        return None
    try:
        min_lon, min_lat, max_lon, max_lat = [float(p) for p in parts]
    except ValueError:
        errors.append({"field": "bbox", "message": "Las coordenadas de bbox deben ser numericas."})
        return None

    if not all(math.isfinite(v) for v in (min_lon, min_lat, max_lon, max_lat)):
        errors.append({"field": "bbox", "message": "Las coordenadas de bbox deben ser finitas."})
        return None
    if min_lon >= max_lon or min_lat >= max_lat:
        errors.append(
            {
                "field": "bbox",
                "message": "bbox invalido: min_lon debe ser < max_lon y min_lat < max_lat.",
            }
        )
        return None

    peru_lon_min = float(PERU_LON_MIN)
    peru_lon_max = float(PERU_LON_MAX)
    peru_lat_min = float(PERU_LAT_MIN)
    peru_lat_max = float(PERU_LAT_MAX)
    if (
        min_lon < peru_lon_min
        or max_lon > peru_lon_max
        or min_lat < peru_lat_min
        or max_lat > peru_lat_max
    ):
        errors.append(
            {
                "field": "bbox",
                "message": (
                    f"bbox fuera de los limites territoriales aprobados de Peru "
                    f"(lon [{peru_lon_min}, {peru_lon_max}], lat [{peru_lat_min}, {peru_lat_max}])."
                ),
            }
        )
        return None
    return (min_lon, min_lat, max_lon, max_lat)


def validate_cod_ipress(raw: str) -> str:
    val = (raw or "").strip()
    if not COD_IPRESS_RE.match(val):
        _raise_400(
            [
                {
                    "field": "cod_ipress",
                    "message": "cod_ipress debe tener exactamente 8 digitos numericos (con ceros iniciales).",
                }
            ]
        )
    return val


def parse_list_query_params(query_params) -> ListQueryParams:
    errors: list[dict[str, str]] = []

    q = (query_params.get("q") or "").strip()
    if len(q) > MAX_QUERY_LEN:
        errors.append(
            {"field": "q", "message": f"Longitud maxima permitida: {MAX_QUERY_LEN} caracteres."}
        )

    dept = (query_params.get("department_code") or "").strip()
    if dept and not DEPT_CODE_RE.match(dept):
        errors.append({"field": "department_code", "message": "Debe tener exactamente 2 digitos."})

    prov = (query_params.get("province_code") or "").strip()
    if prov and not PROV_CODE_RE.match(prov):
        errors.append({"field": "province_code", "message": "Debe tener exactamente 4 digitos."})

    ubigeo = (query_params.get("ubigeo") or "").strip()
    if ubigeo and not UBIGEO_CODE_RE.match(ubigeo):
        errors.append({"field": "ubigeo", "message": "Debe tener exactamente 6 digitos."})

    sector = (query_params.get("sector") or "").strip().upper()
    if sector and sector not in ALLOWED_SECTORS:
        errors.append(
            {
                "field": "sector",
                "message": f"Sector invalido. Valores permitidos: {sorted(ALLOWED_SECTORS)}.",
            }
        )

    organization = (query_params.get("organization") or "").strip()
    if len(organization) > MAX_QUERY_LEN:
        errors.append(
            {
                "field": "organization",
                "message": f"Longitud maxima permitida: {MAX_QUERY_LEN} caracteres.",
            }
        )

    category_raw = (query_params.get("category") or "").strip().upper().replace(" ", "_")
    if category_raw and category_raw not in ALLOWED_CATEGORIES:
        errors.append(
            {
                "field": "category",
                "message": f"Categoria invalida. Valores permitidos: {sorted(ALLOWED_CATEGORIES)}.",
            }
        )

    mappable_only = _parse_bool(
        query_params.get("mappable_only"), field="mappable_only", errors=errors
    )

    raw_states = query_params.getlist("confidence_state") if hasattr(query_params, "getlist") else []
    parsed_states: list[str] = []
    for chunk in raw_states:
        for item in (chunk or "").split(","):
            token = item.strip().upper()
            if not token:
                continue
            if token not in ALLOWED_CONFIDENCE_STATES:
                errors.append(
                    {
                        "field": "confidence_state",
                        "message": f"Estado de confianza invalido: {token}.",
                    }
                )
            elif token not in parsed_states:
                parsed_states.append(token)

    default_sort = "relevance" if q else "name_asc"
    sort = (query_params.get("sort") or default_sort).strip().lower()
    if sort not in ALLOWED_SORTS:
        errors.append(
            {
                "field": "sort",
                "message": f"Orden invalido. Valores permitidos: {sorted(ALLOWED_SORTS)}.",
            }
        )

    page = _parse_int_range(
        query_params.get("page"),
        field="page",
        default=1,
        min_val=1,
        max_val=100000,
        errors=errors,
    )
    page_size = _parse_int_range(
        query_params.get("page_size"),
        field="page_size",
        default=DEFAULT_PAGE_SIZE,
        min_val=1,
        max_val=MAX_PAGE_SIZE,
        errors=errors,
    )

    if errors:
        _raise_400(errors)

    return ListQueryParams(
        q=q,
        department_code=dept,
        province_code=prov,
        ubigeo=ubigeo,
        sector=sector,
        organization=organization,
        category=category_raw,
        mappable_only=mappable_only,
        confidence_states=tuple(parsed_states),
        sort=sort,
        page=page,
        page_size=page_size,
    )


def parse_locations_query_params(query_params) -> LocationsQueryParams:
    errors: list[dict[str, str]] = []

    bbox = _parse_bbox(query_params.get("bbox"), errors=errors)

    ubigeo = (query_params.get("ubigeo") or "").strip()
    if ubigeo and not UBIGEO_CODE_RE.match(ubigeo):
        errors.append({"field": "ubigeo", "message": "Debe tener exactamente 6 digitos."})

    sector = (query_params.get("sector") or "").strip().upper()
    if sector and sector not in ALLOWED_SECTORS:
        errors.append(
            {
                "field": "sector",
                "message": f"Sector invalido. Valores permitidos: {sorted(ALLOWED_SECTORS)}.",
            }
        )

    category_raw = (query_params.get("category") or "").strip().upper().replace(" ", "_")
    if category_raw and category_raw not in ALLOWED_CATEGORIES:
        errors.append(
            {
                "field": "category",
                "message": f"Categoria invalida. Valores permitidos: {sorted(ALLOWED_CATEGORIES)}.",
            }
        )

    q = (query_params.get("q") or "").strip()
    if len(q) > MAX_QUERY_LEN:
        errors.append(
            {"field": "q", "message": f"Longitud maxima permitida: {MAX_QUERY_LEN} caracteres."}
        )

    limit = _parse_int_range(
        query_params.get("limit"),
        field="limit",
        default=DEFAULT_LOCATIONS_LIMIT,
        min_val=1,
        max_val=MAX_LOCATIONS_LIMIT,
        errors=errors,
    )

    if errors:
        _raise_400(errors)

    return LocationsQueryParams(
        bbox=bbox,
        ubigeo=ubigeo,
        sector=sector,
        category=category_raw,
        q=q,
        limit=limit,
    )


def get_public_establishments_queryset() -> QuerySet[Establishment]:
    """Queryset base unico y obligatorio para toda consulta publica de establecimientos.

    Exige simultaneamente:
    - operational_status = ACTIVO
    - editorial_status = PUBLICADO
    - is_publicly_visible = True
    """
    return (
        Establishment.objects.filter(
            operational_status=Establishment.OperationalStatus.ACTIVO,
            editorial_status=Establishment.EditorialStatus.PUBLICADO,
            is_publicly_visible=True,
        )
        .select_related(
            "source",
            "establishment_type",
            "organization",
            "primary_evidence",
            "primary_evidence__ingestion_run",
            "primary_evidence__ingestion_run__source_resource",
        )
        .prefetch_related(
            Prefetch(
                "addresses",
                queryset=Address.objects.filter(is_current=True).select_related(
                    "administrative_area",
                    "administrative_area__parent",
                    "administrative_area__parent__parent",
                ),
                to_attr="prefetched_current_addresses",
            ),
            Prefetch(
                "locations",
                queryset=GeographicLocation.objects.filter(is_current=True),
                to_attr="prefetched_current_locations",
            ),
        )
    )


def _apply_common_filters(
    qs: QuerySet[Establishment],
    *,
    q: str = "",
    department_code: str = "",
    province_code: str = "",
    ubigeo: str = "",
    sector: str = "",
    organization: str = "",
    category: str = "",
    mappable_only: bool = False,
    confidence_states: tuple[str, ...] = (),
) -> QuerySet[Establishment]:
    if department_code:
        qs = qs.filter(
            Q(
                addresses__is_current=True,
                addresses__administrative_area__ubigeo_code__startswith=department_code,
            )
            | Q(addresses__is_current=True, addresses__ubigeo_raw__startswith=department_code)
        )
    if province_code:
        qs = qs.filter(
            Q(
                addresses__is_current=True,
                addresses__administrative_area__ubigeo_code__startswith=province_code,
            )
            | Q(addresses__is_current=True, addresses__ubigeo_raw__startswith=province_code)
        )
    if ubigeo:
        qs = qs.filter(
            Q(addresses__is_current=True, addresses__administrative_area__ubigeo_code=ubigeo)
            | Q(addresses__is_current=True, addresses__ubigeo_raw=ubigeo)
        )
    if sector:
        qs = qs.filter(organization__sector_type=sector)
    if organization:
        qs = qs.filter(
            Q(organization__short_name__iexact=organization)
            | Q(organization__name__icontains=organization)
        )
    if category:
        if category == "SIN_CATEGORIA":
            qs = qs.filter(
                Q(establishment_type__category_code__iexact="SIN CATEGORIA")
                | Q(establishment_type__category_code__iexact="SIN_CATEGORIA")
                | Q(establishment_type__category_code="")
            )
        else:
            qs = qs.filter(establishment_type__category_code__iexact=category)

    if mappable_only:
        qs = qs.filter(
            locations__is_current=True,
            locations__is_mappable=True,
            locations__confidence_state__in=list(GeographicLocation.MAPPABLE_CONFIDENCE_STATES),
            locations__crosses_ubigeo=False,
        )
    if confidence_states:
        qs = qs.filter(
            locations__is_current=True,
            locations__confidence_state__in=list(confidence_states),
        )

    if q:
        qs = _apply_text_search(qs, q)

    return qs.distinct()


def _apply_text_search(qs: QuerySet[Establishment], q: str) -> QuerySet[Establishment]:
    """Aplica busqueda textual compatible con PostgreSQL (unaccent+FTS+pg_trgm) y SQLite."""
    if connection.vendor == "postgresql":
        # Usa la funcion inmutable sanvia_unaccent y los indices GIN FTS/trgm de ADR-05
        # cuando estan disponibles en PostgreSQL real.
        fts_or_trgm_sql = (
            "(to_tsvector('spanish', sanvia_unaccent(coalesce(establishments_establishment.name, ''))) "
            "@@ plainto_tsquery('spanish', sanvia_unaccent(%s)) "
            "OR sanvia_unaccent(coalesce(establishments_establishment.name, '')) ILIKE ('%%' || sanvia_unaccent(%s) || '%%') "
            "OR similarity(sanvia_unaccent(coalesce(establishments_establishment.name, '')), sanvia_unaccent(%s)) >= 0.25)"
        )
        rank_sql = (
            "(CASE WHEN establishments_establishment.cod_ipress = %s THEN 10.0 ELSE 0.0 END "
            "+ ts_rank(to_tsvector('spanish', sanvia_unaccent(coalesce(establishments_establishment.name, ''))), "
            "plainto_tsquery('spanish', sanvia_unaccent(%s))) * 2.0 "
            "+ similarity(sanvia_unaccent(coalesce(establishments_establishment.name, '')), sanvia_unaccent(%s)))"
        )
        qs = qs.annotate(
            _search_rank=RawSQL(rank_sql, [q, q, q]),
            _pg_name_match=RawSQL(fts_or_trgm_sql, [q, q, q]),
        ).filter(
            Q(_pg_name_match=True)
            | Q(cod_ipress__icontains=q)
            | Q(addresses__is_current=True, addresses__address_normalized__icontains=q)
            | Q(addresses__is_current=True, addresses__address_raw__icontains=q)
            | Q(addresses__is_current=True, addresses__district_raw__icontains=q)
        )
        return qs

    # Fallback determinista para SQLite (pruebas locales no espaciales)
    return qs.annotate(_search_rank=Value(0.0)).filter(
        Q(name__icontains=q)
        | Q(cod_ipress__icontains=q)
        | Q(addresses__is_current=True, addresses__address_normalized__icontains=q)
        | Q(addresses__is_current=True, addresses__address_raw__icontains=q)
        | Q(addresses__is_current=True, addresses__district_raw__icontains=q)
    )


def filter_and_sort_establishments(params: ListQueryParams) -> QuerySet[Establishment]:
    qs = get_public_establishments_queryset()
    qs = _apply_common_filters(
        qs,
        q=params.q,
        department_code=params.department_code,
        province_code=params.province_code,
        ubigeo=params.ubigeo,
        sector=params.sector,
        organization=params.organization,
        category=params.category,
        mappable_only=params.mappable_only,
        confidence_states=params.confidence_states,
    )

    if params.sort == "relevance" and params.q:
        qs = qs.order_by(F("_search_rank").desc(nulls_last=True), "name", "cod_ipress", "id")
    elif params.sort == "name_desc":
        qs = qs.order_by("-name", "cod_ipress", "id")
    elif params.sort == "category_asc":
        qs = qs.order_by("establishment_type__category_code", "name", "cod_ipress", "id")
    else:
        qs = qs.order_by("name", "cod_ipress", "id")
    return qs


def query_mappable_locations(
    params: LocationsQueryParams,
) -> tuple[list[Establishment], int, int]:
    """Retorna (items_mapeables_hasta_limit, total_mapeables, total_excluidos_del_mapa)."""
    base_matching = _apply_common_filters(
        get_public_establishments_queryset(),
        q=params.q,
        ubigeo=params.ubigeo,
        sector=params.sector,
        category=params.category,
        mappable_only=False,
    )

    mappable_q = Q(
        locations__is_current=True,
        locations__is_mappable=True,
        locations__confidence_state__in=list(GeographicLocation.MAPPABLE_CONFIDENCE_STATES),
        locations__crosses_ubigeo=False,
    )
    unmapped_matching_count = base_matching.exclude(mappable_q).distinct().count()

    mapped_qs = base_matching.filter(mappable_q)

    if params.bbox is not None:
        min_lon, min_lat, max_lon, max_lat = params.bbox
        if connection.vendor == "postgresql":
            # Consulta espacial PostGIS real usando indice GiST parcial sobre geom_point (SRID 4326)
            mapped_qs = mapped_qs.extra(
                where=[
                    "EXISTS ("
                    "SELECT 1 FROM establishments_geographiclocation gl "
                    "WHERE gl.establishment_id = establishments_establishment.id "
                    "AND gl.is_current = TRUE "
                    "AND gl.is_mappable = TRUE "
                    "AND gl.geom_point IS NOT NULL "
                    "AND ST_SRID(gl.geom_point) = 4326 "
                    "AND gl.geom_point && ST_MakeEnvelope(%s, %s, %s, %s, 4326) "
                    "AND ST_Covers(ST_MakeEnvelope(%s, %s, %s, %s, 4326), gl.geom_point)"
                    ")"
                ],
                params=[
                    min_lon,
                    min_lat,
                    max_lon,
                    max_lat,
                    min_lon,
                    min_lat,
                    max_lon,
                    max_lat,
                ],
            )
        else:
            # Fallback no espacial exclusivamente para pruebas unitarias SQLite
            min_lon_d, min_lat_d = Decimal(str(min_lon)), Decimal(str(min_lat))
            max_lon_d, max_lat_d = Decimal(str(max_lon)), Decimal(str(max_lat))
            mapped_qs = mapped_qs.filter(
                Q(
                    locations__is_current=True,
                    locations__is_mappable=True,
                    locations__validated_lat__gte=min_lat_d,
                    locations__validated_lat__lte=max_lat_d,
                    locations__validated_lon__gte=min_lon_d,
                    locations__validated_lon__lte=max_lon_d,
                )
                | Q(
                    locations__is_current=True,
                    locations__is_mappable=True,
                    locations__validated_lat__isnull=True,
                    locations__raw_norte_lat__gte=min_lat_d,
                    locations__raw_norte_lat__lte=max_lat_d,
                    locations__raw_este_lon__gte=min_lon_d,
                    locations__raw_este_lon__lte=max_lon_d,
                )
            )

    mapped_qs = mapped_qs.distinct().order_by("cod_ipress", "id")
    total_mapped = mapped_qs.count()
    items = list(mapped_qs[: params.limit])
    return items, total_mapped, unmapped_matching_count
