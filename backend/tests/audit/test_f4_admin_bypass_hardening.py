"""Pruebas de cierre de bypass en Django Admin para entidades del directorio y validacion (F4-02)."""

from __future__ import annotations

from decimal import Decimal

import pytest
from django.contrib.admin.sites import AdminSite
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import PermissionDenied
from django.test import RequestFactory

from apps.establishments.admin import (
    AddressAdmin,
    AdministrativeAreaAdmin,
    EstablishmentAdmin,
    EstablishmentTypeAdmin,
    GeographicLocationAdmin,
    OrganizationAdmin,
)
from apps.establishments.models import (
    Address,
    AdministrativeArea,
    Establishment,
    EstablishmentType,
    GeographicLocation,
    Organization,
)
from apps.ingestion.models import Evidence, IngestionRun
from apps.sources.models import Source, SourceResource
from apps.validation.admin import ReviewAdmin, ValidationIssueAdmin
from apps.validation.models import Review, ValidationIssue

HARDENED_F4_ADMINS = [
    (OrganizationAdmin, Organization),
    (EstablishmentTypeAdmin, EstablishmentType),
    (AdministrativeAreaAdmin, AdministrativeArea),
    (EstablishmentAdmin, Establishment),
    (AddressAdmin, Address),
    (GeographicLocationAdmin, GeographicLocation),
    (ValidationIssueAdmin, ValidationIssue),
    (ReviewAdmin, Review),
]


def _make_user(username: str, *, is_staff: bool = True, is_superuser: bool = False):
    user_model = get_user_model()
    if is_superuser:
        return user_model.objects.create_superuser(
            username=username,
            email=f"{username}@example.invalid",
            password="test-password-only",
        )
    return user_model.objects.create_user(
        username=username,
        email=f"{username}@example.invalid",
        password="test-password-only",
        is_staff=is_staff,
    )


def _seed_establishment_graph():
    source = Source.objects.create(
        code="SYN-F4-ADM",
        name="Fuente F4 Admin Test",
        institution="MINSA",
        license_type=Source.LicenseType.ODC_BY,
        redistribution_allowed=True,
    )
    resource = SourceResource.objects.create(
        source=source,
        resource_identifier="f4-adm-csv",
        canonical_url="https://example.invalid/f4-adm.csv",
        format=SourceResource.Format.CSV,
    )
    run = IngestionRun.objects.create(source_resource=resource, extraction_method="TEST")
    ev = Evidence.objects.create(
        ingestion_run=run,
        external_record_id="00009001",
        source_url=resource.canonical_url,
        payload_sha256="a" * 64,
    )
    org = Organization.objects.create(
        name="MINSA F4 TEST",
        sector_type=Organization.SectorType.PUBLICO,
    )
    est_type = EstablishmentType.objects.create(
        classification="CENTRO DE SALUD",
        facility_type="SIN INTERNAMIENTO",
        category_code="I-3",
    )
    area = AdministrativeArea.objects.create(
        ubigeo_code="150101",
        level=AdministrativeArea.Level.DIST,
        name="LIMA",
    )
    est = Establishment.objects.create(
        source=source,
        origin_identifier="00009001",
        cod_ipress="00009001",
        name="CENTRO DE SALUD PRUEBA ADMIN",
        establishment_type=est_type,
        organization=org,
        editorial_status=Establishment.EditorialStatus.VALIDADO_TECNICAMENTE,
        is_publicly_visible=False,
        primary_evidence=ev,
    )
    addr = Address.objects.create(
        establishment=est,
        administrative_area=area,
        address_raw="AV. PRUEBA 123",
        address_normalized="AV. PRUEBA 123",
        ubigeo_raw="150101",
        is_current=True,
        evidence=ev,
    )
    geo = GeographicLocation.objects.create(
        establishment=est,
        raw_norte_lat=Decimal("-12.0463740"),
        raw_este_lon=Decimal("-77.0427930"),
        confidence_state=GeographicLocation.ConfidenceState.DECLARADA_EN_PERU,
        precision_level=GeographicLocation.PrecisionLevel.APROXIMADA,
        is_mappable=False,
        is_current=True,
        evidence=ev,
    )
    issue = ValidationIssue.objects.create(
        ingestion_run=run,
        entity_type="Establishment",
        entity_id=est.cod_ipress,
        issue_code="TEST_ADMIN_GUARD",
        severity=ValidationIssue.Severity.MEDIA,
        description="Incidencia de prueba",
    )
    reviewer = _make_user("reviewer_seed_f4", is_staff=True)
    review = Review.objects.create(
        reviewer_user=reviewer,
        entity_type="Establishment",
        entity_id=est.cod_ipress,
        validation_issue=issue,
        action=Review.Action.APROBAR,
        rationale="Revision inicial de prueba",
    )
    return {
        "est": est,
        "addr": addr,
        "geo": geo,
        "area": area,
        "issue": issue,
        "review": review,
    }


