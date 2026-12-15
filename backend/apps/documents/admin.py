"""Configuracion endurecida de Django Admin para entidades documentales (F5).

Cierra el bypass de edicion/publicacion directa en las 4 entidades documentales
(`Document`, `DocumentVersion`, `DocumentSource`, `NormativeRelationship`)
reutilizando `StrictlyReadOnlyGovernanceAdmin` (ADR-06 / ADR-11).
Toda mutacion, clasificacion, revision de vigencia, vinculacion normativa o
transicion de publicacion debe ejecutarse mediante `DocumentEditorialService`.
"""

from django.contrib import admin

from apps.audit.admin import StrictlyReadOnlyGovernanceAdmin

from .models import Document, DocumentSource, DocumentVersion, NormativeRelationship


@admin.register(Document)
class DocumentAdmin(StrictlyReadOnlyGovernanceAdmin):
    list_display = (
        "norm_number",
        "document_type",
        "organization",
        "processing_status",
        "review_status",
        "validity_status",
        "publication_status",
        "published_at",
    )
    list_filter = (
        "document_type",
        "processing_status",
        "review_status",
        "validity_status",
        "publication_status",
    )
    search_fields = ("norm_number", "title")


@admin.register(DocumentVersion)
class DocumentVersionAdmin(StrictlyReadOnlyGovernanceAdmin):
    list_display = (
        "document",
        "version_label",
        "extraction_method",
        "processing_status",
        "review_status",
        "publication_status",
        "captured_at",
    )
    list_filter = ("extraction_method", "processing_status", "review_status", "publication_status")
    search_fields = ("document__norm_number", "version_label", "file_sha256")


@admin.register(DocumentSource)
class DocumentSourceAdmin(StrictlyReadOnlyGovernanceAdmin):
    list_display = (
        "document_version",
        "source_resource",
        "is_primary_official",
        "redistribution_policy",
        "last_http_status",
        "last_checked_at",
    )
    list_filter = ("is_primary_official", "redistribution_policy")
    search_fields = ("official_url", "pdf_url", "document_version__document__norm_number")


@admin.register(NormativeRelationship)
class NormativeRelationshipAdmin(StrictlyReadOnlyGovernanceAdmin):
    list_display = (
        "source_document",
        "relation_type",
        "target_document",
        "effective_date",
        "verified_by_review",
    )
    list_filter = ("relation_type",)
    search_fields = ("source_document__norm_number", "target_document__norm_number")
