"""Pruebas del servicio editorial Capa 2 -> Capa 3, restricciones DB y reversibilidad (F4-02)."""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from pathlib import Path

import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import override_settings
from django.utils import timezone

from apps.audit.models import AuditEvent
from apps.establishments.editorial import (
    EditorialAuthorizationError,
    EditorialTransitionError,
    EstablishmentEditorialService,
    PublicationDisabledError,
    describe_lifecycle_stage,
)
from apps.establishments.models import Establishment, GeographicLocation
from apps.ingestion.connectors.renipress import RenipressPndaConnector
from apps.ingestion.models import Evidence
from apps.ingestion.pipeline import StagingIngestionPipeline
from apps.ingestion.promotion import StagingPromotionService
from apps.sources.models import Source, SourceResource
from apps.validation.models import Review, ValidationIssue

FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"
RENIPRESS_V1 = FIXTURES_DIR / "renipress_synthetic_v1.csv"


def _make_reviewer(username: str = "editor_f4"):
    user_model = get_user_model()
    return user_model.objects.create_user(
        username=username,
        email=f"{username}@example.invalid",
        password="test-password-only",
        is_staff=True,
    )


def _stage_and_promote_one(cod_ipress: str = "00000101"):
    reviewer = _make_reviewer(f"rev_{cod_ipress}")
    source = Source.objects.create(
        code=f"SRC-ED-{cod_ipress}",
        name="RENIPRESS Test Editorial",
        institution="SUSALUD",
        license_type=Source.LicenseType.ODC_BY,
        redistribution_allowed=True,
    )
    resource = SourceResource.objects.create(
        source=source,
        resource_identifier=f"renipress-ed-{cod_ipress}",
        canonical_url="https://www.datosabiertos.gob.pe/sites/default/files/RENIPRESS_SYN.csv",
        format=SourceResource.Format.CSV,
    )
    connector = RenipressPndaConnector(
        offline_csv_path=RENIPRESS_V1,
        source_code=source.code,
        resource_identifier=resource.resource_identifier,
    )
    pipe_out = StagingIngestionPipeline().execute(resource, connector, actor_id="editorial-test")
    ev = Evidence.objects.get(ingestion_run=pipe_out.run, external_record_id=cod_ipress)
    promo_review = Review.objects.create(
        reviewer_user=reviewer,
        entity_type="Evidence",
        entity_id=str(ev.pk),
        action=Review.Action.APROBAR,
        rationale="Promocion controlada a Capa 2 para pruebas F4-02.",
    )
    StagingPromotionService().promote_evidences(
        evidence_ids=[ev.pk],
        review=promo_review,
        requested_by="editorial-test",
    )
    est = Establishment.objects.get(cod_ipress=cod_ipress)
    return est, reviewer, ev


@pytest.mark.idempotency
@pytest.mark.django_db
def test_editorial_geo_verification_separates_geo_from_publication_and_is_idempotent():
    est, reviewer, ev = _stage_and_promote_one("00000101")
    service = EstablishmentEditorialService()

    # Inicialmente en Capa 2: DECLARADA_EN_PERU, is_mappable=False, no publicado
    stage0 = describe_lifecycle_stage(est)
    assert stage0["editorial_stage"] == "REVISADO_CAPA2"
    assert stage0["is_publicly_visible"] is False
    assert stage0["is_mappable"] is False

    geo_review = Review.objects.create(
        reviewer_user=reviewer,
        entity_type="Establishment",
        entity_id=est.cod_ipress,
        action=Review.Action.CORREGIR_COORDENADA,
        rationale="Verificacion offline QGIS contra direccion oficial.",
        supporting_source_url="https://www.datosabiertos.gob.pe/dataset/renipress",
    )
    res1 = service.verify_location_manually(
        est,
        validated_lat=Decimal("-12.0465100"),
        validated_lon=Decimal("-77.0429100"),
        corroboration_source="QGIS_OFFLINE_VERIFICATION",
        review=geo_review,
        requested_by="curador-geo",
    )
    assert res1.status == "APPLIED"
    assert res1.audit_event_id is not None

    # No publica automaticamente el establecimiento
    est.refresh_from_db()
    assert est.is_publicly_visible is False
    assert est.editorial_status == Establishment.EditorialStatus.VALIDADO_TECNICAMENTE
    assert est.locations.count() == 2  # Historial conservado
    cur_loc = est.locations.get(is_current=True)
    assert cur_loc.confidence_state == GeographicLocation.ConfidenceState.VERIFICADA_MANUALMENTE
    assert cur_loc.is_mappable is True
    assert cur_loc.validated_lat == Decimal("-12.0465100")
    assert cur_loc.validated_lon == Decimal("-77.0429100")
    assert cur_loc.raw_norte_lat == Decimal("-12.0463740")  # Crudo preservado intacto
    assert cur_loc.evidence_id == ev.pk

    stage1 = describe_lifecycle_stage(est)
    assert stage1["editorial_stage"] == "REVISADO_CAPA2"
    assert stage1["geographic_stage"] == "VALIDADO_GEOGRAFICAMENTE"

    # Reintento identico es idempotente
    res2 = service.verify_location_manually(
        est,
        validated_lat=Decimal("-12.0465100"),
        validated_lon=Decimal("-77.0429100"),
        corroboration_source="QGIS_OFFLINE_VERIFICATION",
        review=geo_review,
        requested_by="curador-geo",
    )
    assert res2.status == "UNCHANGED"
    assert est.locations.count() == 2

    # Ocultar pin limpia is_mappable sin borrar historial
    hide_review = Review.objects.create(
        reviewer_user=reviewer,
        entity_type="Establishment",
        entity_id=est.cod_ipress,
        action=Review.Action.OCULTAR_PIN,
        rationale="Reporte ciudadano de cambio de local pendiente de re-verificacion.",
    )
    hide_res = service.hide_location_pin(est, review=hide_review, requested_by="curador-geo")
    assert hide_res.status == "APPLIED"
    assert est.locations.count() == 3
    hidden_loc = est.locations.get(is_current=True)
    assert hidden_loc.is_mappable is False
    assert hidden_loc.raw_norte_lat == Decimal("-12.0463740")


