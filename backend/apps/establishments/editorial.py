"""Servicio editorial y de curaduria geografica auditado Capa 2 -> Capa 3 (F4-02).

Reutiliza el patron de `StagingPromotionService`, `Review`, `ValidationIssue` y
`AuditEvent` append-only sin introducir un segundo sistema de auditoria ni nuevas
entidades fuera de las 17 aprobadas en ADR-06.

Separa estrictamente:
1. Validacion de calidad geografica (`verify_location_manually`, `hide_location_pin`):
   - Nunca autoriza ni publica automaticamente el establecimiento.
   - `DECLARADA_EN_PERU` nunca se considera mapeable ni corroborada.
   - Conserva siempre `raw_norte_lat`, `raw_este_lon`, `evidence` e historial.
2. Autorizacion editorial (`authorize_for_publication`):
   - Exige establecimiento `ACTIVO` ya promovido a Capa 2 y sin bloqueos abiertos.
   - Avanza a `editorial_status=APROBACION_LOTE` con `is_publicly_visible=False`
     (nunca publica automaticamente).
3. Publicacion controlada (`publish_establishment`):
   - Bloqueada estrictamente mientras `settings.SANVIA_PUBLIC_CATALOG_ENABLED=False`.
   - Incluso cuando se habilite en una fase futura, exige `APROBACION_LOTE`,
     `ACTIVO` y una `Review` humana de aprobacion vigente.
4. Reversion controlada no destructiva (`revert_editorial_action`):
   - Restaura el estado previo desde `AuditEvent.diff_before_json` sin borrar
     `Evidence`, `GeographicLocation` ni `AuditEvent`.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from enum import StrEnum
from typing import Any, Callable
from urllib.parse import urlparse

from django.conf import settings
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from apps.audit.models import AuditEvent
from apps.establishments.models import (
    PERU_LAT_MAX,
    PERU_LAT_MIN,
    PERU_LON_MAX,
    PERU_LON_MIN,
    Establishment,
    GeographicLocation,
)
from apps.ingestion.promotion import BLOCKING_VALIDATION_ISSUE_CODES
from apps.validation.models import Review, ValidationIssue


class EditorialServiceError(Exception):
    """Error base del servicio editorial y de curaduria geografica."""


class EditorialAuthorizationError(EditorialServiceError, PermissionError):
    """Lanzado cuando falta una Review humana valida, vigente y compatible."""


class EditorialTransitionError(EditorialServiceError, ValueError):
    """Lanzado cuando el registro o los parametros incumplen las reglas de transicion."""


class PublicationDisabledError(EditorialServiceError, PermissionError):
    """Lanzado cuando se intenta publicar mientras SANVIA_PUBLIC_CATALOG_ENABLED=False."""


EDITORIAL_REVIEW_PERMISSION = "establishments.can_review_establishments"
EDITORIAL_RATIONALE_MIN_LENGTH = 5
EDITORIAL_RATIONALE_MAX_LENGTH = 2000


class EditorialDecision(StrEnum):
    """Decisiones editoriales humanas permitidas en el flujo F7 (sin autopublicacion)."""

    APROBAR_EDITORIAL = "APROBAR_EDITORIAL"
    REQUIERE_CORRECCION = "REQUIERE_CORRECCION"
    REQUIERE_EVIDENCIA = "REQUIERE_EVIDENCIA"
    RECHAZAR_PUBLICACION = "RECHAZAR_PUBLICACION"
    OCULTAR_PIN = "OCULTAR_PIN"


EDITORIAL_REVERTIBLE_EVENTS: tuple[str, ...] = (
    "ESTABLISHMENT_PUBLISHED",
    "ESTABLISHMENT_AUTHORIZED_FOR_PUBLICATION",
    "LOCATION_VERIFIED_MANUALLY",
    "LOCATION_PIN_HIDDEN",
)


@dataclass(frozen=True)
class EditorialOperationOutcome:
    entity_type: str
    entity_id: str
    operation: str
    status: str  # APPLIED | UNCHANGED | REVERTED
    review_id: int
    authorized_by_user_id: int
    audit_event_id: int | None = None
    location_id: int | None = None
    reason: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "entity_type": self.entity_type,
            "entity_id": self.entity_id,
            "operation": self.operation,
            "status": self.status,
            "review_id": self.review_id,
            "authorized_by_user_id": self.authorized_by_user_id,
            "audit_event_id": self.audit_event_id,
            "location_id": self.location_id,
            "reason": self.reason,
        }


def _quantize_coord(value: Decimal | str | float, field_name: str) -> Decimal:
    try:
        dec = Decimal(str(value).strip())
        if not dec.is_finite():
            raise EditorialTransitionError(f"{field_name} no es un numero finito.")
        return dec.quantize(Decimal("0.0000001"))
    except (InvalidOperation, ValueError) as exc:
        raise EditorialTransitionError(f"{field_name} invalido: {value!r}.") from exc


def _snapshot_establishment_editorial(
    est: Establishment,
    loc: GeographicLocation | None,
) -> dict[str, Any]:
    return {
        "cod_ipress": est.cod_ipress,
        "operational_status": est.operational_status,
        "editorial_status": est.editorial_status,
        "is_publicly_visible": est.is_publicly_visible,
        "primary_evidence_id": est.primary_evidence_id,
        "last_verified_at": est.last_verified_at.isoformat() if est.last_verified_at else None,
        "location": (
            {
                "location_id": loc.pk,
                "evidence_id": loc.evidence_id,
                "raw_norte_lat": str(loc.raw_norte_lat) if loc.raw_norte_lat is not None else None,
                "raw_este_lon": str(loc.raw_este_lon) if loc.raw_este_lon is not None else None,
                "validated_lat": str(loc.validated_lat) if loc.validated_lat is not None else None,
                "validated_lon": str(loc.validated_lon) if loc.validated_lon is not None else None,
                "confidence_state": loc.confidence_state,
                "precision_level": loc.precision_level,
                "cluster_id": loc.cluster_id,
                "cluster_size": loc.cluster_size,
                "crosses_ubigeo": loc.crosses_ubigeo,
                "distance_to_declared_dept_km": (
                    str(loc.distance_to_declared_dept_km)
                    if loc.distance_to_declared_dept_km is not None
                    else None
                ),
                "corroboration_source": loc.corroboration_source,
                "is_mappable": loc.is_mappable,
                "is_current": loc.is_current,
                "last_verified_at": (
                    loc.last_verified_at.isoformat() if loc.last_verified_at else None
                ),
            }
            if loc is not None
            else None
        ),
    }


def describe_lifecycle_stage(establishment: Establishment) -> dict[str, Any]:
    """Distingue explicitamente las etapas del ciclo de vida sin mezclar calidad geo y publicacion."""
    loc = establishment.locations.filter(is_current=True).first() or establishment.locations.first()
    geo_corroborated = bool(
        loc is not None
        and loc.is_mappable
        and loc.confidence_state in GeographicLocation.MAPPABLE_CONFIDENCE_STATES
    )

    if establishment.is_publicly_visible and establishment.editorial_status == Establishment.EditorialStatus.PUBLICADO:
        editorial_stage = "PUBLICADO"
    elif establishment.editorial_status == Establishment.EditorialStatus.APROBACION_LOTE:
        editorial_stage = "AUTORIZADO_PUBLICACION"
    elif establishment.editorial_status in {
        Establishment.EditorialStatus.VALIDADO_TECNICAMENTE,
        Establishment.EditorialStatus.EN_REVISION_MANUAL,
    }:
        editorial_stage = "REVISADO_CAPA2"
    elif establishment.editorial_status == Establishment.EditorialStatus.CAPTURADO_STAGING:
        editorial_stage = "EN_STAGING"
    else:
        editorial_stage = establishment.editorial_status

    return {
        "cod_ipress": establishment.cod_ipress,
        "editorial_stage": editorial_stage,
        "editorial_status": establishment.editorial_status,
        "is_publicly_visible": establishment.is_publicly_visible,
        "operational_status": establishment.operational_status,
        "geographic_stage": (
            "VALIDADO_GEOGRAFICAMENTE"
            if geo_corroborated
            else (loc.confidence_state if loc is not None else "SIN_COORDENADAS")
        ),
        "is_mappable": bool(loc.is_mappable) if loc is not None else False,
        "primary_evidence_id": establishment.primary_evidence_id,
    }


class EstablishmentEditorialService:
    """Servicio transaccional auditado para curaduria geografica y autorizacion Capa 2 -> Capa 3."""

    def _actor_label(self, review: Review, requested_by: str) -> str:
        username = review.reviewer_user.get_username() if review.reviewer_user else "unknown"
        return f"{requested_by}|reviewed_by:{username}(review:{review.pk})"[:128]

    def _validate_review(
        self,
        *,
        review: Review | None,
        allowed_actions: set[str],
        establishment: Establishment,
        location: GeographicLocation | None,
        incompatible_newer_actions: set[str],
        require_not_older_than_evidence: bool = True,
        expected_evidence_id: int | None = None,
    ) -> None:
        if review is None or review.pk is None:
            raise EditorialAuthorizationError(
                "La operacion editorial exige una Review humana persistida."
            )
        if review.reviewer_user_id is None:
            raise EditorialAuthorizationError(
                f"Review#{review.pk} carece de reviewer_user humano."
            )
        if not (review.rationale or "").strip():
            raise EditorialAuthorizationError(
                f"Review#{review.pk} requiere rationale documentado."
            )
        if review.action not in allowed_actions:
            raise EditorialAuthorizationError(
                f"Review#{review.pk} tiene action={review.action}; se requiere una de {sorted(allowed_actions)}."
            )

        est_ids = {establishment.cod_ipress, str(establishment.pk)}
        matches_est = review.entity_type == "Establishment" and review.entity_id in est_ids
        matches_loc = (
            location is not None
            and review.entity_type == "GeographicLocation"
            and review.entity_id == str(location.pk)
        )
        if not (matches_est or matches_loc):
            raise EditorialAuthorizationError(
                f"Review#{review.pk} ({review.entity_type}:{review.entity_id}) no corresponde a "
                f"Establishment {establishment.cod_ipress}"
                + (f" ni a GeographicLocation#{location.pk}." if location else ".")
            )

        if expected_evidence_id is not None and establishment.primary_evidence_id != expected_evidence_id:
            raise EditorialAuthorizationError(
                f"La version de evidencia del establecimiento cambio "
                f"(esperada Evidence#{expected_evidence_id}, actual Evidence#{establishment.primary_evidence_id})."
            )

        if require_not_older_than_evidence:
            ref_evidence = location.evidence if (matches_loc and location is not None) else establishment.primary_evidence
            if review.reviewed_at < ref_evidence.captured_at:
                raise EditorialAuthorizationError(
                    f"Review#{review.pk} ({review.reviewed_at.isoformat()}) es anterior a la evidencia vigente "
                    f"Evidence#{ref_evidence.pk} ({ref_evidence.captured_at.isoformat()}); revision obsoleta."
                )

        # Impedir ejecucion si existe rechazo o revision incompatible posterior
        entity_filter = Q(entity_type="Establishment", entity_id__in=list(est_ids))
        if location is not None:
            entity_filter |= Q(entity_type="GeographicLocation", entity_id=str(location.pk))

        newer_conflict = (
            Review.objects.filter(
                action__in=incompatible_newer_actions,
                reviewed_at__gte=review.reviewed_at,
            )
            .filter(entity_filter)
            .exclude(pk=review.pk)
            .order_by("-reviewed_at", "-id")
            .first()
        )
        if newer_conflict is not None:
            raise EditorialAuthorizationError(
                f"Existe una Review posterior incompatible (Review#{newer_conflict.pk}, "
                f"action={newer_conflict.action}) para {establishment.cod_ipress}."
            )

    def _current_location(self, establishment: Establishment) -> GeographicLocation | None:
        return (
            establishment.locations.filter(is_current=True).first()
            or establishment.locations.first()
        )

    def _has_open_blocking_issues(self, establishment: Establishment) -> bool:
        return ValidationIssue.objects.filter(
            entity_type="Establishment",
            entity_id__in=[establishment.cod_ipress, str(establishment.pk)],
            issue_code__in=BLOCKING_VALIDATION_ISSUE_CODES,
            status__in=[ValidationIssue.Status.ABIERTA, ValidationIssue.Status.EN_REVISION],
        ).exists()

    @transaction.atomic
    def verify_location_manually(
        self,
        establishment: Establishment,
        *,
        validated_lat: Decimal | str | float,
        validated_lon: Decimal | str | float,
        corroboration_source: str,
        review: Review,
        requested_by: str,
        precision_level: str = GeographicLocation.PrecisionLevel.EXACTA,
        expected_location_id: int | None = None,
        before_commit_hook: Callable[[], None] | None = None,
    ) -> EditorialOperationOutcome:
        """Valida manualmente una coordenada (calidad geografica). Nunca publica el establecimiento."""
        if not requested_by.strip():
            raise EditorialTransitionError("requested_by es obligatorio.")
        source_clean = (corroboration_source or "").strip()
        if not source_clean:
            raise EditorialTransitionError(
                "corroboration_source es obligatorio para marcar VERIFICADA_MANUALMENTE."
            )
        if precision_level not in {
            GeographicLocation.PrecisionLevel.EXACTA,
            GeographicLocation.PrecisionLevel.APROXIMADA,
        }:
            raise EditorialTransitionError(
                f"precision_level invalido para verificacion manual: {precision_level!r}."
            )

        lat_dec = _quantize_coord(validated_lat, "validated_lat")
        lon_dec = _quantize_coord(validated_lon, "validated_lon")
        if lat_dec == Decimal("0") and lon_dec == Decimal("0"):
            raise EditorialTransitionError("Coordenada validada (0, 0) rechazada.")
        if not (PERU_LAT_MIN <= lat_dec <= PERU_LAT_MAX and PERU_LON_MIN <= lon_dec <= PERU_LON_MAX):
            raise EditorialTransitionError(
                f"Coordenada validada ({lat_dec}, {lon_dec}) fuera del bounding box de Peru."
            )

        est = Establishment.objects.select_for_update().select_related("primary_evidence").get(
            pk=establishment.pk
        )
        current_loc = self._current_location(est)
        if current_loc is None:
            raise EditorialTransitionError(
                f"Establishment {est.cod_ipress} carece de GeographicLocation base en Capa 2."
            )
        if expected_location_id is not None and current_loc.pk != expected_location_id:
            raise EditorialAuthorizationError(
                f"GeographicLocation vigente cambio (esperada #{expected_location_id}, actual #{current_loc.pk})."
            )

        self._validate_review(
            review=review,
            allowed_actions={Review.Action.CORREGIR_COORDENADA},
            establishment=est,
            location=current_loc,
            incompatible_newer_actions={
                Review.Action.RECHAZAR,
                Review.Action.OCULTAR_PIN,
                Review.Action.RETIRAR,
                Review.Action.CORREGIR_COORDENADA,
            },
        )

        # Idempotencia ante reintentos
        if (
            current_loc.confidence_state == GeographicLocation.ConfidenceState.VERIFICADA_MANUALMENTE
            and current_loc.is_mappable is True
            and current_loc.validated_lat == lat_dec
            and current_loc.validated_lon == lon_dec
            and current_loc.precision_level == precision_level
            and current_loc.corroboration_source == source_clean
        ):
            return EditorialOperationOutcome(
                entity_type="GeographicLocation",
                entity_id=est.cod_ipress,
                operation="VERIFY_LOCATION_MANUALLY",
                status="UNCHANGED",
                review_id=review.pk,
                authorized_by_user_id=review.reviewer_user_id,
                location_id=current_loc.pk,
                reason="Ubicacion ya verificada manualmente con los mismos valores.",
            )

        before_snap = _snapshot_establishment_editorial(est, current_loc)
        now = timezone.now()

        # Historial no destructivo: desactivar bandera vigente previa y crear nueva fila
        est.locations.filter(is_current=True).update(is_current=False)
        new_loc = GeographicLocation.objects.create(
            establishment=est,
            raw_norte_lat=current_loc.raw_norte_lat,
            raw_este_lon=current_loc.raw_este_lon,
            validated_lat=lat_dec,
            validated_lon=lon_dec,
            confidence_state=GeographicLocation.ConfidenceState.VERIFICADA_MANUALMENTE,
            precision_level=precision_level,
            cluster_id=current_loc.cluster_id,
            cluster_size=current_loc.cluster_size,
            crosses_ubigeo=False,
            distance_to_declared_dept_km=current_loc.distance_to_declared_dept_km,
            corroboration_source=source_clean[:128],
            is_mappable=True,
            is_current=True,
            captured_at=current_loc.captured_at,
            last_verified_at=now,
            evidence=current_loc.evidence,
        )

        if review.validation_issue_id:
            ValidationIssue.objects.filter(pk=review.validation_issue_id).update(
                status=ValidationIssue.Status.RESUELTA
            )

        if before_commit_hook is not None:
            before_commit_hook()

        after_snap = _snapshot_establishment_editorial(est, new_loc)
        audit = AuditEvent.objects.create(
            actor_type=AuditEvent.ActorType.ADMIN_USER,
            actor_id=self._actor_label(review, requested_by),
            entity_type="GeographicLocation",
            entity_id=est.cod_ipress,
            event_type="LOCATION_VERIFIED_MANUALLY",
            diff_before_json=before_snap,
            diff_after_json={
                **after_snap,
                "requested_by": requested_by,
                "review_rationale": review.rationale,
                "supporting_source_url": review.supporting_source_url,
            },
            ingestion_run=current_loc.evidence.ingestion_run,
            review=review,
        )
        return EditorialOperationOutcome(
            entity_type="GeographicLocation",
            entity_id=est.cod_ipress,
            operation="VERIFY_LOCATION_MANUALLY",
            status="APPLIED",
            review_id=review.pk,
            authorized_by_user_id=review.reviewer_user_id,
            audit_event_id=audit.pk,
            location_id=new_loc.pk,
        )

    @transaction.atomic
    def hide_location_pin(
        self,
        establishment: Establishment,
        *,
        review: Review,
        requested_by: str,
        downgrade_confidence_state: str | None = None,
        before_commit_hook: Callable[[], None] | None = None,
    ) -> EditorialOperationOutcome:
        """Oculta el pin de una ubicacion (is_mappable=False) limpiando geom_point en PostGIS."""
        if not requested_by.strip():
            raise EditorialTransitionError("requested_by es obligatorio.")

        est = Establishment.objects.select_for_update().select_related("primary_evidence").get(
            pk=establishment.pk
        )
        current_loc = self._current_location(est)
        if current_loc is None:
            raise EditorialTransitionError(
                f"Establishment {est.cod_ipress} carece de GeographicLocation."
            )

        self._validate_review(
            review=review,
            allowed_actions={Review.Action.OCULTAR_PIN},
            establishment=est,
            location=current_loc,
            incompatible_newer_actions={
                Review.Action.CORREGIR_COORDENADA,
                Review.Action.RECHAZAR,
            },
        )

        target_state = downgrade_confidence_state or (
            GeographicLocation.ConfidenceState.INCONSISTENCIA_TERRITORIAL
            if current_loc.confidence_state in GeographicLocation.MAPPABLE_CONFIDENCE_STATES
            else current_loc.confidence_state
        )
        if target_state not in GeographicLocation.NON_MAPPABLE_STATES:
            raise EditorialTransitionError(
                f"Estado destino {target_state!r} no corresponde a un estado no mapeable."
            )

        if current_loc.is_mappable is False and current_loc.confidence_state == target_state:
            return EditorialOperationOutcome(
                entity_type="GeographicLocation",
                entity_id=est.cod_ipress,
                operation="HIDE_LOCATION_PIN",
                status="UNCHANGED",
                review_id=review.pk,
                authorized_by_user_id=review.reviewer_user_id,
                location_id=current_loc.pk,
                reason="El pin ya se encontraba oculto con el mismo estado de confianza.",
            )

        before_snap = _snapshot_establishment_editorial(est, current_loc)
        est.locations.filter(is_current=True).update(is_current=False)
        new_loc = GeographicLocation.objects.create(
            establishment=est,
            raw_norte_lat=current_loc.raw_norte_lat,
            raw_este_lon=current_loc.raw_este_lon,
            validated_lat=current_loc.validated_lat,
            validated_lon=current_loc.validated_lon,
            confidence_state=target_state,
            precision_level=GeographicLocation.PrecisionLevel.NINGUNA,
            cluster_id=current_loc.cluster_id,
            cluster_size=current_loc.cluster_size,
            crosses_ubigeo=current_loc.crosses_ubigeo,
            distance_to_declared_dept_km=current_loc.distance_to_declared_dept_km,
            corroboration_source=current_loc.corroboration_source,
            is_mappable=False,
            is_current=True,
            captured_at=current_loc.captured_at,
            last_verified_at=current_loc.last_verified_at,
            evidence=current_loc.evidence,
        )

        if before_commit_hook is not None:
            before_commit_hook()

        after_snap = _snapshot_establishment_editorial(est, new_loc)
        audit = AuditEvent.objects.create(
            actor_type=AuditEvent.ActorType.ADMIN_USER,
            actor_id=self._actor_label(review, requested_by),
            entity_type="GeographicLocation",
            entity_id=est.cod_ipress,
            event_type="LOCATION_PIN_HIDDEN",
            diff_before_json=before_snap,
            diff_after_json={
                **after_snap,
                "requested_by": requested_by,
                "review_rationale": review.rationale,
            },
            ingestion_run=current_loc.evidence.ingestion_run,
            review=review,
        )
        return EditorialOperationOutcome(
            entity_type="GeographicLocation",
            entity_id=est.cod_ipress,
            operation="HIDE_LOCATION_PIN",
            status="APPLIED",
            review_id=review.pk,
            authorized_by_user_id=review.reviewer_user_id,
            audit_event_id=audit.pk,
            location_id=new_loc.pk,
        )

    @transaction.atomic
    def authorize_for_publication(
        self,
        establishment: Establishment,
        *,
        review: Review,
        requested_by: str,
        expected_evidence_id: int | None = None,
        before_commit_hook: Callable[[], None] | None = None,
    ) -> EditorialOperationOutcome:
        """Autoriza editorialmente un establecimiento (APROBACION_LOTE) SIN publicarlo automaticamente."""
        if not requested_by.strip():
            raise EditorialTransitionError("requested_by es obligatorio.")

        est = Establishment.objects.select_for_update().select_related("primary_evidence").get(
            pk=establishment.pk
        )
        current_loc = self._current_location(est)

        self._validate_review(
            review=review,
            allowed_actions={Review.Action.APROBAR},
            establishment=est,
            location=None,
            incompatible_newer_actions={
                Review.Action.RECHAZAR,
                Review.Action.RETIRAR,
                Review.Action.SUSTITUIR,
            },
            expected_evidence_id=expected_evidence_id,
        )

        if est.operational_status != Establishment.OperationalStatus.ACTIVO:
            raise EditorialTransitionError(
                f"No se puede autorizar publicacion de Establishment {est.cod_ipress} "
                f"con operational_status={est.operational_status} (se requiere ACTIVO)."
            )
        if est.editorial_status == Establishment.EditorialStatus.CAPTURADO_STAGING:
            raise EditorialTransitionError(
                f"Establishment {est.cod_ipress} sigue en CAPTURADO_STAGING; "
                "debe promoverse primero a Capa 2."
            )
        if est.editorial_status in {
            Establishment.EditorialStatus.RETIRADO,
            Establishment.EditorialStatus.SUSTITUIDO,
        }:
            raise EditorialTransitionError(
                f"Establishment {est.cod_ipress} esta en estado terminal {est.editorial_status}."
            )
        if self._has_open_blocking_issues(est):
            raise EditorialTransitionError(
                f"Establishment {est.cod_ipress} tiene ValidationIssue bloqueante abierta."
            )

        # Idempotencia
        if (
            est.editorial_status == Establishment.EditorialStatus.APROBACION_LOTE
            and est.is_publicly_visible is False
        ):
            return EditorialOperationOutcome(
                entity_type="Establishment",
                entity_id=est.cod_ipress,
                operation="AUTHORIZE_FOR_PUBLICATION",
                status="UNCHANGED",
                review_id=review.pk,
                authorized_by_user_id=review.reviewer_user_id,
                reason="Establecimiento ya autorizado en APROBACION_LOTE (sin publicar).",
            )

        if est.editorial_status == Establishment.EditorialStatus.PUBLICADO:
            raise EditorialTransitionError(
                f"Establishment {est.cod_ipress} ya esta PUBLICADO."
            )

        before_snap = _snapshot_establishment_editorial(est, current_loc)
        est.editorial_status = Establishment.EditorialStatus.APROBACION_LOTE
        est.is_publicly_visible = False  # Prohibicion estricta de autopublicacion
        est.last_verified_at = timezone.now()
        est.save()

        if before_commit_hook is not None:
            before_commit_hook()

        after_snap = _snapshot_establishment_editorial(est, current_loc)
        audit = AuditEvent.objects.create(
            actor_type=AuditEvent.ActorType.ADMIN_USER,
            actor_id=self._actor_label(review, requested_by),
            entity_type="Establishment",
            entity_id=est.cod_ipress,
            event_type="ESTABLISHMENT_AUTHORIZED_FOR_PUBLICATION",
            diff_before_json=before_snap,
            diff_after_json={
                **after_snap,
                "requested_by": requested_by,
                "review_rationale": review.rationale,
            },
            ingestion_run=est.primary_evidence.ingestion_run,
            review=review,
        )
        return EditorialOperationOutcome(
            entity_type="Establishment",
            entity_id=est.cod_ipress,
            operation="AUTHORIZE_FOR_PUBLICATION",
            status="APPLIED",
            review_id=review.pk,
            authorized_by_user_id=review.reviewer_user_id,
            audit_event_id=audit.pk,
        )

    @transaction.atomic
    def publish_establishment(
        self,
        establishment: Establishment,
        *,
        review: Review,
        requested_by: str,
        expected_evidence_id: int | None = None,
        before_commit_hook: Callable[[], None] | None = None,
    ) -> EditorialOperationOutcome:
        """Publica en Capa 3 un establecimiento autorizado. Bloqueado si SANVIA_PUBLIC_CATALOG_ENABLED=False."""
        if not bool(getattr(settings, "SANVIA_PUBLIC_CATALOG_ENABLED", False)):
            raise PublicationDisabledError(
                "Publicacion ciudadana deshabilitada (SANVIA_PUBLIC_CATALOG_ENABLED=False)."
            )
        if not requested_by.strip():
            raise EditorialTransitionError("requested_by es obligatorio.")

        est = Establishment.objects.select_for_update().select_related("primary_evidence").get(
            pk=establishment.pk
        )
        current_loc = self._current_location(est)

        self._validate_review(
            review=review,
            allowed_actions={Review.Action.APROBAR},
            establishment=est,
            location=None,
            incompatible_newer_actions={
                Review.Action.RECHAZAR,
                Review.Action.RETIRAR,
                Review.Action.SUSTITUIR,
            },
            expected_evidence_id=expected_evidence_id,
        )

        if est.operational_status != Establishment.OperationalStatus.ACTIVO:
            raise EditorialTransitionError(
                f"Solo establecimientos ACTIVO pueden publicarse (actual: {est.operational_status})."
            )
        if self._has_open_blocking_issues(est):
            raise EditorialTransitionError(
                f"Establishment {est.cod_ipress} tiene ValidationIssue bloqueante abierta."
            )

        if (
            est.editorial_status == Establishment.EditorialStatus.PUBLICADO
            and est.is_publicly_visible is True
        ):
            return EditorialOperationOutcome(
                entity_type="Establishment",
                entity_id=est.cod_ipress,
                operation="PUBLISH_ESTABLISHMENT",
                status="UNCHANGED",
                review_id=review.pk,
                authorized_by_user_id=review.reviewer_user_id,
                reason="Establecimiento ya publicado.",
            )

        if est.editorial_status != Establishment.EditorialStatus.APROBACION_LOTE:
            raise EditorialTransitionError(
                f"Establishment {est.cod_ipress} debe estar en APROBACION_LOTE antes de publicarse "
                f"(actual: {est.editorial_status})."
            )

        before_snap = _snapshot_establishment_editorial(est, current_loc)
        est.editorial_status = Establishment.EditorialStatus.PUBLICADO
        est.is_publicly_visible = True
        est.last_verified_at = timezone.now()
        est.save()

        if before_commit_hook is not None:
            before_commit_hook()

        after_snap = _snapshot_establishment_editorial(est, current_loc)
        audit = AuditEvent.objects.create(
            actor_type=AuditEvent.ActorType.ADMIN_USER,
            actor_id=self._actor_label(review, requested_by),
            entity_type="Establishment",
            entity_id=est.cod_ipress,
            event_type="ESTABLISHMENT_PUBLISHED",
            diff_before_json=before_snap,
            diff_after_json={
                **after_snap,
                "requested_by": requested_by,
                "review_rationale": review.rationale,
            },
            ingestion_run=est.primary_evidence.ingestion_run,
            review=review,
        )
        return EditorialOperationOutcome(
            entity_type="Establishment",
            entity_id=est.cod_ipress,
            operation="PUBLISH_ESTABLISHMENT",
            status="APPLIED",
            review_id=review.pk,
            authorized_by_user_id=review.reviewer_user_id,
            audit_event_id=audit.pk,
        )

    @transaction.atomic
    def revert_editorial_action(
        self,
        establishment: Establishment,
        *,
        review: Review,
        requested_by: str,
        before_commit_hook: Callable[[], None] | None = None,
    ) -> EditorialOperationOutcome:
        """Revierte de forma auditable y no destructiva la ultima accion editorial o geografica."""
        if not requested_by.strip():
            raise EditorialTransitionError("requested_by es obligatorio.")

        est = Establishment.objects.select_for_update().select_related("primary_evidence").get(
            pk=establishment.pk
        )
        current_loc = self._current_location(est)

        self._validate_review(
            review=review,
            allowed_actions={Review.Action.RETIRAR, Review.Action.RECHAZAR},
            establishment=est,
            location=current_loc,
            incompatible_newer_actions=set(),
            require_not_older_than_evidence=False,
        )

        last_event = (
            AuditEvent.objects.filter(
                entity_id=est.cod_ipress,
                event_type__in=EDITORIAL_REVERTIBLE_EVENTS,
            )
            .order_by("-occurred_at", "-id")
            .first()
        )
        if last_event is None or not isinstance(last_event.diff_before_json, dict):
            raise EditorialTransitionError(
                f"No existe evento editorial reversible previo para {est.cod_ipress}."
            )

        before_state = last_event.diff_before_json
        current_snap = _snapshot_establishment_editorial(est, current_loc)
        restored_loc = current_loc

        if last_event.event_type in {"LOCATION_VERIFIED_MANUALLY", "LOCATION_PIN_HIDDEN"}:
            prev_loc_data = before_state.get("location")
            if not isinstance(prev_loc_data, dict) or current_loc is None:
                raise EditorialTransitionError("Estado geografico previo no reconstruible.")
            prev_val_lat = (
                Decimal(prev_loc_data["validated_lat"])
                if prev_loc_data.get("validated_lat") is not None
                else None
            )
            prev_val_lon = (
                Decimal(prev_loc_data["validated_lon"])
                if prev_loc_data.get("validated_lon") is not None
                else None
            )
            prev_last_ver = (
                timezone.datetime.fromisoformat(prev_loc_data["last_verified_at"])
                if prev_loc_data.get("last_verified_at")
                else None
            )
            est.locations.filter(is_current=True).update(is_current=False)
            restored_loc = GeographicLocation.objects.create(
                establishment=est,
                raw_norte_lat=current_loc.raw_norte_lat,
                raw_este_lon=current_loc.raw_este_lon,
                validated_lat=prev_val_lat,
                validated_lon=prev_val_lon,
                confidence_state=prev_loc_data["confidence_state"],
                precision_level=prev_loc_data["precision_level"],
                cluster_id=prev_loc_data.get("cluster_id", ""),
                cluster_size=int(prev_loc_data.get("cluster_size", 1)),
                crosses_ubigeo=bool(prev_loc_data.get("crosses_ubigeo", False)),
                distance_to_declared_dept_km=current_loc.distance_to_declared_dept_km,
                corroboration_source=prev_loc_data.get("corroboration_source", ""),
                is_mappable=bool(prev_loc_data.get("is_mappable", False)),
                is_current=True,
                captured_at=current_loc.captured_at,
                last_verified_at=prev_last_ver,
                evidence=current_loc.evidence,
            )
        else:
            prev_editorial = before_state.get("editorial_status") or Establishment.EditorialStatus.EN_REVISION_MANUAL
            est.editorial_status = prev_editorial
            est.is_publicly_visible = False
            est.save()

        if before_commit_hook is not None:
            before_commit_hook()

        after_snap = _snapshot_establishment_editorial(est, restored_loc)
        audit = AuditEvent.objects.create(
            actor_type=AuditEvent.ActorType.ADMIN_USER,
            actor_id=self._actor_label(review, requested_by),
            entity_type=last_event.entity_type,
            entity_id=est.cod_ipress,
            event_type="EDITORIAL_ACTION_REVERTED",
            diff_before_json=current_snap,
            diff_after_json={
                **after_snap,
                "reverted_audit_event_id": last_event.pk,
                "reverted_event_type": last_event.event_type,
                "requested_by": requested_by,
                "review_rationale": review.rationale,
                "evidences_deleted": 0,
                "locations_deleted": 0,
            },
            ingestion_run=est.primary_evidence.ingestion_run,
            review=review,
        )
        return EditorialOperationOutcome(
            entity_type=last_event.entity_type,
            entity_id=est.cod_ipress,
            operation="REVERT_EDITORIAL_ACTION",
            status="REVERTED",
            review_id=review.pk,
            authorized_by_user_id=review.reviewer_user_id,
            audit_event_id=audit.pk,
            location_id=restored_loc.pk if restored_loc else None,
        )

    @transaction.atomic
    def record_editorial_decision(
        self,
        establishment: Establishment,
        *,
        reviewer_user: Any,
        decision: EditorialDecision | str,
        rationale: str,
        supporting_source_url: str = "",
        validation_issue: ValidationIssue | None = None,
        expected_editorial_status: str | None = None,
        expected_evidence_id: int | None = None,
        before_commit_hook: Callable[[], None] | None = None,
    ) -> EditorialOperationOutcome:
        """Registra atomicamente Review + transicion editorial + AuditEvent (F7).

        Garantias obligatorias:
        - Exige usuario activo, staff y con permiso `establishments.can_review_establishments`.
        - Bloquea fila con `select_for_update()` y valida `expected_editorial_status` /
          `expected_evidence_id` contra concurrencia o pestanas obsoletas.
        - Nunca publica ni establece `is_publicly_visible=True` ni `editorial_status=PUBLICADO`.
        - Nunca altera `Evidence` ni elimina historial previo.
        - Si falla `AuditEvent` o `before_commit_hook`, revierte toda la transaccion
          (cero `Review` huerfanas).
        """
        if (
            reviewer_user is None
            or not getattr(reviewer_user, "pk", None)
            or not getattr(reviewer_user, "is_active", False)
            or not getattr(reviewer_user, "is_staff", False)
            or not reviewer_user.has_perm(EDITORIAL_REVIEW_PERMISSION)
        ):
            raise EditorialAuthorizationError(
                "El usuario no cuenta con el permiso administrativo requerido "
                f"({EDITORIAL_REVIEW_PERMISSION}) para registrar decisiones editoriales."
            )

        try:
            decision_enum = EditorialDecision(str(decision).strip())
        except ValueError as exc:
            raise EditorialTransitionError(f"Decision editorial no permitida: {decision!r}.") from exc

        cleaned_rationale = (rationale or "").strip()
        if len(cleaned_rationale) < EDITORIAL_RATIONALE_MIN_LENGTH:
            raise EditorialTransitionError(
                f"La justificacion editorial es obligatoria (minimo {EDITORIAL_RATIONALE_MIN_LENGTH} caracteres)."
            )
        if len(cleaned_rationale) > EDITORIAL_RATIONALE_MAX_LENGTH:
            raise EditorialTransitionError(
                f"La justificacion editorial excede el maximo permitido ({EDITORIAL_RATIONALE_MAX_LENGTH} caracteres)."
            )

        cleaned_url = (supporting_source_url or "").strip()
        if cleaned_url:
            parsed = urlparse(cleaned_url)
            if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                raise EditorialTransitionError(
                    "La URL de respaldo debe usar esquema http:// o https:// valido."
                )

        est = Establishment.objects.select_for_update().select_related(
            "primary_evidence", "primary_evidence__ingestion_run"
        ).get(pk=establishment.pk)

        if expected_editorial_status and est.editorial_status != expected_editorial_status:
            raise EditorialTransitionError(
                f"Conflicto de concurrencia: el estado editorial actual ({est.editorial_status}) "
                f"difiere del esperado ({expected_editorial_status}). Recarga la ficha antes de decidir."
            )
        if expected_evidence_id is not None and est.primary_evidence_id != expected_evidence_id:
            raise EditorialTransitionError(
                f"Conflicto de evidencia: la evidencia primaria cambio de {expected_evidence_id} "
                f"a {est.primary_evidence_id}. Revisa la nueva captura antes de decidir."
            )

        if validation_issue is not None and validation_issue.entity_id not in {
            est.cod_ipress,
            str(est.pk),
        }:
            raise EditorialTransitionError(
                "La incidencia de validacion no corresponde al establecimiento seleccionado."
            )

        current_loc = est.locations.filter(is_current=True).first()
        before_snap = _snapshot_establishment_editorial(est, current_loc)
        requested_by = f"admin:{reviewer_user.get_username()}"
        now = timezone.now()

        review_action_map = {
            EditorialDecision.APROBAR_EDITORIAL: Review.Action.APROBAR,
            EditorialDecision.REQUIERE_CORRECCION: Review.Action.RECHAZAR,
            EditorialDecision.REQUIERE_EVIDENCIA: Review.Action.RECHAZAR,
            EditorialDecision.RECHAZAR_PUBLICACION: Review.Action.RETIRAR,
            EditorialDecision.OCULTAR_PIN: Review.Action.OCULTAR_PIN,
        }
        event_type_map = {
            EditorialDecision.APROBAR_EDITORIAL: "ESTABLISHMENT_AUTHORIZED_FOR_PUBLICATION",
            EditorialDecision.REQUIERE_CORRECCION: "ESTABLISHMENT_EDITORIAL_CORRECTION_REQUESTED",
            EditorialDecision.REQUIERE_EVIDENCIA: "ESTABLISHMENT_EDITORIAL_EVIDENCE_REQUESTED",
            EditorialDecision.RECHAZAR_PUBLICACION: "ESTABLISHMENT_EDITORIAL_REJECTED",
            EditorialDecision.OCULTAR_PIN: "LOCATION_PIN_HIDDEN",
        }

        if est.editorial_status in {
            Establishment.EditorialStatus.CAPTURADO_STAGING,
            Establishment.EditorialStatus.RETIRADO,
            Establishment.EditorialStatus.SUSTITUIDO,
        }:
            raise EditorialTransitionError(
                f"No se permite la decision {decision_enum.value} sobre un establecimiento "
                f"en estado {est.editorial_status}."
            )
        if (
            est.editorial_status == Establishment.EditorialStatus.PUBLICADO
            and decision_enum != EditorialDecision.OCULTAR_PIN
        ):
            raise EditorialTransitionError(
                f"No se permite la decision {decision_enum.value} sobre un establecimiento "
                f"en estado {est.editorial_status}."
            )

        new_loc = current_loc

        if decision_enum == EditorialDecision.APROBAR_EDITORIAL:
            if est.editorial_status == Establishment.EditorialStatus.APROBACION_LOTE:
                raise EditorialTransitionError(
                    f"El establecimiento {est.cod_ipress} ya cuenta con aprobacion editorial vigente (APROBACION_LOTE)."
                )
            if est.operational_status != Establishment.OperationalStatus.ACTIVO:
                raise EditorialTransitionError(
                    f"Solo establecimientos ACTIVO pueden recibir aprobacion editorial (actual: {est.operational_status})."
                )
            blocking = ValidationIssue.objects.filter(
                entity_type="Establishment",
                entity_id__in=[est.cod_ipress, str(est.pk)],
                status__in=[ValidationIssue.Status.ABIERTA, ValidationIssue.Status.EN_REVISION],
                issue_code__in=BLOCKING_VALIDATION_ISSUE_CODES,
            )
            if blocking.exists():
                codes = sorted(set(blocking.values_list("issue_code", flat=True)))
                raise EditorialTransitionError(
                    f"Existen incidencias bloqueantes abiertas que impiden la aprobacion editorial: {codes}."
                )
            est.editorial_status = Establishment.EditorialStatus.APROBACION_LOTE
            est.is_publicly_visible = False
            est.last_verified_at = now
            est.save()

        elif decision_enum in {
            EditorialDecision.REQUIERE_CORRECCION,
            EditorialDecision.REQUIERE_EVIDENCIA,
        }:
            est.editorial_status = Establishment.EditorialStatus.EN_REVISION_MANUAL
            est.is_publicly_visible = False
            est.save()

        elif decision_enum == EditorialDecision.RECHAZAR_PUBLICACION:
            est.editorial_status = Establishment.EditorialStatus.RETIRADO
            est.is_publicly_visible = False
            est.save()

        elif decision_enum == EditorialDecision.OCULTAR_PIN:
            if current_loc is None:
                raise EditorialTransitionError(
                    f"El establecimiento {est.cod_ipress} no tiene ubicacion geografica actual para ocultar pin."
                )
            if not current_loc.is_mappable:
                raise EditorialTransitionError(
                    f"El establecimiento {est.cod_ipress} ya tiene el pin oculto (is_mappable=False)."
                )
            est.locations.filter(is_current=True).update(is_current=False)
            new_loc = GeographicLocation.objects.create(
                establishment=est,
                raw_norte_lat=current_loc.raw_norte_lat,
                raw_este_lon=current_loc.raw_este_lon,
                validated_lat=None,
                validated_lon=None,
                confidence_state=GeographicLocation.ConfidenceState.INCONSISTENCIA_TERRITORIAL,
                precision_level=GeographicLocation.PrecisionLevel.NINGUNA,
                cluster_id=current_loc.cluster_id,
                cluster_size=current_loc.cluster_size,
                crosses_ubigeo=current_loc.crosses_ubigeo,
                distance_to_declared_dept_km=current_loc.distance_to_declared_dept_km,
                corroboration_source=current_loc.corroboration_source,
                corroboration_polygon_version=current_loc.corroboration_polygon_version,
                corroboration_declared_ubigeo=current_loc.corroboration_declared_ubigeo,
                corroboration_matched_ubigeo=current_loc.corroboration_matched_ubigeo,
                corroboration_method=current_loc.corroboration_method,
                corroboration_result=current_loc.corroboration_result,
                corroboration_checked_at=current_loc.corroboration_checked_at,
                is_mappable=False,
                is_current=True,
                captured_at=current_loc.captured_at,
                last_verified_at=now,
                evidence=current_loc.evidence,
            )

        review = Review.objects.create(
            reviewer_user=reviewer_user,
            entity_type="GeographicLocation" if decision_enum == EditorialDecision.OCULTAR_PIN else "Establishment",
            entity_id=(
                str(current_loc.pk)
                if decision_enum == EditorialDecision.OCULTAR_PIN and current_loc is not None
                else est.cod_ipress
            ),
            validation_issue=validation_issue,
            action=review_action_map[decision_enum],
            rationale=cleaned_rationale,
            supporting_source_url=cleaned_url,
            reviewed_at=now,
        )

        if validation_issue is not None:
            if decision_enum == EditorialDecision.APROBAR_EDITORIAL:
                validation_issue.status = ValidationIssue.Status.RESUELTA
            elif decision_enum in {
                EditorialDecision.REQUIERE_CORRECCION,
                EditorialDecision.REQUIERE_EVIDENCIA,
            }:
                validation_issue.status = ValidationIssue.Status.EN_REVISION
            validation_issue.save(update_fields=["status"])

        if before_commit_hook is not None:
            before_commit_hook()

        after_snap = _snapshot_establishment_editorial(est, new_loc)
        audit = AuditEvent.objects.create(
            actor_type=AuditEvent.ActorType.ADMIN_USER,
            actor_id=self._actor_label(review, requested_by),
            entity_type=review.entity_type,
            entity_id=est.cod_ipress,
            event_type=event_type_map[decision_enum],
            diff_before_json=before_snap,
            diff_after_json={
                **after_snap,
                "decision": decision_enum.value,
                "review_action": review.action,
                "review_rationale": cleaned_rationale,
                "supporting_source_url": cleaned_url,
                "requested_by": requested_by,
                "public_catalog_enabled": bool(getattr(settings, "SANVIA_PUBLIC_CATALOG_ENABLED", False)),
                "evidences_modified": 0,
            },
            ingestion_run=est.primary_evidence.ingestion_run,
            review=review,
        )
        return EditorialOperationOutcome(
            entity_type=review.entity_type,
            entity_id=est.cod_ipress,
            operation=decision_enum.value,
            status="APPLIED",
            review_id=review.pk,
            authorized_by_user_id=reviewer_user.pk,
            audit_event_id=audit.pk,
            location_id=new_loc.pk if new_loc else None,
        )
