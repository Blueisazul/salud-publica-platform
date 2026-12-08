"""Pruebas de promocion controlada staging -> Capa 2, proteccion de curados y reversibilidad."""

from __future__ import annotations

import json
from decimal import Decimal
from io import StringIO
from pathlib import Path

import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.utils import timezone

from apps.audit.models import AuditEvent
from apps.documents.models import Document, DocumentSource, DocumentVersion
from apps.establishments.models import (
    Address,
    Establishment,
    EstablishmentType,
    GeographicLocation,
    Organization,
)
from apps.ingestion.connectors import GobPeMinsaConnector, RenipressPndaConnector
from apps.ingestion.models import Evidence, IngestionRun
from apps.ingestion.pipeline import StagingIngestionPipeline
from apps.ingestion.promotion import (
    PromotionAuthorizationError,
    PromotionEligibilityError,
    StagingPromotionService,
)
from apps.sources.models import Source, SourceResource
from apps.validation.models import Review, ValidationIssue

FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"
RENIPRESS_V1 = FIXTURES_DIR / "renipress_synthetic_v1.csv"
RENIPRESS_V2 = FIXTURES_DIR / "renipress_synthetic_v2_changed.csv"
GOBPE_V1 = FIXTURES_DIR / "gobpe_minsa_normas_v1.html"


def _make_reviewer(username: str = "validador_sanvia"):
    user_model = get_user_model()
    return user_model.objects.create_user(
        username=username,
        email=f"{username}@example.invalid",
        password="test-password-only",
        is_staff=True,
    )


def _create_renipress_resource(code: str = "SRC-01") -> SourceResource:
    source = Source.objects.create(
        code=code,
        name="RENIPRESS PNDA",
        institution="SUSALUD",
        license_type=Source.LicenseType.ODC_BY,
        redistribution_allowed=True,
        active=True,
    )
    return SourceResource.objects.create(
        source=source,
        resource_identifier="renipress-pnda-csv",
        canonical_url="https://www.datosabiertos.gob.pe/sites/default/files/RENIPRESS_TEST.csv",
        format=SourceResource.Format.CSV,
        expected_frequency="Monthly",
    )


def _ingest_renipress(resource: SourceResource, csv_path: Path):
    pipeline = StagingIngestionPipeline()
    connector = RenipressPndaConnector(offline_csv_path=csv_path, verify_license_page=False)
    return pipeline.execute(resource, connector, actor_id="test-renipress-ingest")


