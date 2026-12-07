"""Pruebas de auditoria e inmutabilidad append-only de AuditEvent (ADR-06 / ADR-11)."""

from __future__ import annotations

import pytest
from django.contrib.admin.sites import AdminSite

from apps.audit.admin import AuditEventAdmin
from apps.audit.models import AuditEvent, AuditEventImmutableError


@pytest.mark.audit
@pytest.mark.django_db
def test_audit_event_blocks_update_delete_queryset_and_bulk_update():
    event = AuditEvent.objects.create(
        actor_type=AuditEvent.ActorType.SYSTEM_INGESTION,
        actor_id="test-audit",
        entity_type="IngestionRun",
        entity_id="1",
        event_type="INGESTION_STAGED",
        diff_after_json={"records_seen": 3},
    )
    assert event.pk is not None

    # Bloqueo de actualizacion sobre instancia
    event.event_type = "TAMPERED"
    with pytest.raises(AuditEventImmutableError):
        event.save()

    # Bloqueo de eliminacion sobre instancia
    with pytest.raises(AuditEventImmutableError):
        event.delete()

    # Bloqueo de QuerySet.update()
    with pytest.raises(AuditEventImmutableError):
        AuditEvent.objects.filter(pk=event.pk).update(event_type="TAMPERED")

    # Bloqueo de QuerySet.delete()
    with pytest.raises(AuditEventImmutableError):
        AuditEvent.objects.filter(pk=event.pk).delete()

    # Bloqueo de bulk_update()
    with pytest.raises(AuditEventImmutableError):
        AuditEvent.objects.bulk_update([event], ["event_type"])

    # Bloqueo de update_or_create() y bulk_create(update_conflicts=True)
    with pytest.raises(AuditEventImmutableError):
        AuditEvent.objects.update_or_create(pk=event.pk, defaults={"event_type": "TAMPERED"})

    with pytest.raises(AuditEventImmutableError):
        AuditEvent.objects.bulk_create(
            [
                AuditEvent(
                    actor_type=AuditEvent.ActorType.SYSTEM_INGESTION,
                    actor_id="test",
                    entity_type="IngestionRun",
                    entity_id="2",
                    event_type="X",
                )
            ],
            update_conflicts=True,
            update_fields=["event_type"],
        )

    # Verificar que el registro original sigue intacto
    refreshed = AuditEvent.objects.get(pk=event.pk)
    assert refreshed.event_type == "INGESTION_STAGED"


@pytest.mark.audit
def test_audit_event_admin_is_strictly_read_only():
    admin_inst = AuditEventAdmin(AuditEvent, AdminSite())
    assert admin_inst.has_add_permission(request=None) is False
    assert admin_inst.has_change_permission(request=None) is False
    assert admin_inst.has_delete_permission(request=None) is False