@pytest.mark.idempotency
@pytest.mark.django_db
def test_editorial_authorization_publication_gate_and_reversion():
    est, reviewer, ev = _stage_and_promote_one("00000101")
    service = EstablishmentEditorialService()

    auth_review = Review.objects.create(
        reviewer_user=reviewer,
        entity_type="Establishment",
        entity_id=est.cod_ipress,
        action=Review.Action.APROBAR,
        rationale="Autorizado para lote editorial tras revision documental.",
    )
    auth_res = service.authorize_for_publication(
        est,
        review=auth_review,
        requested_by="editor-jefe",
        expected_evidence_id=ev.pk,
    )
    assert auth_res.status == "APPLIED"
    est.refresh_from_db()
    assert est.editorial_status == Establishment.EditorialStatus.APROBACION_LOTE
    assert est.is_publicly_visible is False  # Nunca autopublica
    assert describe_lifecycle_stage(est)["editorial_stage"] == "AUTORIZADO_PUBLICACION"

    # Idempotencia de autorizacion
    auth_res_2 = service.authorize_for_publication(
        est, review=auth_review, requested_by="editor-jefe"
    )
    assert auth_res_2.status == "UNCHANGED"

    # Publicacion estrictamente bloqueada mientras SANVIA_PUBLIC_CATALOG_ENABLED=False
    with pytest.raises(PublicationDisabledError):
        service.publish_establishment(est, review=auth_review, requested_by="editor-jefe")

    # Simular habilitacion futura aislada para verificar el flujo completo Capa 2 -> Capa 3 y reversion
    with override_settings(SANVIA_PUBLIC_CATALOG_ENABLED=True):
        pub_review = Review.objects.create(
            reviewer_user=reviewer,
            entity_type="Establishment",
            entity_id=est.cod_ipress,
            action=Review.Action.APROBAR,
            rationale="Publicacion de prueba controlada en entorno aislado.",
        )
        pub_res = service.publish_establishment(est, review=pub_review, requested_by="editor-jefe")
        assert pub_res.status == "APPLIED"
        est.refresh_from_db()
        assert est.editorial_status == Establishment.EditorialStatus.PUBLICADO
        assert est.is_publicly_visible is True
        assert describe_lifecycle_stage(est)["editorial_stage"] == "PUBLICADO"

        # Reversion no destructiva
        rev_review = Review.objects.create(
            reviewer_user=reviewer,
            entity_type="Establishment",
            entity_id=est.cod_ipress,
            action=Review.Action.RETIRAR,
            rationale="Reversion de publicacion por verificacion adicional.",
        )
        rev_res = service.revert_editorial_action(est, review=rev_review, requested_by="editor-jefe")
        assert rev_res.status == "REVERTED"
        est.refresh_from_db()
        assert est.is_publicly_visible is False
        assert est.editorial_status == Establishment.EditorialStatus.APROBACION_LOTE
        assert AuditEvent.objects.filter(
            entity_id=est.cod_ipress, event_type="EDITORIAL_ACTION_REVERTED"
        ).exists()


