"""Pruebas funcionales, de seguridad e integridad del flujo editorial F7."""

from __future__ import annotations

from decimal import Decimal
from unittest.mock import patch

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from apps.audit.models import AuditEvent
from apps.establishments.editorial import (
    EDITORIAL_REVIEW_PERMISSION,
    EditorialAuthorizationError,
    EditorialDecision,
    EditorialTransitionError,
    EstablishmentEditorialService,
)
from apps.establishments.models import (
    Address,
    Establishment,
    EstablishmentType,
    GeographicLocation,
    Organization,
)
from apps.ingestion.models import Evidence, IngestionRun
from apps.sources.models import Source, SourceResource
from apps.validation.models import Review, ValidationIssue

User = get_user_model()


def _make_user(username: str, *, is_staff: bool = False, is_superuser: bool = False, can_review: bool = False):
    user = User.objects.create_user(
        username=username,
        password="test-password-123!",
        is_staff=is_staff,
        is_superuser=is_superuser,
    )
    if can_review:
        ct = ContentType.objects.get_for_model(Establishment)
        perm = Permission.objects.get(content_type=ct, codename="can_review_establishments")
        user.user_permissions.add(perm)
    return user


def _seed_establishment(
    cod_ipress: str = "00070001",
    *,
    name: str = "Centro de Salud F7 Sintetico",
    editorial_status: str = Establishment.EditorialStatus.VALIDADO_TECNICAMENTE,
    operational_status: str = Establishment.OperationalStatus.ACTIVO,
    is_mappable: bool = True,
    confidence_state: str = GeographicLocation.ConfidenceState.COINCIDENTE_CON_DISTRITO,
    crosses_ubigeo: bool = False,
    cluster_size: int = 1,
    issue_code: str | None = None,
) -> tuple[Establishment, Evidence, GeographicLocation]:
    source, _ = Source.objects.get_or_create(
        code="SRC-01",
        defaults={
            "name": "RENIPRESS PNDA",
            "institution": "SUSALUD",
            "license_type": Source.LicenseType.ODC_BY,
            "redistribution_allowed": True,
        },
    )
    resource, _ = SourceResource.objects.get_or_create(
        source=source,
        resource_identifier="f7-renipress-csv",
        defaults={
            "canonical_url": "https://datosabiertos.gob.pe/renipress.csv",
            "format": SourceResource.Format.CSV,
        },
    )
    run = IngestionRun.objects.create(
        source_resource=resource,
        extraction_method="TEST",
        run_status=IngestionRun.RunStatus.COMPLETED,
        validation_status=IngestionRun.ValidationStatus.PASSED,
        approval_status=IngestionRun.ApprovalStatus.APPROVED,
    )
    evidence = Evidence.objects.create(
        ingestion_run=run,
        external_record_id=cod_ipress,
        captured_at=timezone.now(),
        source_url="https://datosabiertos.gob.pe/renipress.csv",
        payload_sha256="a" * 64,
        raw_payload_json={"COD_IPRESS": cod_ipress, "NOMBRE": name},
    )
    org, _ = Organization.objects.get_or_create(name="MINSA", defaults={"sector_type": "PUBLICO"})
    est_type, _ = EstablishmentType.objects.get_or_create(category_code="I-3", defaults={"facility_type": "CS"})

    est = Establishment.objects.create(
        source=source,
        origin_identifier=cod_ipress,
        cod_ipress=cod_ipress,
        name=name,
        establishment_type=est_type,
        organization=org,
        operational_status=operational_status,
        editorial_status=editorial_status,
        is_publicly_visible=False,
        captured_at=timezone.now(),
        primary_evidence=evidence,
    )
    Address.objects.create(
        establishment=est,
        address_raw="Av. Sintetica 123",
        address_normalized="Av. Sintetica 123",
        ubigeo_raw="150101",
        is_current=True,
        evidence=evidence,
    )
    loc = GeographicLocation.objects.create(
        establishment=est,
        raw_norte_lat=Decimal("-12.0464000"),
        raw_este_lon=Decimal("-77.0428000"),
        validated_lat=Decimal("-12.0464000") if is_mappable else None,
        validated_lon=Decimal("-77.0428000") if is_mappable else None,
        confidence_state=confidence_state,
        precision_level=(
            GeographicLocation.PrecisionLevel.EXACTA if is_mappable else GeographicLocation.PrecisionLevel.NINGUNA
        ),
        cluster_size=cluster_size,
        crosses_ubigeo=crosses_ubigeo,
        is_mappable=is_mappable,
        is_current=True,
        captured_at=timezone.now(),
        last_verified_at=timezone.now() if is_mappable else None,
        evidence=evidence,
    )
    if issue_code:
        ValidationIssue.objects.create(
            ingestion_run=run,
            entity_type="Establishment",
            entity_id=cod_ipress,
            issue_code=issue_code,
            severity=ValidationIssue.Severity.ALTA,
            description=f"Incidencia sintetica {issue_code}",
            status=ValidationIssue.Status.ABIERTA,
        )
    return est, evidence, loc


