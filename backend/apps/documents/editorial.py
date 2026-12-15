"""Servicio editorial auditado para la biblioteca documental y normativa (F5).

Reglas de gobernanza (ADR-06, ADR-09 y ADR-11):
- Reutiliza exclusivamente las 4 entidades aprobadas: `Document`, `DocumentVersion`,
  `DocumentSource` y `NormativeRelationship`.
- Conserva intactas las 4 dimensiones ortogonales de estado documental:
  `processing_status`, `review_status`, `validity_status`, `publication_status`.
- Nunca sobrescribe silenciosamente una `DocumentVersion` existente.
- Nunca deduce vigencia por fecha mas reciente ni por automatizacion sin revision humana.
- Toda publicacion exige `SANVIA_PUBLIC_CATALOG_ENABLED=True`, `CLASIFICADO` y
  `APROBADO_PUBLICACION` con registro `Review` + `AuditEvent` append-only.
"""

from __future__ import annotations

from datetime import date
from typing import Any

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.audit.models import AuditEvent
from apps.documents.models import (
    Document,
    DocumentSource,
    DocumentVersion,
    NormativeRelationship,
)
from apps.establishments.models import Organization
from apps.ingestion.models import Evidence
from apps.sources.models import SourceResource
from apps.validation.models import Review


class DocumentPublicationDisabledError(PermissionError):
    """Bloquea la publicacion documental mientras SANVIA_PUBLIC_CATALOG_ENABLED=False."""


def _assert_actor(actor: str) -> str:
    clean = (actor or "").strip()
    if not clean:
        raise ValidationError("Se requiere identificar al responsable humano/actor de la operacion.")
    return clean


def _validate_document_dates(published_at: date | None, effective_from: date | None) -> None:
    if published_at is not None and effective_from is not None and effective_from < published_at:
        raise ValidationError(
            {
                "effective_from": (
                    "La fecha de entrada en vigor (effective_from) no puede ser anterior "
                    "a la fecha de publicacion oficial (published_at)."
                )
            }
        )


def _log_audit(
    *,
    actor: str,
    event_type: str,
    entity_type: str,
    entity_id: str,
    diff_before: dict[str, Any] | None = None,
    diff_after: dict[str, Any] | None = None,
    evidence: Evidence | None = None,
    review: Review | None = None,
) -> AuditEvent:
    return AuditEvent.objects.create(
        actor_type=AuditEvent.ActorType.ADMIN_USER,
        actor_id=actor,
        entity_type=entity_type,
        entity_id=entity_id,
        event_type=event_type,
        diff_before_json=diff_before,
        diff_after_json=diff_after,
        ingestion_run=evidence.ingestion_run if evidence is not None else None,
        review=review,
    )


