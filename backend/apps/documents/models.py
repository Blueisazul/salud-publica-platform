"""Entidades 11 a 14: Document, DocumentVersion, DocumentSource y NormativeRelationship.

Alineado con docs/architecture/data-model.md, ADR-06 y ADR-11 (cuatro dimensiones
ortogonales de estado documental + Opcion 1 aprobada para SUSTITUIDO).
"""

from __future__ import annotations

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Document(models.Model):
    """Identidad logica de una norma o documento oficial sanitario (Entidad 11)."""

    class DocumentType(models.TextChoices):
        LEY = "LEY", "Ley"
        DS = "DS", "Decreto Supremo"
        DL = "DL", "Decreto Legislativo"
        RM = "RM", "Resolucion Ministerial"
        RD = "RD", "Resolucion Directoral"
        DIRECTIVA = "DIRECTIVA", "Directiva"
        NTS = "NTS", "Norma Tecnica de Salud"
        GUIA = "GUIA", "Guia Tecnica"

    class ProcessingStatus(models.TextChoices):
        ENCONTRADO = "ENCONTRADO", "Encontrado"
        PROCESADO = "PROCESADO", "Procesado"
        CLASIFICADO = "CLASIFICADO", "Clasificado"
        DESCARTADO = "DESCARTADO", "Descartado"

    class ReviewStatus(models.TextChoices):
        PENDIENTE_REVISION = "PENDIENTE_REVISION", "Pendiente de revision"
        EN_REVISION = "EN_REVISION", "En revision humana"
        VIGENCIA_VERIFICADA = "VIGENCIA_VERIFICADA", "Vigencia verificada"
        INTERPRETACION_REVISADA = "INTERPRETACION_REVISADA", "Interpretacion revisada"
        APROBADO_PUBLICACION = "APROBADO_PUBLICACION", "Aprobado para publicacion"
        RECHAZADO = "RECHAZADO", "Rechazado"

    class ValidityStatus(models.TextChoices):
        NO_VERIFICADA = "NO_VERIFICADA", "Vigencia no verificada"
        VIGENTE = "VIGENTE", "Vigente"
        MODIFICADA = "MODIFICADA", "Modificada"
        DEROGADA = "DEROGADA", "Derogada"

    class PublicationStatus(models.TextChoices):
        NO_PUBLICADO = "NO_PUBLICADO", "No publicado"
        PUBLICADO = "PUBLICADO", "Publicado"
        SUSTITUIDO = "SUSTITUIDO", "Sustituido (historico)"
        RETIRADO = "RETIRADO", "Retirado"
        ARCHIVADO = "ARCHIVADO", "Archivado"

    SUPERSEDED_WARNING_TEXT = "DOCUMENTO SUSTITUIDO — NO VIGENTE"

    organization = models.ForeignKey(
        "establishments.Organization",
        on_delete=models.PROTECT,
        related_name="documents",
    )
    title = models.CharField(max_length=500)
    document_type = models.CharField(max_length=24, choices=DocumentType.choices)
    norm_number = models.CharField(max_length=128, db_index=True)
    subject_tags = models.JSONField(default=list, blank=True)
    published_at = models.DateField(null=True, blank=True)
    effective_from = models.DateField(null=True, blank=True)

    # Cuatro dimensiones ortogonales de estado (ADR-11 / data-model.md)
    processing_status = models.CharField(
        max_length=24,
        choices=ProcessingStatus.choices,
        default=ProcessingStatus.ENCONTRADO,
    )
    review_status = models.CharField(
        max_length=32,
        choices=ReviewStatus.choices,
        default=ReviewStatus.PENDIENTE_REVISION,
    )
    validity_status = models.CharField(
        max_length=24,
        choices=ValidityStatus.choices,
        default=ValidityStatus.NO_VERIFICADA,
    )
    publication_status = models.CharField(
        max_length=24,
        choices=PublicationStatus.choices,
        default=PublicationStatus.NO_PUBLICADO,
    )

    # Opcion 1 aprobada para SUSTITUIDO: referencia directa a norma sucesora
    superseded_by = models.ForeignKey(
        "self",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="supersedes_documents",
    )
    last_reviewed_at = models.DateTimeField(null=True, blank=True)
    next_review_due_at = models.DateTimeField(null=True, blank=True)
    non_clinical_disclaimer_required = models.BooleanField(default=True)

    class Meta:
        ordering = ["-published_at", "norm_number"]
        verbose_name = "Documento normativo"
        verbose_name_plural = "Documentos normativos"

    def clean(self) -> None:
        super().clean()
        if self.publication_status == self.PublicationStatus.PUBLICADO:
            if self.processing_status != self.ProcessingStatus.CLASIFICADO:
                raise ValidationError(
                    {
                        "publication_status": (
                            "No se puede publicar un documento cuyo processing_status "
                            "no es CLASIFICADO."
                        )
                    }
                )
            if self.review_status != self.ReviewStatus.APROBADO_PUBLICACION:
                raise ValidationError(
                    {
                        "publication_status": (
                            "No se puede publicar un documento sin "
                            "review_status=APROBADO_PUBLICACION (revision humana obligatoria)."
                        )
                    }
                )
        if self.superseded_by_id and self.pk and self.superseded_by_id == self.pk:
            raise ValidationError({"superseded_by": "Un documento no puede sustituirse a si mismo."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    @property
    def is_visible_in_default_catalog(self) -> bool:
        """Opcion 1 ADR-11: solo PUBLICADO + APROBADO_PUBLICACION por defecto."""
        return (
            self.publication_status == self.PublicationStatus.PUBLICADO
            and self.review_status == self.ReviewStatus.APROBADO_PUBLICACION
        )

    @property
    def is_visible_in_superseded_history(self) -> bool:
        """Opcion 1 ADR-11: consulta historica explicita con advertencia y noindex."""
        return self.publication_status == self.PublicationStatus.SUSTITUIDO

    @property
    def requires_noindex(self) -> bool:
        return self.publication_status != self.PublicationStatus.PUBLICADO

    def __str__(self) -> str:
        return f"{self.norm_number} — {self.title[:60]}"


class DocumentVersion(models.Model):
    """Captura/version concreta de un documento normativo (Entidad 12)."""

    class ExtractionMethod(models.TextChoices):
        HTML_METADATA = "HTML_METADATA", "Metadatos HTML"
        PDF_NATIVE_META = "PDF_NATIVE_META", "Metadatos PDF nativo"
        MANUAL = "MANUAL", "Registro manual"

    document = models.ForeignKey(
        Document,
        on_delete=models.PROTECT,
        related_name="versions",
    )
    version_label = models.CharField(max_length=64)
    captured_at = models.DateTimeField(default=timezone.now)
    extraction_method = models.CharField(
        max_length=24,
        choices=ExtractionMethod.choices,
        default=ExtractionMethod.HTML_METADATA,
    )
    file_sha256 = models.CharField(max_length=64, blank=True)
    summary_plain_language = models.TextField(blank=True)
    processing_status = models.CharField(
        max_length=24,
        choices=Document.ProcessingStatus.choices,
        default=Document.ProcessingStatus.ENCONTRADO,
    )
    review_status = models.CharField(
        max_length=32,
        choices=Document.ReviewStatus.choices,
        default=Document.ReviewStatus.PENDIENTE_REVISION,
    )
    publication_status = models.CharField(
        max_length=24,
        choices=Document.PublicationStatus.choices,
        default=Document.PublicationStatus.NO_PUBLICADO,
    )
    evidence = models.ForeignKey(
        "ingestion.Evidence",
        on_delete=models.PROTECT,
        related_name="document_versions",
    )

    class Meta:
        ordering = ["-captured_at", "-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["document", "version_label"],
                name="uq_document_version_label",
            )
        ]
        verbose_name = "Version documental"
        verbose_name_plural = "Versiones documentales"

    def clean(self) -> None:
        super().clean()
        if self.publication_status == Document.PublicationStatus.PUBLICADO:
            if self.processing_status != Document.ProcessingStatus.CLASIFICADO:
                raise ValidationError(
                    {"publication_status": "DocumentVersion requiere processing_status=CLASIFICADO."}
                )
            if self.review_status != Document.ReviewStatus.APROBADO_PUBLICACION:
                raise ValidationError(
                    {
                        "publication_status": (
                            "DocumentVersion requiere review_status=APROBADO_PUBLICACION."
                        )
                    }
                )

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.document.norm_number} ({self.version_label})"


