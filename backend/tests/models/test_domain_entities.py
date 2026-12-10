"""Pruebas de modelos y persistencia no espacial (17 entidades aprobadas — SQLite)."""

from __future__ import annotations

from decimal import Decimal

import pytest
from django.apps import apps
from django.core.exceptions import ValidationError

from apps.audit.models import AuditEvent
from apps.documents.models import (
    Document,
    DocumentSource,
    DocumentVersion,
    NormativeRelationship,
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
from apps.validation.models import Review, ValidationIssue

EXPECTED_17_ENTITIES = {
    "Source",
    "SourceResource",
    "IngestionRun",
    "Evidence",
    "Organization",
    "EstablishmentType",
    "AdministrativeArea",
    "Establishment",
    "Address",
    "GeographicLocation",
    "Document",
    "DocumentVersion",
    "DocumentSource",
    "NormativeRelationship",
    "ValidationIssue",
    "Review",
    "AuditEvent",
}


@pytest.mark.models
def test_exact_17_approved_domain_entities_registered():
    domain_apps = {"sources", "ingestion", "establishments", "documents", "validation", "audit"}
    registered = {
        model.__name__
        for model in apps.get_models()
        if model._meta.app_label in domain_apps
    }
    assert registered == EXPECTED_17_ENTITIES
    assert len(registered) == 17


@pytest.mark.models
@pytest.mark.django_db
def test_all_17_entities_relational_lineage_and_constraints():
    source = Source.objects.create(
        code="SYN-SRC-01",
        name="Fuente Sintetica Abierta",
        institution="ENTIDAD TEST",
        license_type=Source.LicenseType.ODC_BY,
        redistribution_allowed=True,
    )
    resource = SourceResource.objects.create(
        source=source,
        resource_identifier="synthetic-csv",
        canonical_url="https://example.invalid/synthetic.csv",
        format=SourceResource.Format.CSV,
    )
    run = IngestionRun.objects.create(
        source_resource=resource,
        extraction_method="OFFLINE_FIXTURE_CSV",
        resource_hash_sha256="a" * 64,
    )
    evidence = Evidence.objects.create(
        ingestion_run=run,
        external_record_id="SYN-EST-001",
        source_url=resource.canonical_url,
        payload_sha256="b" * 64,
        raw_payload_json={"cod_ipress": "90000001"},
        license_note="ODC-By 1.0",
    )
    org = Organization.objects.create(
        name="INSTITUCION SINTETICA",
        short_name="INST-SYN",
        sector_type=Organization.SectorType.PUBLICO,
        level=Organization.Level.NACIONAL,
    )
    est_type = EstablishmentType.objects.create(
        classification="CENTRO DE SALUD",
        facility_type="SIN INTERNAMIENTO",
        category_code="I-3",
    )
    dep = AdministrativeArea.objects.create(
        ubigeo_code="15",
        level=AdministrativeArea.Level.DEP,
        name="DEPARTAMENTO TEST",
    )
    dist = AdministrativeArea.objects.create(
        ubigeo_code="150101",
        level=AdministrativeArea.Level.DIST,
        name="DISTRITO TEST",
        parent=dep,
    )
    est = Establishment.objects.create(
        source=source,
        origin_identifier="SYN-EST-001",
        cod_ipress="90000001",
        name="ESTABLECIMIENTO SINTETICO",
        establishment_type=est_type,
        organization=org,
        primary_evidence=evidence,
    )
    assert est.is_publicly_visible is False
    assert est.editorial_status == Establishment.EditorialStatus.CAPTURADO_STAGING

    addr = Address.objects.create(
        establishment=est,
        administrative_area=dist,
        address_raw="AV. SINTETICA 123",
        ubigeo_raw="150101",
        evidence=evidence,
    )
    assert addr.administrative_area == dist

    geo = GeographicLocation.objects.create(
        establishment=est,
        raw_norte_lat=Decimal("-12.0463740"),
        raw_este_lon=Decimal("-77.0427930"),
        confidence_state=GeographicLocation.ConfidenceState.DECLARADA_EN_PERU,
        precision_level=GeographicLocation.PrecisionLevel.APROXIMADA,
        is_mappable=False,
        evidence=evidence,
    )
    assert geo.is_mappable is False

    doc_old = Document.objects.create(
        organization=org,
        title="Norma sintetica anterior",
        document_type=Document.DocumentType.RM,
        norm_number="RM-SYN-OLD-2025",
        processing_status=Document.ProcessingStatus.CLASIFICADO,
        review_status=Document.ReviewStatus.APROBADO_PUBLICACION,
        validity_status=Document.ValidityStatus.DEROGADA,
        publication_status=Document.PublicationStatus.SUSTITUIDO,
    )
    doc_new = Document.objects.create(
        organization=org,
        title="Norma sintetica vigente sucesora",
        document_type=Document.DocumentType.RM,
        norm_number="RM-SYN-NEW-2026",
        processing_status=Document.ProcessingStatus.CLASIFICADO,
        review_status=Document.ReviewStatus.APROBADO_PUBLICACION,
        validity_status=Document.ValidityStatus.VIGENTE,
        publication_status=Document.PublicationStatus.PUBLICADO,
    )
    doc_old.superseded_by = doc_new
    doc_old.save()

    assert doc_new.is_visible_in_default_catalog is True
    assert doc_new.requires_noindex is False
    assert doc_old.is_visible_in_default_catalog is False
    assert doc_old.is_visible_in_superseded_history is True
    assert doc_old.requires_noindex is True
    assert doc_old.SUPERSEDED_WARNING_TEXT == "DOCUMENTO SUSTITUIDO — NO VIGENTE"

    doc_ver = DocumentVersion.objects.create(
        document=doc_new,
        version_label="v1",
        evidence=evidence,
    )
    doc_src = DocumentSource.objects.create(
        document_version=doc_ver,
        source_resource=resource,
        official_url="https://example.invalid/normas/rm-syn-new",
    )
    assert doc_src.redistribution_policy == DocumentSource.RedistributionPolicy.METADATA_AND_LINK

    issue = ValidationIssue.objects.create(
        ingestion_run=run,
        entity_type="Establishment",
        entity_id=est.cod_ipress,
        issue_code="TEST_ISSUE",
        severity=ValidationIssue.Severity.MEDIA,
        description="Incidencia sintetica",
    )
    review = Review.objects.create(
        entity_type="Document",
        entity_id=str(doc_new.pk),
        validation_issue=issue,
        action=Review.Action.MARCAR_VIGENCIA,
        rationale="Verificacion sintetica de prueba",
    )
    rel = NormativeRelationship.objects.create(
        source_document=doc_new,
        target_document=doc_old,
        relation_type=NormativeRelationship.RelationType.SUSTITUYE,
        verified_by_review=review,
    )
    audit = AuditEvent.objects.create(
        actor_type=AuditEvent.ActorType.ADMIN_USER,
        actor_id="reviewer-test",
        entity_type="Document",
        entity_id=str(doc_new.pk),
        event_type="REVIEW_RECORDED",
        ingestion_run=run,
        review=review,
    )
    assert rel.pk is not None
    assert audit.pk is not None


@pytest.mark.models
@pytest.mark.django_db
def test_document_cannot_publish_without_human_approval():
    org = Organization.objects.create(
        name="EMISOR SINTETICO",
        sector_type=Organization.SectorType.PUBLICO,
    )
    with pytest.raises(ValidationError):
        Document.objects.create(
            organization=org,
            title="Intento de autopublicacion bloqueado",
            document_type=Document.DocumentType.NTS,
            norm_number="NTS-SYN-BLOCK",
            processing_status=Document.ProcessingStatus.PROCESADO,
            review_status=Document.ReviewStatus.PENDIENTE_REVISION,
            publication_status=Document.PublicationStatus.PUBLICADO,
        )


@pytest.mark.models
@pytest.mark.django_db
def test_geographic_location_blocks_mappable_for_invalid_or_cluster_states():
    source = Source.objects.create(
        code="SYN-GEO-SRC",
        name="Fuente Geo",
        institution="TEST",
        license_type=Source.LicenseType.ODC_BY,
        redistribution_allowed=True,
    )
    res = SourceResource.objects.create(
        source=source,
        resource_identifier="geo-csv",
        canonical_url="https://example.invalid/geo.csv",
        format=SourceResource.Format.CSV,
    )
    run = IngestionRun.objects.create(source_resource=res, extraction_method="TEST")
    ev = Evidence.objects.create(
        ingestion_run=run,
        external_record_id="G1",
        source_url=res.canonical_url,
        payload_sha256="c" * 64,
    )
    org = Organization.objects.create(name="ORG GEO", sector_type=Organization.SectorType.PUBLICO)
    et = EstablishmentType.objects.create(classification="CS", facility_type="T", category_code="I-3")
    est = Establishment.objects.create(
        source=source,
        origin_identifier="G1",
        cod_ipress="90000099",
        name="EST GEO",
        establishment_type=et,
        organization=org,
        primary_evidence=ev,
    )

    with pytest.raises(ValidationError):
        GeographicLocation.objects.create(
            establishment=est,
            confidence_state=GeographicLocation.ConfidenceState.SIN_COORDENADAS,
            is_mappable=True,
            evidence=ev,
        )

    # Politica F4-02: DECLARADA_EN_PERU nunca es mapeable aunque tenga coordenadas en Peru
    with pytest.raises(ValidationError):
        GeographicLocation.objects.create(
            establishment=est,
            raw_norte_lat=Decimal("-12.0463740"),
            raw_este_lon=Decimal("-77.0427930"),
            confidence_state=GeographicLocation.ConfidenceState.DECLARADA_EN_PERU,
            is_mappable=True,
            evidence=ev,
        )

    with pytest.raises(ValidationError):
        GeographicLocation.objects.create(
            establishment=est,
            confidence_state=GeographicLocation.ConfidenceState.COINCIDENTE_CON_DISTRITO,
            cluster_size=5,
            crosses_ubigeo=True,
            is_mappable=True,
            evidence=ev,
        )


@pytest.mark.models
@pytest.mark.django_db
def test_evidence_forbids_raw_payload_when_source_disallows_redistribution():
    source = Source.objects.create(
        code="SYN-LINK-ONLY",
        name="Fuente Solo Enlace",
        institution="TEST",
        license_type=Source.LicenseType.ART_9B_DL822,
        redistribution_allowed=False,
    )
    res = SourceResource.objects.create(
        source=source,
        resource_identifier="norms-html",
        canonical_url="https://example.invalid/norms",
        format=SourceResource.Format.HTML,
    )
    run = IngestionRun.objects.create(source_resource=res, extraction_method="OFFLINE_FIXTURE_HTML")
    with pytest.raises(ValidationError):
        Evidence.objects.create(
            ingestion_run=run,
            external_record_id="DOC-1",
            source_url=res.canonical_url,
            payload_sha256="d" * 64,
            raw_payload_json={"html": "no permitido"},
        )


@pytest.mark.models
@pytest.mark.django_db
def test_administrative_area_document_version_and_mappable_coord_guards():
    # AdministrativeArea exige longitud acorde al nivel (DEP=2, PROV=4, DIST=6)
    with pytest.raises(ValidationError):
        AdministrativeArea.objects.create(
            ubigeo_code="1501",
            level=AdministrativeArea.Level.DIST,
            name="DISTRITO CON UBIGEO CORTO",
        )

    # DocumentVersion bloquea PUBLICADO sin CLASIFICADO + APROBADO_PUBLICACION
    source = Source.objects.create(
        code="SYN-DV-SRC",
        name="Fuente DV",
        institution="TEST",
        license_type=Source.LicenseType.ODC_BY,
        redistribution_allowed=True,
    )
    res = SourceResource.objects.create(
        source=source,
        resource_identifier="dv-res",
        canonical_url="https://example.invalid/dv",
        format=SourceResource.Format.HTML,
    )
    run = IngestionRun.objects.create(source_resource=res, extraction_method="TEST")
    ev = Evidence.objects.create(
        ingestion_run=run,
        external_record_id="DV1",
        source_url=res.canonical_url,
        payload_sha256="e" * 64,
    )
    org = Organization.objects.create(name="ORG DV", sector_type=Organization.SectorType.PUBLICO)
    doc = Document.objects.create(
        organization=org,
        title="Norma sintetica borrador",
        document_type=Document.DocumentType.RM,
        norm_number="RM-DV-1",
    )
    with pytest.raises(ValidationError):
        DocumentVersion.objects.create(
            document=doc,
            version_label="v1-bad",
            processing_status=Document.ProcessingStatus.PROCESADO,
            review_status=Document.ReviewStatus.PENDIENTE_REVISION,
            publication_status=Document.PublicationStatus.PUBLICADO,
            evidence=ev,
        )

    # GeographicLocation rechaza is_mappable=True sin ninguna coordenada
    et = EstablishmentType.objects.create(classification="PS", facility_type="T", category_code="I-1")
    est = Establishment.objects.create(
        source=source,
        origin_identifier="DV1",
        cod_ipress="90000088",
        name="PUESTO SIN COORD",
        establishment_type=et,
        organization=org,
        primary_evidence=ev,
    )
    with pytest.raises(ValidationError):
        GeographicLocation.objects.create(
            establishment=est,
            confidence_state=GeographicLocation.ConfidenceState.DECLARADA_EN_PERU,
            is_mappable=True,
            evidence=ev,
        )