@pytest.mark.django_db
@pytest.mark.audit
def test_f7_security_four_user_tiers_and_csrf_protection():
    est, _, _ = _seed_establishment("00070010")
    queue_url = reverse("admin:establishments_establishment_editorial_queue")
    detail_url = reverse("admin:establishments_establishment_editorial_detail", args=[est.pk])

    anon = Client()
    assert anon.get(queue_url).status_code == 302
    assert anon.get(detail_url).status_code == 302
    assert anon.post(detail_url, {"decision": "APROBAR_EDITORIAL", "rationale": "Intento anonimo"}).status_code == 302

    normal_user = _make_user("citizen_f7", is_staff=False)
    c_normal = Client()
    c_normal.force_login(normal_user)
    assert c_normal.get(queue_url).status_code == 302
    assert c_normal.post(detail_url, {"decision": "APROBAR_EDITORIAL", "rationale": "Intento sin staff"}).status_code == 302

    staff_no_perm = _make_user("staff_viewer_f7", is_staff=True, can_review=False)
    c_staff = Client()
    c_staff.force_login(staff_no_perm)
    assert c_staff.get(queue_url).status_code == 403
    assert c_staff.get(detail_url).status_code == 403
    assert c_staff.post(detail_url, {"decision": "APROBAR_EDITORIAL", "rationale": "Sin permiso"}).status_code == 403

    reviewer = _make_user("reviewer_f7", is_staff=True, can_review=True)
    assert reviewer.has_perm(EDITORIAL_REVIEW_PERMISSION)
    c_rev = Client()
    c_rev.force_login(reviewer)
    assert c_rev.get(queue_url).status_code == 200
    assert c_rev.get(detail_url).status_code == 200
    assert c_rev.delete(detail_url).status_code == 405

    # CSRF strictly enforced on POST
    c_csrf = Client(enforce_csrf_checks=True)
    c_csrf.force_login(reviewer)
    csrf_resp = c_csrf.post(
        detail_url,
        {"decision": "APROBAR_EDITORIAL", "rationale": "Sin token CSRF valido"},
    )
    assert csrf_resp.status_code == 403
    assert Review.objects.count() == 0
    assert AuditEvent.objects.count() == 0