class DocumentSource(models.Model):
    """Vinculo entre una version documental y una o mas URLs oficiales (Entidad 13)."""

    class RedistributionPolicy(models.TextChoices):
        LINK_ONLY = "LINK_ONLY", "Solo enlace oficial"
        METADATA_AND_LINK = "METADATA_AND_LINK", "Metadatos propios y enlace oficial"

    document_version = models.ForeignKey(
        DocumentVersion,
        on_delete=models.PROTECT,
        related_name="sources",
    )
    source_resource = models.ForeignKey(
        "sources.SourceResource",
        on_delete=models.PROTECT,
        related_name="document_sources",
    )
    official_url = models.URLField(max_length=1000)
    pdf_url = models.URLField(max_length=1000, blank=True)
    is_primary_official = models.BooleanField(default=True)
    last_http_status = models.PositiveSmallIntegerField(null=True, blank=True)
    last_checked_at = models.DateTimeField(null=True, blank=True)
    redistribution_policy = models.CharField(
        max_length=24,
        choices=RedistributionPolicy.choices,
        default=RedistributionPolicy.METADATA_AND_LINK,
    )

    class Meta:
        ordering = ["-is_primary_official", "id"]
        verbose_name = "Fuente documental"
        verbose_name_plural = "Fuentes documentales"

    def __str__(self) -> str:
        return f"{self.document_version} -> {self.official_url}"


class NormativeRelationship(models.Model):
    """Grafo explicito de relaciones entre normas (Entidad 14)."""

    class RelationType(models.TextChoices):
        MODIFICA = "MODIFICA", "Modifica a"
        DEROGA = "DEROGA", "Deroga a"
        REGLAMENTA = "REGLAMENTA", "Reglamenta a"
        COMPLEMENTA = "COMPLEMENTA", "Complementa a"
        SUSTITUYE = "SUSTITUYE", "Sustituye a"

    source_document = models.ForeignKey(
        Document,
        on_delete=models.PROTECT,
        related_name="outgoing_relationships",
    )
    target_document = models.ForeignKey(
        Document,
        on_delete=models.PROTECT,
        related_name="incoming_relationships",
    )
    relation_type = models.CharField(max_length=24, choices=RelationType.choices)
    effective_date = models.DateField(null=True, blank=True)
    evidence_note = models.TextField(blank=True)
    verified_by_review = models.ForeignKey(
        "validation.Review",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="verified_normative_relationships",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["source_document", "target_document", "relation_type"],
                name="uq_normative_relationship",
            )
        ]
        verbose_name = "Relacion normativa"
        verbose_name_plural = "Relaciones normativas"

    def clean(self) -> None:
        super().clean()
        if self.source_document_id and self.source_document_id == self.target_document_id:
            raise ValidationError("Una norma no puede relacionarse consigo misma.")

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.source_document.norm_number} {self.relation_type} {self.target_document.norm_number}"