@pytest.mark.idempotency
@pytest.mark.django_db
def test_valid_promotion_requires_human_review_is_idempotent_and_never_auto_publishes():
    reviewer = _make_reviewer()
    resource = _create_renipress_resource()
    outcome = _ingest_renipress(resource, RENIPRESS_V1)
    ev_101 = Evidence.objects.get(ingestion_run=outcome.run, external_record_id="00000101")
    ev_102 = Evidence.objects.get(ingestion_run=outcome.run, external_record_id="00000102")

    service = StagingPromotionService()

    # 1. Sin Review humana -> bloqueado
    with pytest.raises(PromotionAuthorizationError):
        service.promote_evidences(
            evidence_ids=[ev_101.pk],
            review=None,
            requested_by="cli-test",
        )
    assert Establishment.objects.count() == 0

    # 2. Review sin reviewer_user -> bloqueado (el sistema no puede autoaprobar)
    system_review = Review.objects.create(
        reviewer_user=None,
        entity_type="IngestionRun",
        entity_id=str(outcome.run.pk),
        action=Review.Action.APROBAR,
        rationale="Intento sin usuario humano",
    )
    with pytest.raises(PromotionAuthorizationError):
        service.promote_evidences(
            evidence_ids=[ev_101.pk],
            review=system_review,
            requested_by="cli-test",
        )
    assert Establishment.objects.count() == 0

    # 3. Review humana valida (APROBAR) -> promueve en Capa 2 sin publicar
    human_review = Review.objects.create(
        reviewer_user=reviewer,
        entity_type="IngestionRun",
        entity_id=str(outcome.run.pk),
        action=Review.Action.APROBAR,
        rationale="Validacion tecnica revisada para promocion controlada a Capa 2.",
    )
    batch = service.promote_evidences(
        evidence_ids=[ev_101.pk, ev_102.pk],
        review=human_review,
        requested_by="cli-promo-test",
    )
    assert batch.promoted_count == 2
    assert batch.rejected_count == 0
    assert Establishment.objects.count() == 2

    est_101 = Establishment.objects.get(cod_ipress="00000101")
    est_102 = Establishment.objects.get(cod_ipress="00000102")

    # Limites de publicacion y aislamiento frente al catalogo publico
    assert est_101.is_publicly_visible is False
    assert est_101.editorial_status == Establishment.EditorialStatus.VALIDADO_TECNICAMENTE
    assert est_101.primary_evidence_id == ev_101.pk
    assert est_101.source == resource.source
    assert est_101.locations.first().is_mappable is False
    assert est_101.addresses.filter(is_current=True).count() == 1
    assert est_101.addresses.filter(is_current=True).first().administrative_area.ubigeo_code == "150101"

    # Registro sin coordenadas pasa a EN_REVISION_MANUAL y nunca a PUBLICADO/mapeable
    assert est_102.is_publicly_visible is False
    assert est_102.editorial_status == Establishment.EditorialStatus.EN_REVISION_MANUAL
    assert est_102.locations.first().is_mappable is False

    # Consulta estricta de catalogo publico ciudadano devuelve 0 registros
    public_catalog_qs = Establishment.objects.filter(
        is_publicly_visible=True,
        editorial_status=Establishment.EditorialStatus.PUBLICADO,
        operational_status=Establishment.OperationalStatus.ACTIVO,
    )
    assert public_catalog_qs.count() == 0

    # Auditoria registra actor solicitante, usuario autorizador, Review e IngestionRun
    promo_audit = AuditEvent.objects.get(
        entity_type="Establishment",
        entity_id="00000101",
        event_type="STAGING_PROMOTED",
    )
    assert promo_audit.ingestion_run_id == outcome.run.pk
    assert promo_audit.review_id == human_review.pk
    assert promo_audit.diff_after_json["provenance"]["requested_by"] == "cli-promo-test"
    assert promo_audit.diff_after_json["provenance"]["authorized_by_user_id"] == reviewer.pk

    # Distinguir datos importados vs curados
    prov = service.describe_data_provenance(est_101)
    assert prov["has_manual_curation"] is False
    assert prov["primary_evidence_id"] == ev_101.pk
    assert human_review.pk in prov["review_ids"]

    # 4. Idempotencia ante reejecucion repetida -> UNCHANGED sin duplicados
    batch_repeat = service.promote_evidences(
        evidence_ids=[ev_101.pk, ev_102.pk],
        review=human_review,
        requested_by="cli-promo-test",
    )
    assert batch_repeat.unchanged_count == 2
    assert Establishment.objects.count() == 2
    assert Address.objects.count() == 2
    assert GeographicLocation.objects.count() == 2


