"""Entidades 3 y 4: IngestionRun y Evidence (docs/architecture/data-model.md)."""

from __future__ import annotations

import re
from typing import Any

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

# Claves estrictamente permitidas en factual_metadata_json para fuentes sin redistribucion
# (modo METADATA_AND_LINK / LINK_ONLY, p. ej. SRC-04 Gob.pe/MINSA bajo Art. 9.b D.L. 822).
RESTRICTED_FACTUAL_METADATA_ALLOWED_KEYS: frozenset[str] = frozenset(
    {
        "schema_version",
        "entity_type",
        "source_code",
        "external_record_id",
        "gobpe_numeric_id",
        "title",
        "norm_number",
        "document_type",
        "institution",
        "official_url",
        "pdf_url",
        "published_at",
        "published_at_raw",
        "captured_from_url",
        "redistribution_policy",
        "legal_basis",
        "pdf_downloaded",
        "processing_status",
        "review_status",
        "validity_status",
        "publication_status",
        "validation_status",
        "validation_warnings",
    }
)

# Claves prohibidas en cualquier factual_metadata_json (nunca almacenar HTML/PDF/imagenes).
FORBIDDEN_FACTUAL_METADATA_KEYS: frozenset[str] = frozenset(
    {
        "html",
        "raw_html",
        "html_body",
        "body",
        "pdf_bytes",
        "pdf_content",
        "full_text",
        "raw_payload",
        "summary_excerpt",
        "summary_excerpt_raw",
        "IMAGEN_1",
        "IMAGEN_2",
        "IMAGEN_3",
        "FE_ACT_IMAGEN_1",
        "FE_ACT_IMAGEN_2",
        "FE_ACT_IMAGEN_3",
    }
)

_FORBIDDEN_CONTENT_MARKERS_RE = re.compile(
    r"(<!doctype\s+html|<html\b|<body\b|<script\b|<div\b|%PDF-)",
    flags=re.IGNORECASE,
)


def _iter_strings(obj: Any):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for val in obj.values():
            yield from _iter_strings(val)
    elif isinstance(obj, (list, tuple)):
        for item in obj:
            yield from _iter_strings(item)


def validate_factual_metadata_payload(
    payload: Any,
    *,
    redistribution_allowed: bool,
) -> None:
    """Valida que factual_metadata_json respete limites legales y no contenga HTML/PDF."""
    if payload is None:
        return
    if not isinstance(payload, dict):
        raise ValidationError(
            {"factual_metadata_json": "factual_metadata_json debe ser un objeto JSON (dict)."}
        )

    forbidden_present = sorted(set(payload.keys()) & FORBIDDEN_FACTUAL_METADATA_KEYS)
    if forbidden_present:
        raise ValidationError(
            {
                "factual_metadata_json": (
                    f"Claves prohibidas en factual_metadata_json: {forbidden_present}."
                )
            }
        )

    for text in _iter_strings(payload):
        if _FORBIDDEN_CONTENT_MARKERS_RE.search(text):
            raise ValidationError(
                {
                    "factual_metadata_json": (
                        "Se detecto contenido HTML o firma PDF prohibida en factual_metadata_json."
                    )
                }
            )

    if not redistribution_allowed:
        disallowed_keys = sorted(set(payload.keys()) - RESTRICTED_FACTUAL_METADATA_ALLOWED_KEYS)
        if disallowed_keys:
            raise ValidationError(
                {
                    "factual_metadata_json": (
                        "Claves no permitidas para fuente sin redistribucion "
                        f"(METADATA_AND_LINK): {disallowed_keys}."
                    )
                }
            )
        if payload.get("pdf_downloaded") is True:
            raise ValidationError(
                {"factual_metadata_json": "pdf_downloaded debe permanecer False para METADATA_AND_LINK."}
            )
        policy = payload.get("redistribution_policy")
        if policy is not None and policy not in {"METADATA_AND_LINK", "LINK_ONLY"}:
            raise ValidationError(
                {"factual_metadata_json": f"redistribution_policy invalida: {policy!r}."}
            )
        validity = payload.get("validity_status")
        if validity is not None and validity != "NO_VERIFICADA":
            raise ValidationError(
                {
                    "factual_metadata_json": (
                        "No se permite inferir validity_status distinto de NO_VERIFICADA en staging."
                    )
                }
            )
        pub_status = payload.get("publication_status")
        if pub_status is not None and pub_status != "NO_PUBLICADO":
            raise ValidationError(
                {
                    "factual_metadata_json": (
                        "publication_status en staging debe permanecer NO_PUBLICADO."
                    )
                }
            )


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
    factual_metadata_json = models.JSONField(null=True, blank=True)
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
        redistribution_allowed = False
        if self.ingestion_run_id:
            source = self.ingestion_run.source_resource.source
            redistribution_allowed = bool(source.redistribution_allowed)
            if self.raw_payload_json is not None and not redistribution_allowed:
                raise ValidationError(
                    {
                        "raw_payload_json": (
                            "No se permite almacenar raw_payload_json para fuentes "
                            "sin autorizacion de conservacion/redistribucion."
                        )
                    }
                )
        if self.factual_metadata_json is not None:
            validate_factual_metadata_payload(
                self.factual_metadata_json,
                redistribution_allowed=redistribution_allowed,
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"Evidence#{self.pk} ({self.external_record_id})"
