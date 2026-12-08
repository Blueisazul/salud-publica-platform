"""Comprobacion basica de frescura de fuentes conforme a ADR-09 (DEC-14).

Reglas implementadas:
- Utiliza la ultima adquisicion valida con hash SHA-256 distinto (`COMPLETED` / `PARTIAL_ERROR`).
- Aplica umbral por defecto de >40 dias sin nuevo SHA-256 para SRC-01 (RENIPRESS),
  conforme a ADR-09 / DEC-14, y umbral configurable para otras fuentes (ej. 14 dias SRC-04).
- Diferencia explicitamente:
    * FRESH: adquisicion valida reciente dentro del umbral.
    * UNCHANGED_WITHIN_THRESHOLD: consulta exitosa sin cambios (NO_CHANGES) dentro del umbral.
    * STALE: supero el umbral configurado sin nuevo SHA-256 valido.
    * NEVER_FETCHED: fuente/recurso sin ejecuciones previas (sin falsa alerta de obsolescencia).
    * LAST_RUN_FAILED: la ultima ejecucion fallo (evita falsa alerta de frescura; senala fallo operativo).
- Registra el resultado de forma inspeccionable en AuditEvent sin introducir colas ni servicios externos.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from typing import Any

from django.utils import timezone

from apps.audit.models import AuditEvent
from apps.ingestion.models import IngestionRun
from apps.sources.models import SourceResource

DEFAULT_RENIPRESS_MAX_STALE_DAYS = 40
DEFAULT_GENERIC_MAX_STALE_DAYS = 14


class FreshnessStatus(StrEnum):
    FRESH = "FRESH"
    UNCHANGED_WITHIN_THRESHOLD = "UNCHANGED_WITHIN_THRESHOLD"
    STALE = "STALE"
    NEVER_FETCHED = "NEVER_FETCHED"
    LAST_RUN_FAILED = "LAST_RUN_FAILED"


@dataclass(frozen=True)
class ResourceFreshnessReport:
    source_code: str
    source_resource_id: int
    resource_identifier: str
    status: FreshnessStatus
    max_stale_days: int
    checked_at: str
    is_stale_alert: bool
    is_failure_alert: bool
    days_since_last_content_change: float | None
    last_content_change_at: str | None
    last_content_sha256: str
    last_run_id: int | None
    last_run_status: str
    last_run_at: str | None
    detail: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "source_code": self.source_code,
            "source_resource_id": self.source_resource_id,
            "resource_identifier": self.resource_identifier,
            "status": self.status.value,
            "max_stale_days": self.max_stale_days,
            "checked_at": self.checked_at,
            "is_stale_alert": self.is_stale_alert,
            "is_failure_alert": self.is_failure_alert,
            "days_since_last_content_change": (
                round(self.days_since_last_content_change, 2)
                if self.days_since_last_content_change is not None
                else None
            ),
            "last_content_change_at": self.last_content_change_at,
            "last_content_sha256": self.last_content_sha256,
            "last_run_id": self.last_run_id,
            "last_run_status": self.last_run_status,
            "last_run_at": self.last_run_at,
            "detail": self.detail,
        }


class SourceFreshnessChecker:
    """Evalua frescura de SourceResource segun ADR-09 (DEC-14) sin falsos positivos."""

    def __init__(
        self,
        *,
        renipress_max_stale_days: int = DEFAULT_RENIPRESS_MAX_STALE_DAYS,
        default_max_stale_days: int = DEFAULT_GENERIC_MAX_STALE_DAYS,
    ) -> None:
        if renipress_max_stale_days <= 0 or default_max_stale_days <= 0:
            raise ValueError("Los umbrales de frescura deben ser enteros positivos.")
        self.renipress_max_stale_days = renipress_max_stale_days
        self.default_max_stale_days = default_max_stale_days

    def threshold_for_resource(self, resource: SourceResource) -> int:
        if resource.source.code == "SRC-01":
            return self.renipress_max_stale_days
        return self.default_max_stale_days

    def evaluate_resource(
        self,
        resource: SourceResource,
        *,
        now: datetime | None = None,
        max_stale_days: int | None = None,
        record_audit: bool = True,
        actor_id: str = "freshness-checker",
    ) -> ResourceFreshnessReport:
        ref_now = now or timezone.now()
        threshold = max_stale_days if max_stale_days is not None else self.threshold_for_resource(resource)

        latest_run = (
            IngestionRun.objects.filter(source_resource=resource)
            .order_by("-started_at", "-id")
            .first()
        )
        latest_content_run = (
            IngestionRun.objects.filter(
                source_resource=resource,
                run_status__in=[
                    IngestionRun.RunStatus.COMPLETED,
                    IngestionRun.RunStatus.PARTIAL_ERROR,
                ],
            )
            .exclude(resource_hash_sha256="")
            .order_by("-started_at", "-id")
            .first()
        )

        last_content_ts = (
            (latest_content_run.finished_at or latest_content_run.started_at)
            if latest_content_run is not None
            else None
        )
        age_days = (
            max(0.0, (ref_now - last_content_ts).total_seconds() / 86400.0)
            if last_content_ts is not None
            else None
        )
        last_run_ts = (
            (latest_run.finished_at or latest_run.started_at)
            if latest_run is not None
            else None
        )

        # 1. Sin ejecuciones previas -> NEVER_FETCHED (evita falsa alerta de obsolescencia)
        if latest_run is None:
            report = ResourceFreshnessReport(
                source_code=resource.source.code,
                source_resource_id=resource.pk,
                resource_identifier=resource.resource_identifier,
                status=FreshnessStatus.NEVER_FETCHED,
                max_stale_days=threshold,
                checked_at=ref_now.isoformat(),
                is_stale_alert=False,
                is_failure_alert=False,
                days_since_last_content_change=None,
                last_content_change_at=None,
                last_content_sha256="",
                last_run_id=None,
                last_run_status="NONE",
                last_run_at=None,
                detail="Recurso nunca consultado; no se emite alerta falsa de desactualizacion.",
            )
        # 2. Ultima ejecucion fallida -> LAST_RUN_FAILED (evita falsa alerta de frescura)
        elif latest_run.run_status == IngestionRun.RunStatus.FAILED:
            detail = (
                f"Ultima ejecucion Run#{latest_run.pk} fallo (FAILED); "
                "revisar error de recoleccion antes de asumir desactualizacion de fuente."
            )
            report = ResourceFreshnessReport(
                source_code=resource.source.code,
                source_resource_id=resource.pk,
                resource_identifier=resource.resource_identifier,
                status=FreshnessStatus.LAST_RUN_FAILED,
                max_stale_days=threshold,
                checked_at=ref_now.isoformat(),
                is_stale_alert=False,
                is_failure_alert=True,
                days_since_last_content_change=age_days,
                last_content_change_at=last_content_ts.isoformat() if last_content_ts else None,
                last_content_sha256=(
                    latest_content_run.resource_hash_sha256 if latest_content_run else ""
                ),
                last_run_id=latest_run.pk,
                last_run_status=latest_run.run_status,
                last_run_at=last_run_ts.isoformat() if last_run_ts else None,
                detail=detail,
            )
        # 3. Sin adquisicion valida con SHA-256 (ej. RUNNING o fallo previo sin corte valido)
        elif latest_content_run is None or age_days is None:
            report = ResourceFreshnessReport(
                source_code=resource.source.code,
                source_resource_id=resource.pk,
                resource_identifier=resource.resource_identifier,
                status=FreshnessStatus.NEVER_FETCHED,
                max_stale_days=threshold,
                checked_at=ref_now.isoformat(),
                is_stale_alert=False,
                is_failure_alert=False,
                days_since_last_content_change=None,
                last_content_change_at=None,
                last_content_sha256="",
                last_run_id=latest_run.pk,
                last_run_status=latest_run.run_status,
                last_run_at=last_run_ts.isoformat() if last_run_ts else None,
                detail="Sin adquisicion valida con SHA-256 registrada todavia.",
            )
        # 4. Supero el umbral configurado sin nuevo SHA-256 -> STALE
        elif age_days > threshold:
            report = ResourceFreshnessReport(
                source_code=resource.source.code,
                source_resource_id=resource.pk,
                resource_identifier=resource.resource_identifier,
                status=FreshnessStatus.STALE,
                max_stale_days=threshold,
                checked_at=ref_now.isoformat(),
                is_stale_alert=True,
                is_failure_alert=False,
                days_since_last_content_change=age_days,
                last_content_change_at=last_content_ts.isoformat(),
                last_content_sha256=latest_content_run.resource_hash_sha256,
                last_run_id=latest_run.pk,
                last_run_status=latest_run.run_status,
                last_run_at=last_run_ts.isoformat() if last_run_ts else None,
                detail=(
                    f"Fuente desactualizada: {age_days:.2f} dias sin nuevo SHA-256 "
                    f"(umbral DEC-14: >{threshold} dias)."
                ),
            )
        # 5. Ultima consulta fue NO_CHANGES dentro del umbral -> UNCHANGED_WITHIN_THRESHOLD
        elif latest_run.run_status == IngestionRun.RunStatus.NO_CHANGES:
            report = ResourceFreshnessReport(
                source_code=resource.source.code,
                source_resource_id=resource.pk,
                resource_identifier=resource.resource_identifier,
                status=FreshnessStatus.UNCHANGED_WITHIN_THRESHOLD,
                max_stale_days=threshold,
                checked_at=ref_now.isoformat(),
                is_stale_alert=False,
                is_failure_alert=False,
                days_since_last_content_change=age_days,
                last_content_change_at=last_content_ts.isoformat(),
                last_content_sha256=latest_content_run.resource_hash_sha256,
                last_run_id=latest_run.pk,
                last_run_status=latest_run.run_status,
                last_run_at=last_run_ts.isoformat() if last_run_ts else None,
                detail=(
                    f"Sin cambios en ultima consulta ({age_days:.2f} dias desde ultimo SHA-256; "
                    f"dentro del umbral de {threshold} dias)."
                ),
            )
        # 6. Ultima adquisicion valida dentro del umbral -> FRESH
        else:
            report = ResourceFreshnessReport(
                source_code=resource.source.code,
                source_resource_id=resource.pk,
                resource_identifier=resource.resource_identifier,
                status=FreshnessStatus.FRESH,
                max_stale_days=threshold,
                checked_at=ref_now.isoformat(),
                is_stale_alert=False,
                is_failure_alert=False,
                days_since_last_content_change=age_days,
                last_content_change_at=last_content_ts.isoformat(),
                last_content_sha256=latest_content_run.resource_hash_sha256,
                last_run_id=latest_run.pk,
                last_run_status=latest_run.run_status,
                last_run_at=last_run_ts.isoformat() if last_run_ts else None,
                detail=(
                    f"Fuente vigente dentro del umbral ({age_days:.2f} <= {threshold} dias)."
                ),
            )

        if record_audit:
            AuditEvent.objects.create(
                actor_type=AuditEvent.ActorType.SYSTEM_INGESTION,
                actor_id=actor_id,
                entity_type="SourceResource",
                entity_id=str(resource.pk),
                event_type="SOURCE_FRESHNESS_CHECKED",
                diff_after_json=report.to_dict(),
                ingestion_run=latest_run,
            )
        return report

    def evaluate_all_active(
        self,
        *,
        source_code: str = "",
        now: datetime | None = None,
        record_audit: bool = True,
        actor_id: str = "freshness-checker",
    ) -> list[ResourceFreshnessReport]:
        qs = SourceResource.objects.select_related("source").filter(source__active=True)
        if source_code.strip():
            qs = qs.filter(source__code=source_code.strip())
        return [
            self.evaluate_resource(
                res,
                now=now,
                record_audit=record_audit,
                actor_id=actor_id,
            )
            for res in qs.order_by("source__code", "resource_identifier")
        ]
