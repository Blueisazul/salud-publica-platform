"""Serializadores explicitos de lista blanca para la API de biblioteca normativa (F5).

Alineados con docs/architecture/ux-ui-and-api-contracts.md §4.4–§4.5 y ADR-11:
- Prohibido exponer campos internos (`reviewer_user_id`, notas internas de `Review`,
  `raw_payload_json`, `ValidationIssue`).
- Opcion 1 ADR-11: todo documento `SUSTITUIDO` devuelve `superseded_warning`
  (`DOCUMENTO SUSTITUIDO — NO VIGENTE`), `superseded_by_document_id` y `requires_noindex=True`.
- Descargo obligatorio no clinico y no juridico en todas las fichas.
"""

from __future__ import annotations

from typing import Any

from rest_framework import serializers

from apps.documents.models import Document, DocumentSource, DocumentVersion, NormativeRelationship

NORMATIVE_DISCLAIMER = (
    "La localizacion de un documento oficial en SANVIA es estrictamente informativa "
    "y no equivale a una interpretacion juridica ni a un procedimiento o recomendacion "
    "sanitaria validada para casos individuales. Ante dudas medicas o emergencias, "
    "comuniquese con la Linea 113 Salud o acuda a un establecimiento de salud."
)

NORMATIVE_DISCLAIMER_CODE = "SANVIA_NON_CLINICAL_NON_LEGAL_V1"


def _get_latest_version(obj: Document) -> DocumentVersion | None:
    prefetched = getattr(obj, "prefetched_versions", None)
    if prefetched is not None:
        return prefetched[0] if prefetched else None
    return obj.versions.prefetch_related("sources").first()


def _get_version_sources(version: DocumentVersion | None) -> list[DocumentSource]:
    if version is None:
        return []
    prefetched = getattr(version, "prefetched_sources", None)
    if prefetched is not None:
        return list(prefetched)
    return list(version.sources.all())


class DocumentListItemSerializer(serializers.Serializer):
    """Lista blanca explicita para GET /api/v1/documents."""

    id = serializers.IntegerField(read_only=True)
    norm_number = serializers.CharField(read_only=True)
    title = serializers.CharField(read_only=True)
    document_type = serializers.CharField(read_only=True)
    institution = serializers.SerializerMethodField()
    subjects = serializers.SerializerMethodField()
    published_at = serializers.DateField(read_only=True)
    effective_from = serializers.DateField(read_only=True)
    validity_status = serializers.CharField(read_only=True)
    publication_status = serializers.CharField(read_only=True)
    superseded_by_document_id = serializers.IntegerField(source="superseded_by_id", read_only=True)
    superseded_warning = serializers.SerializerMethodField()
    requires_noindex = serializers.BooleanField(read_only=True)
    last_reviewed_at = serializers.DateTimeField(read_only=True)
    official_url = serializers.SerializerMethodField()
    pdf_url = serializers.SerializerMethodField()
    disclaimer_code = serializers.SerializerMethodField()

    def _primary_source(self, obj: Document) -> DocumentSource | None:
        cache_attr = "_cached_api_primary_source"
        if hasattr(obj, cache_attr):
            return getattr(obj, cache_attr)
        sources = _get_version_sources(_get_latest_version(obj))
        primary = sources[0] if sources else None
        setattr(obj, cache_attr, primary)
        return primary

    def get_institution(self, obj: Document) -> str:
        if not obj.organization_id:
            return ""
        return obj.organization.short_name or obj.organization.name

    def get_subjects(self, obj: Document) -> list[str]:
        return list(obj.subject_tags or [])

    def get_superseded_warning(self, obj: Document) -> str | None:
        if obj.publication_status == Document.PublicationStatus.SUSTITUIDO:
            return Document.SUPERSEDED_WARNING_TEXT
        return None

    def get_official_url(self, obj: Document) -> str | None:
        src = self._primary_source(obj)
        return src.official_url if src and src.official_url else None

    def get_pdf_url(self, obj: Document) -> str | None:
        src = self._primary_source(obj)
        return src.pdf_url if src and src.pdf_url else None

    def get_disclaimer_code(self, _obj: Document) -> str:
        return NORMATIVE_DISCLAIMER_CODE


