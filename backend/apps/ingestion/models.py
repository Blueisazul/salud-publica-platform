"""Entidades 3 y 4: IngestionRun y Evidence (docs/architecture/data-model.md)."""

from __future__ import annotations

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class IngestionRun(models.Model):
    """Ejecucion trazable de un conector independiente hacia staging."""

    class RunStatus(models.TextChoices):
        RUNNING = "RUNNING", "En ejecucion"
        COMPLETED = "COMPLETED", "Completada"
        NO_CHANGES = "NO_CHANGES", "Sin cambios (SHA-256 / 304)"
        PARTIAL_ERROR = "PARTIAL_ERROR", "Completada con errores parciales"
        FAILED = "FAILED", "Fallida"

    class ValidationStatus(models.TextChoices):
        PENDING = "PENDING", "Pendiente"
        PASSED = "PASSED", "Aprobada tecnicamente"
        PASSED_WITH_WARNINGS = "PASSED_WITH_WARNINGS", "Aprobada con advertencias"
        FAILED = "FAILED", "Fallida"

    class ApprovalStatus(models.TextChoices):
        PENDING = "PENDING", "Pendiente de revision humana"
        APPROVED = "APPROVED", "Aprobado por humano"
        REJECTED = "REJECTED", "Rechazado por humano"

    source_resource = models.ForeignKey(
        "sources.SourceResource",
        on_delete=models.PROTECT,
        related_name="ingestion_runs",
    )
    started_at = models.DateTimeField(default=timezone.now)
    finished_at = models.DateTimeField(null=True, blank=True)
    extraction_method = models.CharField(max_length=64)
    source_published_at = models.DateTimeField(null=True, blank=True)
    resource_hash_sha256 = models.CharField(max_length=64, blank=True, db_index=True)
    http_etag = models.CharField(max_length=255, blank=True)
    http_last_modified = models.CharField(max_length=255, blank=True)
    run_status = models.CharField(
        max_length=24,
        choices=RunStatus.choices,
        default=RunStatus.RUNNING,
    )
    records_seen = models.PositiveIntegerField(default=0)
    records_changed = models.PositiveIntegerField(default=0)
    errors_count = models.PositiveIntegerField(default=0)
    warnings_count = models.PositiveIntegerField(default=0)
    validation_status = models.CharField(
        max_length=32,
        choices=ValidationStatus.choices,
        default=ValidationStatus.PENDING,
    )
    approval_status = models.CharField(
        max_length=16,
        choices=ApprovalStatus.choices,
        default=ApprovalStatus.PENDING,
    )
    report_json = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-started_at", "-id"]
        verbose_name = "Ejecucion de ingesta"
        verbose_name_plural = "Ejecuciones de ingesta"

    def __str__(self) -> str:
        return f"Run#{self.pk} {self.source_resource} [{self.run_status}/{self.approval_status}]"


class Evidence(models.Model):
    """Evidencia puntual inmutable de captura vinculada a un IngestionRun.

    Regla de gobernanza (ADR-06 / data-model.md):
    `raw_payload_json` solo se permite cuando la fuente autoriza conservacion/
    redistribucion (ej. ODC-By). Para fuentes LINK_ONLY / METADATA_AND_LINK sin
    copia autorizada debe permanecer nulo.
    """

    ingestion_run = models.ForeignKey(
        IngestionRun,
        on_delete=models.PROTECT,
        related_name="evidences",
    )
    external_record_id = models.CharField(max_length=255, db_index=True)
    captured_at = models.DateTimeField(default=timezone.now)
    source_url = models.URLField(max_length=1000)
    payload_sha256 = models.CharField(max_length=64, db_index=True)
    raw_payload_json = models.JSONField(null=True, blank=True)
    license_note = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["-captured_at", "-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["ingestion_run", "external_record_id"],
                name="uq_evidence_run_external_id",
            )
        ]
        verbose_name = "Evidencia"
        verbose_name_plural = "Evidencias"

    def clean(self) -> None:
        super().clean()
        if self.raw_payload_json is not None and self.ingestion_run_id:
            source = self.ingestion_run.source_resource.source
            if not source.redistribution_allowed:
                raise ValidationError(
                    {
                        "raw_payload_json": (
                            "No se permite almacenar raw_payload_json para fuentes "
                            "sin autorizacion de conservacion/redistribucion."
                        )
                    }
                )

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"Evidence#{self.pk} ({self.external_record_id})"
