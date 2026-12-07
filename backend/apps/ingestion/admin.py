from django.contrib import admin

from .models import Evidence, IngestionRun


@admin.register(IngestionRun)
class IngestionRunAdmin(admin.ModelAdmin):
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
    readonly_fields = ("resource_hash_sha256", "started_at", "finished_at")


@admin.register(Evidence)
class EvidenceAdmin(admin.ModelAdmin):
    list_display = ("id", "ingestion_run", "external_record_id", "payload_sha256", "captured_at")
    search_fields = ("external_record_id", "payload_sha256", "source_url")
    readonly_fields = ("captured_at", "payload_sha256")