@pytest.mark.idempotency
@pytest.mark.django_db
def test_promotion_rejects_invalid_records_rejected_review_and_rolls_back_on_error():
    reviewer = _make_reviewer("validador_reject")
    resource = _create_renipress_resource("SRC-01-REJ")
    outcome = _ingest_renipress(resource, RENIPRESS_V1)
    ev_101 = Evidence.objects.get(ingestion_run=outcome.run, external_record_id="00000101")

    service = StagingPromotionService()

    # 1. Rollback atomico ante error transaccional (no deja entidades ni AuditEvent parciales)
    review_ok = Review.objects.create(
        reviewer_user=reviewer,
        entity_type="Evidence",
        entity_id=str(ev_101.pk),
        action=Review.Action.APROBAR,
        rationale="Aprobacion para prueba de rollback.",
    )

    def _boom():
        raise RuntimeError("Fallo simulado antes de confirmar transaccion")

    with pytest.raises(RuntimeError, match="Fallo simulado"):
        service.promote_evidences(
            evidence_ids=[ev_101.pk],
            review=review_ok,
            requested_by="rollback-test",
            before_commit_hook=_boom,
        )
    assert Establishment.objects.count() == 0
    assert Address.objects.count() == 0
    assert GeographicLocation.objects.count() == 0
    assert AuditEvent.objects.filter(event_type="STAGING_PROMOTED").count() == 0

    # 2. Incidencia bloqueante abierta rechaza promocion del registro afectado
    ValidationIssue.objects.create(
        ingestion_run=outcome.run,
        entity_type="Establishment",
        entity_id=ev_101.external_record_id,
        issue_code="SCHEMA_VALIDATION_ERROR",
        severity=ValidationIssue.Severity.ALTA,
        description="Error bloqueante simulado.",
        status=ValidationIssue.Status.ABIERTA,
    )
    batch_blocked = service.promote_evidences(
        evidence_ids=[ev_101.pk],
        review=review_ok,
        requested_by="blocked-test",
    )
    assert batch_blocked.rejected_count == 1
    assert Establishment.objects.count() == 0
    assert AuditEvent.objects.filter(event_type="PROMOTION_REJECTED").exists()

    # 3. Review posterior de RECHAZAR impide usar una aprobacion previa
    Review.objects.create(
        reviewer_user=reviewer,
        entity_type="Evidence",
        entity_id=str(ev_101.pk),
        action=Review.Action.RECHAZAR,
        rationale="Revocacion humana de autorizacion.",
    )
    with pytest.raises(PromotionAuthorizationError):
        service.promote_evidences(
            evidence_ids=[ev_101.pk],
            review=review_ok,
            requested_by="revoked-test",
        )

    # 4. Lista vacia de IDs -> error explicito
    with pytest.raises(PromotionEligibilityError):
        service.promote_evidences(
            evidence_ids=[],
            review=review_ok,
            requested_by="empty-test",
        )


