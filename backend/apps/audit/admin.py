from django.contrib import admin

from .models import AuditEvent


@admin.register(AuditEvent)
class AuditEventAdmin(admin.ModelAdmin):
    list_display = ("id", "occurred_at", "actor_type", "actor_id", "entity_type", "entity_id", "event_type")
    list_filter = ("actor_type", "entity_type", "event_type")
    search_fields = ("actor_id", "entity_id", "event_type")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
