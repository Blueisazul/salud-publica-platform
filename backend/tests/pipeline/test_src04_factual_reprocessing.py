"""Pruebas de persistencia factual y reprocesamiento controlado de SRC-04 (METADATA_AND_LINK)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from django.core.exceptions import ValidationError

from apps.audit.models import AuditEvent
from apps.documents.models import Document
from apps.ingestion.connectors import GobPeMinsaConnector
from apps.ingestion.connectors.gob_pe_minsa import GOB_PE_MINSA_NORMAS_URL
from apps.ingestion.models import Evidence, IngestionRun
from apps.ingestion.pipeline import (
    FACTUAL_SCHEMA_VERSION_SRC04,
    StagingIngestionPipeline,
)
from apps.sources.models import Source, SourceResource

FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"
GOBPE_V1_HTML = FIXTURES_DIR / "gobpe_minsa_normas_v1.html"


def _create_src04_resource(code: str = "SRC-04") -> SourceResource:
    source = Source.objects.create(
        code=code,
        name="Gob.pe — MINSA Normas Legales",
        institution="Ministerio de Salud (MINSA)",
        license_type=Source.LicenseType.ART_9B_DL822,
        redistribution_allowed=False,
        terms_url="https://www.gob.pe/robots.txt",
        active=True,
    )
    return SourceResource.objects.create(
        source=source,
        resource_identifier="gobpe-minsa-normas-legales",
        canonical_url=GOB_PE_MINSA_NORMAS_URL,
        format=SourceResource.Format.HTML,
        expected_frequency="Weekly",
    )


@pytest.mark.idempotency
@pytest.mark.django_db
def test_src04_persists_allowed_factual_metadata_and_reprocesses_idempotently_without_html_or_pdf():
    resource = _create_src04_resource()
    pipeline = StagingIngestionPipeline()
    connector = GobPeMinsaConnector(offline_html_path=GOBPE_V1_HTML)

    outcome = pipeline.execute(resource, connector, actor_id="test-src04-factual")
    assert outcome.run.run_status == IngestionRun.RunStatus.COMPLETED
    assert outcome.evidences_created == 3
    assert Document.objects.count() == 0

    evidences = list(outcome.run.evidences.order_by("external_record_id"))
    original_hashes = {ev.external_record_id: ev.payload_sha256 for ev in evidences}
    original_urls = {ev.external_record_id: ev.source_url for ev in evidences}

    for ev in evidences:
        # Invariante estricta METADATA_AND_LINK: raw_payload_json siempre nulo
        assert ev.raw_payload_json is None
        fm = ev.factual_metadata_json
        assert isinstance(fm, dict)
        assert fm["schema_version"] == FACTUAL_SCHEMA_VERSION_SRC04
        assert fm["source_code"] == "SRC-04"
        assert fm["institution"] == "Ministerio de Salud (MINSA)"
        assert fm["redistribution_policy"] == "METADATA_AND_LINK"
        assert fm["pdf_downloaded"] is False
        assert fm["validity_status"] == "NO_VERIFICADA"
        assert fm["publication_status"] == "NO_PUBLICADO"
        assert "summary_excerpt" not in fm
        assert "summary_excerpt_raw" not in fm
        assert "html" not in fm
        serialized = json.dumps(fm, ensure_ascii=False).lower()
        assert "<html" not in serialized
        assert "<div" not in serialized
        assert "%pdf-" not in serialized

    # Norma con metadatos incompletos conserva published_at=None sin inventar fecha
    ev_9001003 = Evidence.objects.get(
        ingestion_run=outcome.run, external_record_id="gobpe-minsa-9001003"
    )
    assert ev_9001003.factual_metadata_json["published_at"] is None
    assert ev_9001003.factual_metadata_json["pdf_url"] == ""
    assert ev_9001003.factual_metadata_json["validation_status"] == "VALID_WITH_WARNINGS"
    assert "MISSING_PUBLISHED_DATE" in ev_9001003.factual_metadata_json["validation_warnings"]

    # Reprocesamiento controlado desde evidencia factual (sin leer HTML ni red)
    reproc1 = pipeline.reprocess_from_evidence(outcome.run, connector, actor_id="test-reproc-1")
    assert reproc1.records_seen == 3
    assert len(reproc1.valid_records) == 3
    assert reproc1.errors_count == 0
    reproc_ids = sorted(rec.external_record_id for rec in reproc1.valid_records)
    assert reproc_ids == ["gobpe-minsa-9001001", "gobpe-minsa-9001002", "gobpe-minsa-9001003"]

    # Reejecucion idempotente del reprocesamiento
    reproc2 = pipeline.reprocess_from_evidence(outcome.run, connector, actor_id="test-reproc-2")
    assert len(reproc2.valid_records) == 3
    assert Evidence.objects.filter(ingestion_run=outcome.run).count() == 3

    # Hashes, URLs y raw_payload_json=None intactos tras reprocesar
    for ev in outcome.run.evidences.all():
        assert ev.raw_payload_json is None
        assert ev.payload_sha256 == original_hashes[ev.external_record_id]
        assert ev.source_url == original_urls[ev.external_record_id]

    reproc_events = AuditEvent.objects.filter(
        ingestion_run=outcome.run, event_type="INGESTION_REPROCESSED"
    )
    assert reproc_events.count() == 2
    assert reproc_events.first().diff_after_json["reprocess_mode"] == "FACTUAL_METADATA"
    assert reproc_events.first().diff_after_json["evidences_mutated"] == 0
    assert reproc_events.first().diff_after_json["raw_payload_kept_null"] is True


@pytest.mark.models
@pytest.mark.django_db
def test_evidence_factual_metadata_blocks_html_pdf_and_disallowed_fields_for_src04():
    resource = _create_src04_resource("SRC-04-GUARD")
    run = IngestionRun.objects.create(
        source_resource=resource,
        extraction_method="GOB_PE_MINSA_OFFLINE_HTML",
        resource_hash_sha256="a" * 64,
    )

    # Prohibido almacenar HTML en factual_metadata_json
    with pytest.raises(ValidationError):
        Evidence.objects.create(
            ingestion_run=run,
            external_record_id="gobpe-bad-html",
            source_url="https://www.gob.pe/institucion/minsa/normas-legales/1-a",
            payload_sha256="b" * 64,
            raw_payload_json=None,
            factual_metadata_json={"title": "<html><body>Contenido prohibido</body></html>"},
        )

    # Prohibido almacenar claves fuera de allowlist o extractos editoriales en METADATA_AND_LINK
    with pytest.raises(ValidationError):
        Evidence.objects.create(
            ingestion_run=run,
            external_record_id="gobpe-bad-key",
            source_url="https://www.gob.pe/institucion/minsa/normas-legales/2-a",
            payload_sha256="c" * 64,
            raw_payload_json=None,
            factual_metadata_json={"summary_excerpt": "Extracto prohibido"},
        )

    # Prohibido inferir vigencia o marcar pdf_downloaded=True
    with pytest.raises(ValidationError):
        Evidence.objects.create(
            ingestion_run=run,
            external_record_id="gobpe-bad-validity",
            source_url="https://www.gob.pe/institucion/minsa/normas-legales/3-a",
            payload_sha256="d" * 64,
            raw_payload_json=None,
            factual_metadata_json={
                "source_code": "SRC-04",
                "validity_status": "VIGENTE",
                "pdf_downloaded": False,
            },
        )


@pytest.mark.idempotency
@pytest.mark.django_db
def test_src04_reprocessing_records_errors_for_incomplete_or_missing_factual_metadata():
    resource = _create_src04_resource("SRC-04-ERR")
    run = IngestionRun.objects.create(
        source_resource=resource,
        extraction_method="GOB_PE_MINSA_OFFLINE_HTML",
        resource_hash_sha256="1" * 64,
        run_status=IngestionRun.RunStatus.COMPLETED,
        validation_status=IngestionRun.ValidationStatus.PASSED,
    )
    # 1. Evidencia sin factual_metadata_json (ej. registro historico incompleto)
    Evidence.objects.create(
        ingestion_run=run,
        external_record_id="gobpe-minsa-8001",
        source_url="https://www.gob.pe/institucion/minsa/normas-legales/8001-sin-meta",
        payload_sha256="2" * 64,
        raw_payload_json=None,
        factual_metadata_json=None,
    )
    # 2. Evidencia con titulo invalido/vacio -> debe registrarse error sin crear ficha ficticia
    Evidence.objects.create(
        ingestion_run=run,
        external_record_id="gobpe-minsa-8002",
        source_url="https://www.gob.pe/institucion/minsa/normas-legales/8002-incompleta",
        payload_sha256="3" * 64,
        raw_payload_json=None,
        factual_metadata_json={
            "schema_version": FACTUAL_SCHEMA_VERSION_SRC04,
            "entity_type": "Document",
            "source_code": "SRC-04",
            "gobpe_numeric_id": "8002",
            "external_record_id": "gobpe-minsa-8002",
            "title": "X",
            "official_url": "https://www.gob.pe/institucion/minsa/normas-legales/8002-incompleta",
            "pdf_downloaded": False,
            "redistribution_policy": "METADATA_AND_LINK",
            "validity_status": "NO_VERIFICADA",
            "publication_status": "NO_PUBLICADO",
        },
    )

    pipeline = StagingIngestionPipeline()
    connector = GobPeMinsaConnector(offline_html_path=GOBPE_V1_HTML)
    result = pipeline.reprocess_from_evidence(run, connector, actor_id="test-err-reproc")

    assert len(result.valid_records) == 0
    assert result.errors_count == 2
    codes = {i.issue_code for i in result.issues}
    assert {"MISSING_FACTUAL_METADATA", "SCHEMA_VALIDATION_ERROR"}.issubset(codes)
    assert Document.objects.count() == 0