@pytest.mark.django_db
@pytest.mark.audit
def test_f7_queue_filtering_pagination_and_detail_context():
    reviewer = _make_user("reviewer_queue", is_staff=True, can_review=True)
    for idx in range(25):
        _seed_establishment(
            f"00071{idx:03d}",
            name=f"Posta Medica {idx:03d}",
            issue_code="COORDINATE_CLUSTER_MULTI_UBIGEO" if idx == 0 else None,
            cluster_size=6 if idx == 0 else 1,
            crosses_ubigeo=(idx == 0),
            is_mappable=(idx != 0),
            confidence_state=(
                GeographicLocation.ConfidenceState.INCONSISTENCIA_TERRITORIAL
                if idx == 0
                else GeographicLocation.ConfidenceState.COINCIDENTE_CON_DISTRITO
            ),
        )

    client = Client()
    client.force_login(reviewer)
    queue_url = reverse("admin:establishments_establishment_editorial_queue")

    p1 = client.get(queue_url)
    assert p1.status_code == 200
    assert len(p1.context["rows"]) == 20
    assert p1.context["total_count"] == 25

    p2 = client.get(queue_url, {"page": 2})
    assert p2.status_code == 200
    assert len(p2.context["rows"]) == 5

    filtered = client.get(queue_url, {"q": "00071000", "has_issues": "open"})
    assert filtered.status_code == 200
    assert filtered.context["total_count"] == 1
    assert filtered.context["rows"][0]["is_suspicious_geo"] is True

    est0 = Establishment.objects.get(cod_ipress="00071000")
    detail = client.get(reverse("admin:establishments_establishment_editorial_detail", args=[est0.pk]))
    assert detail.status_code == 200
    body = detail.content.decode("utf-8")
    assert "00071000" in body
    assert "ADVERTENCIA GEOGRAFICA" in body
    assert "COORDINATE_CLUSTER_MULTI_UBIGEO" in body
    assert "SANVIA_PUBLIC_CATALOG_ENABLED = False" in body


@pytest.mark.django_db
@pytest.mark.audit
def test_f7_decisions_mandatory_rationale_no_autopublish_and_evidence_immutable():
    est, evidence, _ = _seed_establishment("00070020")
    original_sha = evidence.payload_sha256
    original_raw = dict(evidence.raw_payload_json)
    reviewer = _make_user("reviewer_decisions", is_staff=True, can_review=True)
    client = Client()
    client.force_login(reviewer)
    detail_url = reverse("admin:establishments_establishment_editorial_detail", args=[est.pk])

    # Empty rationale rejected
    bad = client.post(detail_url, {"decision": "APROBAR_EDITORIAL", "rationale": "   "})
    assert bad.status_code == 200
    assert Review.objects.count() == 0

    # Invalid URL scheme rejected
    bad_url = client.post(
        detail_url,
        {
            "decision": "REQUIERE_CORRECCION",
            "rationale": "Se solicita validar direccion oficial",
            "supporting_source_url": "javascript:alert(1)",
        },
    )
    assert bad_url.status_code == 200
    assert Review.objects.count() == 0

    # 1. Request correction -> EN_REVISION_MANUAL
    r1 = client.post(
        detail_url,
        {
            "decision": EditorialDecision.REQUIERE_CORRECCION.value,
            "rationale": "Coordenada requiere contraste con plano municipal.",
            "expected_editorial_status": est.editorial_status,
            "expected_evidence_id": est.primary_evidence_id,
        },
    )
    assert r1.status_code == 302
    est.refresh_from_db()
    assert est.editorial_status == Establishment.EditorialStatus.EN_REVISION_MANUAL
    assert est.is_publicly_visible is False

    # 2. Approve editorially -> APROBACION_LOTE (NEVER PUBLICADO)
    r2 = client.post(
        detail_url,
        {
            "decision": EditorialDecision.APROBAR_EDITORIAL.value,
            "rationale": "Verificado contra ficha RENIPRESS y padron institucional.",
            "supporting_source_url": "https://www.gob.pe/minsa",
            "expected_editorial_status": est.editorial_status,
            "expected_evidence_id": est.primary_evidence_id,
            "is_publicly_visible": "true",  # forged field must be ignored
        },
    )
    assert r2.status_code == 302
    est.refresh_from_db()
    assert est.editorial_status == Establishment.EditorialStatus.APROBACION_LOTE
    assert est.is_publicly_visible is False

    # History is append-only (2 Reviews + 2 AuditEvents)
    assert Review.objects.filter(entity_id=est.cod_ipress).count() == 2
    assert AuditEvent.objects.filter(entity_id=est.cod_ipress).count() == 2

    # Original Evidence completely untouched
    evidence.refresh_from_db()
    assert evidence.payload_sha256 == original_sha
    assert evidence.raw_payload_json == original_raw


