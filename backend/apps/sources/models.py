"""Entidades 1 y 2: Source y SourceResource (docs/architecture/data-model.md)."""

from __future__ import annotations

from django.db import models


class Source(models.Model):
    """Registro maestro de fuentes institucionales (ej. SRC-01, SRC-04)."""

    class LicenseType(models.TextChoices):
        ODC_BY = "ODC_BY", "ODC-By 1.0"
        ART_9B_DL822 = "ART_9B_DL822", "Art. 9.b D.L. N.° 822"
        NO_VERIFICADA = "NO_VERIFICADA", "No verificada (excluida)"

    code = models.CharField(max_length=32, unique=True)
    name = models.CharField(max_length=255)
    institution = models.CharField(max_length=255)
    license_type = models.CharField(
        max_length=32,
        choices=LicenseType.choices,
        default=LicenseType.NO_VERIFICADA,
    )
    redistribution_allowed = models.BooleanField(default=False)
    terms_url = models.URLField(max_length=500, blank=True)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["code"]
        verbose_name = "Fuente"
        verbose_name_plural = "Fuentes"

    def __str__(self) -> str:
        return f"{self.code} — {self.name}"


class SourceResource(models.Model):
    """Recurso o endpoint concreto expuesto por una fuente."""

    class Format(models.TextChoices):
        CSV = "CSV", "CSV"
        HTML = "HTML", "HTML"
        XML = "XML", "XML"
        SHP = "SHP", "Shapefile"
        JSON = "JSON", "JSON"

    source = models.ForeignKey(
        Source,
        on_delete=models.PROTECT,
        related_name="resources",
    )
    resource_identifier = models.CharField(max_length=128)
    canonical_url = models.URLField(max_length=1000)
    format = models.CharField(max_length=16, choices=Format.choices)
    expected_frequency = models.CharField(max_length=64, blank=True)
    robots_policy_checked_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["source__code", "resource_identifier"]
        constraints = [
            models.UniqueConstraint(
                fields=["source", "resource_identifier"],
                name="uq_source_resource_identifier",
            )
        ]
        verbose_name = "Recurso de fuente"
        verbose_name_plural = "Recursos de fuente"

    def __str__(self) -> str:
        return f"{self.source.code}:{self.resource_identifier}"