class DocumentDetailSerializer(DocumentListItemSerializer):
    """Lista blanca explicita para GET /api/v1/documents/{id}."""

    organization_name = serializers.SerializerMethodField()
    version = serializers.SerializerMethodField()
    versions = serializers.SerializerMethodField()
    official_sources = serializers.SerializerMethodField()
    relationships = serializers.SerializerMethodField()
    provenance = serializers.SerializerMethodField()
    disclaimer = serializers.SerializerMethodField()

    def get_organization_name(self, obj: Document) -> str:
        return obj.organization.name if obj.organization_id else ""

    def _serialize_version(self, ver: DocumentVersion) -> dict[str, Any]:
        return {
            "version_label": ver.version_label,
            "captured_at": ver.captured_at.isoformat() if ver.captured_at else None,
            "extraction_method": ver.extraction_method,
            "file_sha256": ver.file_sha256 or None,
            "summary_plain_language": ver.summary_plain_language or None,
        }

    def get_version(self, obj: Document) -> dict[str, Any] | None:
        ver = _get_latest_version(obj)
        return self._serialize_version(ver) if ver is not None else None

    def get_versions(self, obj: Document) -> list[dict[str, Any]]:
        prefetched = getattr(obj, "prefetched_versions", None)
        all_versions = list(prefetched) if prefetched is not None else list(obj.versions.all())
        return [self._serialize_version(v) for v in all_versions]

    def get_official_sources(self, obj: Document) -> list[dict[str, Any]]:
        sources = _get_version_sources(_get_latest_version(obj))
        return [
            {
                "official_url": s.official_url,
                "pdf_url": s.pdf_url or None,
                "is_primary_official": s.is_primary_official,
                "redistribution_policy": s.redistribution_policy,
                "last_http_status": s.last_http_status,
                "last_checked_at": s.last_checked_at.isoformat() if s.last_checked_at else None,
            }
            for s in sources
        ]

    def get_relationships(self, obj: Document) -> dict[str, list[dict[str, Any]]]:
        outgoing_qs = getattr(obj, "prefetched_outgoing_rels", None)
        if outgoing_qs is None:
            outgoing_qs = obj.outgoing_relationships.select_related("target_document").all()

        incoming_qs = getattr(obj, "prefetched_incoming_rels", None)
        if incoming_qs is None:
            incoming_qs = obj.incoming_relationships.select_related("source_document").all()

        def _is_public_target(doc: Document) -> bool:
            return doc.is_visible_in_default_catalog or doc.is_visible_in_superseded_history

        outgoing = [
            {
                "relation_type": rel.relation_type,
                "document_id": rel.target_document_id,
                "norm_number": rel.target_document.norm_number,
                "title": rel.target_document.title,
                "validity_status": rel.target_document.validity_status,
                "effective_date": rel.effective_date.isoformat() if rel.effective_date else None,
                "verified": rel.verified_by_review_id is not None,
            }
            for rel in outgoing_qs
            if isinstance(rel, NormativeRelationship) and _is_public_target(rel.target_document)
        ]

        incoming = [
            {
                "relation_type": rel.relation_type,
                "document_id": rel.source_document_id,
                "norm_number": rel.source_document.norm_number,
                "title": rel.source_document.title,
                "validity_status": rel.source_document.validity_status,
                "effective_date": rel.effective_date.isoformat() if rel.effective_date else None,
                "verified": rel.verified_by_review_id is not None,
            }
            for rel in incoming_qs
            if isinstance(rel, NormativeRelationship) and _is_public_target(rel.source_document)
        ]

        return {"outgoing": outgoing, "incoming": incoming}

    def get_provenance(self, obj: Document) -> dict[str, Any]:
        ver = _get_latest_version(obj)
        sources = _get_version_sources(ver)
        primary = sources[0] if sources else None
        source = (
            primary.source_resource.source
            if primary is not None and primary.source_resource_id
            else None
        )
        return {
            "source_code": source.code if source else "",
            "source_name": source.name if source else "",
            "institution": source.institution if source else (obj.organization.name if obj.organization_id else ""),
            "redistribution_policy": primary.redistribution_policy if primary else DocumentSource.RedistributionPolicy.METADATA_AND_LINK,
            "captured_at": ver.captured_at.isoformat() if ver and ver.captured_at else None,
            "last_reviewed_at": obj.last_reviewed_at.isoformat() if obj.last_reviewed_at else None,
        }

    def get_disclaimer(self, _obj: Document) -> str:
        return NORMATIVE_DISCLAIMER