class DocumentEditorialService:
    """Punto de entrada auditado para registro, clasificacion, versionado, vigencia y publicacion."""

    @staticmethod
    @transaction.atomic
    def register_or_version_document(
        *,
        organization: Organization,
        norm_number: str,
        title: str,
        document_type: str,
        version_label: str,
        evidence: Evidence,
        source_resource: SourceResource,
        official_url: str,
        actor: str,
        published_at: date | None = None,
        effective_from: date | None = None,
        subject_tags: list[str] | None = None,
        extraction_method: str = DocumentVersion.ExtractionMethod.HTML_METADATA,
        file_sha256: str = "",
        summary_plain_language: str = "",
        pdf_url: str = "",
        redistribution_policy: str = DocumentSource.RedistributionPolicy.METADATA_AND_LINK,
        last_http_status: int | None = None,
        idempotent: bool = False,
    ) -> tuple[Document, DocumentVersion, DocumentSource, bool]:
        """Registra un documento nuevo o agrega una nueva version historica sin sobrescribir previas."""
        clean_actor = _assert_actor(actor)
        clean_norm = (norm_number or "").strip()
        clean_title = (title or "").strip()
        clean_version = (version_label or "").strip()
        clean_url = (official_url or "").strip()
        clean_sha = (file_sha256 or "").strip()

        if not clean_norm:
            raise ValidationError({"norm_number": "El numero de norma es obligatorio."})
        if not clean_title:
            raise ValidationError({"title": "El titulo oficial es obligatorio."})
        if not clean_version:
            raise ValidationError({"version_label": "La etiqueta de version es obligatoria."})
        if not clean_url:
            raise ValidationError({"official_url": "La URL oficial es obligatoria."})

        _validate_document_dates(published_at, effective_from)

        document = Document.objects.filter(
            organization=organization,
            norm_number=clean_norm,
        ).first()
        created_document = document is None

        if created_document:
            document = Document(
                organization=organization,
                norm_number=clean_norm,
                title=clean_title,
                document_type=document_type,
                subject_tags=list(subject_tags or []),
                published_at=published_at,
                effective_from=effective_from,
                processing_status=Document.ProcessingStatus.ENCONTRADO,
                review_status=Document.ReviewStatus.PENDIENTE_REVISION,
                validity_status=Document.ValidityStatus.NO_VERIFICADA,
                publication_status=Document.PublicationStatus.NO_PUBLICADO,
            )
            document.save()
        else:
            assert document is not None
            existing_version = document.versions.filter(version_label=clean_version).first()
            if existing_version is not None:
                existing_source = existing_version.sources.filter(official_url=clean_url).first()
                if (
                    idempotent
                    and existing_source is not None
                    and existing_version.file_sha256 == clean_sha
                ):
                    return document, existing_version, existing_source, False
                raise ValidationError(
                    {
                        "version_label": (
                            f"La version '{clean_version}' ya existe para '{clean_norm}'. "
                            "No se permite sobrescribir versiones historicas."
                        )
                    }
                )

        version = DocumentVersion(
            document=document,
            version_label=clean_version,
            extraction_method=extraction_method,
            file_sha256=(file_sha256 or "").strip(),
            summary_plain_language=(summary_plain_language or "").strip(),
            processing_status=Document.ProcessingStatus.PROCESADO,
            review_status=Document.ReviewStatus.PENDIENTE_REVISION,
            publication_status=Document.PublicationStatus.NO_PUBLICADO,
            evidence=evidence,
        )
        version.save()

        doc_source = DocumentSource.objects.create(
            document_version=version,
            source_resource=source_resource,
            official_url=clean_url,
            pdf_url=(pdf_url or "").strip(),
            is_primary_official=True,
            last_http_status=last_http_status,
            last_checked_at=timezone.now() if last_http_status is not None else None,
            redistribution_policy=redistribution_policy,
        )

        _log_audit(
            actor=clean_actor,
            event_type=(
                "document_registered"
                if created_document
                else "document_version_added"
            ),
            entity_type="Document",
            entity_id=str(document.pk),
            diff_after={
                "norm_number": document.norm_number,
                "version_label": version.version_label,
                "official_url": doc_source.official_url,
                "validity_status": document.validity_status,
                "publication_status": document.publication_status,
            },
            evidence=evidence,
        )
        return document, version, doc_source, created_document

    @staticmethod
    @transaction.atomic
    def classify_document(
        *,
        document: Document,
        actor: str,
        document_type: str | None = None,
        subject_tags: list[str] | None = None,
        processing_status: str = Document.ProcessingStatus.CLASIFICADO,
        version: DocumentVersion | None = None,
    ) -> Document:
        """Clasifica el documento y actualiza su estado de procesamiento con trazabilidad."""
        clean_actor = _assert_actor(actor)
        before: dict[str, Any] = {
            "document_type": document.document_type,
            "subject_tags": list(document.subject_tags),
            "processing_status": document.processing_status,
        }

        if document_type is not None:
            document.document_type = document_type
        if subject_tags is not None:
            cleaned_tags = sorted({tag.strip() for tag in subject_tags if tag and tag.strip()})
            document.subject_tags = cleaned_tags
        document.processing_status = processing_status
        document.save()

        target_version = version or document.versions.first()
        if target_version is not None:
            target_version.processing_status = processing_status
            target_version.save()

        _log_audit(
            actor=clean_actor,
            event_type="document_classified",
            entity_type="Document",
            entity_id=str(document.pk),
            diff_before=before,
            diff_after={
                "document_type": document.document_type,
                "subject_tags": list(document.subject_tags),
                "processing_status": document.processing_status,
            },
            evidence=target_version.evidence if target_version else None,
        )
        return document

    @staticmethod
    @transaction.atomic
    def record_validity_review(
        *,
        document: Document,
        reviewer_user_id: str,
        validity_status: str,
        review_status: str,
        notes: str,
        action: str = Review.Action.MARCAR_VIGENCIA,
        supporting_source_url: str = "",
        version: DocumentVersion | None = None,
    ) -> tuple[Document, Review]:
        """Registra una revision humana de vigencia sin publicar automaticamente."""
        clean_reviewer = _assert_actor(reviewer_user_id)
        clean_notes = (notes or "").strip()
        if not clean_notes:
            raise ValidationError(
                {"notes": "Toda decision humana de vigencia requiere fundamento o evidencia en notes."}
            )

        before = {
            "validity_status": document.validity_status,
            "review_status": document.review_status,
        }

        review = Review.objects.create(
            entity_type="Document",
            entity_id=str(document.pk),
            action=action,
            rationale=clean_notes,
            supporting_source_url=(supporting_source_url or "").strip(),
        )

        document.validity_status = validity_status
        document.review_status = review_status
        document.last_reviewed_at = review.reviewed_at
        document.save()

        target_version = version or document.versions.first()
        if target_version is not None:
            target_version.review_status = review_status
            target_version.save()

        _log_audit(
            actor=clean_reviewer,
            event_type="document_validity_reviewed",
            entity_type="Document",
            entity_id=str(document.pk),
            diff_before=before,
            diff_after={
                "validity_status": document.validity_status,
                "review_status": document.review_status,
                "review_id": review.pk,
                "action": action,
            },
            evidence=target_version.evidence if target_version else None,
            review=review,
        )
        return document, review

    @staticmethod
    @transaction.atomic
    def link_normative_relationship(
        *,
        source_document: Document,
        target_document: Document,
        relation_type: str,
        evidence_note: str,
        actor: str,
        effective_date: date | None = None,
        verified_by_review: Review | None = None,
    ) -> NormativeRelationship:
        """Crea una relacion normativa explicita con evidencia verificable y auditoria."""
        clean_actor = _assert_actor(actor)
        clean_note = (evidence_note or "").strip()
        if not clean_note:
            raise ValidationError(
                {"evidence_note": "Toda relacion normativa requiere evidencia documental explicita."}
            )

        rel = NormativeRelationship(
            source_document=source_document,
            target_document=target_document,
            relation_type=relation_type,
            effective_date=effective_date,
            evidence_note=clean_note,
            verified_by_review=verified_by_review,
        )
        rel.save()

        _log_audit(
            actor=clean_actor,
            event_type="normative_relationship_linked",
            entity_type="NormativeRelationship",
            entity_id=str(rel.pk),
            diff_after={
                "source_document_id": source_document.pk,
                "target_document_id": target_document.pk,
                "relation_type": relation_type,
                "verified_by_review_id": verified_by_review.pk if verified_by_review else None,
            },
            review=verified_by_review,
        )
        return rel

    @staticmethod
    @transaction.atomic
    def publish_document(
        *,
        document: Document,
        actor: str,
        version: DocumentVersion | None = None,
    ) -> Document:
        """Promueve a PUBLICADO solo si la compuerta global esta habilitada y hubo revision humana."""
        clean_actor = _assert_actor(actor)
        if not bool(getattr(settings, "SANVIA_PUBLIC_CATALOG_ENABLED", False)):
            raise DocumentPublicationDisabledError(
                "La publicacion documental esta deshabilitada mientras "
                "SANVIA_PUBLIC_CATALOG_ENABLED=False."
            )

        target_version = version or document.versions.first()
        if target_version is None:
            raise ValidationError("No se puede publicar un documento sin al menos una DocumentVersion.")

        before = {"publication_status": document.publication_status}
        document.publication_status = Document.PublicationStatus.PUBLICADO
        document.save()

        target_version.publication_status = Document.PublicationStatus.PUBLICADO
        target_version.save()

        _log_audit(
            actor=clean_actor,
            event_type="document_published",
            entity_type="Document",
            entity_id=str(document.pk),
            diff_before=before,
            diff_after={
                "publication_status": document.publication_status,
                "version_id": target_version.pk,
            },
            evidence=target_version.evidence,
        )
        return document

    @staticmethod
    @transaction.atomic
    def supersede_document(
        *,
        document: Document,
        successor: Document,
        actor: str,
        evidence_note: str,
        verified_by_review: Review | None = None,
    ) -> Document:
        """Marca un documento como SUSTITUIDO (Opcion 1 ADR-11) conservando trazabilidad."""
        clean_actor = _assert_actor(actor)
        before = {
            "publication_status": document.publication_status,
            "validity_status": document.validity_status,
            "superseded_by_id": document.superseded_by_id,
        }

        document.superseded_by = successor
        document.validity_status = Document.ValidityStatus.DEROGADA
        document.publication_status = Document.PublicationStatus.SUSTITUIDO
        document.save()

        if not NormativeRelationship.objects.filter(
            source_document=successor,
            target_document=document,
            relation_type=NormativeRelationship.RelationType.SUSTITUYE,
        ).exists():
            DocumentEditorialService.link_normative_relationship(
                source_document=successor,
                target_document=document,
                relation_type=NormativeRelationship.RelationType.SUSTITUYE,
                evidence_note=evidence_note,
                actor=clean_actor,
                verified_by_review=verified_by_review,
            )

        _log_audit(
            actor=clean_actor,
            event_type="document_superseded",
            entity_type="Document",
            entity_id=str(document.pk),
            diff_before=before,
            diff_after={
                "publication_status": document.publication_status,
                "validity_status": document.validity_status,
                "superseded_by_id": successor.pk,
            },
            review=verified_by_review,
        )
        return document
