"""Pruebas de endurecimiento en solo lectura de EvidenceAdmin, IngestionRunAdmin y AuditEventAdmin."""

from __future__ import annotations

from pathlib import Path

import pytest
from django.contrib.admin.sites import AdminSite
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.test import RequestFactory

from apps.audit.admin import AuditEventAdmin
from apps.audit.models import AuditEvent
from apps.ingestion.admin import EvidenceAdmin, IngestionRunAdmin
from apps.ingestion.connectors import SyntheticFixtureConnector
from apps.ingestion.models import Evidence, IngestionRun
from apps.ingestion.pipeline import StagingIngestionPipeline
from apps.sources.models import Source, SourceResource

FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"


def _make_superuser(username: str = "admin_readonly_test"):
    user_model = get_user_model()
    return user_model.objects.create_superuser(
        username=username,
        email=f"{username}@example.invalid",
        password="test-password-only",
    )


@pytest.mark.audit
@pytest.mark.django_db
@pytest.mark.parametrize(
    ("admin_cls", "model_cls"),
    [
        (EvidenceAdmin, Evidence),
        (IngestionRunAdmin, IngestionRun),
        (AuditEventAdmin, AuditEvent),
    ],
)
def test_governance_admins_are_strictly_read_only_and_strip_bulk_actions(admin_cls, model_cls):
    superuser = _make_superuser(f"su_{model_cls.__name__.lower()}")
    request = RequestFactory().get("/admin/")
    request.user = superuser

    admin_inst = admin_cls(model_cls, AdminSite())

    # Permisos de escritura/borrado denegados incluso para superusuario
    assert admin_inst.has_add_permission(request) is False
    assert admin_inst.has_change_permission(request) is False
    assert admin_inst.has_delete_permission(request) is False

    # Visualizacion conservada
    assert admin_inst.has_view_permission(request) is True

    # Sin acciones masivas (ni delete_selected)
    assert admin_inst.actions is None
    assert admin_inst.get_actions(request) == {}

    # Todos los campos del modelo expuestos como solo lectura
    model_fields = {f.name for f in model_cls._meta.fields}
    assert set(admin_inst.get_readonly_fields(request)) == model_fields

    # Defensa en profundidad en save_model / delete_model / delete_queryset
    with pytest.raises(PermissionDenied):
        admin_inst.save_model(request, None, None, False)
    with pytest.raises(PermissionDenied):
        admin_inst.delete_model(request, None)
    with pytest.raises(PermissionDenied):
        admin_inst.delete_queryset(request, model_cls.objects.none())


@pytest.mark.audit
@pytest.mark.django_db
def test_admin_read_only_views_work_and_do_not_block_pipeline_writes(client):
    superuser = _make_superuser("su_http_admin")
    source = Source.objects.create(
        code="SYN-ADM-01",
        name="Fuente Admin Test",
        institution="TEST",
        license_type=Source.LicenseType.ODC_BY,
        redistribution_allowed=True,
        active=True,
    )
    resource = SourceResource.objects.create(
        source=source,
        resource_identifier="adm-csv",
        canonical_url="https://example.invalid/adm.csv",
        format=SourceResource.Format.CSV,
    )
    conn = SyntheticFixtureConnector(
        source_code=source.code,
        resource_identifier=resource.resource_identifier,
        canonical_url=resource.canonical_url,
        fixture_format="CSV",
        fixture_path=FIXTURES_DIR / "establishments_v1.csv",
    )

    # El pipeline legitimo sigue escribiendo normalmente en IngestionRun, Evidence y AuditEvent
    outcome = StagingIngestionPipeline().execute(resource, conn, actor_id="admin-test-pipe")
    assert outcome.evidences_created == 3
    ev = outcome.run.evidences.first()

    client.force_login(superuser)

    # Consulta de listados y detalle funciona (HTTP 200)
    for url in (
        "/admin/ingestion/ingestionrun/",
        f"/admin/ingestion/ingestionrun/{outcome.run.pk}/change/",
        "/admin/ingestion/evidence/",
        f"/admin/ingestion/evidence/{ev.pk}/change/",
        "/admin/audit/auditevent/",
    ):
        resp = client.get(url)
        assert resp.status_code == 200, f"GET {url} devolvio {resp.status_code}"

    # Intentos de creacion y borrado por HTTP son rechazados (403 Forbidden)
    for forbidden_url in (
        "/admin/ingestion/ingestionrun/add/",
        f"/admin/ingestion/ingestionrun/{outcome.run.pk}/delete/",
        "/admin/ingestion/evidence/add/",
        f"/admin/ingestion/evidence/{ev.pk}/delete/",
        "/admin/audit/auditevent/add/",
    ):
        resp = client.get(forbidden_url)
        assert resp.status_code == 403, f"GET {forbidden_url} debio devolver 403, devolvio {resp.status_code}"
