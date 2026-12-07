"""Pruebas del pipeline offline de staging, idempotencia, errores y aislamiento."""

from __future__ import annotations

from pathlib import Path

import httpx
import pytest

from apps.audit.models import AuditEvent
from apps.documents.models import Document
from apps.establishments.models import Establishment
from apps.ingestion.connectors import PoliteHttpClient, SyntheticFixtureConnector
from apps.ingestion.models import Evidence, IngestionRun
from apps.ingestion.pipeline import StagingIngestionPipeline, UnverifiedSourceError
from apps.sources.models import Source, SourceResource
from apps.validation.models import ValidationIssue

FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"


def _create_source_and_resource(
    *,
    code: str = "SYN-SRC-01",
    fmt: str = SourceResource.Format.CSV,
    redistribution_allowed: bool = True,
) -> SourceResource:
    source = Source.objects.create(
        code=code,
        name=f"Fuente Sintetica {code}",
        institution="ENTIDAD SINTETICA",
        license_type=(
            Source.LicenseType.ODC_BY
            if redistribution_allowed
            else Source.LicenseType.ART_9B_DL822
        ),
        redistribution_allowed=redistribution_allowed,
    )
    return SourceResource.objects.create(
        source=source,
        resource_identifier=f"res-{code.lower()}",
        canonical_url=f"https://example.invalid/{code.lower()}",
        format=fmt,
    )


@pytest.mark.idempotency
@pytest.mark.django_db
def test_first_ingestion_idempotency_and_change_detection():
    resource = _create_source_and_resource()
    pipeline = StagingIngestionPipeline()

    # 1. Primera ingesta valida
    conn_v1 = SyntheticFixtureConnector(
        source_code=resource.source.code,
        resource_identifier=resource.resource_identifier,
        canonical_url=resource.canonical_url,
        fixture_format="CSV",
        fixture_path=FIXTURES_DIR / "establishments_v1.csv",
    )
    out1 = pipeline.execute(resource, conn_v1)
    assert out1.run.run_status == IngestionRun.RunStatus.COMPLETED
    assert out1.run.approval_status == IngestionRun.ApprovalStatus.PENDING
    assert out1.evidences_created == 3
    assert out1.run.records_seen == 3
    assert out1.run.records_changed == 3
    assert len(out1.run.resource_hash_sha256) == 64
    # Una fila sin coordenadas genera advertencia SIN_COORDENADAS
    assert out1.issues_created == 1
    assert ValidationIssue.objects.filter(issue_code="SIN_COORDENADAS").count() == 1
    # Invariante critica: ningun conector publica en catalogo ciudadano
    assert Establishment.objects.count() == 0
    assert Document.objects.count() == 0

    # 2. Segunda ingesta del mismo contenido -> NO_CHANGES sin duplicar Evidence
    out2 = pipeline.execute(resource, conn_v1)
    assert out2.run.run_status == IngestionRun.RunStatus.NO_CHANGES
    assert out2.run.approval_status == IngestionRun.ApprovalStatus.PENDING
    assert out2.evidences_created == 0
    assert Evidence.objects.count() == 3

    # 3. Cambio de contenido -> nuevo SHA-256, conserva evidencia original y cuenta solo cambiados
    conn_v2 = SyntheticFixtureConnector(
        source_code=resource.source.code,
        resource_identifier=resource.resource_identifier,
        canonical_url=resource.canonical_url,
        fixture_format="CSV",
        fixture_path=FIXTURES_DIR / "establishments_v2_changed.csv",
    )
    out3 = pipeline.execute(resource, conn_v2)
    assert out3.run.run_status == IngestionRun.RunStatus.COMPLETED
    assert out3.run.resource_hash_sha256 != out1.run.resource_hash_sha256
    assert out3.run.records_changed == 1  # Solo SYN-EST-001 cambio
    assert out3.evidences_created == 3
    # Evidencia original del run 1 intacta
    ev_orig = Evidence.objects.get(ingestion_run=out1.run, external_record_id="SYN-EST-001")
    assert ev_orig.raw_payload_json["name"] == "CENTRO DE SALUD SINTETICO NORTE"
    assert AuditEvent.objects.filter(entity_type="IngestionRun").count() == 3


