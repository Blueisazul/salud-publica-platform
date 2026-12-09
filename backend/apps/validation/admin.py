"""Administracion endurecida en solo lectura para ValidationIssue y Review (F4-02).

Impide alterar o eliminar incidencias de validacion y registros humanos de Review
mediante formularios o acciones masivas en Django Admin, conservando la lectura
administrativa bajo principio de minimo privilegio (`view_<model>`).
"""

from __future__ import annotations

from django.contrib import admin

from apps.audit.admin import StrictlyReadOnlyGovernanceAdmin

from .models import Review, ValidationIssue


@admin.register(ValidationIssue)
class ValidationIssueAdmin(StrictlyReadOnlyGovernanceAdmin):
    list_display = (
        "id",
        "severity",
        "issue_code",
        "entity_type",
        "entity_id",
        "status",
        "ingestion_run",
        "detected_at",
    )
    list_filter = ("severity", "status", "entity_type", "issue_code")
    search_fields = ("entity_id", "issue_code", "description")


@admin.register(Review)
class ReviewAdmin(StrictlyReadOnlyGovernanceAdmin):
    list_display = (
        "id",
        "action",
        "entity_type",
        "entity_id",
        "reviewer_user",
        "reviewed_at",
    )
    list_filter = ("action", "entity_type")
    search_fields = ("entity_id", "rationale", "supporting_source_url")