@pytest.mark.idempotency
@pytest.mark.django_db
def test_editorial_service_rejects_invalid_stale_superseded_inactive_and_rolls_back_atomically():
    est, reviewer, ev = _stage_and_promote_one("00000101")
    service = EstablishmentEditorialService()

    # 1. Sin responsable humano
    no_user_review = Review.objects.create(
        reviewer_user=None,
        entity_type="Establishment",
        entity_id=est.cod_ipress,
        action=Review.Action.APROBAR,
        rationale="Intento sin usuario responsable.",
    )
    with pytest.raises(EditorialAuthorizationError):
        service.authorize_for_publication(est, review=no_user_review, requested_by="editor")

    # 2. Accion incompatible
    wrong_action = Review.objects.create(
        reviewer_user=reviewer,
        entity_type="Establishment",
        entity_id=est.cod_ipress,
        action=Review.Action.CORREGIR_COORDENADA,
        rationale="Accion equivocada para autorizacion editorial.",
    )
    with pytest.raises(EditorialAuthorizationError):
        service.authorize_for_publication(est, review=wrong_action, requested_by="editor")

    # 3. Revision obsoleta (anterior a la evidencia vigente)
    stale_review = Review.objects.create(
        reviewer_user=reviewer,
        entity_type="Establishment",
        entity_id=est.cod_ipress,
        action=Review.Action.APROBAR,
        rationale="Revision anterior a la captura de evidencia.",
        reviewed_at=ev.captured_at - timedelta(days=5),
    )
    with pytest.raises(EditorialAuthorizationError):
        service.authorize_for_publication(est, review=stale_review, requested_by="editor")

    # 4. Version de evidencia no coincide
    good_review = Review.objects.create(
        reviewer_user=reviewer,
        entity_type="Establishment",
        entity_id=est.cod_ipress,
        action=Review.Action.APROBAR,
        rationale="Revision vigente.",
    )
    with pytest.raises(EditorialAuthorizationError):
        service.authorize_for_publication(
            est, review=good_review, requested_by="editor", expected_evidence_id=ev.pk + 999
        )

    # 5. Atomicidad ante fallo durante la transaccion
    before_audit_count = AuditEvent.objects.count()
    with pytest.raises(RuntimeError, match="Fallo inyectado"):
        service.authorize_for_publication(
            est,
            review=good_review,
            requested_by="editor",
            before_commit_hook=lambda: (_ for _ in ()).throw(RuntimeError("Fallo inyectado")),
        )
    est.refresh_from_db()
    assert est.editorial_status == Establishment.EditorialStatus.VALIDADO_TECNICAMENTE
    assert AuditEvent.objects.count() == before_audit_count

    # 6. Rechazo posterior invalida la aprobacion previa
    Review.objects.create(
        reviewer_user=reviewer,
        entity_type="Establishment",
        entity_id=est.cod_ipress,
        action=Review.Action.RECHAZAR,
        rationale="Rechazo posterior detectado.",
        reviewed_at=good_review.reviewed_at + timedelta(seconds=10),
    )
    with pytest.raises(EditorialAuthorizationError):
        service.authorize_for_publication(est, review=good_review, requested_by="editor")

    # 7. Establecimiento inactivo (00000103 = CIERRE_TEMPORAL en fixture) rechazado
    est_inactive, rev_inactive, _ = _stage_and_promote_one("00000103")
    assert est_inactive.operational_status == Establishment.OperationalStatus.CIERRE_TEMPORAL
    rev_inact_approve = Review.objects.create(
        reviewer_user=rev_inactive,
        entity_type="Establishment",
        entity_id=est_inactive.cod_ipress,
        action=Review.Action.APROBAR,
        rationale="Intento de autorizar inactivo.",
    )
    with pytest.raises(EditorialTransitionError):
        service.authorize_for_publication(est_inactive, review=rev_inact_approve, requested_by="editor")


@pytest.mark.models
@pytest.mark.django_db
def test_database_check_constraints_block_queryset_update_bypass():
    """Incluso QuerySet.update() directo (que salta clean()) queda bloqueado por CheckConstraint DB."""
    est, _, _ = _stage_and_promote_one("00000101")
    loc = est.locations.get(is_current=True)

    # No se puede marcar is_publicly_visible=True si editorial_status != PUBLICADO
    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Establishment.objects.filter(pk=est.pk).update(is_publicly_visible=True)

    # No se puede marcar is_mappable=True en DECLARADA_EN_PERU
    with pytest.raises(IntegrityError):
        with transaction.atomic():
            GeographicLocation.objects.filter(pk=loc.pk).update(is_mappable=True)

    # No se puede guardar coordenada validada fuera del bbox de Peru
    with pytest.raises(IntegrityError):
        with transaction.atomic():
            GeographicLocation.objects.filter(pk=loc.pk).update(
                validated_lat=Decimal("40.4168000"),
                validated_lon=Decimal("-3.7038000"),
            )