@pytest.mark.django_db
@pytest.mark.audit
@pytest.mark.idempotency
def test_f7_atomic_rollback_on_audit_failure_and_concurrency_guard():
    est, _, _ = _seed_establishment("00070030")
    reviewer = _make_user("reviewer_atomic", is_staff=True, can_review=True)
    staff_no_perm = _make_user("staff_denied", is_staff=True, can_review=False)
    service = EstablishmentEditorialService()

    # Unauthorized direct service call fails closed
    with pytest.raises(EditorialAuthorizationError):
        service.record_editorial_decision(
            est,
            reviewer_user=staff_no_perm,
            decision=EditorialDecision.APROBAR_EDITORIAL,
            rationale="Intento directo sin permiso.",
        )

    # Simulated AuditEvent failure must roll back Review + Establishment atomically
    with patch.object(AuditEvent.objects, "create", side_effect=RuntimeError("Simulated audit failure")):
        with pytest.raises(RuntimeError, match="Simulated audit failure"):
            service.record_editorial_decision(
                est,
                reviewer_user=reviewer,
                decision=EditorialDecision.APROBAR_EDITORIAL,
                rationale="Aprobacion editorial que debe revertirse si falla auditoria.",
            )

    est.refresh_from_db()
    assert est.editorial_status == Establishment.EditorialStatus.VALIDADO_TECNICAMENTE
    assert Review.objects.filter(entity_id=est.cod_ipress).count() == 0
    assert AuditEvent.objects.filter(entity_id=est.cod_ipress).count() == 0

    # Valid approval succeeds
    outcome = service.record_editorial_decision(
        est,
        reviewer_user=reviewer,
        decision=EditorialDecision.APROBAR_EDITORIAL,
        rationale="Aprobacion editorial valida.",
        expected_editorial_status=Establishment.EditorialStatus.VALIDADO_TECNICAMENTE,
        expected_evidence_id=est.primary_evidence_id,
    )
    assert outcome.status == "APPLIED"

    # Duplicate / stale-tab approval rejected cleanly
    with pytest.raises(EditorialTransitionError, match="Conflicto de concurrencia|ya cuenta con aprobacion"):
        service.record_editorial_decision(
            est,
            reviewer_user=reviewer,
            decision=EditorialDecision.APROBAR_EDITORIAL,
            rationale="Intento duplicado desde pestana obsoleta.",
            expected_editorial_status=Establishment.EditorialStatus.VALIDADO_TECNICAMENTE,
        )
    assert Review.objects.filter(entity_id=est.cod_ipress).count() == 1
    assert AuditEvent.objects.filter(entity_id=est.cod_ipress).count() == 1

    # Hide pin decision creates non-destructive GeographicLocation with is_mappable=False
    hide_out = service.record_editorial_decision(
        est,
        reviewer_user=reviewer,
        decision=EditorialDecision.OCULTAR_PIN,
        rationale="Ocultar pin por reporte de ubicacion dudosa.",
    )
    assert hide_out.status == "APPLIED"
    assert est.locations.count() == 2
    assert est.locations.filter(is_current=True).first().is_mappable is False

    # State-machine guard: CAPTURADO_STAGING cannot bypass Capa 2 via REQUIERE_CORRECCION
    staging_est, _, _ = _seed_establishment(
        "00070031",
        editorial_status=Establishment.EditorialStatus.CAPTURADO_STAGING,
    )
    with pytest.raises(EditorialTransitionError, match="CAPTURADO_STAGING"):
        service.record_editorial_decision(
            staging_est,
            reviewer_user=reviewer,
            decision=EditorialDecision.REQUIERE_CORRECCION,
            rationale="Intento de bypass desde CAPTURADO_STAGING.",
        )

    # Non-integer object_id never triggers HTTP 500 (falls through to Admin redirect/404)
    c_rev = Client()
    c_rev.force_login(reviewer)
    non_int_resp = c_rev.get("/admin/establishments/establishment/not-an-int/editorial-review/")
    assert non_int_resp.status_code in {302, 404}