@pytest.mark.idempotency
@pytest.mark.django_db
def test_invalid_file_and_partial_row_error_and_idempotent_reprocess():
    resource = _create_source_and_resource(code="SYN-SRC-ERR")
    pipeline = StagingIngestionPipeline()

    # Archivo invalido
    bad_conn = SyntheticFixtureConnector(
        source_code=resource.source.code,
        resource_identifier=resource.resource_identifier,
        canonical_url=resource.canonical_url,
        fixture_format="CSV",
        fixture_path=FIXTURES_DIR / "invalid_header.csv",
    )
    out_bad = pipeline.execute(resource, bad_conn)
    assert out_bad.run.run_status == IngestionRun.RunStatus.FAILED
    assert out_bad.run.validation_status == IngestionRun.ValidationStatus.FAILED
    assert out_bad.run.approval_status == IngestionRun.ApprovalStatus.PENDING
    assert out_bad.evidences_created == 0
    assert ValidationIssue.objects.filter(
        ingestion_run=out_bad.run, issue_code="INVALID_CSV_HEADER"
    ).exists()

    # Error parcial de una fila (2 validas + 1 invalida)
    partial_conn = SyntheticFixtureConnector(
        source_code=resource.source.code,
        resource_identifier=resource.resource_identifier,
        canonical_url=resource.canonical_url,
        fixture_format="CSV",
        fixture_path=FIXTURES_DIR / "establishments_partial_error.csv",
    )
    out_partial = pipeline.execute(resource, partial_conn)
    assert out_partial.run.run_status == IngestionRun.RunStatus.PARTIAL_ERROR
    assert out_partial.run.records_seen == 3
    assert out_partial.evidences_created == 2
    assert out_partial.run.errors_count == 1
    assert out_partial.run.warnings_count == 1  # fila SYN-EST-011 con (0,0)
    assert ValidationIssue.objects.filter(
        ingestion_run=out_partial.run, issue_code="SCHEMA_VALIDATION_ERROR"
    ).count() == 1
    assert ValidationIssue.objects.filter(
        ingestion_run=out_partial.run, issue_code="COORDENADA_INVALIDA"
    ).count() == 1

    # Reprocesamiento idempotente desde Evidence conservada sin duplicar
    before_ev_count = Evidence.objects.count()
    reproc = pipeline.reprocess_from_evidence(out_partial.run, partial_conn)
    assert len(reproc.valid_records) == 2
    assert Evidence.objects.count() == before_ev_count
    assert AuditEvent.objects.filter(event_type="INGESTION_REPROCESSED").count() == 1


@pytest.mark.idempotency
@pytest.mark.django_db
def test_simulated_http_error_and_304_in_pipeline():
    resource = _create_source_and_resource(code="SYN-SRC-HTTP")
    pipeline = StagingIngestionPipeline()
    csv_bytes = (FIXTURES_DIR / "establishments_v1.csv").read_bytes()

    mode = {"state": "fail"}

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nAllow: /\n")
        if mode["state"] == "fail":
            return httpx.Response(503)
        if request.headers.get("if-none-match") == '"etag-syn-1"':
            return httpx.Response(304, headers={"ETag": '"etag-syn-1"'})
        return httpx.Response(200, content=csv_bytes, headers={"ETag": '"etag-syn-1"'})

    transport = httpx.MockTransport(handler)
    with PoliteHttpClient(
        transport=transport,
        max_retries=2,
        base_backoff_seconds=0.01,
        default_min_delay_seconds=0.0,
        sleep_fn=lambda _: None,
    ) as client:
        conn = SyntheticFixtureConnector(
            source_code=resource.source.code,
            resource_identifier=resource.resource_identifier,
            canonical_url=resource.canonical_url,
            fixture_format="CSV",
            http_client=client,
        )

        # Error HTTP 503 simulado
        out_err = pipeline.execute(resource, conn)
        assert out_err.run.run_status == IngestionRun.RunStatus.FAILED
        assert ValidationIssue.objects.filter(
            ingestion_run=out_err.run, issue_code="COLLECTION_ERROR"
        ).exists()

        # Exito HTTP 200
        mode["state"] = "ok"
        out_ok = pipeline.execute(resource, conn)
        assert out_ok.run.run_status == IngestionRun.RunStatus.COMPLETED
        assert out_ok.run.http_etag == '"etag-syn-1"'
        assert out_ok.evidences_created == 3

        # Reconsulta condicional -> HTTP 304 Not Modified -> NO_CHANGES sin duplicar
        out_304 = pipeline.execute(resource, conn)
        assert out_304.run.run_status == IngestionRun.RunStatus.NO_CHANGES
        assert out_304.evidences_created == 0
        assert Evidence.objects.count() == 3