@pytest.mark.idempotency
@pytest.mark.django_db
def test_promotion_protects_curated_fields_records_conflicts_and_preserves_history(tmp_path):
    reviewer = _make_reviewer("curador_geo")
    resource = _create_renipress_resource("SRC-01-CUR")
    out_v1 = _ingest_renipress(resource, RENIPRESS_V1)
    ev1 = Evidence.objects.get(ingestion_run=out_v1.run, external_record_id="00000101")

    review_v1 = Review.objects.create(
        reviewer_user=reviewer,
        entity_type="Evidence",
        entity_id=str(ev1.pk),
        action=Review.Action.APROBAR,
        rationale="Promocion inicial v1.",
    )
    service = StagingPromotionService()
    batch_v1 = service.promote_evidences(
        evidence_ids=[ev1.pk],
        review=review_v1,
        requested_by="curacion-test",
    )
    assert batch_v1.promoted_count == 1

    # Curacion humana manual de coordenadas y verificacion del establecimiento
    est = Establishment.objects.get(cod_ipress="00000101")
    est.last_verified_at = timezone.now()
    est.save()
    geo = est.locations.first()
    geo.validated_lat = Decimal("-12.0465000")
    geo.validated_lon = Decimal("-77.0429000")
    geo.confidence_state = GeographicLocation.ConfidenceState.VERIFICADA_MANUALMENTE
    geo.precision_level = GeographicLocation.PrecisionLevel.EXACTA
    geo.is_mappable = True
    geo.last_verified_at = timezone.now()
    geo.save()

    # Nuevo corte v2 cambia NOMBRE y coordenadas crudas
    v2_changed_coords = tmp_path / "renipress_v2_coords.csv"
    v2_text = RENIPRESS_V2.read_text(encoding="utf-8").replace(
        "-12.0463740;-77.0427930", "-12.0500000;-77.0500000"
    )
    v2_changed_coords.write_text(v2_text, encoding="utf-8")

    out_v2 = _ingest_renipress(resource, v2_changed_coords)
    ev2 = Evidence.objects.get(ingestion_run=out_v2.run, external_record_id="00000101")
    review_v2 = Review.objects.create(
        reviewer_user=reviewer,
        entity_type="Evidence",
        entity_id=str(ev2.pk),
        action=Review.Action.APROBAR,
        rationale="Promocion v2 con verificacion de conflictos.",
    )
    batch_v2 = service.promote_evidences(
        evidence_ids=[ev2.pk],
        review=review_v2,
        requested_by="curacion-test",
    )
    assert batch_v2.conflict_preserved_count == 1
    rec_res = batch_v2.results[0]
    assert "Establishment.name" in rec_res.preserved_curated_fields
    assert "GeographicLocation.validated_lat" in rec_res.preserved_curated_fields
    assert "GeographicLocation.validated_lon" in rec_res.preserved_curated_fields

    # Verificar que los valores curados NO fueron sobrescritos
    est.refresh_from_db()
    assert est.name == "CENTRO DE SALUD SINTETICO LIMA CENTRO"
    assert est.locations.count() == 2  # Historial previo conservado
    latest_geo = est.locations.first()
    assert latest_geo.raw_norte_lat == Decimal("-12.0500000")
    assert latest_geo.validated_lat == Decimal("-12.0465000")
    assert latest_geo.validated_lon == Decimal("-77.0429000")
    assert latest_geo.confidence_state == GeographicLocation.ConfidenceState.VERIFICADA_MANUALMENTE
    assert latest_geo.is_mappable is True

    # Conflicto registrado en ValidationIssue y AuditEvent
    assert ValidationIssue.objects.filter(
        ingestion_run=out_v2.run,
        entity_id="00000101",
        issue_code="CURATED_FIELD_CONFLICT",
    ).exists()
    assert AuditEvent.objects.filter(
        entity_type="Establishment",
        entity_id="00000101",
        event_type="PROMOTION_CONFLICT_RECORDED",
    ).exists()

    # Distinguir claramente importado vs curado
    prov = service.describe_data_provenance(est)
    assert prov["has_manual_curation"] is True
    assert "GeographicLocation.validated_lat" in prov["curated_fields"]


