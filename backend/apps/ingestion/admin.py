from django.contrib import admin

from apps.audit.admin import StrictlyReadOnlyGovernanceAdmin

from .models import Evidence, IngestionRun


@admin.register(IngestionRun)
class IngestionRunAdmin(StrictlyReadOnlyGovernanceAdmin):
    list_display = (
        "id",
        "source_resource",
        "run_status",
        "validation_status",
        "approval_status",
        "records_seen",
        "records_changed",
        "errors_count",
        "started_at",
    )
    list_filter = ("run_status", "validation_status", "approval_status", "source_resource")
    search_fields = ("resource_hash_sha256", "extraction_method")


@admin.register(Evidence)
class EvidenceAdmin(StrictlyReadOnlyGovernanceAdmin):
    list_display = ("id", "ingestion_run", "external_record_id", "payload_sha256", "captured_at")
    list_filter = ("ingestion_run__source_resource",)
    search_fields = ("external_record_id", "payload_sha256", "source_url")
