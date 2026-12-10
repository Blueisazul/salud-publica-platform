from django.contrib import admin
from django.core.exceptions import PermissionDenied

from .models import AuditEvent


class StrictlyReadOnlyGovernanceAdmin(admin.ModelAdmin):
    """Base de solo lectura para entidades inmutables de auditoria, ingesta y evidencia.

    Nota de limites de seguridad:
    Esta guarda protege exclusivamente la interfaz/capa Django Admin y no
    sustituye privilegios de rol PostgreSQL (`REVOKE UPDATE, DELETE, TRUNCATE`)
    ni triggers DB (ver `postgis_extensions.sql`).
    """

    actions = None
    inlines = ()

    def get_actions(self, request, action_location=None):
        return {}

    def get_inlines(self, request, obj=None):
        return ()

    def get_readonly_fields(self, request, obj=None):
        return tuple(field.name for field in self.model._meta.fields)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def save_model(self, request, obj, form, change):
        raise PermissionDenied(
            f"{self.model.__name__} es solo lectura en Django Admin; escritura prohibida."
        )

    def save_related(self, request, form, formsets, change):
        raise PermissionDenied(
            f"{self.model.__name__} es solo lectura en Django Admin; modificacion de relaciones prohibida."
        )

    def delete_model(self, request, obj):
        raise PermissionDenied(
            f"{self.model.__name__} es solo lectura en Django Admin; eliminacion prohibida."
        )

    def delete_queryset(self, request, queryset):
        raise PermissionDenied(
            f"{self.model.__name__} es solo lectura en Django Admin; borrado masivo prohibido."
        )


@admin.register(AuditEvent)
class AuditEventAdmin(StrictlyReadOnlyGovernanceAdmin):
    list_display = ("id", "occurred_at", "actor_type", "actor_id", "entity_type", "entity_id", "event_type")
    list_filter = ("actor_type", "entity_type", "event_type")
    search_fields = ("actor_id", "entity_id", "event_type")