@pytest.mark.idempotency
@pytest.mark.django_db
def test_promotion_handles_257_char_classification_updates_history_and_reverts_auditably(tmp_path):
    reviewer = _make_reviewer("validador_257")
    resource = _create_renipress_resource("SRC-01-257")

    long_classification = "ESTABLECIMIENTO DE SALUD DE ATENCION ESPECIALIZADA " * 5 + "X" * 2
    assert len(long_classification) == 257

    csv_257 = tmp_path / "renipress_257.csv"
    lines = RENIPRESS_V1.read_text(encoding="utf-8").splitlines()
    lines[1] = lines[1].replace("CENTROS DE SALUD O CENTROS MEDICOS", long_classification)
    csv_257.write_text("\n".join(lines) + "\n", encoding="utf-8")

    out_v1 = _ingest_renipress(resource, csv_257)
    ev1 = Evidence.objects.get(ingestion_run=out_v1.run, external_record_id="00000101")
    rev1 = Review.objects.create(
        reviewer_user=reviewer,
        entity_type="Evidence",
        entity_id=str(ev1.pk),
        action=Review.Action.APROBAR,
        rationale="Promocion con clasificacion RENIPRESS de 257 caracteres.",
    )
    service = StagingPromotionService()
    batch1 = service.promote_evidences(
        evidence_ids=[ev1.pk],
        review=rev1,
        requested_by="test-257",
    )
    assert batch1.promoted_count == 1
    est = Establishment.objects.get(cod_ipress="00000101")
    # Sin truncamiento silencioso
    assert est.establishment_type.classification == long_classification
    assert len(est.establishment_type.classification) == 257

    # Actualizacion no curada (v2 cambia nombre y direccion) -> historial preservado
    csv_v2 = tmp_path / "renipress_v2_addr.csv"
    lines_v2 = RENIPRESS_V2.read_text(encoding="utf-8").splitlines()
    lines_v2[1] = lines_v2[1].replace("AV. SINTETICA 100", "AV. NUEVA SINTETICA 999")
    csv_v2.write_text("\n".join(lines_v2) + "\n", encoding="utf-8")

    out_v2 = _ingest_renipress(resource, csv_v2)
    ev2 = Evidence.objects.get(ingestion_run=out_v2.run, external_record_id="00000101")
    rev2 = Review.objects.create(
        reviewer_user=reviewer,
        entity_type="Evidence",
        entity_id=str(ev2.pk),
        action=Review.Action.APROBAR,
        rationale="Actualizacion no curada v2.",
    )
    batch2 = service.promote_evidences(
        evidence_ids=[ev2.pk],
        review=rev2,
        requested_by="test-257",
    )
    assert batch2.updated_count == 1
    est.refresh_from_db()
    assert est.name == "CENTRO DE SALUD SINTETICO LIMA CENTRO ACTUALIZADO"
    assert est.addresses.count() == 2
    assert est.addresses.filter(is_current=True).first().address_normalized == "AV. NUEVA SINTETICA 999"

    # Reversion auditable del update -> restaura estado anterior sin borrar Evidence ni direcciones
    rev_revert = Review.objects.create(
        reviewer_user=reviewer,
        entity_type="Establishment",
        entity_id="00000101",
        action=Review.Action.RETIRAR,
        rationale="Revertir actualizacion v2 por correccion detectada.",
    )
    ev_count_before = Evidence.objects.count()
    reversal = service.revert_promotion(
        entity_type="Establishment",
        entity_id="00000101",
        review=rev_revert,
        requested_by="test-revert",
    )
    assert reversal.reversal_mode == "RESTORED_PREVIOUS_STATE"
    est.refresh_from_db()
    assert est.name == "CENTRO DE SALUD SINTETICO LIMA CENTRO"
    assert est.addresses.filter(is_current=True).first().address_normalized == "AV. SINTETICA 100"
    assert est.addresses.count() == 2  # Ninguna direccion eliminada
    assert Evidence.objects.count() == ev_count_before  # Ninguna evidencia eliminada
    assert AuditEvent.objects.filter(
        entity_type="Establishment",
        entity_id="00000101",
        event_type="PROMOTION_REVERTED",
    ).exists()


@pytest.mark.idempotency
@pytest.mark.django_db
def test_promotion_halts_on_unresolvable_source_conflict_and_cli_command_works():
    reviewer = _make_reviewer("validador_cli")
    res_a = _create_renipress_resource("SRC-01-A")
    res_b = _create_renipress_resource("SRC-01-B")

    out_a = _ingest_renipress(res_a, RENIPRESS_V1)
    ev_a = Evidence.objects.get(ingestion_run=out_a.run, external_record_id="00000101")
    rev_a = Review.objects.create(
        reviewer_user=reviewer,
        entity_type="Evidence",
        entity_id=str(ev_a.pk),
        action=Review.Action.APROBAR,
        rationale="Promocion CLI fuente A.",
    )

    # Ejecutar mediante comando de gestion controlado
    stdout = StringIO()
    call_command(
        "promote_staging_records",
        evidence_ids=str(ev_a.pk),
        review_id=rev_a.pk,
        actor_id="cli-command-test",
        stdout=stdout,
    )
    cli_out = json.loads(stdout.getvalue())
    assert cli_out["counts"]["promoted"] == 1
    assert Establishment.objects.get(cod_ipress="00000101").is_publicly_visible is False

    # Conflicto no resoluble: otra fuente intenta promover el mismo cod_ipress
    out_b = _ingest_renipress(res_b, RENIPRESS_V1)
    ev_b = Evidence.objects.get(ingestion_run=out_b.run, external_record_id="00000101")
    rev_b = Review.objects.create(
        reviewer_user=reviewer,
        entity_type="Evidence",
        entity_id=str(ev_b.pk),
        action=Review.Action.APROBAR,
        rationale="Intento de fuente B.",
    )
    service = StagingPromotionService()
    batch_b = service.promote_evidences(
        evidence_ids=[ev_b.pk],
        review=rev_b,
        requested_by="conflict-source-test",
    )
    assert batch_b.halted_conflict_count == 1
    assert Establishment.objects.get(cod_ipress="00000101").source == res_a.source
    assert Evidence.objects.filter(pk=ev_b.pk).exists()  # Evidencia preservada
    assert ValidationIssue.objects.filter(
        ingestion_run=out_b.run, issue_code="PROMOTION_CONFLICT_UNRESOLVABLE"
    ).exists()
    assert AuditEvent.objects.filter(event_type="PROMOTION_HALTED_CONFLICT").exists()