@pytest.mark.audit
@pytest.mark.django_db
@pytest.mark.parametrize(("admin_cls", "model_cls"), HARDENED_F4_ADMINS)
def test_f4_admins_block_all_direct_and_indirect_writes_even_for_superuser(admin_cls, model_cls):
    superuser = _make_user(f"su_f4_{model_cls.__name__.lower()}", is_superuser=True)
    request = RequestFactory().get("/admin/")
    request.user = superuser

    admin_inst = admin_cls(model_cls, AdminSite())

    assert admin_inst.has_add_permission(request) is False
    assert admin_inst.has_change_permission(request) is False
    assert admin_inst.has_delete_permission(request) is False
    assert admin_inst.has_view_permission(request) is True

    # Sin acciones masivas ni inlines que permitan mutacion indirecta
    assert admin_inst.actions is None
    assert admin_inst.get_actions(request) == {}
    assert admin_inst.inlines == ()
    assert admin_inst.get_inlines(request) == ()

    model_fields = {f.name for f in model_cls._meta.fields}
    assert set(admin_inst.get_readonly_fields(request)) == model_fields

    # Defensa en profundidad sobre todas las rutas de escritura
    with pytest.raises(PermissionDenied):
        admin_inst.save_model(request, None, None, False)
    with pytest.raises(PermissionDenied):
        admin_inst.save_related(request, None, [], False)
    with pytest.raises(PermissionDenied):
        admin_inst.delete_model(request, None)
    with pytest.raises(PermissionDenied):
        admin_inst.delete_queryset(request, model_cls.objects.none())


@pytest.mark.audit
@pytest.mark.django_db
def test_admin_least_privilege_unprivileged_vs_readonly_viewer_and_no_publication_bypass(client):
    seeded = _seed_establishment_graph()
    est = seeded["est"]
    geo = seeded["geo"]
    review = seeded["review"]

    # 1. Usuario staff SIN permisos no puede ver ni escribir
    no_perm_user = _make_user("staff_no_perms", is_staff=True)
    client.force_login(no_perm_user)
    for url in (
        "/admin/establishments/establishment/",
        f"/admin/establishments/establishment/{est.pk}/change/",
        "/admin/establishments/geographiclocation/",
        "/admin/validation/review/",
    ):
        assert client.get(url).status_code == 403

    # 2. Usuario staff SOLO con permisos view_* puede consultar (200) pero no editar/añadir/borrar (403)
    viewer = _make_user("staff_viewer_only", is_staff=True)
    for model_cls in (Establishment, GeographicLocation, Address, ValidationIssue, Review):
        ct = ContentType.objects.get_for_model(model_cls)
        perm = Permission.objects.get(content_type=ct, codename=f"view_{model_cls._meta.model_name}")
        viewer.user_permissions.add(perm)

    client.force_login(viewer)
    assert client.get("/admin/establishments/establishment/").status_code == 200
    assert client.get(f"/admin/establishments/establishment/{est.pk}/change/").status_code == 200
    assert client.get(f"/admin/establishments/geographiclocation/{geo.pk}/change/").status_code == 200
    assert client.get(f"/admin/validation/review/{review.pk}/change/").status_code == 200

    # 3. Incluso superusuario no puede publicar ni alterar campos protegidos via POST o delete
    superuser = _make_user("su_bypass_attempt", is_superuser=True)
    client.force_login(superuser)

    post_est = client.post(
        f"/admin/establishments/establishment/{est.pk}/change/",
        data={
            "editorial_status": Establishment.EditorialStatus.PUBLICADO,
            "is_publicly_visible": "on",
        },
    )
    assert post_est.status_code == 403
    est.refresh_from_db()
    assert est.editorial_status == Establishment.EditorialStatus.VALIDADO_TECNICAMENTE
    assert est.is_publicly_visible is False

    post_geo = client.post(
        f"/admin/establishments/geographiclocation/{geo.pk}/change/",
        data={
            "confidence_state": GeographicLocation.ConfidenceState.VERIFICADA_MANUALMENTE,
            "is_mappable": "on",
            "validated_lat": "-12.0465000",
            "validated_lon": "-77.0429000",
        },
    )
    assert post_geo.status_code == 403
    geo.refresh_from_db()
    assert geo.confidence_state == GeographicLocation.ConfidenceState.DECLARADA_EN_PERU
    assert geo.is_mappable is False

    # Bloqueo de add y delete por HTTP
    for blocked in (
        "/admin/establishments/establishment/add/",
        f"/admin/establishments/establishment/{est.pk}/delete/",
        "/admin/establishments/geographiclocation/add/",
        f"/admin/establishments/geographiclocation/{geo.pk}/delete/",
        "/admin/validation/review/add/",
        f"/admin/validation/review/{review.pk}/delete/",
        "/admin/validation/validationissue/add/",
    ):
        assert client.get(blocked).status_code == 403
