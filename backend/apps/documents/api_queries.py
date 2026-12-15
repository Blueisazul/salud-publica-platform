"""Capa de consultas, validacion y busqueda PostgreSQL FTS para documentos normativos (F5).

Reglas de gobernanza y rendimiento:
- Unico punto de entrada para consultas publicas (`get_public_documents_queryset`):
  por defecto devuelve exclusivamente `publication_status=PUBLICADO` y
  `review_status=APROBADO_PUBLICACION` (Opcion 1 ADR-11).
- Cuando `include_superseded=True`, incluye tambien `publication_status=SUSTITUIDO`.
- Nunca expone `NO_PUBLICADO`, `RETIRADO` ni `ARCHIVADO`.
- Evita N+1 mediante `select_related` + `Prefetch`.
- En PostgreSQL aprovecha `sanvia_unaccent`, `to_tsvector('spanish', ...)` y `pg_trgm`
  sobre los indices existentes `idx_document_fts`, `idx_document_title_trgm` y
  `idx_document_norm_number_trgm`.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from django.db import connection
from django.db.models import Prefetch, Q, QuerySet
from django.db.models.expressions import RawSQL
from rest_framework import status

from apps.documents.models import Document, DocumentSource, DocumentVersion, NormativeRelationship
from apps.establishments.api_exceptions import ApiProblemError

MAX_DOCUMENT_QUERY_LEN = 150
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

ALLOWED_DOCUMENT_TYPES = frozenset(choice[0] for choice in Document.DocumentType.choices)
ALLOWED_VALIDITY_STATUSES = frozenset(choice[0] for choice in Document.ValidityStatus.choices)
ALLOWED_SORTS = frozenset({"relevance", "published_desc", "published_asc"})


@dataclass(frozen=True)
class DocumentListQueryParams:
    q: str = ""
    institution: str = ""
    document_type: str = ""
    subject: str = ""
    validity_status: str = ""
    published_from: date | None = None
    published_to: date | None = None
    include_superseded: bool = False
    sort: str = "published_desc"
    page: int = 1
    page_size: int = DEFAULT_PAGE_SIZE


def _raise_400(errors: list[dict[str, str]]) -> None:
    raise ApiProblemError(
        status_code=status.HTTP_400_BAD_REQUEST,
        problem_type="https://sanvia.pe/problems/invalid-parameters",
        title="Parametros de consulta invalidos",
        detail="Uno o mas parametros de la consulta documental no son validos.",
        errors=errors,
    )


def _parse_iso_date(raw: str | None, *, field: str, errors: list[dict[str, str]]) -> date | None:
    if not raw or not raw.strip():
        return None
    try:
        return date.fromisoformat(raw.strip())
    except ValueError:
        errors.append({"field": field, "message": "Debe tener formato ISO YYYY-MM-DD."})
        return None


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
        errors.append({"field": field, "message": f"Debe estar entre {min_val} y {max_val}."})
        return default
    return num


def parse_document_list_params(query_params) -> DocumentListQueryParams:
    errors: list[dict[str, str]] = []

    q = (query_params.get("q") or "").strip()
    if len(q) > MAX_DOCUMENT_QUERY_LEN:
        errors.append(
            {"field": "q", "message": f"Longitud maxima permitida: {MAX_DOCUMENT_QUERY_LEN} caracteres."}
        )

    institution = (query_params.get("institution") or "").strip()
    if len(institution) > MAX_DOCUMENT_QUERY_LEN:
        errors.append(
            {"field": "institution", "message": f"Longitud maxima permitida: {MAX_DOCUMENT_QUERY_LEN} caracteres."}
        )

    doc_type = (query_params.get("document_type") or "").strip().upper()
    if doc_type and doc_type not in ALLOWED_DOCUMENT_TYPES:
        errors.append(
            {
                "field": "document_type",
                "message": f"Tipo documental invalido. Permitidos: {sorted(ALLOWED_DOCUMENT_TYPES)}.",
            }
        )

    subject = (query_params.get("subject") or "").strip()
    if len(subject) > 80:
        errors.append({"field": "subject", "message": "Longitud maxima permitida: 80 caracteres."})

    validity = (query_params.get("validity_status") or "").strip().upper()
    if validity and validity not in ALLOWED_VALIDITY_STATUSES:
        errors.append(
            {
                "field": "validity_status",
                "message": f"Estado de vigencia invalido. Permitidos: {sorted(ALLOWED_VALIDITY_STATUSES)}.",
            }
        )

    published_from = _parse_iso_date(
        query_params.get("published_from"), field="published_from", errors=errors
    )
    published_to = _parse_iso_date(
        query_params.get("published_to"), field="published_to", errors=errors
    )
    if published_from and published_to and published_from > published_to:
        errors.append(
            {
                "field": "published_from",
                "message": "published_from no puede ser posterior a published_to.",
            }
        )

    include_superseded = _parse_bool(
        query_params.get("include_superseded"), field="include_superseded", errors=errors
    )

    sort_raw = (query_params.get("sort") or "").strip().lower()
    if not sort_raw:
        sort_val = "relevance" if q else "published_desc"
    elif sort_raw in ALLOWED_SORTS:
        sort_val = sort_raw
    else:
        errors.append(
            {"field": "sort", "message": f"Orden invalido. Permitidos: {sorted(ALLOWED_SORTS)}."}
        )
        sort_val = "published_desc"

    page = _parse_int_range(
        query_params.get("page"), field="page", default=1, min_val=1, max_val=10000, errors=errors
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

    return DocumentListQueryParams(
        q=q,
        institution=institution,
        document_type=doc_type,
        subject=subject,
        validity_status=validity,
        published_from=published_from,
        published_to=published_to,
        include_superseded=include_superseded,
        sort=sort_val,
        page=page,
        page_size=page_size,
    )


def get_public_documents_queryset(*, include_superseded: bool = False, detailed: bool = False) -> QuerySet[Document]:
    """Queryset canonico de biblioteca documental respetando ADR-11 Opcion 1."""
    visible_q = Q(
        publication_status=Document.PublicationStatus.PUBLICADO,
        review_status=Document.ReviewStatus.APROBADO_PUBLICACION,
    )
    if include_superseded:
        visible_q |= Q(publication_status=Document.PublicationStatus.SUSTITUIDO)

    sources_qs = DocumentSource.objects.select_related("source_resource", "source_resource__source")
    versions_qs = DocumentVersion.objects.prefetch_related(
        Prefetch("sources", queryset=sources_qs, to_attr="prefetched_sources")
    )

    prefetches: list[Prefetch] = [
        Prefetch("versions", queryset=versions_qs, to_attr="prefetched_versions")
    ]
    if detailed:
        prefetches.extend(
            [
                Prefetch(
                    "outgoing_relationships",
                    queryset=NormativeRelationship.objects.select_related("target_document"),
                    to_attr="prefetched_outgoing_rels",
                ),
                Prefetch(
                    "incoming_relationships",
                    queryset=NormativeRelationship.objects.select_related("source_document"),
                    to_attr="prefetched_incoming_rels",
                ),
            ]
        )

    return (
        Document.objects.filter(visible_q)
        .select_related("organization", "superseded_by")
        .prefetch_related(*prefetches)
    )


def filter_and_sort_documents(params: DocumentListQueryParams) -> QuerySet[Document]:
    qs = get_public_documents_queryset(include_superseded=params.include_superseded, detailed=False)

    if params.institution:
        qs = qs.filter(
            Q(organization__short_name__iexact=params.institution)
            | Q(organization__name__icontains=params.institution)
        )
    if params.document_type:
        qs = qs.filter(document_type=params.document_type)
    if params.validity_status:
        qs = qs.filter(validity_status=params.validity_status)
    if params.published_from:
        qs = qs.filter(published_at__gte=params.published_from)
    if params.published_to:
        qs = qs.filter(published_at__lte=params.published_to)
    if params.subject:
        if connection.vendor == "postgresql":
            qs = qs.filter(subject_tags__contains=[params.subject])
        else:
            qs = qs.filter(subject_tags__icontains=params.subject)

    if params.q:
        if connection.vendor == "postgresql":
            qs = qs.annotate(
                _fts_rank=RawSQL(
                    "ts_rank("
                    "to_tsvector('spanish', sanvia_unaccent(coalesce(documents_document.title, '') || ' ' || coalesce(documents_document.norm_number, ''))), "
                    "plainto_tsquery('spanish', sanvia_unaccent(%s))"
                    ")",
                    [params.q],
                ),
                _trgm_sim=RawSQL(
                    "GREATEST("
                    "similarity(sanvia_unaccent(coalesce(documents_document.title, '')), sanvia_unaccent(%s)), "
                    "similarity(sanvia_unaccent(coalesce(documents_document.norm_number, '')), sanvia_unaccent(%s))"
                    ")",
                    [params.q, params.q],
                ),
            ).filter(
                Q(
                    pk__in=Document.objects.extra(
                        where=[
                            "to_tsvector('spanish', sanvia_unaccent(coalesce(title, '') || ' ' || coalesce(norm_number, ''))) "
                            "@@ plainto_tsquery('spanish', sanvia_unaccent(%s)) "
                            "OR sanvia_unaccent(coalesce(title, '')) ILIKE '%%' || sanvia_unaccent(%s) || '%%' "
                            "OR sanvia_unaccent(coalesce(norm_number, '')) ILIKE '%%' || sanvia_unaccent(%s) || '%%' "
                            "OR similarity(sanvia_unaccent(coalesce(title, '')), sanvia_unaccent(%s)) >= 0.25"
                        ],
                        params=[params.q, params.q, params.q, params.q],
                    )
                )
            )
        else:
            qs = qs.filter(
                Q(title__icontains=params.q)
                | Q(norm_number__icontains=params.q)
                | Q(organization__name__icontains=params.q)
                | Q(organization__short_name__icontains=params.q)
            )

    if params.sort == "relevance" and params.q and connection.vendor == "postgresql":
        return qs.order_by("-_fts_rank", "-_trgm_sim", "-published_at", "id")
    if params.sort == "published_asc":
        return qs.order_by("published_at", "norm_number", "id")
    return qs.order_by("-published_at", "norm_number", "id")