@pytest.mark.idempotency
@pytest.mark.django_db
def test_document_promotion_protects_curated_validity_and_never_auto_publishes():
    reviewer = _make_reviewer("validador_doc")
    source = Source.objects.create(
        code="SRC-04",
        name="Gob.pe MINSA",
        institution="Ministerio de Salud (MINSA)",
        license_type=Source.LicenseType.ART_9B_DL822,
        redistribution_allowed=False,
        active=True,
    )
    resource = SourceResource.objects.create(
        source=source,
        resource_identifier="gobpe-minsa-normas-legales",
        canonical_url="https://www.gob.pe/institucion/minsa/normas-legales",
        format=SourceResource.Format.HTML,
    )
    pipeline = StagingIngestionPipeline()
    conn = GobPeMinsaConnector(offline_html_path=GOBPE_V1)
    out = pipeline.execute(resource, conn, actor_id="test-doc-promo")

    ev_rm = Evidence.objects.get(ingestion_run=out.run, external_record_id="gobpe-minsa-9001001")
    ev_otro = Evidence.objects.get(ingestion_run=out.run, external_record_id="gobpe-minsa-9001003")

    review = Review.objects.create(
        reviewer_user=reviewer,
        entity_type="IngestionRun",
        entity_id=str(out.run.pk),
        action=Review.Action.APROBAR,
        rationale="Promocion controlada de metadatos factuales SRC-04.",
    )
    service = StagingPromotionService()
    batch = service.promote_evidences(
        evidence_ids=[ev_rm.pk, ev_otro.pk],
        review=review,
        requested_by="doc-promo-test",
    )
    # RM valida se promueve; RS ('OTRO') ambigua se rechaza sin crear documento ficticio
    assert batch.promoted_count == 1
    assert batch.rejected_count == 1
    assert Document.objects.count() == 1
    assert DocumentVersion.objects.count() == 1
    assert DocumentSource.objects.count() == 1

    doc = Document.objects.first()
    assert doc.processing_status == Document.ProcessingStatus.PROCESADO
    assert doc.review_status == Document.ReviewStatus.PENDIENTE_REVISION
    assert doc.validity_status == Document.ValidityStatus.NO_VERIFICADA
    assert doc.publication_status == Document.PublicationStatus.NO_PUBLICADO
    assert doc.is_visible_in_default_catalog is False
    doc_ver = doc.versions.first()
    assert doc_ver.file_sha256 == ""  # Sin descarga de PDF
    assert doc_ver.evidence_id == ev_rm.pk
    assert doc_ver.sources.first().redistribution_policy == DocumentSource.RedistributionPolicy.METADATA_AND_LINK

    # Reversion auditable de promocion inicial -> RETIRADO sin borrar Evidence ni DocumentVersion
    rev_retire = Review.objects.create(
        reviewer_user=reviewer,
        entity_type="Document",
        entity_id=str(doc.pk),
        action=Review.Action.RETIRAR,
        rationale="Retiro auditable de prueba.",
    )
    rev_out = service.revert_promotion(
        entity_type="Document",
        entity_id=str(doc.pk),
        review=rev_retire,
        requested_by="doc-revert-test",
    )
    assert rev_out.reversal_mode == "RETIRED_INITIAL_PROMOTION"
    doc.refresh_from_db()
    assert doc.publication_status == Document.PublicationStatus.RETIRADO
    assert doc.is_visible_in_default_catalog is False
    assert DocumentVersion.objects.count() == 1
    assert Evidence.objects.filter(pk=ev_rm.pk).exists()

    # Verificar proteccion de documento curado (vigencia/revision verificada) ante nueva evidencia
    doc.processing_status = Document.ProcessingStatus.CLASIFICADO
    doc.review_status = Document.ReviewStatus.APROBADO_PUBLICACION
    doc.validity_status = Document.ValidityStatus.VIGENTE
    doc.publication_status = Document.PublicationStatus.PUBLICADO
    doc.last_reviewed_at = timezone.now()
    doc.save()

    # Simular nueva corrida con cambio de titulo en la misma URL oficial
    run2 = IngestionRun.objects.create(
        source_resource=resource,
        extraction_method="GOB_PE_MINSA_OFFLINE_HTML",
        resource_hash_sha256="f" * 64,
        run_status=IngestionRun.RunStatus.COMPLETED,
        validation_status=IngestionRun.ValidationStatus.PASSED,
    )
    ev_rm_v2 = Evidence.objects.create(
        ingestion_run=run2,
        external_record_id="gobpe-minsa-9001001",
        source_url="https://www.gob.pe/institucion/minsa/normas-legales/9001001-901-2026-minsa",
        payload_sha256="e" * 64,
        raw_payload_json=None,
        factual_metadata_json={
            "schema_version": "src04-factual-v1",
            "entity_type": "Document",
            "source_code": "SRC-04",
            "gobpe_numeric_id": "9001001",
            "external_record_id": "gobpe-minsa-9001001",
            "title": "Resolución Ministerial N.° 901-2026-MINSA (Modificacion de titulo)",
            "norm_number": "Resolución Ministerial N.° 901-2026-MINSA",
            "document_type": "RM",
            "institution": "Ministerio de Salud (MINSA)",
            "official_url": "https://www.gob.pe/institucion/minsa/normas-legales/9001001-901-2026-minsa",
            "pdf_url": "https://cdn.www.gob.pe/uploads/document/file/990001/9001001-rm-901-2026-minsa.pdf",
            "published_at": "2026-12-02",
            "published_at_raw": "2026-12-02 00:00:00 -0500",
            "captured_from_url": resource.canonical_url,
            "redistribution_policy": "METADATA_AND_LINK",
            "legal_basis": "ART_9B_DL822",
            "pdf_downloaded": False,
            "processing_status": "ENCONTRADO",
            "review_status": "PENDIENTE_REVISION",
            "validity_status": "NO_VERIFICADA",
            "publication_status": "NO_PUBLICADO",
            "validation_status": "VALID",
            "validation_warnings": [],
        },
        license_note="Art. 9.b D.L. N.° 822",
    )
    review2 = Review.objects.create(
        reviewer_user=reviewer,
        entity_type="Evidence",
        entity_id=str(ev_rm_v2.pk),
        action=Review.Action.APROBAR,
        rationale="Evaluar promocion v2 sobre norma curada.",
    )
    batch2 = service.promote_evidences(
        evidence_ids=[ev_rm_v2.pk],
        review=review2,
        requested_by="doc-curated-test",
    )
    assert batch2.conflict_preserved_count == 1
    doc.refresh_from_db()
    assert doc.validity_status == Document.ValidityStatus.VIGENTE
    assert doc.review_status == Document.ReviewStatus.APROBADO_PUBLICACION
    assert doc.publication_status == Document.PublicationStatus.PUBLICADO
    assert doc.title == "Resolución Ministerial N.° 901-2026-MINSA"
    assert ValidationIssue.objects.filter(
        ingestion_run=run2, issue_code="CURATED_FIELD_CONFLICT"
    ).exists()
