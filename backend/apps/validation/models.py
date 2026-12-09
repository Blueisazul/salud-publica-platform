"""Entidades 15 y 16: ValidationIssue y Review (docs/architecture/data-model.md)."""

from __future__ import annotations

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class ValidationIssue(models.Model):
    """Incidencia de calidad detectada automatica o manualmente (Entidad 15)."""

    class Severity(models.TextChoices):
        CRITICA = "CRITICA", "Critica"
        ALTA = "ALTA", "Alta"
        MEDIA = "MEDIA", "Media"
        BAJA = "BAJA", "Baja"

    class Status(models.TextChoices):
        ABIERTA = "ABIERTA", "Abierta"
        EN_REVISION = "EN_REVISION", "En revision"
        RESUELTA = "RESUELTA", "Resuelta"
        DESCARTADA = "DESCARTADA", "Descartada"

    ingestion_run = models.ForeignKey(
        "ingestion.IngestionRun",
        on_delete=models.PROTECT,
        related_name="validation_issues",
    )
    entity_type = models.CharField(max_length=64, db_index=True)
    entity_id = models.CharField(max_length=128, db_index=True)
    issue_code = models.CharField(max_length=64, db_index=True)
    severity = models.CharField(max_length=16, choices=Severity.choices)
    description = models.TextField()
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.ABIERTA,
    )
    detected_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-detected_at", "-id"]
        verbose_name = "Incidencia de validacion"
        verbose_name_plural = "Incidencias de validacion"

    def __str__(self) -> str:
        return f"[{self.severity}] {self.issue_code} ({self.entity_type}:{self.entity_id})"


class Review(models.Model):
    """Decision humana documentada de validacion o aprobacion editorial (Entidad 16)."""

    class Action(models.TextChoices):
        APROBAR = "APROBAR", "Aprobar"
        RECHAZAR = "RECHAZAR", "Rechazar"
        CORREGIR_COORDENADA = "CORREGIR_COORDENADA", "Corregir coordenada"
        MARCAR_VIGENCIA = "MARCAR_VIGENCIA", "Marcar vigencia"
        OCULTAR_PIN = "OCULTAR_PIN", "Ocultar pin"
        RETIRAR = "RETIRAR", "Retirar"
        SUSTITUIR = "SUSTITUIR", "Sustituir"

    reviewer_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="sanvia_reviews",
    )
    entity_type = models.CharField(max_length=64, db_index=True)
    entity_id = models.CharField(max_length=128, db_index=True)
    validation_issue = models.ForeignKey(
        ValidationIssue,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="reviews",
    )
    action = models.CharField(max_length=32, choices=Action.choices)
    rationale = models.TextField()
    supporting_source_url = models.URLField(max_length=1000, blank=True)
    reviewed_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-reviewed_at", "-id"]
        verbose_name = "Revision humana"
        verbose_name_plural = "Revisiones humanas"

    def clean(self) -> None:
        super().clean()
        if not (self.rationale or "").strip():
            raise ValidationError(
                {"rationale": "Toda revision humana exige justificacion documentada (rationale)."}
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"Review#{self.pk} {self.action} ({self.entity_type}:{self.entity_id})"
