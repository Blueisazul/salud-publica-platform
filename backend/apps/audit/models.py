"""Entidad 17: AuditEvent append-only (ADR-06 / ADR-11 / data-model.md).

Limitacion documentada de seguridad:
Las guardas de este modulo bloquean modificaciones y eliminaciones a traves de
la capa de aplicacion y el ORM de Django (`save`, `delete`, `QuerySet.update`,
`QuerySet.delete`, `bulk_update`). Esta proteccion **no** impide cambios hechos
mediante SQL directo ni con credenciales DBA/SUPERUSER; en PostgreSQL productivo
debe complementarse con privilegios de rol (`REVOKE UPDATE, DELETE ON audit_auditevent`).
"""

from __future__ import annotations

from django.db import models
from django.utils import timezone


class AuditEventImmutableError(PermissionError):
    """Error lanzado al intentar modificar o eliminar un AuditEvent append-only."""


class AppendOnlyAuditQuerySet(models.QuerySet):
    """QuerySet que impide operaciones destructivas o de actualizacion masiva."""

    def update(self, **kwargs):
        raise AuditEventImmutableError(
            "AuditEvent es append-only: no se permite QuerySet.update()."
        )

    def delete(self):
        raise AuditEventImmutableError(
            "AuditEvent es append-only: no se permite QuerySet.delete()."
        )

    def update_or_create(self, defaults=None, create_defaults=None, **kwargs):
        raise AuditEventImmutableError(
            "AuditEvent es append-only: no se permite update_or_create()."
        )


class AppendOnlyAuditManager(models.Manager.from_queryset(AppendOnlyAuditQuerySet)):
    """Manager append-only para AuditEvent."""

    def bulk_update(self, objs, fields, batch_size=None):
        raise AuditEventImmutableError(
            "AuditEvent es append-only: no se permite bulk_update()."
        )

    def bulk_create(self, objs, batch_size=None, ignore_conflicts=False, update_conflicts=False, update_fields=None, unique_fields=None):
        if update_conflicts or update_fields:
            raise AuditEventImmutableError(
                "AuditEvent es append-only: no se permite bulk_create con update_conflicts."
            )
        return super().bulk_create(
            objs,
            batch_size=batch_size,
            ignore_conflicts=ignore_conflicts,
            update_conflicts=False,
        )


class AuditEvent(models.Model):
    """Bitacora append-only de cambios relevantes y acciones de ingesta/revision."""

    class ActorType(models.TextChoices):
        SYSTEM_INGESTION = "SYSTEM_INGESTION", "Sistema de ingesta"
        ADMIN_USER = "ADMIN_USER", "Usuario administrativo"

    occurred_at = models.DateTimeField(default=timezone.now, db_index=True)
    actor_type = models.CharField(max_length=24, choices=ActorType.choices)
    actor_id = models.CharField(max_length=128)
    entity_type = models.CharField(max_length=64, db_index=True)
    entity_id = models.CharField(max_length=128, db_index=True)
    event_type = models.CharField(max_length=64, db_index=True)
    diff_before_json = models.JSONField(null=True, blank=True)
    diff_after_json = models.JSONField(null=True, blank=True)
    ingestion_run = models.ForeignKey(
        "ingestion.IngestionRun",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="audit_events",
    )
    review = models.ForeignKey(
        "validation.Review",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="audit_events",
    )

    objects = AppendOnlyAuditManager()

    class Meta:
        ordering = ["-occurred_at", "-id"]
        verbose_name = "Evento de auditoria"
        verbose_name_plural = "Eventos de auditoria"

    def save(self, *args, **kwargs):
        if self.pk is not None:
            raise AuditEventImmutableError(
                "AuditEvent es append-only: no se permite actualizar un evento existente."
            )
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise AuditEventImmutableError(
            "AuditEvent es append-only: no se permite eliminar eventos de auditoria."
        )

    def __str__(self) -> str:
        return f"Audit#{self.pk} {self.event_type} ({self.entity_type}:{self.entity_id})"