@pytest.mark.idempotency
@pytest.mark.django_db
def test_link_only_html_source_preserves_evidence_without_raw_payload():
    resource = _create_source_and_resource(
        code="SYN-SRC-DOC",
        fmt=SourceResource.Format.HTML,
        redistribution_allowed=False,
    )
    pipeline = StagingIngestionPipeline()
    conn = SyntheticFixtureConnector(
        source_code=resource.source.code,
        resource_identifier=resource.resource_identifier,
        canonical_url=resource.canonical_url,
        fixture_format="HTML",
        entity_kind="Document",
        fixture_path=FIXTURES_DIR / "documents_synthetic.html",
    )
    out = pipeline.execute(resource, conn)
    assert out.run.run_status == IngestionRun.RunStatus.COMPLETED
    assert out.run.approval_status == IngestionRun.ApprovalStatus.PENDING
    assert out.evidences_created == 2
    assert all(ev.raw_payload_json is None for ev in out.run.evidences.all())
    assert Document.objects.count() == 0


@pytest.mark.idempotency
@pytest.mark.django_db
def test_pipeline_rejects_unverified_or_inactive_sources_and_handles_duplicate_ids(tmp_path):
    pipeline = StagingIngestionPipeline()

    # 1. Fuente con licencia NO_VERIFICADA debe ser rechazada antes de recolectar
    unverified_src = Source.objects.create(
        code="SYN-UNVERIFIED",
        name="Fuente Sin Licencia",
        institution="TEST",
        license_type=Source.LicenseType.NO_VERIFICADA,
        redistribution_allowed=False,
        active=True,
    )
    unverified_res = SourceResource.objects.create(
        source=unverified_src,
        resource_identifier="blocked-csv",
        canonical_url="https://example.invalid/blocked.csv",
        format=SourceResource.Format.CSV,
    )
    blocked_conn = SyntheticFixtureConnector(
        source_code=unverified_src.code,
        resource_identifier=unverified_res.resource_identifier,
        canonical_url=unverified_res.canonical_url,
        fixture_format="CSV",
        fixture_path=FIXTURES_DIR / "establishments_v1.csv",
    )
    with pytest.raises(UnverifiedSourceError):
        pipeline.execute(unverified_res, blocked_conn)
    assert IngestionRun.objects.filter(source_resource=unverified_res).count() == 0

    # 2. Duplicado de external_record_id dentro del mismo lote no rompe la transaccion
    dup_csv = tmp_path / "dup_ids.csv"
    dup_csv.write_text(
        "external_record_id,cod_ipress,name,ubigeo,operational_status,category,sector,norte_lat,este_lon,phone_raw\n"
        "SYN-DUP-1,90000051,CENTRO DUPLICADO UNO,150101,ACTIVO,I-3,PUBLICO,-12.05,-77.04,01-4000051\n"
        "SYN-DUP-1,90000052,CENTRO DUPLICADO DOS,150101,ACTIVO,I-3,PUBLICO,-12.06,-77.05,01-4000052\n",
        encoding="utf-8",
    )
    valid_res = _create_source_and_resource(code="SYN-SRC-DUP")
    dup_conn = SyntheticFixtureConnector(
        source_code=valid_res.source.code,
        resource_identifier=valid_res.resource_identifier,
        canonical_url=valid_res.canonical_url,
        fixture_format="CSV",
        fixture_path=dup_csv,
    )
    out = pipeline.execute(valid_res, dup_conn)
    assert out.run.run_status == IngestionRun.RunStatus.PARTIAL_ERROR
    assert out.evidences_created == 1
    assert out.run.errors_count == 1
    assert ValidationIssue.objects.filter(
        ingestion_run=out.run, issue_code="DUPLICATE_EXTERNAL_RECORD_ID"
    ).count() == 1
