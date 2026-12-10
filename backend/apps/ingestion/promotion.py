"""Servicio controlado de promocion de staging (Capa 1) a entidades normalizadas (Capa 2).

Cumple ADR-04, ADR-06, ADR-09 y ADR-11:
- Exige identificadores explicitos de registros de staging (`Evidence.id`).
- Exige revision humana (`Review` con `action=APROBAR`, `reviewer_user` y `rationale`).
- Protege campos curados manualmente (`validated_*`, `last_verified_at`,
  `validity_status`, `review_status`, `editorial_status`, `publication_status`)
  mediante politica explicita de conciliacion de 4 ramas:
    1. Dato nuevo identico -> sin cambios innecesarios (`UNCHANGED`).
    2. Dato nuevo distinto y campo no curado -> actualizacion no destructiva (`UPDATED`).
    3. Dato nuevo distinto y campo curado -> preserva curado + abre conflicto (`CONFLICT_PRESERVED`).
    4. Conflicto no resoluble -> detiene promocion del registro y conserva evidencia (`HALTED_CONFLICT`).
- Reversibilidad auditable (`revert_promotion`) sin borrar `Evidence` ni versiones previas.
- Limites estrictos de publicacion: nunca publica ni aprueba automaticamente
  (`is_publicly_visible=False`, `publication_status=NO_PUBLICADO`,
  `validity_status=NO_VERIFICADA`, `review_status=PENDIENTE_REVISION`).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Any, Callable, Sequence

from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from apps.audit.models import AuditEvent
from apps.documents.models import Document, DocumentSource, DocumentVersion
from apps.establishments.models import (
    Address,
    AdministrativeArea,
    Establishment,
    EstablishmentType,
    GeographicLocation,
    Organization,
)
from apps.ingestion.models import Evidence, IngestionRun
from apps.sources.models import Source
from apps.validation.models import Review, ValidationIssue


class PromotionError(Exception):
    """Error base del servicio de promocion controlada."""


class PromotionAuthorizationError(PromotionError, PermissionError):
    """Lanzado cuando falta una Review humana valida o existe rechazo vigente."""


class PromotionEligibilityError(PromotionError, ValueError):
    """Lanzado cuando la solicitud de promocion es invalida o vacia."""


BLOCKING_VALIDATION_ISSUE_CODES: frozenset[str] = frozenset(
    {
        "SCHEMA_VALIDATION_ERROR",
        "DUPLICATE_COD_IPRESS",
        "DUPLICATE_EXTERNAL_RECORD_ID",
        "DUPLICATE_NORM_ID",
        "MALFORMED_CSV_ROW",
        "MALFORMED_HTML_CARD",
        "INVALID_CSV_HEADER",
        "INVALID_CSV_DELIMITER",
        "MISSING_REQUIRED_COLUMNS",
        "HTML_STRUCTURE_MISMATCH",
        "EMPTY_FILE",
        "INVALID_ENCODING",
        "COLLECTION_ERROR",
        "PROMOTION_CONFLICT_UNRESOLVABLE",
    }
)

SPATIAL_REVIEW_WARNING_CODES: frozenset[str] = frozenset(
    {
        "SIN_COORDENADAS",
        "COORDENADA_INVALIDA",
        "LOW_COORDINATE_PRECISION",
        "FUERA_DE_PERU",
        "SUSPECTED_LAT_LON_SWAP",
        "INCONSISTENCIA_TERRITORIAL",
        "COORDINATE_CLUSTER_MULTI_UBIGEO",
        "COORDINATE_CLUSTER_SAME_UBIGEO",
        "ANOMALOUS_DEPT_DISTANCE_GT_500KM",
    }
)

CURATED_ESTABLISHMENT_REVIEW_ACTIONS: frozenset[str] = frozenset(
    {
        Review.Action.CORREGIR_COORDENADA,
        Review.Action.MARCAR_VIGENCIA,
        Review.Action.OCULTAR_PIN,
        Review.Action.RETIRAR,
        Review.Action.SUSTITUIR,
    }
)


@dataclass(frozen=True)
class PromotionRecordResult:
    evidence_id: int
    external_record_id: str
    entity_type: str
    status: str  # PROMOTED | UPDATED | UNCHANGED | CONFLICT_PRESERVED | HALTED_CONFLICT | REJECTED
    target_entity_id: str = ""
    reason: str = ""
    preserved_curated_fields: list[str] = field(default_factory=list)
    updated_fields: list[str] = field(default_factory=list)
    conflict_issue_ids: list[int] = field(default_factory=list)
    audit_event_ids: list[int] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "evidence_id": self.evidence_id,
            "external_record_id": self.external_record_id,
            "entity_type": self.entity_type,
            "status": self.status,
            "target_entity_id": self.target_entity_id,
            "reason": self.reason,
            "preserved_curated_fields": list(self.preserved_curated_fields),
            "updated_fields": list(self.updated_fields),
            "conflict_issue_ids": list(self.conflict_issue_ids),
            "audit_event_ids": list(self.audit_event_ids),
        }


@dataclass(frozen=True)
class PromotionBatchOutcome:
    review_id: int
    requested_by: str
    authorized_by_user_id: int
    results: list[PromotionRecordResult]

    @property
    def promoted_count(self) -> int:
        return sum(1 for r in self.results if r.status == "PROMOTED")

    @property
    def updated_count(self) -> int:
        return sum(1 for r in self.results if r.status == "UPDATED")

    @property
    def unchanged_count(self) -> int:
        return sum(1 for r in self.results if r.status == "UNCHANGED")

    @property
    def conflict_preserved_count(self) -> int:
        return sum(1 for r in self.results if r.status == "CONFLICT_PRESERVED")

    @property
    def halted_conflict_count(self) -> int:
        return sum(1 for r in self.results if r.status == "HALTED_CONFLICT")

    @property
    def rejected_count(self) -> int:
        return sum(1 for r in self.results if r.status == "REJECTED")

    def to_dict(self) -> dict[str, Any]:
        return {
            "review_id": self.review_id,
            "requested_by": self.requested_by,
            "authorized_by_user_id": self.authorized_by_user_id,
            "counts": {
                "promoted": self.promoted_count,
                "updated": self.updated_count,
                "unchanged": self.unchanged_count,
                "conflict_preserved": self.conflict_preserved_count,
                "halted_conflict": self.halted_conflict_count,
                "rejected": self.rejected_count,
            },
            "results": [r.to_dict() for r in self.results],
        }


@dataclass(frozen=True)
class ReversalOutcome:
    entity_type: str
    entity_id: str
    reversal_mode: str  # RESTORED_PREVIOUS_STATE | RETIRED_INITIAL_PROMOTION
    review_id: int
    audit_event_id: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "entity_type": self.entity_type,
            "entity_id": self.entity_id,
            "reversal_mode": self.reversal_mode,
            "review_id": self.review_id,
            "audit_event_id": self.audit_event_id,
        }


def _parse_decimal(value: Any) -> Decimal | None:
    if value in (None, "", "NULL", "null", "None"):
        return None
    try:
        dec = Decimal(str(value).strip())
        if not dec.is_finite():
            return None
        return dec.quantize(Decimal("0.0000001"))
    except (InvalidOperation, ValueError):
        return None


def _parse_iso_date(value: Any) -> date | None:
    if value in (None, ""):
        return None
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value).strip()[:10])
    except ValueError:
        return None


def _check_max_length(field_name: str, value: str, max_len: int) -> str | None:
    if len(value) > max_len:
        return (
            f"El campo '{field_name}' tiene longitud {len(value)} > max_length={max_len}; "
            "prohibido truncar silenciosamente."
        )
    return None


def _establishment_snapshot(
    est: Establishment,
    addr: Address | None,
    geo: GeographicLocation | None,
) -> dict[str, Any]:
    return {
        "cod_ipress": est.cod_ipress,
        "name": est.name,
        "source_id": est.source_id,
        "organization_id": est.organization_id,
        "establishment_type_id": est.establishment_type_id,
        "category_raw": est.category_raw,
        "operational_status": est.operational_status,
        "editorial_status": est.editorial_status,
        "is_publicly_visible": est.is_publicly_visible,
        "phone_raw": est.phone_raw,
        "phone_normalized": est.phone_normalized,
        "phone_is_placeholder": est.phone_is_placeholder,
        "schedule_raw": est.schedule_raw,
        "activity_start_date": est.activity_start_date.isoformat() if est.activity_start_date else None,
        "disa_name": est.disa_name,
        "red_name": est.red_name,
        "microred_name": est.microred_name,
        "last_verified_at": est.last_verified_at.isoformat() if est.last_verified_at else None,
        "primary_evidence_id": est.primary_evidence_id,
        "current_address_id": addr.pk if addr else None,
        "current_address_normalized": addr.address_normalized if addr else "",
        "current_ubigeo_raw": addr.ubigeo_raw if addr else "",
        "latest_geo_id": geo.pk if geo else None,
        "raw_norte_lat": str(geo.raw_norte_lat) if (geo and geo.raw_norte_lat is not None) else None,
        "raw_este_lon": str(geo.raw_este_lon) if (geo and geo.raw_este_lon is not None) else None,
        "validated_lat": str(geo.validated_lat) if (geo and geo.validated_lat is not None) else None,
        "validated_lon": str(geo.validated_lon) if (geo and geo.validated_lon is not None) else None,
        "confidence_state": geo.confidence_state if geo else None,
        "is_mappable": geo.is_mappable if geo else False,
    }


def _document_snapshot(doc: Document, version: DocumentVersion | None) -> dict[str, Any]:
    primary_source = version.sources.filter(is_primary_official=True).first() if version else None
    return {
        "document_id": doc.pk,
        "organization_id": doc.organization_id,
        "title": doc.title,
        "document_type": doc.document_type,
        "norm_number": doc.norm_number,
        "published_at": doc.published_at.isoformat() if doc.published_at else None,
        "processing_status": doc.processing_status,
        "review_status": doc.review_status,
        "validity_status": doc.validity_status,
        "publication_status": doc.publication_status,
        "last_reviewed_at": doc.last_reviewed_at.isoformat() if doc.last_reviewed_at else None,
        "latest_version_id": version.pk if version else None,
        "latest_evidence_id": version.evidence_id if version else None,
        "official_url": primary_source.official_url if primary_source else "",
        "pdf_url": primary_source.pdf_url if primary_source else "",
    }


class StagingPromotionService:
    """Promocion controlada, transaccional, idempotente y reversible de staging a Capa 2."""

    def _validate_human_review_for_evidence(
        self,
        review: Review | None,
        evidence: Evidence,
    ) -> None:
        if review is None or review.pk is None:
            raise PromotionAuthorizationError(
                "La promocion requiere una Review humana persistida con action=APROBAR."
            )
        if review.reviewer_user_id is None:
            raise PromotionAuthorizationError(
                f"Review#{review.pk} carece de reviewer_user humano; el sistema no puede autoaprobar promociones."
            )
        if review.action != Review.Action.APROBAR:
            raise PromotionAuthorizationError(
                f"Review#{review.pk} tiene action={review.action}; se requiere action=APROBAR."
            )
        if not review.rationale.strip():
            raise PromotionAuthorizationError(
                f"Review#{review.pk} requiere rationale documentado para autorizar promocion."
            )

        matches_evidence = (
            review.entity_type == "Evidence" and review.entity_id == str(evidence.pk)
        )
        matches_run = (
            review.entity_type == "IngestionRun"
            and review.entity_id == str(evidence.ingestion_run_id)
        )
        if not (matches_evidence or matches_run):
            raise PromotionAuthorizationError(
                f"Review#{review.pk} ({review.entity_type}:{review.entity_id}) no autoriza "
                f"Evidence#{evidence.pk} ni IngestionRun#{evidence.ingestion_run_id}."
            )

        # Verificar que no exista un rechazo humano posterior sobre la evidencia o ejecucion
        newer_rejection = (
            Review.objects.filter(
                action=Review.Action.RECHAZAR,
                reviewed_at__gte=review.reviewed_at,
            )
            .filter(
                Q(entity_type="Evidence", entity_id=str(evidence.pk))
                | Q(entity_type="IngestionRun", entity_id=str(evidence.ingestion_run_id))
            )
            .exclude(pk=review.pk)
            .exists()
        )
        if newer_rejection:
            raise PromotionAuthorizationError(
                f"Existe una Review humana de RECHAZAR vigente para Evidence#{evidence.pk} "
                f"o IngestionRun#{evidence.ingestion_run_id}."
            )

    def _provenance_metadata(
        self,
        *,
        evidence: Evidence,
        review: Review,
        requested_by: str,
        data_origin: str,
    ) -> dict[str, Any]:
        run = evidence.ingestion_run
        resource = run.source_resource
        source = resource.source
        return {
            "data_origin": data_origin,
            "source_code": source.code,
            "source_id": source.pk,
            "source_resource_id": resource.pk,
            "resource_identifier": resource.resource_identifier,
            "ingestion_run_id": run.pk,
            "evidence_id": evidence.pk,
            "external_record_id": evidence.external_record_id,
            "payload_sha256": evidence.payload_sha256,
            "requested_by": requested_by,
            "authorized_by_review_id": review.pk,
            "authorized_by_user_id": review.reviewer_user_id,
            "authorized_by_username": review.reviewer_user.get_username() if review.reviewer_user else "",
        }

    def _actor_label(self, review: Review, requested_by: str) -> str:
        username = review.reviewer_user.get_username() if review.reviewer_user else "unknown"
        return f"{requested_by}|approved_by:{username}(review:{review.pk})"[:128]

    def _ensure_ubigeo_hierarchy(
        self,
        *,
        ubigeo_code: str,
        department_name: str,
        province_name: str,
        district_name: str,
    ) -> AdministrativeArea | None:
        cleaned = ubigeo_code.strip()
        if len(cleaned) != 6 or not cleaned.isdigit():
            return None
        dep_code = cleaned[:2]
        prov_code = cleaned[:4]
        dep, _ = AdministrativeArea.objects.get_or_create(
            ubigeo_code=dep_code,
            defaults={
                "level": AdministrativeArea.Level.DEP,
                "name": (department_name or f"DEPARTAMENTO {dep_code}")[:160],
            },
        )
        prov, _ = AdministrativeArea.objects.get_or_create(
            ubigeo_code=prov_code,
            defaults={
                "level": AdministrativeArea.Level.PROV,
                "name": (province_name or f"PROVINCIA {prov_code}")[:160],
                "parent": dep,
            },
        )
        dist, _ = AdministrativeArea.objects.get_or_create(
            ubigeo_code=cleaned,
            defaults={
                "level": AdministrativeArea.Level.DIST,
                "name": (district_name or f"DISTRITO {cleaned}")[:160],
                "parent": prov,
            },
        )
        return dist

    def _extract_establishment_payload(self, evidence: Evidence) -> tuple[dict[str, Any] | None, str]:
        fm = evidence.factual_metadata_json
        if isinstance(fm, dict) and isinstance(fm.get("normalized_data"), dict):
            nd = fm["normalized_data"]
            warnings = list(fm.get("validation_warnings") or [])
        elif isinstance(evidence.raw_payload_json, dict):
            nd = evidence.raw_payload_json
            warnings = []
        else:
            return None, "Evidencia sin payload normalizado o crudo utilizable para Establishment."

        cod_ipress = str(nd.get("cod_ipress") or "").strip()
        name = str(nd.get("name_normalized") or nd.get("name") or "").strip()
        if len(cod_ipress) != 8 or not cod_ipress.isdigit():
            return None, f"cod_ipress invalido o ausente en staging: {cod_ipress!r}."
        if len(name) < 2:
            return None, f"Nombre invalido o ausente para cod_ipress={cod_ipress}."

        institution_name = str(
            nd.get("institution_normalized")
            or nd.get("institution_raw")
            or evidence.ingestion_run.source_resource.source.institution
            or "INSTITUCION NO ESPECIFICADA"
        ).strip()
        sector_type = str(nd.get("sector_type") or nd.get("sector") or "MIXTO").strip().upper()
        if sector_type not in set(Organization.SectorType.values):
            sector_type = Organization.SectorType.MIXTO

        classification = str(
            nd.get("classification_normalized") or nd.get("classification_raw") or "NO ESPECIFICADA"
        ).strip()
        facility_type = str(
            nd.get("facility_type_normalized") or nd.get("facility_type_raw") or "NO ESPECIFICADO"
        ).strip()
        category_code = str(
            nd.get("category_normalized") or nd.get("category") or "SIN_CATEGORIA"
        ).strip()
        category_raw = str(nd.get("category_raw") or nd.get("category") or "").strip()

        op_status = str(nd.get("operational_status") or "").strip().upper()
        if op_status not in set(Establishment.OperationalStatus.values):
            return None, f"operational_status invalido en staging: {op_status!r}."

        coords = nd.get("coordinates") if isinstance(nd.get("coordinates"), dict) else {}
        if coords:
            raw_lat = _parse_decimal(coords.get("parsed_lat") or coords.get("raw_norte_lat"))
            raw_lon = _parse_decimal(coords.get("parsed_lon") or coords.get("raw_este_lon"))
            conf_state = str(
                coords.get("confidence_state") or GeographicLocation.ConfidenceState.SIN_COORDENADAS
            )
            prec_level = str(
                coords.get("precision_level") or GeographicLocation.PrecisionLevel.NINGUNA
            )
            cluster_id = str(coords.get("cluster_id") or "")[:64]
            cluster_size = int(coords.get("cluster_size") or 1)
            crosses_ubigeo = bool(coords.get("crosses_ubigeo", False))
            dept_dist = _parse_decimal(coords.get("distance_to_declared_dept_km"))
            if dept_dist is not None:
                dept_dist = dept_dist.quantize(Decimal("0.01"))
        else:
            raw_lat = _parse_decimal(nd.get("norte_lat"))
            raw_lon = _parse_decimal(nd.get("este_lon"))
            if raw_lat is None or raw_lon is None:
                conf_state = GeographicLocation.ConfidenceState.SIN_COORDENADAS
                prec_level = GeographicLocation.PrecisionLevel.NINGUNA
            elif raw_lat == Decimal("0") and raw_lon == Decimal("0"):
                conf_state = GeographicLocation.ConfidenceState.COORDENADA_INVALIDA
                prec_level = GeographicLocation.PrecisionLevel.NINGUNA
            else:
                conf_state = GeographicLocation.ConfidenceState.DECLARADA_EN_PERU
                prec_level = GeographicLocation.PrecisionLevel.APROXIMADA
            cluster_id = ""
            cluster_size = 1
            crosses_ubigeo = False
            dept_dist = None

        if conf_state not in set(GeographicLocation.ConfidenceState.values):
            conf_state = GeographicLocation.ConfidenceState.SIN_COORDENADAS
        if prec_level not in set(GeographicLocation.PrecisionLevel.values):
            prec_level = GeographicLocation.PrecisionLevel.NINGUNA

        # Control explicito anti-truncamiento silencioso sobre columnas clave
        length_checks = [
            ("Establishment.name", name, 255),
            ("Organization.name", institution_name, 255),
            ("EstablishmentType.classification", classification, 512),
            ("EstablishmentType.facility_type", facility_type, 255),
            ("EstablishmentType.category_code", category_code, 32),
            ("Address.address_raw", str(nd.get("address_raw") or ""), 500),
            ("Address.address_normalized", str(nd.get("address_normalized") or ""), 500),
        ]
        for fname, fval, fmax in length_checks:
            err = _check_max_length(fname, fval, fmax)
            if err:
                return None, err

        return (
            {
                "cod_ipress": cod_ipress,
                "name": name,
                "institution_name": institution_name,
                "sector_type": sector_type,
                "classification": classification,
                "facility_type": facility_type,
                "category_code": category_code,
                "category_raw": category_raw[:64],
                "operational_status": op_status,
                "phone_raw": str(nd.get("phone_raw") or "")[:128],
                "phone_normalized": str(nd.get("phone_normalized") or "")[:64],
                "phone_is_placeholder": bool(nd.get("phone_is_placeholder", False)),
                "schedule_raw": str(nd.get("schedule_raw") or "")[:255],
                "activity_start_date": _parse_iso_date(nd.get("activity_start_date")),
                "disa_name": str(nd.get("disa_normalized") or nd.get("disa_raw") or "")[:160],
                "red_name": str(nd.get("red_normalized") or nd.get("red_raw") or "")[:160],
                "microred_name": str(
                    nd.get("microred_normalized") or nd.get("microred_raw") or ""
                )[:160],
                "ubigeo": str(nd.get("ubigeo") or "").strip(),
                "ubigeo_raw": str(nd.get("ubigeo_raw") or nd.get("ubigeo") or "").strip()[:16],
                "address_raw": str(nd.get("address_raw") or ""),
                "address_normalized": str(nd.get("address_normalized") or ""),
                "department_raw": str(nd.get("department_raw") or "")[:120],
                "department_normalized": str(
                    nd.get("department_normalized") or nd.get("department_raw") or ""
                ),
                "province_raw": str(nd.get("province_raw") or "")[:120],
                "province_normalized": str(
                    nd.get("province_normalized") or nd.get("province_raw") or ""
                ),
                "district_raw": str(nd.get("district_raw") or "")[:120],
                "district_normalized": str(
                    nd.get("district_normalized") or nd.get("district_raw") or ""
                ),
                "raw_norte_lat": raw_lat,
                "raw_este_lon": raw_lon,
                "confidence_state": conf_state,
                "precision_level": prec_level,
                "cluster_id": cluster_id,
                "cluster_size": cluster_size,
                "crosses_ubigeo": crosses_ubigeo,
                "distance_to_declared_dept_km": dept_dist,
                "validation_warnings": warnings,
            },
            "",
        )

    def _extract_document_payload(self, evidence: Evidence) -> tuple[dict[str, Any] | None, str]:
        fm = evidence.factual_metadata_json
        if not isinstance(fm, dict):
            return None, "Evidencia documental sin factual_metadata_json."

        doc_type = str(fm.get("document_type") or "").strip().upper()
        if doc_type not in set(Document.DocumentType.values):
            return (
                None,
                f"Tipo documental ambiguo o no mapeado ({doc_type!r}); requiere clasificacion humana antes de promover.",
            )

        title = str(fm.get("title") or "").strip()
        norm_number = str(fm.get("norm_number") or "").strip()
        official_url = str(fm.get("official_url") or evidence.source_url or "").strip()
        pdf_url = str(fm.get("pdf_url") or "").strip()
        institution = str(
            fm.get("institution") or evidence.ingestion_run.source_resource.source.institution
        ).strip()

        if len(title) < 5 or len(norm_number) < 2 or not official_url:
            return None, "Metadatos documentales incompletos (title, norm_number u official_url)."

        for fname, fval, fmax in (
            ("Document.title", title, 500),
            ("Document.norm_number", norm_number, 128),
            ("DocumentSource.official_url", official_url, 1000),
            ("DocumentSource.pdf_url", pdf_url, 1000),
            ("Organization.name", institution, 255),
        ):
            err = _check_max_length(fname, fval, fmax)
            if err:
                return None, err

        policy = str(
            fm.get("redistribution_policy") or DocumentSource.RedistributionPolicy.METADATA_AND_LINK
        )
        if policy not in set(DocumentSource.RedistributionPolicy.values):
            policy = DocumentSource.RedistributionPolicy.METADATA_AND_LINK

        return (
            {
                "title": title,
                "norm_number": norm_number,
                "document_type": doc_type,
                "institution": institution,
                "official_url": official_url,
                "pdf_url": pdf_url,
                "published_at": _parse_iso_date(fm.get("published_at")),
                "redistribution_policy": policy,
                "validation_warnings": list(fm.get("validation_warnings") or []),
            },
            "",
        )

    def _is_establishment_curated(self, est: Establishment) -> bool:
        if est.last_verified_at is not None or est.is_publicly_visible:
            return True
        if est.editorial_status in {
            Establishment.EditorialStatus.PUBLICADO,
            Establishment.EditorialStatus.RETIRADO,
            Establishment.EditorialStatus.SUSTITUIDO,
        }:
            return True
        return Review.objects.filter(
            entity_type="Establishment",
            entity_id__in=[est.cod_ipress, str(est.pk)],
            action__in=CURATED_ESTABLISHMENT_REVIEW_ACTIONS,
        ).exists()

    def _is_geo_curated(self, geo: GeographicLocation | None) -> bool:
        if geo is None:
            return False
        return (
            geo.validated_lat is not None
            or geo.validated_lon is not None
            or geo.confidence_state == GeographicLocation.ConfidenceState.VERIFICADA_MANUALMENTE
            or geo.last_verified_at is not None
        )

    def _is_document_curated(self, doc: Document) -> bool:
        return (
            doc.validity_status != Document.ValidityStatus.NO_VERIFICADA
            or doc.review_status != Document.ReviewStatus.PENDIENTE_REVISION
            or doc.publication_status != Document.PublicationStatus.NO_PUBLICADO
            or doc.last_reviewed_at is not None
        )

    def _promote_establishment(
        self,
        *,
        evidence: Evidence,
        review: Review,
        requested_by: str,
        actor_label: str,
        before_commit_hook: Callable[[], None] | None = None,
    ) -> PromotionRecordResult:
        run = evidence.ingestion_run
        source = run.source_resource.source
        payload, err = self._extract_establishment_payload(evidence)
        if payload is None:
            issue = ValidationIssue.objects.create(
                ingestion_run=run,
                entity_type="Establishment",
                entity_id=evidence.external_record_id,
                issue_code="PROMOTION_CONFLICT_UNRESOLVABLE"
                if "max_length" in err
                else "PROMOTION_REJECTED_PAYLOAD",
                severity=ValidationIssue.Severity.CRITICA
                if "max_length" in err
                else ValidationIssue.Severity.ALTA,
                description=err,
            )
            audit = AuditEvent.objects.create(
                actor_type=AuditEvent.ActorType.ADMIN_USER,
                actor_id=actor_label,
                entity_type="Establishment",
                entity_id=evidence.external_record_id,
                event_type="PROMOTION_HALTED_CONFLICT"
                if "max_length" in err
                else "PROMOTION_REJECTED",
                diff_after_json={
                    "reason": err,
                    **self._provenance_metadata(
                        evidence=evidence,
                        review=review,
                        requested_by=requested_by,
                        data_origin="IMPORTED_STAGING",
                    ),
                },
                ingestion_run=run,
                review=review,
            )
            return PromotionRecordResult(
                evidence_id=evidence.pk,
                external_record_id=evidence.external_record_id,
                entity_type="Establishment",
                status="HALTED_CONFLICT" if "max_length" in err else "REJECTED",
                reason=err,
                conflict_issue_ids=[issue.pk],
                audit_event_ids=[audit.pk],
            )

        cod_ipress = payload["cod_ipress"]
        org, _ = Organization.objects.get_or_create(
            name=payload["institution_name"],
            defaults={
                "sector_type": payload["sector_type"],
                "level": Organization.Level.NACIONAL,
            },
        )
        est_type, _ = EstablishmentType.objects.get_or_create(
            classification=payload["classification"],
            facility_type=payload["facility_type"],
            category_code=payload["category_code"],
        )
        admin_area = self._ensure_ubigeo_hierarchy(
            ubigeo_code=payload["ubigeo"],
            department_name=payload["department_normalized"],
            province_name=payload["province_normalized"],
            district_name=payload["district_normalized"],
        )

        has_spatial_warnings = bool(
            set(payload["validation_warnings"]) & SPATIAL_REVIEW_WARNING_CODES
        ) or payload["confidence_state"] in GeographicLocation.SPATIAL_ERROR_STATES
        target_editorial = (
            Establishment.EditorialStatus.EN_REVISION_MANUAL
            if has_spatial_warnings
            else Establishment.EditorialStatus.VALIDADO_TECNICAMENTE
        )

        existing = Establishment.objects.filter(cod_ipress=cod_ipress).first()

        # 1. Creacion inicial (entidad nueva en Capa 2)
        if existing is None:
            est = Establishment.objects.create(
                source=source,
                origin_identifier=evidence.external_record_id,
                cod_ipress=cod_ipress,
                name=payload["name"],
                establishment_type=est_type,
                organization=org,
                category_raw=payload["category_raw"],
                operational_status=payload["operational_status"],
                editorial_status=target_editorial,
                phone_raw=payload["phone_raw"],
                phone_normalized=payload["phone_normalized"],
                phone_is_placeholder=payload["phone_is_placeholder"],
                schedule_raw=payload["schedule_raw"],
                activity_start_date=payload["activity_start_date"],
                disa_name=payload["disa_name"],
                red_name=payload["red_name"],
                microred_name=payload["microred_name"],
                is_publicly_visible=False,
                captured_at=evidence.captured_at,
                last_verified_at=None,
                primary_evidence=evidence,
            )
            addr = Address.objects.create(
                establishment=est,
                administrative_area=admin_area,
                address_raw=payload["address_raw"],
                address_normalized=payload["address_normalized"],
                department_raw=payload["department_raw"],
                province_raw=payload["province_raw"],
                district_raw=payload["district_raw"],
                ubigeo_raw=payload["ubigeo_raw"],
                is_current=True,
                evidence=evidence,
            )
            geo = GeographicLocation.objects.create(
                establishment=est,
                raw_norte_lat=payload["raw_norte_lat"],
                raw_este_lon=payload["raw_este_lon"],
                validated_lat=None,
                validated_lon=None,
                confidence_state=payload["confidence_state"],
                precision_level=payload["precision_level"],
                cluster_id=payload["cluster_id"],
                cluster_size=payload["cluster_size"],
                crosses_ubigeo=payload["crosses_ubigeo"],
                distance_to_declared_dept_km=payload["distance_to_declared_dept_km"],
                is_mappable=False,  # Limite estricto: promocion tecnica nunca activa pines
                is_current=True,
                captured_at=evidence.captured_at,
                last_verified_at=None,
                evidence=evidence,
            )
            if before_commit_hook is not None:
                before_commit_hook()

            audit = AuditEvent.objects.create(
                actor_type=AuditEvent.ActorType.ADMIN_USER,
                actor_id=actor_label,
                entity_type="Establishment",
                entity_id=est.cod_ipress,
                event_type="STAGING_PROMOTED",
                diff_before_json=None,
                diff_after_json={
                    "state": _establishment_snapshot(est, addr, geo),
                    "provenance": self._provenance_metadata(
                        evidence=evidence,
                        review=review,
                        requested_by=requested_by,
                        data_origin="IMPORTED_STAGING",
                    ),
                },
                ingestion_run=run,
                review=review,
            )
            return PromotionRecordResult(
                evidence_id=evidence.pk,
                external_record_id=evidence.external_record_id,
                entity_type="Establishment",
                status="PROMOTED",
                target_entity_id=est.cod_ipress,
                audit_event_ids=[audit.pk],
            )

        # 2. Conflicto no resoluble: mismo cod_ipress desde fuente diferente
        if existing.source_id != source.pk:
            reason = (
                f"Conflicto no resoluble: Establishment {cod_ipress} pertenece a fuente "
                f"{existing.source.code}, no a {source.code}."
            )
            issue = ValidationIssue.objects.create(
                ingestion_run=run,
                entity_type="Establishment",
                entity_id=cod_ipress,
                issue_code="PROMOTION_CONFLICT_UNRESOLVABLE",
                severity=ValidationIssue.Severity.CRITICA,
                description=reason,
            )
            audit = AuditEvent.objects.create(
                actor_type=AuditEvent.ActorType.ADMIN_USER,
                actor_id=actor_label,
                entity_type="Establishment",
                entity_id=cod_ipress,
                event_type="PROMOTION_HALTED_CONFLICT",
                diff_before_json={"source_code": existing.source.code},
                diff_after_json={
                    "incoming_source_code": source.code,
                    "reason": reason,
                    "provenance": self._provenance_metadata(
                        evidence=evidence,
                        review=review,
                        requested_by=requested_by,
                        data_origin="IMPORTED_STAGING",
                    ),
                },
                ingestion_run=run,
                review=review,
            )
            return PromotionRecordResult(
                evidence_id=evidence.pk,
                external_record_id=evidence.external_record_id,
                entity_type="Establishment",
                status="HALTED_CONFLICT",
                target_entity_id=cod_ipress,
                reason=reason,
                conflict_issue_ids=[issue.pk],
                audit_event_ids=[audit.pk],
            )

        current_addr = existing.addresses.filter(is_current=True).first()
        latest_geo = existing.locations.first()
        before_snap = _establishment_snapshot(existing, current_addr, latest_geo)

        # Evaluar diferencias de campos base, direccion y coordenadas
        incoming_scalar_fields = {
            "name": payload["name"],
            "establishment_type_id": est_type.pk,
            "organization_id": org.pk,
            "category_raw": payload["category_raw"],
            "operational_status": payload["operational_status"],
            "phone_raw": payload["phone_raw"],
            "phone_normalized": payload["phone_normalized"],
            "phone_is_placeholder": payload["phone_is_placeholder"],
            "schedule_raw": payload["schedule_raw"],
            "activity_start_date": payload["activity_start_date"],
            "disa_name": payload["disa_name"],
            "red_name": payload["red_name"],
            "microred_name": payload["microred_name"],
        }
        changed_est_fields = {
            field_name: new_val
            for field_name, new_val in incoming_scalar_fields.items()
            if getattr(existing, field_name) != new_val
        }

        address_changed = (
            current_addr is None
            or current_addr.address_raw != payload["address_raw"]
            or current_addr.address_normalized != payload["address_normalized"]
            or current_addr.ubigeo_raw != payload["ubigeo_raw"]
            or current_addr.administrative_area_id != (admin_area.pk if admin_area else None)
        )

        geo_raw_changed = (
            latest_geo is None
            or latest_geo.raw_norte_lat != payload["raw_norte_lat"]
            or latest_geo.raw_este_lon != payload["raw_este_lon"]
            or (
                not self._is_geo_curated(latest_geo)
                and latest_geo.confidence_state != payload["confidence_state"]
            )
        )

        # Rama 1: Dato nuevo identico -> sin cambios innecesarios (idempotencia)
        if not changed_est_fields and not address_changed and not geo_raw_changed:
            return PromotionRecordResult(
                evidence_id=evidence.pk,
                external_record_id=evidence.external_record_id,
                entity_type="Establishment",
                status="UNCHANGED",
                target_entity_id=cod_ipress,
                reason="Dato identico al estado normalizado actual; sin modificaciones.",
            )

        est_curated = self._is_establishment_curated(existing)
        geo_curated = self._is_geo_curated(latest_geo)
        preserved_fields: list[str] = []
        updated_fields: list[str] = []
        conflict_issue_ids: list[int] = []
        audit_event_ids: list[int] = []

        # Rama 3: Proteccion de campos curados en Establishment
        curated_protected_est_fields = {"name", "operational_status"}
        est_conflicts: dict[str, dict[str, Any]] = {}
        for field_name, new_val in changed_est_fields.items():
            if est_curated and field_name in curated_protected_est_fields:
                preserved_fields.append(f"Establishment.{field_name}")
                est_conflicts[field_name] = {
                    "preserved_curated": str(getattr(existing, field_name)),
                    "incoming_staging": str(new_val),
                }
            else:
                setattr(existing, field_name, new_val)
                updated_fields.append(f"Establishment.{field_name}")

        # Nunca degradar ni sobreescribir editorial_status ni visibilidad curados;
        # para no curados, mantener estrictamente fuera del catalogo publico.
        if not est_curated:
            existing.editorial_status = target_editorial
            existing.is_publicly_visible = False
        existing.primary_evidence = evidence
        existing.save()

        # Direccion: historial no destructivo
        new_addr = current_addr
        if address_changed:
            if current_addr is not None:
                current_addr.is_current = False
                current_addr.save(update_fields=["is_current"])
            new_addr = Address.objects.create(
                establishment=existing,
                administrative_area=admin_area,
                address_raw=payload["address_raw"],
                address_normalized=payload["address_normalized"],
                department_raw=payload["department_raw"],
                province_raw=payload["province_raw"],
                district_raw=payload["district_raw"],
                ubigeo_raw=payload["ubigeo_raw"],
                is_current=True,
                evidence=evidence,
            )
            updated_fields.append("Address")

        # Coordenadas: historial no destructivo + preservacion obligatoria de validated_*
        new_geo = latest_geo
        geo_conflict_detail: dict[str, Any] | None = None
        if geo_raw_changed:
            if geo_curated and latest_geo is not None:
                preserved_fields.extend(
                    [
                        "GeographicLocation.validated_lat",
                        "GeographicLocation.validated_lon",
                        "GeographicLocation.confidence_state",
                        "GeographicLocation.is_mappable",
                    ]
                )
                geo_conflict_detail = {
                    "preserved_validated_lat": (
                        str(latest_geo.validated_lat)
                        if latest_geo.validated_lat is not None
                        else None
                    ),
                    "preserved_validated_lon": (
                        str(latest_geo.validated_lon)
                        if latest_geo.validated_lon is not None
                        else None
                    ),
                    "preserved_confidence_state": latest_geo.confidence_state,
                    "incoming_raw_norte_lat": (
                        str(payload["raw_norte_lat"])
                        if payload["raw_norte_lat"] is not None
                        else None
                    ),
                    "incoming_raw_este_lon": (
                        str(payload["raw_este_lon"])
                        if payload["raw_este_lon"] is not None
                        else None
                    ),
                }
                # Nuevo registro geografico registra raw_* entrante preservando intactos validated_*
                existing.locations.filter(is_current=True).update(is_current=False)
                new_geo = GeographicLocation.objects.create(
                    establishment=existing,
                    raw_norte_lat=payload["raw_norte_lat"],
                    raw_este_lon=payload["raw_este_lon"],
                    validated_lat=latest_geo.validated_lat,
                    validated_lon=latest_geo.validated_lon,
                    confidence_state=latest_geo.confidence_state,
                    precision_level=latest_geo.precision_level,
                    cluster_id=latest_geo.cluster_id,
                    cluster_size=latest_geo.cluster_size,
                    crosses_ubigeo=latest_geo.crosses_ubigeo,
                    distance_to_declared_dept_km=latest_geo.distance_to_declared_dept_km,
                    corroboration_source=latest_geo.corroboration_source,
                    is_mappable=latest_geo.is_mappable,
                    is_current=True,
                    captured_at=evidence.captured_at,
                    last_verified_at=latest_geo.last_verified_at,
                    evidence=evidence,
                )
            else:
                existing.locations.filter(is_current=True).update(is_current=False)
                new_geo = GeographicLocation.objects.create(
                    establishment=existing,
                    raw_norte_lat=payload["raw_norte_lat"],
                    raw_este_lon=payload["raw_este_lon"],
                    validated_lat=None,
                    validated_lon=None,
                    confidence_state=payload["confidence_state"],
                    precision_level=payload["precision_level"],
                    cluster_id=payload["cluster_id"],
                    cluster_size=payload["cluster_size"],
                    crosses_ubigeo=payload["crosses_ubigeo"],
                    distance_to_declared_dept_km=payload["distance_to_declared_dept_km"],
                    is_mappable=False,
                    is_current=True,
                    captured_at=evidence.captured_at,
                    last_verified_at=None,
                    evidence=evidence,
                )
                updated_fields.append("GeographicLocation")

        if before_commit_hook is not None:
            before_commit_hook()

        after_snap = _establishment_snapshot(existing, new_addr, new_geo)

        if est_conflicts or geo_conflict_detail is not None:
            conflict_desc_parts: list[str] = []
            if est_conflicts:
                conflict_desc_parts.append(f"campos Establishment={sorted(est_conflicts.keys())}")
            if geo_conflict_detail is not None:
                conflict_desc_parts.append("coordenadas validadas manualmente (GeographicLocation)")
            issue = ValidationIssue.objects.create(
                ingestion_run=run,
                entity_type="Establishment",
                entity_id=cod_ipress,
                issue_code="CURATED_FIELD_CONFLICT",
                severity=ValidationIssue.Severity.ALTA,
                description=(
                    f"Conflicto de promocion con datos curados manualmente en {cod_ipress}: "
                    f"{'; '.join(conflict_desc_parts)}. Valores curados preservados para revision humana."
                ),
            )
            conflict_issue_ids.append(issue.pk)
            audit_conflict = AuditEvent.objects.create(
                actor_type=AuditEvent.ActorType.ADMIN_USER,
                actor_id=actor_label,
                entity_type="Establishment",
                entity_id=cod_ipress,
                event_type="PROMOTION_CONFLICT_RECORDED",
                diff_before_json=before_snap,
                diff_after_json={
                    "state": after_snap,
                    "preserved_curated_fields": preserved_fields,
                    "establishment_conflicts": est_conflicts,
                    "coordinate_conflict": geo_conflict_detail,
                    "updated_non_curated_fields": updated_fields,
                    "conflict_issue_id": issue.pk,
                    "provenance": self._provenance_metadata(
                        evidence=evidence,
                        review=review,
                        requested_by=requested_by,
                        data_origin="MIXED_IMPORTED_AND_CURATED",
                    ),
                },
                ingestion_run=run,
                review=review,
            )
            audit_event_ids.append(audit_conflict.pk)
            return PromotionRecordResult(
                evidence_id=evidence.pk,
                external_record_id=evidence.external_record_id,
                entity_type="Establishment",
                status="CONFLICT_PRESERVED",
                target_entity_id=cod_ipress,
                reason="Datos curados preservados y conflicto registrado para revision humana.",
                preserved_curated_fields=preserved_fields,
                updated_fields=updated_fields,
                conflict_issue_ids=conflict_issue_ids,
                audit_event_ids=audit_event_ids,
            )

        audit_upd = AuditEvent.objects.create(
            actor_type=AuditEvent.ActorType.ADMIN_USER,
            actor_id=actor_label,
            entity_type="Establishment",
            entity_id=cod_ipress,
            event_type="STAGING_PROMOTION_UPDATED",
            diff_before_json=before_snap,
            diff_after_json={
                "state": after_snap,
                "updated_fields": updated_fields,
                "provenance": self._provenance_metadata(
                    evidence=evidence,
                    review=review,
                    requested_by=requested_by,
                    data_origin="IMPORTED_STAGING",
                ),
            },
            ingestion_run=run,
            review=review,
        )
        audit_event_ids.append(audit_upd.pk)
        return PromotionRecordResult(
            evidence_id=evidence.pk,
            external_record_id=evidence.external_record_id,
            entity_type="Establishment",
            status="UPDATED",
            target_entity_id=cod_ipress,
            updated_fields=updated_fields,
            audit_event_ids=audit_event_ids,
        )

    def _promote_document(
        self,
        *,
        evidence: Evidence,
        review: Review,
        requested_by: str,
        actor_label: str,
        before_commit_hook: Callable[[], None] | None = None,
    ) -> PromotionRecordResult:
        run = evidence.ingestion_run
        resource = run.source_resource
        payload, err = self._extract_document_payload(evidence)
        if payload is None:
            issue = ValidationIssue.objects.create(
                ingestion_run=run,
                entity_type="Document",
                entity_id=evidence.external_record_id,
                issue_code="AMBIGUOUS_DOCUMENT_TYPE"
                if "ambiguo" in err.lower()
                else "PROMOTION_REJECTED_PAYLOAD",
                severity=ValidationIssue.Severity.ALTA,
                description=err,
            )
            audit = AuditEvent.objects.create(
                actor_type=AuditEvent.ActorType.ADMIN_USER,
                actor_id=actor_label,
                entity_type="Document",
                entity_id=evidence.external_record_id,
                event_type="PROMOTION_REJECTED",
                diff_after_json={
                    "reason": err,
                    "provenance": self._provenance_metadata(
                        evidence=evidence,
                        review=review,
                        requested_by=requested_by,
                        data_origin="IMPORTED_STAGING",
                    ),
                },
                ingestion_run=run,
                review=review,
            )
            return PromotionRecordResult(
                evidence_id=evidence.pk,
                external_record_id=evidence.external_record_id,
                entity_type="Document",
                status="REJECTED",
                reason=err,
                conflict_issue_ids=[issue.pk],
                audit_event_ids=[audit.pk],
            )

        org, _ = Organization.objects.get_or_create(
            name=payload["institution"],
            defaults={
                "sector_type": Organization.SectorType.PUBLICO,
                "level": Organization.Level.NACIONAL,
            },
        )

        # Busqueda determinista de Document existente por URL oficial o por (organization, norm_number)
        by_url_src = (
            DocumentSource.objects.select_related("document_version__document")
            .filter(official_url=payload["official_url"])
            .first()
        )
        doc_by_url = by_url_src.document_version.document if by_url_src else None
        doc_by_norm = Document.objects.filter(
            organization=org,
            norm_number=payload["norm_number"],
        ).first()

        # Rama 4: Conflicto no resoluble de identidad (URL y norm_number apuntan a 2 documentos distintos)
        if doc_by_url is not None and doc_by_norm is not None and doc_by_url.pk != doc_by_norm.pk:
            reason = (
                f"Conflicto no resoluble de identidad documental: official_url corresponde a "
                f"Document#{doc_by_url.pk} mientras norm_number corresponde a Document#{doc_by_norm.pk}."
            )
            issue = ValidationIssue.objects.create(
                ingestion_run=run,
                entity_type="Document",
                entity_id=evidence.external_record_id,
                issue_code="PROMOTION_CONFLICT_UNRESOLVABLE",
                severity=ValidationIssue.Severity.CRITICA,
                description=reason,
            )
            audit = AuditEvent.objects.create(
                actor_type=AuditEvent.ActorType.ADMIN_USER,
                actor_id=actor_label,
                entity_type="Document",
                entity_id=evidence.external_record_id,
                event_type="PROMOTION_HALTED_CONFLICT",
                diff_after_json={
                    "reason": reason,
                    "document_by_url_id": doc_by_url.pk,
                    "document_by_norm_id": doc_by_norm.pk,
                    "provenance": self._provenance_metadata(
                        evidence=evidence,
                        review=review,
                        requested_by=requested_by,
                        data_origin="IMPORTED_STAGING",
                    ),
                },
                ingestion_run=run,
                review=review,
            )
            return PromotionRecordResult(
                evidence_id=evidence.pk,
                external_record_id=evidence.external_record_id,
                entity_type="Document",
                status="HALTED_CONFLICT",
                reason=reason,
                conflict_issue_ids=[issue.pk],
                audit_event_ids=[audit.pk],
            )

        existing = doc_by_url or doc_by_norm
        version_label = f"run-{run.pk}-ev-{evidence.pk}"

        # 1. Creacion inicial (nunca publicado ni vigencia verificada automaticamente)
        if existing is None:
            doc = Document.objects.create(
                organization=org,
                title=payload["title"],
                document_type=payload["document_type"],
                norm_number=payload["norm_number"],
                published_at=payload["published_at"],
                processing_status=Document.ProcessingStatus.PROCESADO,
                review_status=Document.ReviewStatus.PENDIENTE_REVISION,
                validity_status=Document.ValidityStatus.NO_VERIFICADA,
                publication_status=Document.PublicationStatus.NO_PUBLICADO,
                non_clinical_disclaimer_required=True,
            )
            doc_ver = DocumentVersion.objects.create(
                document=doc,
                version_label=version_label,
                captured_at=evidence.captured_at,
                extraction_method=DocumentVersion.ExtractionMethod.HTML_METADATA,
                file_sha256="",  # METADATA_AND_LINK: sin descarga de PDF
                processing_status=Document.ProcessingStatus.PROCESADO,
                review_status=Document.ReviewStatus.PENDIENTE_REVISION,
                publication_status=Document.PublicationStatus.NO_PUBLICADO,
                evidence=evidence,
            )
            DocumentSource.objects.create(
                document_version=doc_ver,
                source_resource=resource,
                official_url=payload["official_url"],
                pdf_url=payload["pdf_url"],
                is_primary_official=True,
                redistribution_policy=payload["redistribution_policy"],
            )
            if before_commit_hook is not None:
                before_commit_hook()

            audit = AuditEvent.objects.create(
                actor_type=AuditEvent.ActorType.ADMIN_USER,
                actor_id=actor_label,
                entity_type="Document",
                entity_id=str(doc.pk),
                event_type="STAGING_PROMOTED",
                diff_before_json=None,
                diff_after_json={
                    "state": _document_snapshot(doc, doc_ver),
                    "provenance": self._provenance_metadata(
                        evidence=evidence,
                        review=review,
                        requested_by=requested_by,
                        data_origin="IMPORTED_STAGING",
                    ),
                },
                ingestion_run=run,
                review=review,
            )
            return PromotionRecordResult(
                evidence_id=evidence.pk,
                external_record_id=evidence.external_record_id,
                entity_type="Document",
                status="PROMOTED",
                target_entity_id=str(doc.pk),
                audit_event_ids=[audit.pk],
            )

        latest_ver = existing.versions.first()
        latest_src = latest_ver.sources.filter(is_primary_official=True).first() if latest_ver else None
        before_snap = _document_snapshot(existing, latest_ver)

        same_metadata = (
            existing.title == payload["title"]
            and existing.document_type == payload["document_type"]
            and existing.published_at == payload["published_at"]
            and (latest_src is not None and latest_src.official_url == payload["official_url"])
            and (latest_src is not None and latest_src.pdf_url == payload["pdf_url"])
        )

        # Rama 1: Dato identico -> sin cambios innecesarios (idempotencia)
        if same_metadata or existing.versions.filter(evidence=evidence).exists():
            return PromotionRecordResult(
                evidence_id=evidence.pk,
                external_record_id=evidence.external_record_id,
                entity_type="Document",
                status="UNCHANGED",
                target_entity_id=str(existing.pk),
                reason="Metadatos documentales identicos o evidencia ya promovida.",
            )

        # Rama 3: Documento curado manualmente -> preservar vigencia/revision/publicacion/titulo
        if self._is_document_curated(existing):
            preserved = [
                "Document.validity_status",
                "Document.review_status",
                "Document.publication_status",
                "Document.title",
                "Document.published_at",
            ]
            issue = ValidationIssue.objects.create(
                ingestion_run=run,
                entity_type="Document",
                entity_id=str(existing.pk),
                issue_code="CURATED_FIELD_CONFLICT",
                severity=ValidationIssue.Severity.ALTA,
                description=(
                    f"Conflicto de promocion sobre Document#{existing.pk} ya revisado/curado "
                    f"(validity_status={existing.validity_status}, review_status={existing.review_status}, "
                    f"publication_status={existing.publication_status}). Valores curados preservados."
                ),
            )
            audit = AuditEvent.objects.create(
                actor_type=AuditEvent.ActorType.ADMIN_USER,
                actor_id=actor_label,
                entity_type="Document",
                entity_id=str(existing.pk),
                event_type="PROMOTION_CONFLICT_RECORDED",
                diff_before_json=before_snap,
                diff_after_json={
                    "state": before_snap,
                    "preserved_curated_fields": preserved,
                    "incoming_metadata": {
                        "title": payload["title"],
                        "document_type": payload["document_type"],
                        "published_at": (
                            payload["published_at"].isoformat() if payload["published_at"] else None
                        ),
                        "official_url": payload["official_url"],
                        "pdf_url": payload["pdf_url"],
                    },
                    "conflict_issue_id": issue.pk,
                    "provenance": self._provenance_metadata(
                        evidence=evidence,
                        review=review,
                        requested_by=requested_by,
                        data_origin="MIXED_IMPORTED_AND_CURATED",
                    ),
                },
                ingestion_run=run,
                review=review,
            )
            return PromotionRecordResult(
                evidence_id=evidence.pk,
                external_record_id=evidence.external_record_id,
                entity_type="Document",
                status="CONFLICT_PRESERVED",
                target_entity_id=str(existing.pk),
                reason="Documento curado manualmente preservado; conflicto registrado para revision.",
                preserved_curated_fields=preserved,
                conflict_issue_ids=[issue.pk],
                audit_event_ids=[audit.pk],
            )

        # Rama 2: Documento no curado con metadatos distintos -> nueva DocumentVersion preservando historia
        updated_fields: list[str] = []
        if existing.title != payload["title"]:
            existing.title = payload["title"]
            updated_fields.append("Document.title")
        if existing.document_type != payload["document_type"]:
            existing.document_type = payload["document_type"]
            updated_fields.append("Document.document_type")
        if existing.published_at != payload["published_at"]:
            existing.published_at = payload["published_at"]
            updated_fields.append("Document.published_at")
        existing.processing_status = Document.ProcessingStatus.PROCESADO
        existing.review_status = Document.ReviewStatus.PENDIENTE_REVISION
        existing.validity_status = Document.ValidityStatus.NO_VERIFICADA
        existing.publication_status = Document.PublicationStatus.NO_PUBLICADO
        existing.save()

        new_ver = DocumentVersion.objects.create(
            document=existing,
            version_label=version_label,
            captured_at=evidence.captured_at,
            extraction_method=DocumentVersion.ExtractionMethod.HTML_METADATA,
            file_sha256="",
            processing_status=Document.ProcessingStatus.PROCESADO,
            review_status=Document.ReviewStatus.PENDIENTE_REVISION,
            publication_status=Document.PublicationStatus.NO_PUBLICADO,
            evidence=evidence,
        )
        DocumentSource.objects.create(
            document_version=new_ver,
            source_resource=resource,
            official_url=payload["official_url"],
            pdf_url=payload["pdf_url"],
            is_primary_official=True,
            redistribution_policy=payload["redistribution_policy"],
        )
        updated_fields.append("DocumentVersion")

        if before_commit_hook is not None:
            before_commit_hook()

        audit = AuditEvent.objects.create(
            actor_type=AuditEvent.ActorType.ADMIN_USER,
            actor_id=actor_label,
            entity_type="Document",
            entity_id=str(existing.pk),
            event_type="STAGING_PROMOTION_UPDATED",
            diff_before_json=before_snap,
            diff_after_json={
                "state": _document_snapshot(existing, new_ver),
                "updated_fields": updated_fields,
                "provenance": self._provenance_metadata(
                    evidence=evidence,
                    review=review,
                    requested_by=requested_by,
                    data_origin="IMPORTED_STAGING",
                ),
            },
            ingestion_run=run,
            review=review,
        )
        return PromotionRecordResult(
            evidence_id=evidence.pk,
            external_record_id=evidence.external_record_id,
            entity_type="Document",
            status="UPDATED",
            target_entity_id=str(existing.pk),
            updated_fields=updated_fields,
            audit_event_ids=[audit.pk],
        )

    @transaction.atomic
    def promote_evidences(
        self,
        *,
        evidence_ids: Sequence[int],
        review: Review | None,
        requested_by: str,
        before_commit_hook: Callable[[], None] | None = None,
    ) -> PromotionBatchOutcome:
        """Promueve registros de staging explicitamente identificados hacia Capa 2."""
        unique_ids = list(dict.fromkeys(int(eid) for eid in evidence_ids))
        if not unique_ids:
            raise PromotionEligibilityError(
                "Debe especificar al menos un identificador explicito de Evidence para promover."
            )
        if not requested_by.strip():
            raise PromotionEligibilityError("Debe especificar requested_by (actor o proceso).")

        evidences_map = {
            ev.pk: ev
            for ev in Evidence.objects.select_related(
                "ingestion_run__source_resource__source"
            ).filter(pk__in=unique_ids)
        }
        missing_ids = [eid for eid in unique_ids if eid not in evidences_map]
        if missing_ids:
            raise PromotionEligibilityError(
                f"Registros de staging (Evidence) no encontrados: {missing_ids}."
            )

        # Validar autorizacion humana para cada registro antes de modificar Capa 2
        for eid in unique_ids:
            self._validate_human_review_for_evidence(review, evidences_map[eid])

        assert review is not None and review.reviewer_user_id is not None
        actor_label = self._actor_label(review, requested_by.strip())
        results: list[PromotionRecordResult] = []

        for eid in unique_ids:
            ev = evidences_map[eid]
            run = ev.ingestion_run
            source = run.source_resource.source

            # Verificacion de elegibilidad de fuente y ejecucion
            if not source.active or source.license_type == Source.LicenseType.NO_VERIFICADA:
                reason = (
                    f"Fuente {source.code} no elegible (active={source.active}, "
                    f"license_type={source.license_type})."
                )
                audit = AuditEvent.objects.create(
                    actor_type=AuditEvent.ActorType.ADMIN_USER,
                    actor_id=actor_label,
                    entity_type="Evidence",
                    entity_id=str(ev.pk),
                    event_type="PROMOTION_REJECTED",
                    diff_after_json={"reason": reason, "evidence_id": ev.pk},
                    ingestion_run=run,
                    review=review,
                )
                results.append(
                    PromotionRecordResult(
                        evidence_id=ev.pk,
                        external_record_id=ev.external_record_id,
                        entity_type="Evidence",
                        status="REJECTED",
                        reason=reason,
                        audit_event_ids=[audit.pk],
                    )
                )
                continue

            if run.run_status not in {
                IngestionRun.RunStatus.COMPLETED,
                IngestionRun.RunStatus.PARTIAL_ERROR,
            } or run.validation_status not in {
                IngestionRun.ValidationStatus.PASSED,
                IngestionRun.ValidationStatus.PASSED_WITH_WARNINGS,
            }:
                reason = (
                    f"IngestionRun#{run.pk} no completo validacion tecnica "
                    f"(run_status={run.run_status}, validation_status={run.validation_status})."
                )
                audit = AuditEvent.objects.create(
                    actor_type=AuditEvent.ActorType.ADMIN_USER,
                    actor_id=actor_label,
                    entity_type="Evidence",
                    entity_id=str(ev.pk),
                    event_type="PROMOTION_REJECTED",
                    diff_after_json={"reason": reason, "evidence_id": ev.pk},
                    ingestion_run=run,
                    review=review,
                )
                results.append(
                    PromotionRecordResult(
                        evidence_id=ev.pk,
                        external_record_id=ev.external_record_id,
                        entity_type="Evidence",
                        status="REJECTED",
                        reason=reason,
                        audit_event_ids=[audit.pk],
                    )
                )
                continue

            # Verificar incidencias bloqueantes abiertas para este registro en su IngestionRun
            blocking_issue = ValidationIssue.objects.filter(
                ingestion_run=run,
                entity_id=ev.external_record_id,
                issue_code__in=BLOCKING_VALIDATION_ISSUE_CODES,
                status__in=[ValidationIssue.Status.ABIERTA, ValidationIssue.Status.EN_REVISION],
            ).first()
            if blocking_issue is not None:
                reason = (
                    f"Registro bloqueado por incidencia abierta {blocking_issue.issue_code} "
                    f"(ValidationIssue#{blocking_issue.pk})."
                )
                audit = AuditEvent.objects.create(
                    actor_type=AuditEvent.ActorType.ADMIN_USER,
                    actor_id=actor_label,
                    entity_type="Evidence",
                    entity_id=str(ev.pk),
                    event_type="PROMOTION_REJECTED",
                    diff_after_json={
                        "reason": reason,
                        "blocking_issue_id": blocking_issue.pk,
                        "evidence_id": ev.pk,
                    },
                    ingestion_run=run,
                    review=review,
                )
                results.append(
                    PromotionRecordResult(
                        evidence_id=ev.pk,
                        external_record_id=ev.external_record_id,
                        entity_type="Evidence",
                        status="REJECTED",
                        reason=reason,
                        conflict_issue_ids=[blocking_issue.pk],
                        audit_event_ids=[audit.pk],
                    )
                )
                continue

            entity_type = ""
            if isinstance(ev.factual_metadata_json, dict):
                entity_type = str(ev.factual_metadata_json.get("entity_type") or "")
            if not entity_type and isinstance(ev.raw_payload_json, dict):
                if "cod_ipress" in ev.raw_payload_json or "COD_IPRESS" in ev.raw_payload_json:
                    entity_type = "Establishment"

            if entity_type == "Establishment":
                res = self._promote_establishment(
                    evidence=ev,
                    review=review,
                    requested_by=requested_by.strip(),
                    actor_label=actor_label,
                    before_commit_hook=before_commit_hook,
                )
            elif entity_type == "Document":
                res = self._promote_document(
                    evidence=ev,
                    review=review,
                    requested_by=requested_by.strip(),
                    actor_label=actor_label,
                    before_commit_hook=before_commit_hook,
                )
            else:
                reason = f"Tipo de entidad no soportado o ausente en staging: {entity_type!r}."
                audit = AuditEvent.objects.create(
                    actor_type=AuditEvent.ActorType.ADMIN_USER,
                    actor_id=actor_label,
                    entity_type="Evidence",
                    entity_id=str(ev.pk),
                    event_type="PROMOTION_REJECTED",
                    diff_after_json={"reason": reason, "evidence_id": ev.pk},
                    ingestion_run=run,
                    review=review,
                )
                res = PromotionRecordResult(
                    evidence_id=ev.pk,
                    external_record_id=ev.external_record_id,
                    entity_type=entity_type or "Unknown",
                    status="REJECTED",
                    reason=reason,
                    audit_event_ids=[audit.pk],
                )
            results.append(res)

        return PromotionBatchOutcome(
            review_id=review.pk,
            requested_by=requested_by.strip(),
            authorized_by_user_id=review.reviewer_user_id,
            results=results,
        )

    @transaction.atomic
    def revert_promotion(
        self,
        *,
        entity_type: str,
        entity_id: str,
        review: Review | None,
        requested_by: str,
    ) -> ReversalOutcome:
        """Revierte de forma auditable y no destructiva la ultima promocion de una entidad.

        Nunca borra Evidence, DocumentVersion, Address, GeographicLocation ni AuditEvent.
        """
        if review is None or review.pk is None or review.reviewer_user_id is None:
            raise PromotionAuthorizationError(
                "La reversion requiere una Review humana con reviewer_user."
            )
        if review.action not in {Review.Action.RETIRAR, Review.Action.RECHAZAR}:
            raise PromotionAuthorizationError(
                f"La reversion requiere Review con action RETIRAR o RECHAZAR (recibido: {review.action})."
            )
        if not review.rationale.strip():
            raise PromotionAuthorizationError("La reversion requiere rationale documentado.")

        last_promo = (
            AuditEvent.objects.filter(
                entity_type=entity_type,
                entity_id=str(entity_id),
                event_type__in=["STAGING_PROMOTED", "STAGING_PROMOTION_UPDATED"],
            )
            .order_by("-occurred_at", "-id")
            .first()
        )
        if last_promo is None:
            raise PromotionEligibilityError(
                f"No existe evento de promocion previo para {entity_type}:{entity_id}."
            )

        actor_label = self._actor_label(review, requested_by.strip() or "promotion-reverter")
        before_promo = last_promo.diff_before_json

        if entity_type == "Establishment":
            est = Establishment.objects.get(cod_ipress=str(entity_id))
            cur_addr = est.addresses.filter(is_current=True).first()
            cur_geo = est.locations.first()
            state_before_revert = _establishment_snapshot(est, cur_addr, cur_geo)

            if before_promo is None:
                mode = "RETIRED_INITIAL_PROMOTION"
                est.editorial_status = Establishment.EditorialStatus.RETIRADO
                est.is_publicly_visible = False
                est.save()
            else:
                mode = "RESTORED_PREVIOUS_STATE"
                est.name = before_promo["name"]
                est.establishment_type_id = before_promo["establishment_type_id"]
                est.organization_id = before_promo["organization_id"]
                est.category_raw = before_promo["category_raw"]
                est.operational_status = before_promo["operational_status"]
                est.editorial_status = before_promo["editorial_status"]
                est.is_publicly_visible = False
                est.phone_raw = before_promo["phone_raw"]
                est.phone_normalized = before_promo["phone_normalized"]
                est.phone_is_placeholder = before_promo["phone_is_placeholder"]
                est.schedule_raw = before_promo["schedule_raw"]
                est.activity_start_date = _parse_iso_date(before_promo.get("activity_start_date"))
                est.disa_name = before_promo["disa_name"]
                est.red_name = before_promo["red_name"]
                est.microred_name = before_promo["microred_name"]
                est.primary_evidence_id = before_promo["primary_evidence_id"]
                est.save()

                prev_addr_id = before_promo.get("current_address_id")
                if prev_addr_id and (cur_addr is None or cur_addr.pk != prev_addr_id):
                    est.addresses.filter(is_current=True).update(is_current=False)
                    est.addresses.filter(pk=prev_addr_id).update(is_current=True)

                prev_geo_id = before_promo.get("latest_geo_id")
                if prev_geo_id and (cur_geo is None or cur_geo.pk != prev_geo_id):
                    est.locations.filter(is_current=True).update(is_current=False)
                    est.locations.filter(pk=prev_geo_id).update(is_current=True)

            after_revert = _establishment_snapshot(
                est,
                est.addresses.filter(is_current=True).first(),
                est.locations.first(),
            )
            audit = AuditEvent.objects.create(
                actor_type=AuditEvent.ActorType.ADMIN_USER,
                actor_id=actor_label,
                entity_type="Establishment",
                entity_id=est.cod_ipress,
                event_type="PROMOTION_REVERTED",
                diff_before_json=state_before_revert,
                diff_after_json={
                    "reversal_mode": mode,
                    "reverted_audit_event_id": last_promo.pk,
                    "state": after_revert,
                    "requested_by": requested_by.strip(),
                    "authorized_by_review_id": review.pk,
                    "authorized_by_user_id": review.reviewer_user_id,
                    "evidences_deleted": 0,
                },
                ingestion_run=last_promo.ingestion_run,
                review=review,
            )
            return ReversalOutcome(
                entity_type="Establishment",
                entity_id=est.cod_ipress,
                reversal_mode=mode,
                review_id=review.pk,
                audit_event_id=audit.pk,
            )

        if entity_type == "Document":
            doc = Document.objects.get(pk=int(entity_id))
            cur_ver = doc.versions.first()
            state_before_revert = _document_snapshot(doc, cur_ver)

            if before_promo is None:
                mode = "RETIRED_INITIAL_PROMOTION"
                doc.publication_status = Document.PublicationStatus.RETIRADO
                doc.processing_status = Document.ProcessingStatus.DESCARTADO
                doc.save()
                if cur_ver is not None:
                    cur_ver.publication_status = Document.PublicationStatus.RETIRADO
                    cur_ver.processing_status = Document.ProcessingStatus.DESCARTADO
                    cur_ver.save()
            else:
                mode = "RESTORED_PREVIOUS_STATE"
                doc.title = before_promo["title"]
                doc.document_type = before_promo["document_type"]
                doc.published_at = _parse_iso_date(before_promo.get("published_at"))
                doc.processing_status = before_promo["processing_status"]
                doc.review_status = before_promo["review_status"]
                doc.validity_status = before_promo["validity_status"]
                doc.publication_status = Document.PublicationStatus.NO_PUBLICADO
                doc.save()
                if cur_ver is not None and cur_ver.pk != before_promo.get("latest_version_id"):
                    cur_ver.publication_status = Document.PublicationStatus.ARCHIVADO
                    cur_ver.processing_status = Document.ProcessingStatus.DESCARTADO
                    cur_ver.save()

            after_revert = _document_snapshot(doc, doc.versions.first())
            audit = AuditEvent.objects.create(
                actor_type=AuditEvent.ActorType.ADMIN_USER,
                actor_id=actor_label,
                entity_type="Document",
                entity_id=str(doc.pk),
                event_type="PROMOTION_REVERTED",
                diff_before_json=state_before_revert,
                diff_after_json={
                    "reversal_mode": mode,
                    "reverted_audit_event_id": last_promo.pk,
                    "state": after_revert,
                    "requested_by": requested_by.strip(),
                    "authorized_by_review_id": review.pk,
                    "authorized_by_user_id": review.reviewer_user_id,
                    "evidences_deleted": 0,
                    "versions_deleted": 0,
                },
                ingestion_run=last_promo.ingestion_run,
                review=review,
            )
            return ReversalOutcome(
                entity_type="Document",
                entity_id=str(doc.pk),
                reversal_mode=mode,
                review_id=review.pk,
                audit_event_id=audit.pk,
            )

        raise PromotionEligibilityError(f"entity_type no soportado para reversion: {entity_type!r}.")

    def describe_data_provenance(self, entity: Establishment | Document) -> dict[str, Any]:
        """Distingue explicitamente campos importados de staging vs campos curados manualmente."""
        if isinstance(entity, Establishment):
            geo = entity.locations.first()
            curated_fields: list[str] = []
            imported_fields = [
                "cod_ipress",
                "name",
                "operational_status",
                "category_raw",
                "phone_raw",
                "schedule_raw",
                "disa_name",
                "red_name",
                "microred_name",
            ]
            if self._is_establishment_curated(entity):
                curated_fields.extend(["editorial_status", "last_verified_at", "is_publicly_visible"])
            if geo is not None:
                imported_fields.extend(["GeographicLocation.raw_norte_lat", "GeographicLocation.raw_este_lon"])
                if self._is_geo_curated(geo):
                    curated_fields.extend(
                        [
                            "GeographicLocation.validated_lat",
                            "GeographicLocation.validated_lon",
                            "GeographicLocation.confidence_state",
                            "GeographicLocation.is_mappable",
                        ]
                    )
            review_ids = list(
                Review.objects.filter(
                    Q(entity_type="Establishment", entity_id__in=[entity.cod_ipress, str(entity.pk)])
                    | Q(entity_type="Evidence", entity_id=str(entity.primary_evidence_id))
                    | Q(
                        entity_type="IngestionRun",
                        entity_id=str(entity.primary_evidence.ingestion_run_id),
                    )
                )
                .values_list("id", flat=True)
                .order_by("id")
            )
            return {
                "entity_type": "Establishment",
                "entity_id": entity.cod_ipress,
                "source_code": entity.source.code,
                "primary_evidence_id": entity.primary_evidence_id,
                "ingestion_run_id": entity.primary_evidence.ingestion_run_id,
                "imported_fields": imported_fields,
                "curated_fields": curated_fields,
                "has_manual_curation": bool(curated_fields),
                "review_ids": review_ids,
            }

        if isinstance(entity, Document):
            latest_ver = entity.versions.first()
            curated_fields = []
            if entity.validity_status != Document.ValidityStatus.NO_VERIFICADA:
                curated_fields.append("validity_status")
            if entity.review_status != Document.ReviewStatus.PENDIENTE_REVISION:
                curated_fields.append("review_status")
            if entity.publication_status != Document.PublicationStatus.NO_PUBLICADO:
                curated_fields.append("publication_status")
            if entity.last_reviewed_at is not None:
                curated_fields.append("last_reviewed_at")
            if latest_ver and latest_ver.summary_plain_language:
                curated_fields.append("DocumentVersion.summary_plain_language")
            return {
                "entity_type": "Document",
                "entity_id": str(entity.pk),
                "norm_number": entity.norm_number,
                "latest_version_id": latest_ver.pk if latest_ver else None,
                "latest_evidence_id": latest_ver.evidence_id if latest_ver else None,
                "ingestion_run_id": latest_ver.evidence.ingestion_run_id if latest_ver else None,
                "imported_fields": [
                    "title",
                    "document_type",
                    "norm_number",
                    "published_at",
                    "DocumentSource.official_url",
                    "DocumentSource.pdf_url",
                ],
                "curated_fields": curated_fields,
                "has_manual_curation": bool(curated_fields),
            }

        raise TypeError(f"Entidad no soportada: {type(entity).__name__}")
